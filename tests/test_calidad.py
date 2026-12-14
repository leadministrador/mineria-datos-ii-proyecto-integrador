"""Pruebas de calidad del Data Lake: Bronze, Silver, Quarantine y maestros."""
from pyspark.sql import functions as F


def test_bronze_eventos_sin_duplicados(leer):
    bronze = leer("bronze/usage_events")
    assert bronze.count() == 43200
    assert bronze.select("event_id").distinct().count() == bronze.count()


def test_bronze_tiene_metadatos(leer):
    bronze = leer("bronze/usage_events")
    for col in ["ingest_ts", "source_file", "event_date"]:
        assert bronze.filter(F.col(col).isNull()).count() == 0, col


def test_silver_mas_quarantine_igual_bronze(leer):
    assert (leer("silver/usage_events").count() + leer("quarantine/usage_events").count()
            == leer("bronze/usage_events").count())


def test_silver_cumple_la_regla(leer):
    silver = leer("silver/usage_events")
    assert silver.filter("event_id IS NULL").count() == 0
    assert silver.filter("cost_usd_increment < -0.01").count() == 0
    assert silver.filter("value IS NOT NULL AND (unit IS NULL OR trim(unit) = '')").count() == 0


def test_quarantine_siempre_tiene_motivo_valido(leer):
    q = leer("quarantine/usage_events")
    motivos = {r.motivo for r in q.select("motivo").distinct().collect()}
    assert motivos <= {"sin_event_id", "costo_negativo", "unit_vacio"}
    assert q.filter("motivo IS NULL").count() == 0


def test_maestros_sin_claves_repetidas(leer):
    for tabla, clave, filas in [("customers_orgs", "org_id", 80), ("users", "user_id", 800),
                                ("billing_monthly", "invoice_id", 240),
                                ("support_tickets", "ticket_id", 1000)]:
        df = leer("bronze/" + tabla)
        assert df.count() == filas, tabla
        assert df.select(clave).distinct().count() == filas, tabla


def test_silver_billing_sin_creditos_nulos(leer):
    assert leer("silver/billing_monthly").filter("credits IS NULL").count() == 0


def test_silver_tickets_csat_en_rango(leer):
    t = leer("silver/support_tickets")
    assert t.filter("csat IS NOT NULL AND (csat < 1 OR csat > 5)").count() == 0
    assert t.filter("csat_fuera_rango").count() == 40
