# Gobierno del dato

Consigna: calidad, metadatos, linaje, responsabilidades, acceso, seguridad y observabilidad como capacidades transversales.

## 1. Responsabilidades

| Rol | Responsable | Qué hace |
|---|---|---|
| Ingeniería de datos (dueño técnico) | Leandro Lencina | Pipeline, calidad, Astra DB, repositorio |
| FinOps (consumidor) | Área de costos | Usa org_daily_usage_by_service, cost_anomaly_mart y revenue_by_org_month |
| Soporte (consumidor) | Área de soporte | Usa tickets_by_org_date y la consulta 3 |
| Producto (consumidor) | Área de producto | Usa genai_tokens_by_org_date y la consulta 5 |

Proyecto individual: los roles de consumidor representan a los usuarios de la consigna 2.3.

## 2. Linaje

| Fuente (Landing) | Bronze | Silver / Quarantine | Gold | Astra DB |
|---|---|---|---|---|
| usage_events_stream/*.jsonl | usage_events | usage_events (+ industry, plan_tier) · quarantine/usage_events con motivo | org_daily_usage_by_service · cost_anomaly_mart · genai_tokens_by_org_date | org_daily_usage_by_service · top_services_14d_by_org · genai_tokens_by_org_date |
| customers_orgs.csv | customers_orgs | se une a Silver de eventos | — | — |
| users.csv | users | — | — | — |
| billing_monthly.csv | billing_monthly | billing_monthly (credits nulo → 0) | revenue_by_org_month | revenue_by_org_month |
| support_tickets.csv | support_tickets | support_tickets (csat_fuera_rango) | tickets_by_org_date | tickets_by_severity_date |

Cada fila guarda de dónde vino: source_file (archivo de Landing) e ingest_ts (momento de ingesta).

## 3. Metadatos

| Columna | Dónde | Para qué |
|---|---|---|
| source_file | Bronze y Silver | archivo de origen (linaje por fila) |
| ingest_ts | Bronze y Silver | cuándo entró el dato |
| event_ts / event_date | eventos | fecha del evento, partición |
| motivo | Quarantine | por qué no pasó la regla |
| csat_fuera_rango | Silver tickets | CSAT inválido marcado |
| subtotales_negativos | Gold revenue | facturas de ajuste en el mes |

## 4. Controles de calidad

| Control | Dónde | Resultado medido (13/12) |
|---|---|---|
| Regla de eventos: event_id no nulo, costo ≥ −0,01, unit presente si hay value | Silver | 40.956 pasan · 2.244 a Quarantine |
| Motivo de Quarantine | Quarantine | 2.033 unit_vacio · 211 costo_negativo |
| Sin duplicados por event_id (watermark 60 días) | Bronze | 43.200 antes y después de re-ejecutar |
| Sin duplicados por clave en maestros y tickets | Bronze | 80 · 800 · 240 · 1.000 |
| CSAT entre 1 y 5 | Silver tickets | 40 marcados |
| Anomalía de costo (MAD) | Gold | 123 días marcados |
| Silver + Quarantine = Bronze | control cruzado | 40.956 + 2.244 = 43.200 |

Las pruebas automáticas de estos controles están en tests/.

## 5. Acceso y seguridad

- El repositorio es público y no tiene credenciales ni datos: el dataset se sube a Colab en cada ejecución.
- El token de Astra está en los Secretos de Colab (ASTRA_TOKEN), con acceso solo para este notebook (D14).
- El Secure Connect Bundle se sube a Colab y nunca al repositorio.
- users.csv tiene emails (dato personal): queda en Bronze y no pasa a Silver, Gold ni Astra.
- Astra DB: una sola base (mineria_datos_ii) y un keyspace (proyecto_integrador) para el proyecto.

## 6. Observabilidad

- Cada celda imprime los conteos de su zona: Bronze, Silver, Quarantine, maestros, Gold, marts y filas cargadas en Astra.
- El streaming usa queryName y lastProgress para ver cuántas filas entraron en cada lote.
- Las salidas esperadas y las capturas están en evidence/README.md.
- Si Astra responde 401, revisar si la base está Hibernated (README, solución de problemas).
