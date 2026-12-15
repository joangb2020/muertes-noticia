# f8_cuerpos_todos.py: censo, sin red, de las 3 268 celdas en cero contra los cuerpos ya bajados del mismo medio.
# En la muestra apareció un punto ciego: notas que el proyecto ya bajó y leyó como candidatas de OTRA víctima y que nombran
# a esta en el cuerpo (regla G0 de f4). Aquí se busca en todas las celdas en cero: texto limpio del corpus v10 y de la
# caché v9 del mismo medio, fecha de página de -7 a +60 días del hecho, con dos palabras seguidas del nombre (claves
# fonéticas del instrumento, al menos una que no sea nombre de pila), y que el par no esté en la base.
# Luego lee los pares nuevos con A y B (mismo protocolo que f6; los ya leídos en f6 no se repiten) y prepara la
# adjudicación ciega de los desacuerdos (tanda f3b).
# Escribe f8_candidatas_LOCAL.csv, f8_pares.csv y, si hay desacuerdos, adjudicacion_LOCAL\f3b. Imprime solo conteos.
import gzip
import json
import pathlib
import sys
import time

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
MN = pathlib.Path(r"<raiz_de_trabajo>")
AQUI = pathlib.Path(__file__).resolve().parent
for p in (MN / "02_datos" / "scripts" / "instrumento_v10", MN / "02_datos" / "scripts" / "codificacion_v10", MN / "herramientas"):
    sys.path.insert(0, str(p))
import instrumento as I  # noqa: E402
import c04_codificador_B as c04  # noqa: E402
from cv_comun import id_nota, cargar_victimas, v9_cache, TEXTO, medio_de  # noqa: E402

TEXTO_ORIGINAL = c04.texto_nota
sys.path.insert(0, str(MN / "articulo_2026-12" / "fuentes_externas" / "cruce" / "marco_ampliado_2026-12-11"))
import ma_comun as M  # noqa: E402
import d3_adjudicar as D3  # noqa: E402

M.CRUDO_B = AQUI / "b_crudo_LOCAL"
D3.DIR = AQUI / "adjudicacion_LOCAL"
D3.CLAVE = AQUI / "adjudicacion_clave"

Z = pd.read_csv(AQUI / "ceros_LOCAL.csv", dtype={"id_victima": str})
V = cargar_victimas()
P = pd.read_csv(MN / "02_datos" / "base_v12_ampliada" / "pares_v10.csv", dtype=str, keep_default_na=False,
                usecols=["id_nota", "id_victima"])
YA = set(zip(P.id_nota, P.id_victima))

TX = []
for f in TEXTO.glob("*/*.json.gz"):
    try:
        d = json.load(gzip.open(f, "rt", encoding="utf-8"))
    except Exception:
        continue
    pars = [p["t"] for p in d.get("parrafos", []) if p.get("papel") in ("cuerpo", "pie", "entradilla", "titulo")]
    TX.append((d.get("id_nota") or f.name[:40], d.get("medio", ""), (d.get("fecha_publicacion") or "")[:10], d.get("url", ""),
               " ".join([d.get("titulo") or "", d.get("descripcion") or ""] + pars)))
vistos = {t[0] for t in TX}
for _, _, x in v9_cache():
    u = x.get("url")
    if not u or id_nota(u) in vistos:
        continue
    vistos.add(id_nota(u))
    TX.append((id_nota(u), x.get("medio") or "", (x.get("publicado") or "")[:10], u,
               " ".join([x.get("titulo") or "", x.get("descripcion") or ""] + [p if isinstance(p, str) else p.get("t", "")
                                                                                for p in x.get("parrafos", [])])))
T = pd.DataFrame(TX, columns=["id_nota", "medio", "fecha", "url", "texto"])
T.loc[T.medio == "", "medio"] = T.url.map(medio_de)
T["fecha"] = pd.to_datetime(T.fecha, errors="coerce")
T = T[T.fecha.notna()].reset_index(drop=True)
T["toks"] = [[I.key(w) for w in I.norm_v10(t).split()] for t in T.texto]
T["big"] = [set(zip(t, t[1:])) for t in T.toks]
print("textos:", len(T), flush=True)

filas = []
for r in Z.itertuples():
    v = V.loc[r.id_victima]
    nk = [I.key(t) for t in I.norm_v10(v["nombre"]).split() if t not in I.PART and len(t) >= 3 and t not in I.PALABRAS_ALIAS]
    nks = set(nk)
    fuertes = {k for k in nks if k not in I.GIVENK10 and k not in I.COMUNESK and len(k) >= 4}
    pares = {(a, b) for a in nks for b in nks if a != b and (a in fuertes or b in fuertes)}
    fh = v["fecha"]
    tt = T[(T.medio == r.medio) & (T.fecha >= fh - pd.Timedelta(days=7)) & (T.fecha <= fh + pd.Timedelta(days=60))]
    for x in tt.itertuples():
        if pares & x.big and (x.id_nota, r.id_victima) not in YA:
            filas.append({"id_victima": r.id_victima, "medio": r.medio, "anio": r.anio, "grado": r.grado, "codigo_celda": r.codigo_celda,
                          "id_nota": x.id_nota, "url": x.url, "demora_mapa": int((x.fecha - fh).days)})
C = pd.DataFrame(filas)
C.to_csv(AQUI / "f8_candidatas_LOCAL.csv", index=False)
print("pares nuevos por el cuerpo:", len(C), "| celdas:", C.groupby(["id_victima", "medio"]).ngroups,
      "| en la ventana del protocolo:", int(C.demora_mapa.between(-3, 21).sum()), flush=True)

# lectura (A y B); los pares ya leídos en f6 se toman de allí
P6 = pd.read_csv(AQUI / "f6_pares.csv", dtype=str, keep_default_na=False)
hechos = set(zip(P6.id_nota, P6.id_victima))
O = M.c03.Otras(V)
fa = []
for x in C.drop_duplicates(["id_nota", "id_victima"]).itertuples():
    n = TEXTO_ORIGINAL(x.id_nota)
    if n is None:
        continue
    n = dict(n, id_nota=x.id_nota)
    M.registrar(n)
    fp = pd.to_datetime(str(n.get("fecha_publicacion") or "")[:10], errors="coerce")
    vic = V.loc[x.id_victima]
    fa.append({"id_nota": x.id_nota, "id_victima": x.id_victima, **M.c03.codificar_A(n, vic, O),
               "demora_pagina": int((fp - vic["fecha"]).days) if pd.notna(fp) else None, "texto_fuente": n.get("fuente_texto", ""),
               "ya_en_f6": int((x.id_nota, x.id_victima) in hechos)})
A = pd.DataFrame(fa)
nuevos = A[A.ya_en_f6 == 0][["id_nota", "id_victima"]]
t0 = time.time()
Bo = c04.correr(nuevos.copy(), AQUI / "f8_B.csv", modelo="qwen3:8b", version="b_v3")
print(f"lector B: {len(nuevos)} pares en {time.time() - t0:.0f} s")
R = C.merge(A, on=["id_nota", "id_victima"], how="left").merge(Bo[["id_nota", "id_victima", "codigo_B"]], on=["id_nota", "id_victima"], how="left")
f6b = P6.set_index(["id_nota", "id_victima"]).codigo_B.to_dict()
R["codigo_B"] = [b if isinstance(b, str) and b else f6b.get((i, v), "") for i, v, b in zip(R.id_nota, R.id_victima, R.codigo_B)]
R.drop(columns=["url"]).to_csv(AQUI / "f8_pares.csv", index=False)
print(pd.crosstab(R.codigo_A.fillna(""), R.codigo_B.fillna("")))
D = R[(R.ya_en_f6 == 0) & (R.codigo_A != R.codigo_B) & (R.codigo_B != "")]
if len(D):
    D[["id_nota", "id_victima", "codigo_A", "codigo_B"]].to_csv(AQUI / "f8_para_adjudicar.csv", index=False)
    vacio = AQUI / "f6_mapa_vacio_LOCAL.csv"
    D3.preparar(AQUI / "f8_para_adjudicar.csv", "f3b", vacio)
