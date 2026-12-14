"""Pruebas de los marts Gold: grano único y totales que cierran con Silver."""
from pyspark.sql import functions as F


def grano_unico(df, columnas):
    return df.count() == df.select(*columnas).distinct().count()


def test_gold_grano_y_total(leer):
    gold = leer("gold/org_daily_usage_by_service")
    assert gold.count() == 11050
    assert grano_unico(gold, ["org_id", "usage_date", "service"])
    total_gold = gold.agg(F.sum("daily_cost_usd")).first()[0]
    total_silver = leer("silver/usage_events").agg(F.sum("cost_usd_increment")).first()[0]
    assert abs(float(total_gold) - float(total_silver)) < 0.5


def test_anomalias_flags_coherentes(leer):
    a = leer("gold/cost_anomaly_mart")
    assert a.count() == leer("gold/org_daily_usage_by_service").count()
    assert a.filter("flag_mad AND abs(mad_score) <= 3.5").count() == 0
    assert a.filter("flag_z AND abs(z_score) <= 3").count() == 0
    assert a.filter("flag_mad").count() == 123
    assert a.filter("flag_z").count() == 88


def test_tickets_mart(leer):
    t = leer("gold/tickets_by_org_date")
    assert grano_unico(t, ["org_id", "ticket_date", "severity"])
    assert t.agg(F.sum("tickets")).first()[0] == 1000
    assert t.filter("sla_breach_rate < 0 OR sla_breach_rate > 1").count() == 0


def test_revenue_mart_identidad(leer):
    r = leer("gold/revenue_by_org_month")
    assert r.count() == 240
    assert grano_unico(r, ["org_id", "month"])
    dif = r.filter(F.abs(F.col("revenue_usd")
                         - (F.col("subtotal_usd") - F.col("credits_usd") + F.col("taxes_usd"))) > 0.02)
    assert dif.count() == 0


def test_genai_mart_cierra_con_silver(leer):
    g = leer("gold/genai_tokens_by_org_date")
    assert grano_unico(g, ["org_id", "usage_date"])
    tokens_silver = leer("silver/usage_events").agg(F.sum("genai_tokens")).first()[0]
    assert g.agg(F.sum("genai_tokens")).first()[0] == tokens_silver
