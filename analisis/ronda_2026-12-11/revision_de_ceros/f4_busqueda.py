# f4_busqueda.py: búsqueda más generosa que la del instrumento para las 264 celdas de la muestra, sin red.
# Dos fuentes, las dos ya en disco:
#  (1) el catálogo del medio (mapas del sitio o listados de 2024, 2025 y 2026, los mismos del instrumento), con ventana
#      ancha (fecha del mapa de 8 días antes a 75 días después del hecho; la fecha de la página decide luego entre la
#      ventana del protocolo, de -3 a +21, y la ancha, de -7 a +60) y anclas sueltas, sin exigir palabra de violencia:
#        G1 dos o más palabras del nombre (claves fonéticas del instrumento), al menos una que no sea nombre de pila;
#        G2 un apellido (no nombre de pila ni palabra común) que aparece en 5 o menos notas del medio en la ventana;
#        G3 un apellido con palabra de violencia del léxico amplio, en la ventana ancha;
#        G4 el municipio (formas de prensa del instrumento), si sale en 30 o menos notas de la ventana; si sale en más,
#           solo con palabra de violencia o de rol;
#  (2) los cuerpos ya bajados de ese medio (texto limpio del corpus v10 y cachés de la v9), fecha de página de -7 a +60:
#        G0 el nombre en el cuerpo: dos palabras seguidas del nombre (claves fonéticas), al menos una que no sea de pila.
# Se descartan los pares que ya están en la base (misma nota y misma víctima).
# Escribe candidatas_LOCAL.csv (direcciones: no sale de esta carpeta) e imprime solo conteos.
import gzip
import hashlib
import json
import pathlib
import re
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
MN = pathlib.Path(r"<raiz_de_trabajo>")
AQUI = pathlib.Path(__file__).resolve().parent
for p in (MN / "02_datos" / "scripts" / "instrumento_v10", MN / "02_datos" / "scripts" / "codificacion_v10", MN / "herramientas"):
    sys.path.insert(0, str(p))
import instrumento as I  # noqa: E402
import datos as D  # noqa: E402
from cv_comun import id_nota, cargar_victimas, v9_cache, TEXTO  # noqa: E402

M = pd.read_csv(AQUI / "muestra_base_LOCAL.csv", dtype={"id_victima": str})
V = cargar_victimas()
BASE = MN / "02_datos" / "base_v12_ampliada"
P = pd.read_csv(BASE / "pares_v10.csv", dtype=str, keep_default_na=False, usecols=["id_nota", "id_victima"])
YA = set(zip(P.id_nota, P.id_victima))
VIOLR = re.compile(I.VIOL_AMPLIA.pattern)
ROLR = I.NUCLEO
COMUNESK = I.COMUNESK
GIVENK = I.GIVENK10


def claves(nombre):
    return [I.key(t) for t in I.norm_v10(nombre).split() if t not in I.PART and len(t) >= 3 and t not in I.PALABRAS_ALIAS]


def cache_web(url):
    c = hashlib.sha1(url.encode("utf-8")).hexdigest()
    return (MN / "02_datos" / "cache_web" / c[:2] / f"{c}.json.gz").exists()


# ---------- textos ya bajados (corpus v10 y v9), por medio ----------
print("cargando textos...", flush=True)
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
    if not u:
        continue
    idn = id_nota(u)
    if idn in vistos:
        continue
    vistos.add(idn)
    TX.append((idn, x.get("medio") or I.MEDIOS.get("", ""), (x.get("publicado") or "")[:10], u,
               " ".join([x.get("titulo") or "", x.get("descripcion") or ""] + [p if isinstance(p, str) else p.get("t", "")
                                                                                for p in x.get("parrafos", [])])))
T = pd.DataFrame(TX, columns=["id_nota", "medio", "fecha", "url", "texto"])
from cv_comun import medio_de  # noqa: E402
T.loc[T.medio == "", "medio"] = T.url.map(medio_de)
T["fecha"] = pd.to_datetime(T.fecha, errors="coerce")
T = T[T.fecha.notna()]
print("textos con fecha:", len(T), "| por medio:", T.medio.value_counts().to_dict(), flush=True)
T["toks"] = [[I.key(w) for w in I.norm_v10(t).split()] for t in T.texto]

# ---------- catálogos ----------
CAT = {}
for medio in sorted(M.medio.unique()):
    partes = []
    for anio in (2024, 2025, 2026):
        t = D.mapa(anio, medio, nuevos=True)
        if t is not None:
            partes.append(t[["url", "fecha"] + (["titulo"] if "titulo" in t else [])])
    t = pd.concat(partes, ignore_index=True)
    if "titulo" not in t:
        t["titulo"] = ""
    t["url_c"] = t.url.map(I.url_canonica)
    t = t.drop_duplicates("url_c")
    t["f"] = pd.to_datetime(t.fecha.str[:10], errors="coerce")
    fr = t.url.map(I.fecha_ruta)
    t["f"] = t.f.fillna(pd.to_datetime(fr, errors="coerce"))
    t = t[t.f.notna()].reset_index(drop=True)
    t["tx"] = [I.texto_emparejable(u, ti) for u, ti in zip(t.url, t.titulo)]
    t["k"] = [set(I.key(w) for w in x.split()) for x in t.tx]
    CAT[medio] = t
    print(f"catálogo {medio}: {len(t)} direcciones", flush=True)

filas = []
for r in M.itertuples():
    v = V.loc[r.id_victima]
    nk = claves(v["nombre"]) + (claves(v["seudonimo"]) if isinstance(v.get("seudonimo"), str) else [])
    nks = set(nk)
    fuertes = {k for k in nks if k not in GIVENK and k not in COMUNESK and len(k) >= 4}
    fh = v["fecha"]
    mun_n = I.norm_v10(v["municipio"])
    formas = I.formas_municipio(mun_n)
    trampas = I.trampas_municipio(formas)
    # (1) catálogo
    t = CAT[r.medio]
    w = t[(t.f >= fh - pd.Timedelta(days=8)) & (t.f <= fh + pd.Timedelta(days=75))]
    frec = {k: sum(1 for s in w.k if k in s) for k in fuertes}
    tq = [I.quitar(x, trampas) for x in w.tx]
    con_mun = [any(f" {f} " in x for f in formas) for x in tq]
    n_mun = sum(con_mun)
    for (idx, x), cm in zip(w.iterrows(), con_mun):
        g = []
        comunes = nks & x.k
        if len(comunes) >= 2 and comunes & fuertes:
            g.append("G1")
        fx = fuertes & x.k
        if fx and min(frec[k] for k in fx) <= 5:
            g.append("G2")
        if fx and VIOLR.search(x.tx):
            g.append("G3")
        if cm and (n_mun <= 30 or VIOLR.search(x.tx) or ROLR.search(x.tx)):
            g.append("G4")
        if not g:
            continue
        idn = id_nota(x.url)
        if (idn, r.id_victima) in YA:
            continue
        filas.append({"caso": r.caso, "id_victima": r.id_victima, "medio": r.medio, "anio": r.anio, "fuente": "catalogo",
                      "reglas_g": ";".join(g), "id_nota": idn, "url": x.url, "fecha_mapa": str(x.f.date()),
                      "demora_mapa": int((x.f - fh).days)})
    # (2) cuerpos ya bajados
    tt = T[(T.medio == r.medio) & (T.fecha >= fh - pd.Timedelta(days=7)) & (T.fecha <= fh + pd.Timedelta(days=60))]
    for x in tt.itertuples():
        tk = x.toks
        hit = False
        for a, b in zip(tk, tk[1:]):
            if a in nks and b in nks and a != b and (a in fuertes or b in fuertes):
                hit = True
                break
        if not hit or (x.id_nota, r.id_victima) in YA:
            continue
        filas.append({"caso": r.caso, "id_victima": r.id_victima, "medio": r.medio, "anio": r.anio, "fuente": "cuerpo",
                      "reglas_g": "G0", "id_nota": x.id_nota, "url": x.url, "fecha_mapa": str(x.fecha.date()),
                      "demora_mapa": int((x.fecha - fh).days)})

C = pd.DataFrame(filas)
C = C.groupby(["caso", "id_victima", "medio", "anio", "id_nota"], as_index=False).agg(
    url=("url", "first"), fecha_mapa=("fecha_mapa", "first"), demora_mapa=("demora_mapa", "first"),
    fuente=("fuente", lambda s: ";".join(sorted(set(s)))), reglas_g=("reglas_g", lambda s: ";".join(sorted(set(";".join(s).split(";"))))))
C["con_texto"] = [int((TEXTO / i[:2] / f"{i}.json.gz").exists() or i in vistos) for i in C.id_nota]
C["en_cache_web"] = [int(cache_web(u)) for u in C.url]
C.to_csv(AQUI / "candidatas_LOCAL.csv", index=False)
print("\ncandidatas nuevas (pares nota y víctima que no están en la base):", len(C), "| celdas con alguna:", C.caso.nunique(), "de", len(M))
for g in ["G0", "G1", "G2", "G3", "G4"]:
    s = C[C.reglas_g.str.contains(g)]
    print(f"  {g}: {len(s)} pares en {s.caso.nunique()} celdas")
print("con texto ya extraído:", int(C.con_texto.sum()), "| en la caché web:", int(C.en_cache_web.sum()),
      "| sin nada (haría falta red):", int(((C.con_texto == 0) & (C.en_cache_web == 0)).sum()))
print("por medio:", C.groupby("medio").size().to_dict())
