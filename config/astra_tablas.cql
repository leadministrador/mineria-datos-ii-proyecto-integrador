-- Tablas de Astra DB (Cassandra). Ejecutar en la CQL console.
USE proyecto_integrador;

-- Consulta 1: costos y requests diarios por organización y servicio en un rango de fechas
CREATE TABLE org_daily_usage_by_service (
  org_id          text,
  service         text,
  usage_date      date,
  daily_cost_usd  double,
  requests        double,
  genai_tokens    double,
  carbon_kg       double,
  PRIMARY KEY ((org_id, service), usage_date)
) WITH CLUSTERING ORDER BY (usage_date DESC);

-- Consulta 2: Top-N servicios por costo de los últimos 14 días para una organización
CREATE TABLE top_services_14d_by_org (org_id text, cost_14d_usd double, service text, PRIMARY KEY ((org_id), cost_14d_usd, service)) WITH CLUSTERING ORDER BY (cost_14d_usd DESC, service ASC);

-- Entrega final: el notebook las crea con IF NOT EXISTS (D20)
CREATE TABLE IF NOT EXISTS tickets_by_severity_date (
    severity text, ticket_date date,
    tickets int, sla_breach_rate double, csat_avg double,
    PRIMARY KEY ((severity), ticket_date)
) WITH CLUSTERING ORDER BY (ticket_date DESC);

CREATE TABLE IF NOT EXISTS revenue_by_org_month (
    org_id text, month date,
    subtotal_usd double, credits_usd double, taxes_usd double, revenue_usd double,
    PRIMARY KEY ((org_id), month)
) WITH CLUSTERING ORDER BY (month DESC);

CREATE TABLE IF NOT EXISTS genai_tokens_by_org_date (
    org_id text, usage_date date,
    genai_tokens bigint, genai_cost_usd double,
    PRIMARY KEY ((org_id), usage_date)
) WITH CLUSTERING ORDER BY (usage_date DESC);
