# f07_codificar.py: codificación doble, con el protocolo de la base, de todo lo que este estudio bajó:
#   - f02a: notas recuperadas en vivo o en el archivo de Internet (todas las víctimas de la lista, 2022 a 2025);
#   - f06: coincidencias nuevas para las víctimas del núcleo que siguen sin nota.
# Lector A de reglas (c03) y lector B qwen3:8b versión b_v3 (c04) tal cual, por el puente ma_comun (sin escribir en las
# carpetas de la base); la salida cruda de B va a b_crudo_LOCAL de ESTA carpeta. Sin red: todo desde la caché.
# Regla de pago: la de ma_comun (si la página se declara de pago, solo titular y entradilla).
# Salidas: f07_pares.csv (identificadores internos y códigos), f07_mapa_LOCAL.csv (id_nota -> dirección leída), f07_A.csv, f07_B.csv.
import pathlib
import sys
import time

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
AQUI = pathlib.Path(__file__).resolve().parent
MN = pathlib.Path(r"<raiz_de_trabajo>")
sys.path.insert(0, str(MN / "articulo_2026-12" / "fuentes_externas" / "cruce" / "marco_ampliado_2026-12-11"))
import ma_comun as M   # noqa: E402

M.CRUDO_B = AQUI / "b_crudo_LOCAL"
v = pd.read_csv(MN / "02_datos" / "base_v12_ampliada" / "victimas_v10.csv", dtype=str, keep_default_na=False)
anio_v = dict(zip(v.id_victima, v.anio))
filas = []
A = pd.read_csv(AQUI / "f02a_recuperadas_LOCAL.csv", dtype=str, keep_default_na=False)
A = A[(A.http == "200") & (A.url_leida != "")]
for x in A.itertuples():
    filas.append({"origen": "f02a_" + x.via, "id_victima": x.id_victima, "medio": x.medio, "regla": x.regla, "catalogo": x.fuente,
                  "url": x.url, "url_leida": x.url_leida, "grupo": x.grupo, "periodo": x.periodo, "codigo_celda": x.codigo_celda})
if (AQUI / "f06_bajadas_LOCAL.csv").exists():
    B = pd.read_csv(AQUI / "f06_bajadas_LOCAL.csv", dtype=str, keep_default_na=False)
    for x in B[B.http == "200"].itertuples():
        filas.append({"origen": "f06", "id_victima": x.id_victima, "medio": x.medio, "regla": x.regla, "catalogo": x.catalogo,
                      "url": x.url, "url_leida": getattr(x, "url_leida", "") or x.url, "grupo": "S", "periodo": "nucleo", "codigo_celda": ""})
L = pd.DataFrame(filas)
print("pares con página:", len(L), "|", L.origen.value_counts().to_dict())
pares, mapa = [], []
for x in L.itertuples():
    d = M.html_cache(x.url_leida)
    if d is None or not d.get("html"):
        print("sin caché:", x.origen, x.id_victima, x.medio)
        continue
    nota = M.nota_de_html(x.url, x.medio, html=d["html"], url_final=x.url)
    nota["id_nota"] = M.id_nota(x.url)
    M.registrar(nota)
    pares.append({"id_nota": nota["id_nota"], "id_victima": x.id_victima, "origen": x.origen, "grupo": x.grupo,
                  "periodo": x.periodo or ("nucleo" if anio_v.get(x.id_victima) in ("2024", "2025") else "2022_2023"),
                  "medio": x.medio, "regla": x.regla, "catalogo": x.catalogo, "codigo_celda": x.codigo_celda,
                  "texto_fuente": nota["fuente_texto"], "palabras_cuerpo": nota["palabras_cuerpo"],
                  "fecha_publicacion": nota["fecha_publicacion"], "via_archivo": int("web.archive.org" in x.url_leida)})
    mapa.append({"id_nota": nota["id_nota"], "url": x.url_leida, "medio": x.medio})
P = pd.DataFrame(pares).drop_duplicates(["id_nota", "id_victima"])
pd.DataFrame(mapa).drop_duplicates("id_nota").to_csv(AQUI / "f07_mapa_LOCAL.csv", index=False)
t0 = time.time()
R = M.codificar(P, AQUI / "f07_A.csv", AQUI / "f07_B.csv")
R = P.merge(R, on=["id_nota", "id_victima"], how="left")
R.to_csv(AQUI / "f07_pares.csv", index=False)
print(f"pares codificados {len(R)} en {time.time() - t0:.0f} s")
print(pd.crosstab(R.codigo_A.fillna(""), R.codigo_B.fillna("")))
print("solo titular:", int((R.texto_fuente == "solo_titular").sum()), "| sin cuerpo:", int((R.palabras_cuerpo.astype(int) == 0).sum()),
      "| problemas B:", int((R.B_problemas.fillna("") != "").sum()) if "B_problemas" in R else "")
