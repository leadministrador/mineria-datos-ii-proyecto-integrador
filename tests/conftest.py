import os
import pytest
from pyspark.sql import SparkSession

# Ruta del Data Lake: en Colab es /content/proyecto/datalake; se puede cambiar con DATALAKE
DATALAKE = os.environ.get("DATALAKE", "/content/proyecto/datalake")


@pytest.fixture(scope="session")
def spark():
    s = (SparkSession.builder.appName("tests-proyecto-integrador")
         .master("local[*]").getOrCreate())
    yield s


@pytest.fixture(scope="session")
def leer(spark):
    def _leer(zona_tabla):
        ruta = os.path.join(DATALAKE, zona_tabla)
        if not os.path.exists(ruta):
            pytest.fail(f"No existe {ruta}: correr antes el notebook 02 completo")
        return spark.read.parquet(ruta)
    return _leer
