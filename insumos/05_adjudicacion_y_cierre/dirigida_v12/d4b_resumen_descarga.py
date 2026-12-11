# d4b_resumen_descarga.py: resumen de la descarga de la lectura dirigida a partir de las bitácoras de red dirigida_v12_<medio>.csv
# y, si ya corrió la extracción (c02 dentro de d5_lectura_A.py), de corpus_v10\notas.csv. Solo conteos.
# Por medio: peticiones de red (con robots.txt y reintentos), notas pedidas, http 200, otras respuestas, vetadas por robots,
# de pago (solo titular) y sin texto extraíble. Escribe intermedios\dirigida_v12\resumen_descarga.json.
# Uso: python -I d4b_resumen_descarga.py
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import dv_comun as dv

L = pd.read_csv(dv.DIRIGIDA / "lista_descarga.csv", dtype=str).fillna("")
N = pd.read_csv(dv.CORPUS / "notas.csv", dtype=str).fillna("").set_index("id_nota")
sal, tot = {}, 0
for medio, g in L.groupby("medio"):
    f = dv.DATOS / "bitacoras" / f"dirigida_v12_{medio}.csv"
    if not f.exists():
        sal[medio] = {"en_lista": len(g), "peticiones_de_red": 0}; continue
    b = pd.read_csv(f, dtype=str).fillna("")
    red = b[b.desde_cache == "0"]
    notas = b[b.url.isin(set(g.url))]
    ult = notas.drop_duplicates("url", keep="last")
    d = {"en_lista": len(g), "peticiones_de_red": len(red), "de_ellas_robots_txt": int(red.motivo.str.contains("robots").sum()),
         "de_ellas_reintentos": int(red.motivo.str.contains("reintento").sum()),
         "notas_pedidas": int(ult.url.nunique()), "http_200": int((ult.http == "200").sum()),
         "otras_respuestas": {k: int(v) for k, v in ult[~ult.http.isin(["200", "-1"])].http.value_counts().items()},
         "vetadas_por_robots": int((ult.http == "-1").sum()), "sin_pedir": int(len(g) - ult.url.nunique())}
    n = N.reindex(g.id_nota)
    if (n.fuente_texto.fillna("") != "").any():
        ok = g.id_nota[g.url.isin(set(ult[ult.http == "200"].url))]
        n2 = N.reindex(ok)
        d.update(de_pago_solo_titular=int((n2.fuente_texto == "solo_titular").sum()), con_texto=int((n2.fuente_texto == "html_v10").sum()),
                 sin_texto_extraible=int((n2.fuente_texto.fillna("") == "").sum()),
                 errores_de_extraccion={k: int(v) for k, v in n2[n2.fuente_texto.fillna("") == ""].error.value_counts().items()})
    sal[medio] = d; tot += len(red)
sal["TOTAL"] = {"peticiones_de_red": tot, "tope": dv.TOPE_TOTAL,
                **{k: sum(v.get(k, 0) for m, v in sal.items() if isinstance(v.get(k, 0), int)) for k in
                   ("en_lista", "notas_pedidas", "http_200", "vetadas_por_robots", "sin_pedir", "de_ellas_robots_txt", "de_ellas_reintentos",
                    "de_pago_solo_titular", "con_texto", "sin_texto_extraible")}}
(dv.DIRIGIDA / "resumen_descarga.json").write_text(json.dumps(sal, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(sal, indent=1, ensure_ascii=False))
