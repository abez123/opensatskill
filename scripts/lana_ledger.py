#!/usr/bin/env python3
"""
Lana Ledger — Motor fiscal para freelancers mexicanos
Maneja el registro, consulta, cálculo de impuestos y exportación de movimientos.
"""

import json
import uuid
import sys
import os
from datetime import datetime, timezone, timedelta
from pathlib import Path
import argparse
import csv
import io

# Timezone México Central
MX_TZ = timezone(timedelta(hours=-6))
LANA_DIR = Path.home() / ".lana"
LEDGER_FILE = LANA_DIR / "ledger.json"
CONFIG_FILE = LANA_DIR / "config.json"

# Tablas ISR RESICO 2024-2026 (mensual)
RESICO_TABLE = [
    (0,        25000.00,   0.01),
    (25000.01, 50000.00,   0.011),
    (50000.01, 83333.33,   0.015),
    (83333.34, 208333.33,  0.02),
    (208333.34, 291666.67, 0.025),  # tope RESICO mensual ~3.5M anual
]

DEFAULT_CONFIG = {
    "regimen": "RESICO",
    "iva_rate": 0.16,
    "monthly_resico_limit": 291666.67,
    "nombre": "",
    "rfc": "",
}

# --- Helpers ---

def ensure_dirs():
    LANA_DIR.mkdir(parents=True, exist_ok=True)

def load_ledger():
    ensure_dirs()
    if LEDGER_FILE.exists():
        with open(LEDGER_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_ledger(entries):
    ensure_dirs()
    with open(LEDGER_FILE, "w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False, indent=2)

def load_config():
    ensure_dirs()
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return DEFAULT_CONFIG.copy()

def save_config(cfg):
    ensure_dirs()
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

def now_mx():
    return datetime.now(MX_TZ)

def parse_month(month_str):
    """Returns (year, month) tuple from 'current', '2026-03', etc."""
    if month_str == "current":
        n = now_mx()
        return (n.year, n.month)
    parts = month_str.split("-")
    return (int(parts[0]), int(parts[1]))

def filter_by_month(entries, year, month):
    results = []
    for e in entries:
        ts = e.get("timestamp", "")
        try:
            dt = datetime.fromisoformat(ts)
            if dt.year == year and dt.month == month:
                results.append(e)
        except (ValueError, TypeError):
            continue
    return results

def calc_resico_isr(monthly_income):
    """Calcula ISR RESICO basado en tabla de tasas."""
    for low, high, rate in RESICO_TABLE:
        if low <= monthly_income <= high:
            return monthly_income * rate
    # Above RESICO limit
    if monthly_income > RESICO_TABLE[-1][1]:
        return monthly_income * 0.025  # max rate, but should flag
    return 0.0

# --- Commands ---

def cmd_add(args):
    entries = load_ledger()
    entry = {
        "id": str(uuid.uuid4()),
        "timestamp": now_mx().isoformat(),
        "type": args.type,
        "amount": float(args.amount),
        "currency": getattr(args, "currency", "MXN") or "MXN",
        "concept": args.concept,
        "category": getattr(args, "category", "general") or "general",
        "deducible": str(getattr(args, "deducible", "false")).lower() == "true",
        "facturado": str(getattr(args, "facturado", "false")).lower() == "true",
        "notes": getattr(args, "notes", "") or "",
    }
    entries.append(entry)
    save_ledger(entries)
    print(json.dumps(entry, ensure_ascii=False, indent=2))

def cmd_summary(args):
    entries = load_ledger()
    year, month = parse_month(args.month)
    monthly = filter_by_month(entries, year, month)

    ingresos = [e for e in monthly if e["type"] == "ingreso"]
    gastos = [e for e in monthly if e["type"] == "gasto"]

    total_ingresos = sum(e["amount"] for e in ingresos)
    total_gastos = sum(e["amount"] for e in gastos)
    gastos_deducibles = sum(e["amount"] for e in gastos if e.get("deducible"))
    gastos_no_deducibles = total_gastos - gastos_deducibles
    ingresos_facturados = sum(e["amount"] for e in ingresos if e.get("facturado"))
    gastos_facturados_ded = sum(e["amount"] for e in gastos if e.get("deducible") and e.get("facturado"))

    neto = total_ingresos - total_gastos

    # Tax estimates
    config = load_config()
    regimen = config.get("regimen", "RESICO")
    iva_rate = config.get("iva_rate", 0.16)

    if regimen == "RESICO":
        isr_est = calc_resico_isr(ingresos_facturados)
    else:
        utilidad = ingresos_facturados - gastos_deducibles
        isr_est = max(0, utilidad * 0.30)  # simplified provisional

    iva_cobrado = ingresos_facturados * iva_rate
    iva_acreditable = gastos_facturados_ded * iva_rate
    iva_por_pagar = max(0, iva_cobrado - iva_acreditable)

    month_name = datetime(year, month, 1).strftime("%B %Y")
    summary = {
        "periodo": f"{month_name}",
        "regimen": regimen,
        "ingresos": {
            "total": total_ingresos,
            "facturados": ingresos_facturados,
            "count": len(ingresos),
        },
        "gastos": {
            "total": total_gastos,
            "deducibles": gastos_deducibles,
            "no_deducibles": gastos_no_deducibles,
            "count": len(gastos),
        },
        "neto": neto,
        "impuestos_estimados": {
            "isr": round(isr_est, 2),
            "iva_cobrado": round(iva_cobrado, 2),
            "iva_acreditable": round(iva_acreditable, 2),
            "iva_por_pagar": round(iva_por_pagar, 2),
        },
        "by_category": {},
    }

    # Group by category
    for e in monthly:
        cat = e.get("category", "general")
        if cat not in summary["by_category"]:
            summary["by_category"][cat] = {"ingresos": 0, "gastos": 0}
        key = "ingresos" if e["type"] == "ingreso" else "gastos"
        summary["by_category"][cat][key] += e["amount"]

    print(json.dumps(summary, ensure_ascii=False, indent=2))

def cmd_taxes(args):
    entries = load_ledger()
    year, month = parse_month(args.month)
    monthly = filter_by_month(entries, year, month)
    config = load_config()
    regimen = config.get("regimen", "RESICO")
    iva_rate = config.get("iva_rate", 0.16)

    ingresos_facturados = sum(e["amount"] for e in monthly if e["type"] == "ingreso" and e.get("facturado"))
    gastos_ded_fact = sum(e["amount"] for e in monthly if e["type"] == "gasto" and e.get("deducible") and e.get("facturado"))

    if regimen == "RESICO":
        isr = calc_resico_isr(ingresos_facturados)
        method = f"RESICO: tasa aplicada sobre ${ingresos_facturados:,.2f} facturados"
    else:
        utilidad = ingresos_facturados - gastos_ded_fact
        isr = max(0, utilidad * 0.30)
        method = f"Provisional 30% sobre utilidad fiscal ${utilidad:,.2f}"

    iva_cobrado = ingresos_facturados * iva_rate
    iva_acreditable = gastos_ded_fact * iva_rate

    taxes = {
        "periodo": f"{year}-{month:02d}",
        "regimen": regimen,
        "isr": {
            "estimado": round(isr, 2),
            "metodo": method,
        },
        "iva": {
            "cobrado": round(iva_cobrado, 2),
            "acreditable": round(iva_acreditable, 2),
            "por_pagar": round(max(0, iva_cobrado - iva_acreditable), 2),
        },
        "disclaimer": "Estos son ESTIMADOS. Consulta a tu contador para cifras exactas.",
    }
    print(json.dumps(taxes, ensure_ascii=False, indent=2))

def cmd_list(args):
    entries = load_ledger()
    n = int(args.last) if args.last else 10
    recent = entries[-n:]
    for e in recent:
        icon = "💰" if e["type"] == "ingreso" else "💸"
        ded = "✓ded" if e.get("deducible") else ""
        fac = "📄" if e.get("facturado") else ""
        print(f'{icon} ${e["amount"]:>10,.2f}  {e["category"]:<15} {ded} {fac}  {e["concept"]}  [{e["timestamp"][:10]}]  id:{e["id"][:8]}')

def cmd_delete(args):
    entries = load_ledger()
    original_len = len(entries)
    entries = [e for e in entries if not e["id"].startswith(args.id)]
    if len(entries) < original_len:
        save_ledger(entries)
        print(f"Eliminado. {original_len - len(entries)} entrada(s) borrada(s).")
    else:
        print(f"No se encontró entrada con id que inicie con '{args.id}'")

def cmd_export(args):
    entries = load_ledger()
    year, month = parse_month(args.month)
    monthly = filter_by_month(entries, year, month)
    config = load_config()
    fmt = getattr(args, "format", "markdown") or "markdown"

    if fmt == "csv":
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=[
            "timestamp", "type", "amount", "concept", "category", "deducible", "facturado", "notes"
        ])
        writer.writeheader()
        for e in monthly:
            writer.writerow({k: e.get(k, "") for k in writer.fieldnames})
        print(output.getvalue())
    else:
        # Markdown report
        month_name = datetime(year, month, 1).strftime("%B %Y")
        ingresos = [e for e in monthly if e["type"] == "ingreso"]
        gastos = [e for e in monthly if e["type"] == "gasto"]
        total_ing = sum(e["amount"] for e in ingresos)
        total_gas = sum(e["amount"] for e in gastos)
        gas_ded = sum(e["amount"] for e in gastos if e.get("deducible"))

        lines = [
            f"# Reporte Fiscal — {month_name}",
            f"**Régimen:** {config.get('regimen', 'N/A')}",
            f"**RFC:** {config.get('rfc', 'N/A')}",
            f"**Generado:** {now_mx().strftime('%Y-%m-%d %H:%M')}",
            "",
            "## Ingresos",
            "| Fecha | Concepto | Monto | Facturado |",
            "|-------|----------|------:|:---------:|",
        ]
        for e in ingresos:
            fac = "✓" if e.get("facturado") else "—"
            lines.append(f'| {e["timestamp"][:10]} | {e["concept"]} | ${e["amount"]:,.2f} | {fac} |')
        lines.append(f"| | **Total ingresos** | **${total_ing:,.2f}** | |")
        lines.append("")
        lines.append("## Gastos")
        lines.append("| Fecha | Concepto | Monto | Categoría | Deducible | Facturado |")
        lines.append("|-------|----------|------:|-----------|:---------:|:---------:|")
        for e in gastos:
            ded = "✓" if e.get("deducible") else "—"
            fac = "✓" if e.get("facturado") else "—"
            lines.append(f'| {e["timestamp"][:10]} | {e["concept"]} | ${e["amount"]:,.2f} | {e.get("category","")} | {ded} | {fac} |')
        lines.append(f"| | **Total gastos** | **${total_gas:,.2f}** | | | |")
        lines.append(f"| | **Gastos deducibles** | **${gas_ded:,.2f}** | | | |")
        lines.append("")
        lines.append("## Resumen")
        lines.append(f"- **Neto:** ${total_ing - total_gas:,.2f}")
        lines.append(f"- **Gastos deducibles:** ${gas_ded:,.2f} ({(gas_ded/total_gas*100) if total_gas > 0 else 0:.1f}% del gasto)")
        lines.append("")
        lines.append("---")
        lines.append("*Generado por Lana — estimados fiscales, consulte a su contador.*")
        print("\n".join(lines))

def cmd_config(args):
    config = load_config()
    if args.show:
        print(json.dumps(config, ensure_ascii=False, indent=2))
        return
    if args.set:
        for pair in args.set:
            key, val = pair.split("=", 1)
            # Try to parse as number
            try:
                val = float(val)
                if val == int(val):
                    val = int(val)
            except ValueError:
                pass
            config[key] = val
        save_config(config)
        print(json.dumps(config, ensure_ascii=False, indent=2))

# --- Main ---

def main():
    parser = argparse.ArgumentParser(description="Lana Ledger — Motor fiscal")
    sub = parser.add_subparsers(dest="command")

    # add
    p_add = sub.add_parser("add")
    p_add.add_argument("--type", required=True, choices=["ingreso", "gasto"])
    p_add.add_argument("--amount", required=True, type=float)
    p_add.add_argument("--concept", required=True)
    p_add.add_argument("--category", default="general")
    p_add.add_argument("--deducible", default="false")
    p_add.add_argument("--facturado", default="false")
    p_add.add_argument("--currency", default="MXN")
    p_add.add_argument("--notes", default="")

    # summary
    p_sum = sub.add_parser("summary")
    p_sum.add_argument("--month", default="current")

    # taxes
    p_tax = sub.add_parser("taxes")
    p_tax.add_argument("--month", default="current")

    # list
    p_list = sub.add_parser("list")
    p_list.add_argument("--last", default="10")

    # delete
    p_del = sub.add_parser("delete")
    p_del.add_argument("--id", required=True)

    # export
    p_exp = sub.add_parser("export")
    p_exp.add_argument("--month", default="current")
    p_exp.add_argument("--format", default="markdown", choices=["markdown", "csv"])

    # config
    p_cfg = sub.add_parser("config")
    p_cfg.add_argument("--show", action="store_true")
    p_cfg.add_argument("--set", nargs="*")

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(1)

    commands = {
        "add": cmd_add,
        "summary": cmd_summary,
        "taxes": cmd_taxes,
        "list": cmd_list,
        "delete": cmd_delete,
        "export": cmd_export,
        "config": cmd_config,
    }
    commands[args.command](args)

if __name__ == "__main__":
    main()
