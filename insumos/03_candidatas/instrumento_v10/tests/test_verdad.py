# test_verdad.py: la función única de verdad por celda (verdad.py), corrección 2 del informe del instrumento.
import sys, pathlib, math
import pandas as pd
import pytest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import verdad as V


def nan(x): return isinstance(x, float) and math.isnan(x)


@pytest.mark.parametrize("codigos, obs, amb, estado, z", [
    (["0", "1", None], True, False, "leida_con_nota", 1),
    (["1"], False, False, "leida_con_nota", 1),                 # la nota existe aunque la ventana no esté cubierta
    (["0", "M", "F"], True, False, "leida_sin_nota", 0),
    (["0", None], True, False, "candidatas_pendientes", None),  # INS-01, PRU-09: falta una
    (["0", "X"], True, False, "candidatas_pendientes", None),   # X va a adjudicación, no es 0
    (["0", None], True, True, "ambigua", None),
    ([], True, False, "sin_candidatas", None),                  # INS-02: falla de la búsqueda, no 0
    (["0"], False, False, "no_observada", None),
    ([], False, False, "no_observada", None),
])
def test_estados(codigos, obs, amb, estado, z):
    e, zz = V.verdad_celda(codigos, obs, amb)
    assert e == estado and (zz == z if z is not None else nan(zz))


def test_leida_sin_nota_solo_si_se_leyeron_todas():
    assert V.verdad_celda(["0"] * 9 + [None])[0] != "leida_sin_nota"


def test_codigos_numericos_o_con_espacios():
    assert V.verdad_celda([1.0, " m "])[1] == 1 and V.verdad_celda(["0.0", "m"])[1] == 0


def test_interfaz_cuenta_una_vez_la_url_repetida_y_las_que_faltan():
    assert nan(V.z_interfaz(["0", "0"], urls=["u", "u"], n_cand=2))
    assert V.z_interfaz(["0", "M"], urls=["u", "v"], n_cand=2) == 0
    assert nan(V.z_interfaz(["0", "0"], leidas=["1", "0"]))


def test_verdad_celdas_contrato():
    celdas = pd.DataFrame({"id_caso": ["a", "a", "b", "c"], "medio": ["m1", "m2", "m1", "m1"], "obs_estricta": [True, True, True, False],
                           "estado_instrumento": ["nota localizada", "lectura ambigua", "ausencia en ventana cubierta", "ventana no observada"]})
    cand = pd.DataFrame({"id_caso": ["a", "a", "a", "c"], "medio": ["m1", "m1", "m2", "m1"], "url_canonica": ["u1", "u2", "u3", "u4"]})
    cod = pd.DataFrame({"id_caso": ["a", "a", "a", "a"], "url_canonica": ["u1", "u2", "u2", "u3"], "codigo": ["0", "0", "1", "0"],
                        "fuente": ["A", "A", "humano", "A"]})
    out = V.verdad_celdas(celdas, cand, cod).set_index(["id_caso", "medio"])
    assert out.loc[("a", "m1"), "estado_verdad"] == "leida_con_nota" and out.loc[("a", "m1"), "fuente_z"] == "humano"
    assert out.loc[("a", "m2"), "estado_verdad"] == "leida_sin_nota"
    assert out.loc[("b", "m1"), "estado_verdad"] == "sin_candidatas"
    assert out.loc[("c", "m1"), "estado_verdad"] == "no_observada"
    solo_humano = V.verdad_celdas(celdas, cand, cod, fuentes_validas={"humano"}).set_index(["id_caso", "medio"])
    assert solo_humano.loc[("a", "m2"), "estado_verdad"] == "ambigua"


def test_ampliada_sin_leer_impide_el_cero_y_un_1_sin_nombre_en_el_cuerpo_es_X():
    celdas = pd.DataFrame({"id_caso": ["a", "b"], "medio": ["m", "m"], "obs_estricta": [True, True], "estado_instrumento": ["nota localizada"] * 2})
    cand = pd.DataFrame({"id_caso": ["a", "a", "b", "b"], "medio": ["m"] * 4, "url_canonica": ["u1", "u2", "u3", "u4"],
                         "tipo": ["instrumento", "ampliada", "instrumento", "ampliada"]})
    cod = pd.DataFrame({"id_caso": ["a", "b", "b"], "url_canonica": ["u1", "u3", "u4"], "codigo": ["0", "0", "1"], "fuente": ["B"] * 3,
                        "nombre_en_cuerpo": [0, 0, 0]})
    out = V.verdad_celdas(celdas, cand, cod).set_index("id_caso")
    assert out.loc["a", "estado_verdad"] == "candidatas_pendientes"      # antes "positivo descartado" = 0
    assert out.loc["b", "estado_verdad"] == "candidatas_pendientes" and out.loc["b", "n_x"] == 1
    cod.loc[2, "nombre_en_cuerpo"] = 1
    assert V.verdad_celdas(celdas, cand, cod).set_index("id_caso").loc["b", "z"] == 1
    solo_primera = V.verdad_celdas(celdas, cand, cod, tipos_requeridos={"instrumento"}).set_index("id_caso")
    assert solo_primera.loc["a", "estado_verdad"] == "leida_sin_nota"


def test_tasa_omitida_estratificada():
    m = pd.DataFrame({"estrato": ["x"] * 4 + ["y"] * 2, "N_h": [40] * 4 + [10] * 2, "n_h": [4] * 4 + [2] * 2,
                      "a": [1, 1, 1, 0, 1, 1], "b": [1, 0, 0, 0, 0, 0]})
    r = V.tasa_omitida(m)
    assert abs(r["R"] - (10 * 1) / (10 * 3 + 5 * 2)) < 1e-12 and r["ee"] > 0 and r["ic95"][0] >= 0
    assert V.tasa_omitida(m.assign(b=0))["R"] == 0


def test_tasa_omitida_diseno_de_url_es_insesgado():
    import numpy as np
    rng = np.random.default_rng(1)
    pob = pd.DataFrame({"estrato": ["x"] * 60 + ["y"] * 40, "z": [1] * 6 + [0] * 54 + [2] * 2 + [0] * 38})
    est = []
    for _ in range(3000):
        s = pd.concat([g.sample(n, random_state=int(rng.integers(1e9))).assign(N_h=len(g), n_h=n)
                       for (h, g), n in zip(pob.groupby("estrato"), (12, 8))])
        est.append(V.tasa_omitida(s, A=50)["T"])
    assert abs(np.mean(est) - pob.z.sum()) < 0.3
    r = V.tasa_omitida(s, A=50)
    assert abs(r["R"] - r["T"] / 50) < 1e-12 and r["ee"] > 0
