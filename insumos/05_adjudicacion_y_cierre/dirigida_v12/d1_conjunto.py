# d1_conjunto.py: conjunto de la lectura dirigida, recalculado desde la base cerrada (solo lectura), y lista de descarga.
#   bloque B: pares sin leer de las celdas "0_corte" de las víctimas de 2024 y 2025 sin ningún 1 en los once medios;
#   bloque D: pares sin leer de las celdas "NA_pendiente" de esas mismas víctimas.
# Cruza cada nota con su URL (pares_base_<anio>_ampliadas3.csv), mira si ya está en cache_web (misma clave que la librería) y si
# alguna tarea anterior ya la pidió (bitácoras de red). Escribe en intermedios\dirigida_v12\:
#   celdas_dirigida.csv   una fila por celda de los bloques (id_victima, medio, anio, bloque, codigo_celda en la cerrada)
#   pares_dirigida.csv    una fila por par sin leer de esas celdas (id_nota, id_victima, medio, anio, bloque, tipo, en_cache)
#   lista_descarga.csv    una fila por nota que no está en la caché (id_nota, medio, url, bloque, intentos previos)  [LOCAL: trae URL]
#   conjunto.json         conteos
# Uso: python -I d1_conjunto.py
import sys, json, hashlib, collections, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import dv_comun as dv

C = pd.read_csv(dv.CERRADA / "celdas_v10.csv", dtype=str).fillna("")
P = pd.read_csv(dv.CERRADA / "pares_v10.csv", dtype=str).fillna("")
nuc = C[C.anio.isin(dv.ANIOS) & (C.marco == "once medios")]
con1 = set(nuc[nuc.codigo_celda == "1"].id_victima)
sin1 = sorted(set(nuc.id_victima) - con1)
cb = nuc[nuc.id_victima.isin(sin1) & (nuc.codigo_celda == "0_corte")].assign(bloque="B")
cd = nuc[nuc.id_victima.isin(sin1) & (nuc.codigo_celda == "NA_pendiente")].assign(bloque="D")
cel = pd.concat([cb, cd])[["id_victima", "medio", "anio", "bloque", "codigo_celda", "n_no_amp", "n_amp", "n_amp_leidas", "n_amp_no_registradas",
                           "n_sin_leer", "n_x", "n_desacuerdo"]]
cel.to_csv(dv.DIRIGIDA / "celdas_dirigida.csv", index=False)
bloque = {(a, b): c for a, b, c in zip(cel.id_victima, cel.medio, cel.bloque)}
pn = P[P.anio.isin(dv.ANIOS) & (P.capa == "nacional")]
en_bloque = pd.Series([(a, b) in bloque for a, b in zip(pn.id_victima, pn.medio)], index=pn.index)
sel = pn[en_bloque & (pn.leida != "1")].copy()
sel["bloque"] = [bloque[(a, b)] for a, b in zip(sel.id_victima, sel.medio)]

# URL de cada nota: la de la tabla de pares de c07 (la misma que usa la caché)
B = pd.concat([pd.read_csv(dv.COD / f"pares_base_{a}_ampliadas3.csv", dtype=str, usecols=["id_nota", "id_victima", "medio", "url", "leida"]).assign(anio=a)
               for a in dv.ANIOS])
url = B.drop_duplicates("id_nota").set_index("id_nota").url
sel["url"] = sel.id_nota.map(url)
assert sel.url.notna().all(), "pares del conjunto sin URL en pares_base"
kb = B.set_index(["id_nota", "id_victima"]).leida
assert (kb.reindex(list(zip(sel.id_nota, sel.id_victima))).fillna("") != "1").all(), "un par del conjunto figura leído en pares_base"


def en_cache(u):
    c = hashlib.sha1(u.encode("utf-8")).hexdigest()
    return (dv.DATOS / "cache_web" / c[:2] / f"{c}.json.gz").exists()


sel["en_cache"] = sel.url.map(en_cache).astype(int)
sel[["id_nota", "id_victima", "medio", "anio", "bloque", "tipo", "prioridad_ampliada", "en_cache"]].to_csv(dv.DIRIGIDA / "pares_dirigida.csv", index=False)

# intentos previos: cualquier bitácora de red que haya pedido esa URL (http de la última vez)
previo = {}
urls = set(sel.url)
for f in sorted((dv.DATOS / "bitacoras").glob("*.csv")):
    if f.name.startswith("dirigida_v12"):
        continue
    try:
        b = pd.read_csv(f, dtype=str, usecols=["url", "http", "desde_cache"])
    except Exception:
        continue
    b = b[b.url.isin(urls)]
    for u, h, dc in zip(b.url, b.http, b.desde_cache):
        previo.setdefault(u, []).append(f"{f.stem.split('_')[0]}:{h}")
N = sel.drop_duplicates("id_nota").copy()
N["bloques"] = N.id_nota.map(sel.groupby("id_nota").bloque.apply(lambda s: "".join(sorted(set(s)))))
N["pares"] = N.id_nota.map(sel.groupby("id_nota").size())
N["intentos_previos"] = N.url.map(lambda u: ";".join(previo.get(u, [])))
L = N[N.en_cache == 0][["id_nota", "medio", "url", "bloques", "pares", "intentos_previos"]].sort_values(["medio", "id_nota"])
L.to_csv(dv.DIRIGIDA / "lista_descarga.csv", index=False)

cnt = lambda s: {k: int(v) for k, v in collections.Counter(s).items()}
sal = {
    "victimas_nucleo": int(nuc.id_victima.nunique()), "victimas_sin_ningun_1": len(sin1),
    "bloque_B": {"celdas": len(cb), "pares_sin_leer": int((sel.bloque == "B").sum()),
                 "notas_distintas": int(sel[sel.bloque == "B"].id_nota.nunique()),
                 "notas_por_medio": cnt(sel[sel.bloque == "B"].drop_duplicates("id_nota").medio),
                 "pares_por_tipo": cnt(sel[sel.bloque == "B"].tipo)},
    "bloque_D": {"celdas": len(cd), "pares_sin_leer": int((sel.bloque == "D").sum()),
                 "notas_distintas": int(sel[sel.bloque == "D"].id_nota.nunique()),
                 "notas_por_medio": cnt(sel[sel.bloque == "D"].drop_duplicates("id_nota").medio),
                 "pares_por_tipo": cnt(sel[sel.bloque == "D"].tipo)},
    "notas_distintas_B_y_D": int(sel.id_nota.nunique()), "notas_en_los_dos_bloques": int((N.bloques == "BD").sum()),
    "pares_B_y_D": len(sel),
    "notas_ya_en_cache": int(N.en_cache.sum()), "notas_ya_en_cache_por_medio": cnt(N[N.en_cache == 1].medio),
    "notas_por_bajar": len(L), "notas_por_bajar_por_medio": cnt(L.medio),
    "por_bajar_con_intento_previo": int((L.intentos_previos != "").sum()),
    "por_bajar_intento_previo_http": cnt(h.split(":")[-1] for x in L.intentos_previos[L.intentos_previos != ""] for h in x.split(";")),
    "hosts_por_bajar": cnt(L.url.str.split("/").str[2]),
    "piloto_del_comite": {"victimas_sin_1": 77, "B_celdas": 380, "B_pares": 1978, "B_notas": 963, "D_celdas": 10, "D_pares": 45, "D_notas": 36},
}
# pares de otras víctimas (fuera de los bloques) que comparten nota con el conjunto: NO se leen en esta tanda
otros = pn[pn.id_nota.isin(set(sel.id_nota)) & (pn.leida != "1") & ~pn.set_index(["id_nota", "id_victima"]).index.isin(sel.set_index(["id_nota", "id_victima"]).index)]
sal["pares_de_otras_celdas_con_las_mismas_notas"] = {"pares": len(otros), "celdas": int(otros.groupby(["id_victima", "medio"]).ngroups),
                                                      "por_codigo_celda": cnt(otros.merge(nuc[["id_victima", "medio", "codigo_celda"]], on=["id_victima", "medio"], how="left").codigo_celda.fillna("fuera del marco"))}
(dv.DIRIGIDA / "conjunto.json").write_text(json.dumps(sal, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(sal, indent=1, ensure_ascii=False))
