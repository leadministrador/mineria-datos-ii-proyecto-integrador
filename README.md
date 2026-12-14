# Proyecto Integrador · Minería de Datos II

ISTEA · 2C 2026 · Prof. Diego Mosquera

Pipeline de datos con PySpark, Data Lake en Parquet y Cassandra (Astra DB) para FinOps, Soporte y Producto: ingesta batch y streaming, calidad con Quarantine, marts Gold, analítica de anomalías de costo y cinco consultas servidas desde Cassandra.

## Archivos

docs/DISENO.md → documento de diseño

docs/ARQUITECTURA_FINAL.md → documentación técnica: arquitectura final, modelo de serving, analítica y limitaciones

docs/GOBIERNO.md → responsables, linaje, metadatos, controles, acceso, seguridad y observabilidad

docs/DICCIONARIO.md → diccionario de datos de todas las zonas y tablas de Astra

docs/CORRECCIONES.md → correcciones de la primera entrega

docs/MATRIZ.md → matriz requisito-componente

docs/BACKLOG.md → backlog priorizado

DECISIONS.md → decisiones D1 a D20, con alternativa y costo

notebooks/01_exploracion_landing.ipynb → exploración de los datos

notebooks/02_streaming_bronze.ipynb → pipeline completo: streaming, Bronze, Silver, Quarantine, maestros, tickets, Gold, anomalías, marts, Astra DB, pruebas, registro y reinicio

tests/ → pruebas automáticas de calidad y de los marts (pytest)

config/ → configuración de ejemplo y tablas CQL, sin credenciales

evidence/ → evidencias y capturas

## Requisitos y versiones

Google Colab (Python 3) · PySpark 4.0 · cassandra-driver · pytest · cuenta gratuita de DataStax Astra DB (Serverless non-vector).

## Quickstart (Google Colab)

1. Abrir notebooks/02_streaming_bronze.ipynb y tocar "Open in Colab".

2. Si aparece "Este cuaderno no lo ha creado Google", tocar "Ejecutar de todos modos".

3. Panel Archivos → carpeta content → subir cloud_provider_challenge_dataset_v1.zip (al mismo nivel que sample_data, no adentro).

4. Astra DB: en Connection details, bajar el Secure Connect Bundle y subirlo a content como secure-connect-mineria-datos-ii.zip (no descomprimir).

5. Astra DB: generar un token (Database Administrator) y guardarlo en Colab → Secretos (llave) con el nombre ASTRA_TOKEN y acceso al notebook activado.

6. Astra DB: crear las 2 primeras tablas en la CQL console con config/astra_tablas.cql. Las otras 3 las crea el notebook (CREATE TABLE IF NOT EXISTS).

7. Entorno de ejecución → Ejecutar todas.

## Resultados esperados

Bronze eventos 43.200 · re-ejecución 43.200 (no duplica)

Silver 40.956 · Quarantine 2.244 (costo_negativo 211 · unit_vacio 2.033)

Maestros 80 · 800 · 240 · Silver billing 240 · tickets 1.000 (40 con CSAT fuera de 1 a 5)

Gold org_daily_usage_by_service 11.050 · cost_anomaly_mart 11.050 (flag_mad 123 · flag_z 88)

Marts: tickets_by_org_date 984 · revenue_by_org_month 240 · genai_tokens_by_org_date 848

Astra DB: 11.050 · 262 · 364 · 240 · 848 filas en las 5 tablas · 5 consultas CQL (ver evidence/)

Pruebas: 13 passed

## Pruebas

La celda "Pruebas automáticas" clona el repositorio y corre tests/ sobre el Data Lake generado:

```
DATALAKE=/content/proyecto/datalake python -m pytest -q /content/repo/tests
```

Controla: Bronze sin duplicados y con metadatos, Silver + Quarantine = Bronze, regla de calidad, motivos válidos, claves únicas en maestros y tickets, grano único de cada mart, totales de Gold iguales a Silver, identidad del revenue y flags de anomalía coherentes.

## Registro de ejecución

La celda "Registro de ejecución" guarda los conteos de cada zona en /content/proyecto/logs/ejecucion_<fecha>.json.

## Limpieza y reinicio

En la última celda poner REINICIAR = True y ejecutarla: borra Bronze, Silver, Quarantine, Gold y checkpoints (Landing queda intacta). Después, Ejecutar todas. Como las escrituras son overwrite y el streaming usa checkpoint, re-ejecutar sin reiniciar tampoco duplica.

## Solución de problemas

| Síntoma | Causa | Solución |
|---|---|---|
| "No se pudo conectar a Astra DB" o HTTP 401 | la base está Hibernated | en Astra: ⋮ → Resume, esperar Active y re-ejecutar desde la celda de conexión |
| No encuentra el ZIP | quedó dentro de sample_data | borrarlo y subirlo sobre content |
| Desaparecen los archivos | Colab cerró la sesión | subir de nuevo los 2 ZIP y Ejecutar todas |
| GitHub: "Las cargas están deshabilitadas" | cuenta sin acceso push | entrar con la cuenta dueña del repo |

El token y el bundle nunca se suben al repo.

La exploración de los datos está en notebooks/01_exploracion_landing.ipynb.
