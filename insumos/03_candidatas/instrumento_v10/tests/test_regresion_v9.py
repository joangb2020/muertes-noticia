# test_regresion_v9.py: modo="v9" reproduce bit a bit la v9 sobre sus mismas entradas (víctimas, mapas y días de la v9):
# celdas_2025_v2.csv y celdas_2024.csv (y, incierta, regla, n_notas, demora_min, observada), evidencia_urls_*.csv (filas exactas) y
# los tres estados (V8 celdas_tres_estados.csv de 2025 y celdas_tres_estados_2024.csv: obs_estricta, estado, usable).
import sys, pathlib, json
import pandas as pd
import pytest
AQUI = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AQUI))
import correr as C
import datos as D

pytestmark = pytest.mark.skipif(not D.ORIG_V9[2025]["celdas"].exists(), reason="faltan los datos de la v9")
_CACHE = {}


def corrida(anio):
    if anio not in _CACHE: _CACHE[anio] = C.correr_v9(anio)
    return _CACHE[anio]


def _txt(s):
    return s.astype(str).replace({"nan": "", "None": ""})


@pytest.mark.parametrize("anio", [2025, 2024])
def test_celdas_v9_identicas(anio):
    cel, _ = corrida(anio)
    o = pd.read_csv(D.ORIG_V9[anio]["celdas"], dtype={"regla": object})
    assert len(cel) == len(o)
    m = o.merge(cel, on=["id_caso", "medio"], suffixes=("_o", "_r"), validate="one_to_one")
    assert len(m) == len(o)
    for c in ["tipo_medio", "observada", "y", "incierta", "regla", "n_notas", "demora_min"]:
        a = m[f"{c}_o"]; b = m[f"{c}_r"]
        if c in ("regla", "tipo_medio"): a, b = _txt(a.fillna("")), _txt(b.fillna(""))
        else: a, b = a.astype(float).fillna(-999), b.astype(float).fillna(-999)
        assert (a.values == b.values).all(), f"{anio} {c}: {(a.values != b.values).sum()} celdas distintas"


@pytest.mark.parametrize("anio", [2025, 2024])
def test_evidencia_v9_identica(anio):
    _, ev = corrida(anio)
    o = pd.read_csv(D.ORIG_V9[anio]["evidencia"], keep_default_na=False)
    k = ["id_caso", "medio", "regla", "cierta", "url", "titulo", "demora_dias"]
    a = sorted(map(tuple, o[k].astype(str).values)); b = sorted(map(tuple, ev[k].astype(str).values))
    assert a == b


@pytest.mark.parametrize("anio", [2025, 2024])
def test_tres_estados_v9_identicos(anio):
    cel, _ = corrida(anio)
    o = pd.read_csv(D.ORIG_V9[anio]["estados"])
    m = o.merge(cel, on=["id_caso", "medio"], suffixes=("_o", "_r"), validate="one_to_one")
    assert len(m) == len(o) == len(cel)
    assert (m.obs_estricta_o.astype(bool) == m.obs_estricta_r.astype(bool)).all()
    assert (m.estado_o == m.estado_r).all()
    assert (m.usable_o == m.usable_r).all()
    (D.SAL).mkdir(parents=True, exist_ok=True)
    f = D.SAL / "regresion_v9.json"
    res = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    res[str(anio)] = {"celdas": len(cel), "estados": cel.estado.value_counts().to_dict(), "identicas": True}
    f.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
