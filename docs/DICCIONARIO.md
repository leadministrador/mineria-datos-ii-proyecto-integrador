# Diccionario de datos

Tipos tal como quedan en Parquet (Spark 4.0). Filas medidas en la ejecución del 13/12/2026.

## Bronze · usage_events (43.200 filas)

| Columna | Tipo | Descripción |
|---|---|---|
| event_id | string | identificador del evento (clave de deduplicación) |
| timestamp | string | fecha y hora del evento, tal como llega |
| org_id | string | organización cliente |
| resource_id | string | recurso que generó el uso |
| service | string | compute, storage, database, networking, analytics, genai |
| region | string | región del recurso |
| metric | string | requests, cpu_hours, storage_gb_hours |
| value | string | cantidad de la métrica (en Silver pasa a número) |
| unit | string | unidad de value |
| cost_usd_increment | decimal(10,4) | costo del evento en USD |
| schema_version | bigint | 1 o 2 (la 2 agrega carbon_kg y genai_tokens desde el 18/07/2025) |
| carbon_kg | decimal(10,4) | huella de carbono (solo v2) |
| genai_tokens | bigint | tokens de GenAI (solo v2) |
| event_ts | timestamp | timestamp convertido (watermark) |
| event_date | date | fecha del evento (partición) |
| ingest_ts | timestamp | momento de ingesta |
| source_file | string | archivo JSONL de origen |

## Silver · usage_events (40.956 filas)

Mismas columnas que Bronze, con value como decimal(12,4), más:

| Columna | Tipo | Descripción |
|---|---|---|
| industry | string | industria de la organización (de customers_orgs) |
| plan_tier | string | plan de la organización (de customers_orgs) |

## Quarantine · usage_events (2.244 filas)

Mismas columnas que Bronze, más motivo (string): unit_vacio, costo_negativo o sin_event_id.

## Bronze · customers_orgs (80 filas)

| Columna | Tipo | Descripción |
|---|---|---|
| org_id | string | clave de la organización |
| org_name | string | nombre |
| industry | string | industria |
| hq_region | string | región de la casa central |
| plan_tier | string | plan contratado |
| is_enterprise | string | si es cliente enterprise |
| signup_date | date | fecha de alta |
| sales_rep | string | vendedor asignado |
| lifecycle_stage | string | etapa del cliente |
| marketing_source | string | canal de adquisición |
| nps_score | decimal(5,1) | puntaje NPS |
| ingest_ts · source_file | | metadatos de ingesta |

## Bronze · users (800 filas)

user_id (clave) · org_id · email (dato personal, no sale de Bronze) · role · active · created_at · last_login · ingest_ts · source_file.

## Silver · billing_monthly (240 filas)

| Columna | Tipo | Descripción |
|---|---|---|
| invoice_id | string | clave de la factura |
| org_id | string | organización |
| month | date | mes facturado (partición) |
| subtotal | decimal(12,2) | subtotal en la moneda original (13 negativos: ajustes) |
| credits | decimal(12,2) | créditos; nulo → 0 |
| taxes | decimal(12,2) | impuestos |
| currency | string | USD, EUR, ARS |
| exchange_rate_to_usd | decimal(10,5) | tasa a USD informada |
| ingest_ts · source_file | | metadatos de ingesta |

## Silver · support_tickets (1.000 filas)

| Columna | Tipo | Descripción |
|---|---|---|
| ticket_id | string | clave del ticket |
| org_id | string | organización |
| category | string | tipo de problema |
| severity | string | low, medium, high, critical |
| created_at | date | fecha de apertura |
| ticket_date | date | igual a created_at (partición) |
| resolved_at | date | fecha de cierre (nula si sigue abierto) |
| csat | double | satisfacción de 1 a 5; fuera de rango → nulo |
| csat_fuera_rango | boolean | CSAT original fuera de 1 a 5 |
| sla_breached | boolean | si incumplió el SLA |
| ingest_ts · source_file | | metadatos de ingesta |

## Gold · org_daily_usage_by_service (11.050 filas)

Grano: día × organización × servicio. Columnas: org_id, service, usage_date (partición), daily_cost_usd, requests, genai_tokens, carbon_kg.

## Gold · cost_anomaly_mart (11.050 filas)

Grano: día × organización × servicio.

| Columna | Tipo | Descripción |
|---|---|---|
| daily_cost_usd | decimal | costo del día |
| dias_serie | bigint | días con uso en la serie org × servicio |
| costo_promedio · costo_desvio | decimal · double | centro y dispersión para z-score |
| costo_mediana · costo_mad | double | centro y dispersión para MAD |
| z_score · mad_score | double | distancia del día a lo normal |
| veces_mediana | double | costo del día ÷ mediana |
| flag_z · flag_mad | boolean | anomalía según cada método (oficial: flag_mad, D15) |

## Gold · tickets_by_org_date (984 filas)

Grano: día × organización × severidad. Columnas: org_id, ticket_date (partición), severity, tickets, sla_breach_rate (0 a 1), csat_avg.

## Gold · revenue_by_org_month (240 filas)

Grano: mes × organización. Columnas: org_id, month (partición), facturas, subtotal_usd, credits_usd, taxes_usd, revenue_usd = (subtotal − créditos + impuestos) × tasa (D17), subtotales_negativos.

## Gold · genai_tokens_by_org_date (848 filas)

Grano: día × organización, solo eventos con tokens (18/07 al 31/08/2025). Columnas: org_id, usage_date (partición), genai_tokens, genai_cost_usd.

## Astra DB · keyspace proyecto_integrador

| Tabla | Clave primaria | Filas | Consulta |
|---|---|---|---|
| org_daily_usage_by_service | ((org_id, service), usage_date DESC) | 11.050 | 1 |
| top_services_14d_by_org | ((org_id), cost_14d_usd DESC, service) | 262 | 2 |
| tickets_by_severity_date | ((severity), ticket_date DESC) | 364 | 3 |
| revenue_by_org_month | ((org_id), month DESC) | 240 | 4 |
| genai_tokens_by_org_date | ((org_id), usage_date DESC) | 848 | 5 |
