# f07b_sensibilidad_pago.py: SENSIBILIDAD, fuera de la escalera canónica. La regla de pago del proyecto (c02 y ma_comun)
# trata como de pago toda página con la clase exacta "paywall", aunque su JSON-LD diga isAccessibleForFree = true. Aquí,
# para las víctimas del núcleo que siguen sin nota, se vuelven a leer con el cuerpo completo SOLO los pares de solo titular
# cuya página se declara gratuita de forma expresa (isAccessibleForFree verdadero y ninguna marca falsa). Sin red: el
# HTML ya está en la caché; no se salta ningún muro (la página se sirve y se declara abierta). Mismos lectores A y B.
# Salidas: f07b_pares.csv, f07b_mapa_LOCAL.csv, f07b_A.csv, f07b_B.csv.
import pathlib
import re
import sys

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
AQUI = pathlib.Path(__file__).resolve().parent
MN = pathlib.Path(r"<raiz_de_trabajo>")
CR = MN / "articulo_2026-12" / "fuentes_externas" / "cruce"
sys.path.insert(0, str(CR / "marco_ampliado_2026-12-11"))
import ma_comun as M   # noqa: E402

M.CRUDO_B = AQUI / "b_crudo_LOCAL"
RE_GRATIS = re.compile(r'"isAccessibleForFree"\s*:\s*"?(true|True|TRUE)"?')
V = pd.read_csv(AQUI / "f09_victimas_LOCAL.csv", dtype=str, keep_default_na=False)
quedan = set(V[V.estado_final == "sin nota localizada"].id_victima)
d6 = pd.read_csv(CR / "marco_ampliado_2026-12-11" / "propuesta_pares_LOCAL.csv", dtype=str, keep_default_na=False)
e5 = pd.read_csv(CR / "lectura_mediacloud_2026-12-11" / "e5_codigos_finales.csv", dtype=str, keep_default_na=False)
mp = pd.read_csv(CR / "lectura_mediacloud_2026-12-11" / "e4_mapa_LOCAL.csv", dtype=str, keep_default_na=False).drop_duplicates("id_nota")
e5 = e5.merge(mp[["id_nota", "url"]], on="id_nota", how="left")
L = pd.concat([d6.assign(lectura_previa="d6")[["id_nota", "id_victima", "medio", "regla", "url", "texto_fuente", "codigo_final", "lectura_previa"]],
               e5.assign(lectura_previa="e5")[["id_nota", "id_victima", "medio", "regla", "url", "texto_fuente", "codigo_final", "lectura_previa"]]])
L = L[L.id_victima.isin(quedan) & (L.texto_fuente == "solo_titular")].drop_duplicates(["id_nota", "id_victima"])
print("pares de solo titular de las que siguen sin nota:", len(L), "| víctimas:", L.id_victima.nunique())
orig = M.RE_PAGO_CLASE
filas, mapa = [], []
for x in L.itertuples():
    d = M.html_cache(x.url)
    if not d or not d.get("html"):
        continue
    h = d["html"]
    if M.RE_LIBRE.search(h) or not RE_GRATIS.search(h):
        continue
    M.RE_PAGO_CLASE = re.compile(r"(?!x)x")   # solo para esta sensibilidad: la clase no cuenta si la página se declara gratuita
    nota = M.nota_de_html(x.url, x.medio, html=h, url_final=d.get("url_final") or x.url)
    M.RE_PAGO_CLASE = orig
    nota["id_nota"] = x.id_nota
    M.registrar(nota)
    filas.append({"id_nota": x.id_nota, "id_victima": x.id_victima, "medio": x.medio, "regla": x.regla, "codigo_previo": x.codigo_final,
                  "lectura_previa": x.lectura_previa, "texto_fuente": "cuerpo_sensibilidad_pago", "palabras_cuerpo": nota["palabras_cuerpo"]})
    mapa.append({"id_nota": x.id_nota, "url": x.url, "medio": x.medio})
P = pd.DataFrame(filas)
print("pares que se declaran gratuitos:", len(P), "| víctimas:", P.id_victima.nunique() if len(P) else 0,
      "| por medio:", P.medio.value_counts().to_dict() if len(P) else {})
if len(P):
    pd.DataFrame(mapa).to_csv(AQUI / "f07b_mapa_LOCAL.csv", index=False)
    R = M.codificar(P, AQUI / "f07b_A.csv", AQUI / "f07b_B.csv")
    R = P.merge(R, on=["id_nota", "id_victima"], how="left")
    R.to_csv(AQUI / "f07b_pares.csv", index=False)
    print(pd.crosstab(R.codigo_A.fillna(""), R.codigo_B.fillna("")))
    print("código previo frente a A:", pd.crosstab(R.codigo_previo, R.codigo_A.fillna("")).to_dict())
