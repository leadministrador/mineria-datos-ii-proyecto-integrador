# Arquitectura final · Entrega final

Minería de Datos II · ISTEA · 2C 2026 · Leandro Lencina

Documentación técnica de la solución entregada (consigna 7.5). El diseño de la primera entrega queda en DISENO.md.

| Tema | Documento |
|---|---|
| Arquitectura final, modelo de serving, analítica y limitaciones | este archivo |
| Diccionario de datos | DICCIONARIO.md |
| Calidad, gobierno, linaje, seguridad y observabilidad | GOBIERNO.md |
| Decisiones y trade-offs (D1 a D20) | ../DECISIONS.md |
| Ejecución, pruebas, limpieza y solución de problemas | ../README.md |
| Evidencias | ../evidence/README.md |

## 1. Arquitectura final

```mermaid
flowchart LR
  E[JSONL eventos: 120 archivos] -->|streaming availableNow · watermark 60 días| BR[Bronze usage_events 43.200]
  M[CSV: orgs 80 · users 800 · billing 240 · tickets 1.000] -->|batch overwrite| BM[Bronze maestros y tickets]
  BR -->|RULE| S[Silver usage_events 40.956]
  BR -->|NOT RULE + motivo| Q[Quarantine 2.244]
  BM --> SB[Silver billing 240 · Silver tickets 1.000]
  S --> G1[Gold org_daily_usage_by_service 11.050]
  G1 --> G2[Gold cost_anomaly_mart: z-score y MAD]
  S --> G3[Gold genai_tokens_by_org_date 848]
  SB --> G4[Gold revenue_by_org_month 240]
  SB --> G5[Gold tickets_by_org_date 984]
  G1 --> C[(Astra DB · 5 tablas)]
  G3 --> C
  G4 --> C
  SB --> C
  C -->|5 consultas CQL| U[FinOps · Soporte · Producto]
```

Transversal: checkpoints, ingest_ts, source_file, motivo de Quarantine, pruebas en tests/, registro de ejecución y reinicio.

Arquitectura Lambda (D1): los eventos entran por streaming hasta Bronze y Silver; maestros, facturación, tickets, Gold, marts y carga a Cassandra corren en batch (D10, D11). Todo el pipeline está en notebooks/02_streaming_bronze.ipynb y se ejecuta con "Ejecutar todas".

| Componente | Tecnología | Por qué |
|---|---|---|
| Procesamiento | PySpark 4.0 (local[*] en Colab) | batch y Structured Streaming con la misma API |
| Almacenamiento | Parquet particionado por fecha | columnar; particiones por fecha para las consultas por rango (D2, D3) |
| Serving | Cassandra en DataStax Astra DB | una tabla por consulta, lecturas de una partición (D7, D13) |
| Pruebas | pytest | suite independiente sobre el Data Lake generado |
| Secretos | Secretos de Colab | el token nunca está en el código (D14) |

## 2. Modelo de serving

| # | Pregunta de negocio | Tabla | Clave primaria | Filas | Se calcula en |
|---|---|---|---|---|---|
| 1 | Costos y requests diarios por organización y servicio en un rango | org_daily_usage_by_service | ((org_id, service), usage_date DESC) | 11.050 | Gold |
| 2 | Top-N servicios por costo de los últimos 14 días | top_services_14d_by_org | ((org_id), cost_14d_usd DESC, service) | 262 | Spark (suma 14 días) |
| 3 | Tickets críticos y tasa de SLA breach por día, últimos 30 días | tickets_by_severity_date | ((severity), ticket_date DESC) | 364 | Spark (agrupado por severidad y día) |
| 4 | Revenue mensual en USD con créditos e impuestos | revenue_by_org_month | ((org_id), month DESC) | 240 | Gold |
| 5 | Tokens GenAI y costo estimado por día | genai_tokens_by_org_date | ((org_id), usage_date DESC) | 848 | Gold |

Regla del modelo: la columna que se pregunta con = es la partición; la del rango u orden es clustering. Lo que Cassandra no puede agrupar entre particiones se calcula antes en Spark. Costo: los datos se repiten entre tablas (D13). Cassandra es AP: el Gold se carga en batch y después solo se lee.

## 3. Analítica: anomalías de costo

cost_anomaly_mart compara cada día con la historia de su serie organización × servicio (262 series de 24 a 60 días).

| Método | Fórmula | Corte | Días marcados |
|---|---|---|---|
| z-score | (costo − promedio) / desvío | 3 | 88 |
| MAD | 0,6745 × (costo − mediana) / MAD | 3,5 | 123 |

Flag oficial: flag_mad (D15). Los dos coinciden en 81 días. Ejemplo: org_41ibljh7 · compute · 24/08/2025 gastó 31,04 USD con mediana 11,39: z = 2,84 no lo marca; MAD = 6,31 sí. Percentil 99 por serie se descartó porque marca siempre un día por serie (262 de 262).

## 4. Calidad y resultados

| Control | Resultado |
|---|---|
| Bronze sin duplicados, también al re-ejecutar | 43.200 = 43.200 |
| Silver + Quarantine = Bronze | 40.956 + 2.244 = 43.200 |
| Motivos de Quarantine | unit_vacio 2.033 · costo_negativo 211 |
| CSAT fuera de 1 a 5 | 40 marcados (D16) |
| Pruebas automáticas | 13 passed |

## 5. Limitaciones

1. Una sola máquina: Spark corre en local[*] dentro de Colab, no en un cluster. El diseño escala, pero no se midió con más nodos.
2. Anomalías sobre la serie completa: el promedio, la mediana y el MAD usan los 60 días, incluidos días posteriores al evaluado. Sirve para análisis histórico; para alertas en tiempo real habría que usar solo días anteriores (ventana móvil).
3. Tasa de cambio: las facturas en USD traen tasas de 0,85 a 1,12 y se aplican tal como vienen (D17).
4. 13 facturas con subtotal negativo se tratan como ajustes; hay meses con revenue negativo (D18).
5. Tokens GenAI solo desde el esquema v2 (18/07/2025): antes de esa fecha no hay datos de tokens ni de carbono.
6. Las consultas usan fechas fijas (18/08 y 02/08) porque el dataset termina el 31/08/2025; en producción serían relativas a la fecha actual.
7. La consulta 3 es global por severidad, no por organización (D19).
8. resources.csv, nps_surveys.csv y marketing_touches.csv no se ingieren: no los requieren las cinco consultas.
9. Las pruebas controlan el Data Lake ya generado, con los conteos esperados de este dataset; no son pruebas unitarias de funciones.
10. Astra DB gratuito pausa la base sin uso (Hibernated) y el token usado tiene rol Database Administrator, más permisos de los necesarios para leer y escribir.
11. El pipeline vive en un notebook, no en módulos src/ o jobs/ separados.

## 6. Próximos pasos

- Mover las transformaciones a funciones en src/ y agregar pruebas unitarias.
- Anomalías con ventana móvil de días anteriores para alertas.
- Token con permisos mínimos y consultas con fechas relativas.
- Ingerir NPS y marketing para analítica de producto y adquisición.
