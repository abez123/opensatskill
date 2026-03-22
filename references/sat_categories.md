# Categorías SAT para Clasificación de Gastos

Este archivo es referencia para clasificar gastos y determinar deducibilidad
según el régimen fiscal del usuario.

## Categorías Deducibles (todos los regímenes)

| Categoría | Ejemplos | Clave SAT aprox |
|-----------|----------|-----------------|
| transporte | Uber/Didi trabajo, gasolina, casetas, estacionamiento | D04 |
| alimentacion_negocio | Comidas con clientes, café de trabajo | D04 |
| oficina | Renta oficina/coworking, internet, luz, agua del despacho | D04 |
| equipo_computo | Laptop, monitor, teclado, mouse, cables | D04 |
| software | Suscripciones SaaS, licencias, dominios, hosting, APIs | D04 |
| telefonia | Plan celular, línea de negocio | D04 |
| papeleria | Hojas, tóner, artículos de oficina | D04 |
| honorarios | Pago a contador, abogado, freelancers | D04 |
| capacitacion | Cursos, talleres, certificaciones, libros técnicos | D04 |
| publicidad | Ads (Meta, Google), tarjetas de presentación, branding | D04 |
| seguros | Seguro de gastos médicos, vida, auto (parte negocio) | D05 |
| aportaciones_retiro | Afore voluntario, PPR | D05 |

## Categorías NO Deducibles

| Categoría | Ejemplos |
|-----------|----------|
| personal | Ropa personal, entretenimiento, streaming |
| alimentacion_personal | Comida del día a día, super para la casa |
| hogar | Renta de casa, servicios domésticos |
| salud_sin_factura | Farmacia sin factura, consultas sin CFDI |
| regalos | Regalos personales |
| prestamos | Préstamos personales dados o recibidos |
| ahorro | Depósitos a ahorro no PPR |

## Categorías Parcialmente Deducibles

| Categoría | Regla |
|-----------|-------|
| auto | Deducible hasta cierto monto anual si se usa para negocio |
| viajes | Deducibles si son de trabajo (requiere factura + justificación) |
| salud_facturada | Gastos médicos con CFDI son deducibles para persona física |

## Reglas por Régimen

### RESICO (Régimen Simplificado de Confianza)
- ISR: tasa reducida sobre ingresos facturados (1% - 2.5%)
- NO se deducen gastos para ISR (la tasa ya es preferencial)
- IVA: sí se puede acreditar IVA de gastos de la actividad
- Límite: ~$3.5M anuales (~$291,666 mensuales)
- Los gastos deducibles importan para IVA aunque no para ISR

### Actividad Empresarial y Profesional
- ISR: pagos provisionales sobre utilidad (ingresos − deducciones)
- SÍ se deducen gastos (reduce base gravable)
- Tasa efectiva: ~30% sobre utilidad
- Sin límite de ingresos

### RIF (ya no vigente pero algunos siguen)
- Similar a RESICO con descuentos graduales
- Si el usuario dice RIF, sugiérele verificar si ya lo migraron a RESICO

## Tips para Clasificación

1. Si el usuario dice "para el trabajo" o "del negocio" → probablemente deducible
2. Si dice "personal" o no menciona contexto de negocio → no deducible
3. En duda, clasifica como "general" y pregunta
4. "Con factura" activa `facturado: true` independientemente de la categoría
5. Montos en USD: registra en USD y anota tipo de cambio en notes
