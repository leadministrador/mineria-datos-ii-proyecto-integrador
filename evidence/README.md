# Evidencias

> [!TIP]
> Corrección 6: evidencias estructuradas (consigna 8.1).

Notebook: notebooks/01_exploracion_landing.ipynb

Fuentes: 8, con clave verificada (filas = únicas).

Eventos: 43.200 · v1 10.800 · v2 32.400.

Calidad: 211 costos < -0,01 · 2.038 unit vacíos con value · 0 event_id repetidos.

Volumen: 720 eventos por día · 120 por día y servicio.

Facturación: USD 160 · ARS 51 · EUR 29 · 13 subtotales negativos.

## Segunda entrega (notebook 02)

Bronze eventos: 43.200 · al repetir la carga: 43.200 (sin duplicados).

Silver: 40.956 · Quarantine: 2.244 · total 43.200.

Quarantine por motivo: costo_negativo 211 · unit_vacio 2.033 (consulta quarantine_usage_events).

Maestros en Bronze: customers_orgs 80 · users 800 · billing_monthly 240.

Silver billing: 240.

Gold org_daily_usage_by_service: 11.050 filas.

## Rutas del Data Lake

Landing: /content/proyecto/datalake/landing

Bronze: /content/proyecto/datalake/bronze/usage_events · customers_orgs · users · billing_monthly

Silver: /content/proyecto/datalake/silver/usage_events · billing_monthly

Quarantine: /content/proyecto/datalake/quarantine/usage_events

Gold: /content/proyecto/datalake/gold/org_daily_usage_by_service

Checkpoints: /content/proyecto/checkpoints/

## Muestras de Quarantine

```
event_id          cost_usd_increment  value    unit      motivo
evt_ls602epdij1k  0.0612              3.0463   NULL      unit_vacio
evt_4u08mhaeqytm  0.0000              0.0      NULL      unit_vacio
evt_z2csvu281t4y  1.7901              121.0    NULL      unit_vacio
evt_pmlgsgb29mur  -7.9514             129.0    count     costo_negativo
evt_9y3nrmfky3lu  -0.8771             10.5777  gb_hours  costo_negativo
evt_fac9pru3xlpd  -0.5116             10.3166  gb_hours  costo_negativo
```
## Serving en Astra DB (Cassandra)

Base mineria_datos_ii · Serverless (non-vector) · AWS us-east-2 · keyspace proyecto_integrador.

Tabla org_daily_usage_by_service: 11.050 filas cargadas (todo el Gold).

Tabla top_services_14d_by_org: 262 filas (organización y servicio con uso del 18/08 al 31/08/2025).

Control cruzado: org_g8sbi4q2 · database suma 92,0382 en la consulta 1 y en la consulta 2.

```
CONSULTA 1
SELECT usage_date, daily_cost_usd, requests FROM org_daily_usage_by_service
 WHERE org_id = 'org_g8sbi4q2' AND service = 'database'
   AND usage_date >= '2025-08-18' AND usage_date <= '2025-08-31';

CONSULTA 2
SELECT service, cost_14d_usd FROM top_services_14d_by_org
 WHERE org_id = 'org_g8sbi4q2' LIMIT 3;
-- database 92.0382 · compute 84.1779 · storage 62.054
```

![Consultas en Astra DB](68519630-36cf-4746-a9aa-e50320e3eb65.png)

## Entrega final · analítica, marts y consultas 3 a 5

Ejecución del 13/12/2026 en Colab, notebook 02 completo con "Ejecutar todas".

Analítica · cost_anomaly_mart: 11.050 filas · flag_z 88 · flag_mad 123 · coinciden en 81.

Tickets: Bronze 1.000 · Silver 1.000 · CSAT fuera de 1 a 5: 40 (marcados con csat_fuera_rango).

Marts Gold: tickets_by_org_date 984 · revenue_by_org_month 240 · genai_tokens_by_org_date 848.

Astra DB: tickets_by_severity_date 364 · revenue_by_org_month 240 · genai_tokens_by_org_date 848.

```
CONSULTA 3 · tickets críticos y tasa de SLA breach por día, 02/08 al 31/08
SELECT ticket_date, tickets, sla_breach_rate FROM tickets_by_severity_date
 WHERE severity = 'critical' AND ticket_date >= '2025-08-02';
-- 15 días · 2025-08-31 1 0.0 ... 2025-08-02 1 0.0

CONSULTA 4 · revenue mensual en USD con créditos e impuestos
SELECT month, subtotal_usd, credits_usd, taxes_usd, revenue_usd
  FROM revenue_by_org_month WHERE org_id = 'org_g8sbi4q2';
-- 2025-08-01 920.6 61.78 193.33 1052.15
-- 2025-07-01 333.52 0.0 70.04 403.56
-- 2025-06-01 -487.73 0.0 102.42 -385.31

CONSULTA 5 · tokens GenAI y costo estimado por día, 18/08 al 31/08
SELECT usage_date, genai_tokens, genai_cost_usd FROM genai_tokens_by_org_date
 WHERE org_id = 'org_pbhsahxt' AND usage_date >= '2025-08-18';
-- 14 días · 2025-08-31 2488 24.7227 ... 2025-08-18 3752 30.663
```

![Consultas 3, 4 y 5 en Astra DB](consultas_3_4_5.png)

## Pruebas automáticas y registro de ejecución

Ejecución del 14/12/2026 desde un entorno limpio de Colab, siguiendo el Quickstart del README (Ejecutar todas).

Pruebas (tests/, pytest): 13 passed.

Registro de ejecución (/content/proyecto/logs/ejecucion_<fecha>.json):

```
bronze/usage_events: 43200
silver/usage_events: 40956
quarantine/usage_events: 2244
bronze/customers_orgs: 80
bronze/users: 800
silver/billing_monthly: 240
silver/support_tickets: 1000
gold/org_daily_usage_by_service: 11050
gold/cost_anomaly_mart: 11050
gold/tickets_by_org_date: 984
gold/revenue_by_org_month: 240
gold/genai_tokens_by_org_date: 848
Errores: ninguno
```

![Pruebas y registro de ejecución](cb5347c0-3998-4a5f-8f29-fe02f0228265.png)
