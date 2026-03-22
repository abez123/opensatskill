# 💰 Lana — Tu Contador de Bolsillo

**Skill para [OpenClaw](https://openclaw.ai)** · Asistente fiscal para freelancers mexicanos

> Hablas por chat → Lana registra, clasifica según el SAT, calcula ISR/IVA, y genera reportes para tu contador.

---

## Qué hace

```
Tú:   Me pagaron 30 mil de un proyecto, con factura
Lana: ✅ Ingreso registrado
      💰 $30,000 — Proyecto (facturado)
      📊 Llevas $30,000 en ingresos este mes

Tú:   Gasté 450 en Uber pal cliente  
Lana: ✅ Gasto registrado
      💸 $450 — Uber al cliente
      📁 Transporte (deducible ✓)

Tú:   89 pesos de Netflix
Lana: ✅ Gasto registrado
      💸 $89 — Netflix
      📁 Personal (NO deducible)

Tú:   ¿Cuánto le debo al SAT?
Lana: 📊 Marzo 2026 — RESICO
      ISR estimado: $330 (1.1% sobre $30,000)
      IVA por pagar: $4,728
      ⚠️ Estimados — consulta a tu contador
```

## Por qué existe

4.7 millones de freelancers en RESICO en México. La mayoría olvida registrar gastos deducibles, no sabe cuánto debe al SAT cada mes, y su contador recibe datos incompletos. Lana resuelve eso desde el chat que ya usas.

## Instalación

### Opción 1: Manual

```bash
# Clonar
git clone https://github.com/TU-USUARIO/lana-openclaw-skill.git

# Copiar a skills de OpenClaw
cp -r lana-openclaw-skill ~/.openclaw/skills/lana

# O si usas workspace:
cp -r lana-openclaw-skill ~/.openclaw/workspace/skills/lana
```

### Opción 2: ClawHub (cuando se publique)

```bash
npx clawhub@latest install lana
```

### Activar

En la UI de OpenClaw: **Settings → Skills → Entries → lana → Enabled**

O en `openclaw.json`:

```json
{
  "skills": {
    "entries": {
      "lana": { "enabled": true }
    }
  }
}
```

Reinicia: `openclaw gateway restart`

## Requisitos

- Python 3.8+ (sin dependencias externas, solo stdlib)
- OpenClaw con `exec` tool habilitado
- Cualquier canal: Slack, Telegram, WhatsApp, Discord, WebChat...

## Estructura

```
lana/
├── SKILL.md                    # Instrucciones para el agente
├── scripts/
│   └── lana_ledger.py          # Motor de registro y cálculos fiscales
└── references/
    └── sat_categories.md       # Categorías deducibles SAT por régimen
```

## Regímenes soportados

| Régimen | ISR | Deducciones | IVA |
|---------|-----|-------------|-----|
| **RESICO** | 1-2.5% sobre ingresos facturados | No aplican para ISR | Sí se acredita |
| **Actividad Empresarial** | 30% sobre utilidad | Sí reducen base gravable | Sí se acredita |
| **RIF** (legacy) | Sugiere migrar a RESICO | — | — |

## Comandos disponibles

| Acción | Trigger en chat |
|--------|----------------|
| Registrar gasto | "gasté 450 en Uber" |
| Registrar ingreso | "me pagaron 30 mil" |
| Con factura | agrega "con factura" |
| Ver resumen | "¿cómo voy?" / "resumen" |
| Calcular impuestos | "¿cuánto le debo al SAT?" |
| Exportar para contador | "resumen para mi contador" |
| Configurar régimen | "soy freelancer en RESICO" |
| Ver últimos gastos | "últimos movimientos" |

## Coloquialismos mexicanos

Lana entiende:

- "me cayó" / "me depositaron" → ingreso
- "solté" / "pagué" → gasto
- "5 mil" → $5,000
- "baro" / "varo" → pregunta monto exacto
- "con factura" / "facturado" → marca como facturado
- "para el negocio" → deducible
- Netflix, Spotify, streaming → personal, no deducible

## Cómo funciona por dentro

1. **SKILL.md** le enseña al LLM a interpretar mensajes fiscales en español mexicano
2. El agente extrae: monto, tipo (ingreso/gasto), concepto, categoría
3. Ejecuta `lana_ledger.py` con los parámetros extraídos
4. El script persiste en `~/.lana/ledger.json` (JSON plano, portable)
5. Para consultas, ejecuta `summary` o `taxes` y presenta los resultados

### Cálculo ISR RESICO

Usa las tablas oficiales del SAT:

| Ingresos mensuales | Tasa |
|-------------------|------|
| Hasta $25,000 | 1.0% |
| $25,001 — $50,000 | 1.1% |
| $50,001 — $83,333 | 1.5% |
| $83,334 — $208,333 | 2.0% |
| $208,334 — $291,666 | 2.5% |

### Cálculo IVA

```
IVA por pagar = IVA cobrado (16% de ingresos facturados)
              − IVA acreditable (16% de gastos deducibles facturados)
```

## Roadmap

- [ ] Leer CFDIs (XML del SAT) automáticamente
- [ ] Reconciliación banco vs registros
- [ ] Integración con portal del SAT
- [ ] Multi-moneda con tipo de cambio automático
- [ ] Dashboard HTML generado por el agente
- [ ] Alertas de fechas límite de declaración

## FAQ

**¿Qué tan preciso es el cálculo?**
Usa las tablas reales del SAT para RESICO. Siempre marca como estimados. No reemplaza al contador.

**¿Funciona sin internet?**
Sí. Todo es local: Python stdlib + JSON. Solo necesitas la conexión del canal de chat.

**¿Puedo usarlo para un negocio, no solo freelance?**
Sí, pero está optimizado para persona física. Para empresas más complejas, úsalo como registro rápido y exporta para tu contador.

**¿Se puede adaptar a otro país?**
Sí. Cambia `sat_categories.md` por las reglas fiscales de tu país y ajusta las tablas en `lana_ledger.py`.

## Licencia

MIT — Úsalo, modifícalo, compártelo.

## Autor

**Abel García** · [Bluemar AI](https://bluemar.ai) · Jalisco, México

Hecho con 🌮 para la comunidad VibeRacing 2026.

---

*¿Te sirvió? Dale ⭐ al repo y compártelo con otros freelancers.*
