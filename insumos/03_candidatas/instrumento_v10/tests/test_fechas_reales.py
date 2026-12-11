# test_fechas_reales.py: con los datos reales de 2024 y 2025, la fecha que usa la v10 para cada nota leída es la de su página en hora
# de Colombia (reemplaza a la prueba de datos de la batería que mide los CSV de la v9, PRU-02), y fecha_confiable se mide, no se supone.
import sys, pathlib
import pandas as pd
import pytest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import instrumento as I, datos as D, correr as C

pytestmark = pytest.mark.skipif(not D.SM[2025].exists(), reason="faltan los mapas de la v9")
PAG = {}


def pag():
    if not PAG: PAG.update(D.paginas_leidas())
    return PAG


@pytest.mark.parametrize("anio, medio", [(2024, "infobae"), (2025, "infobae"), (2025, "heraldo"), (2024, "vanguardia"), (2025, "blu")])
def test_la_nota_leida_lleva_la_fecha_de_colombia_de_su_pagina(anio, medio):
    m = C.notas_resueltas(anio, medio, pag())
    s = m[m.url.isin(pag())]
    s = s[[len(pag()[u][0]) >= 16 for u in s.url]]
    assert len(s) > 20
    esperada = [I.a_bogota(pag()[u][0]) for u in s.url]
    assert list(s.fecha) == esperada and (s.fuente_fecha == "pagina_datePublished").all()


def test_fecha_confiable_medida_por_medio_y_anio():
    m = C.notas_resueltas(2025, "infobae", pag())
    f = C.fiabilidad("infobae", m)
    assert f["base"] == "medida" and f["notas_con_fecha_de_pagina"] >= 20 and 0 <= f["prop_coinciden"] <= 1
    assert (f["margen_antes"], f["margen_despues"]) == ((0, 0) if f["fecha_confiable"] else (1, 1 if f["fecha_a_un_dia"] else C.MARGEN_LASTMOD))
