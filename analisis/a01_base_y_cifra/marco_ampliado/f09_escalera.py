# f09_escalera.py: pasos 5 y 6 del estudio del marco ampliado. Escalera completa de las víctimas del núcleo sin nota localizada (bajo el
# protocolo) cuando el marco se amplía, con numerador, denominador, porcentaje, cotas, procedencia por tipo de medio,
# por rol y año, y el perfil de las que siguen sin nota. Sin red. Entradas (solo lectura):
#   base_v12_ampliada (victimas_v10.csv, celdas_v10.csv: once medios y capa regional de la base)
#   d6 y e5 (lecturas previas), f01_victimas_LOCAL.csv, f08_codigos_finales.csv (este estudio), tipo_medio.csv,
#   B_territorio_2026-12-11/victimas_territorio_LOCAL.csv (PDET y ruralidad)
# Salidas: escalera.csv, procedencia.csv, perfil.csv (solo agregados, con «<5») y f09_victimas_LOCAL.csv.
import pathlib
import sys

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
AQUI = pathlib.Path(__file__).resolve().parent
MN = pathlib.Path(r"<raiz_de_trabajo>")
sys.path.insert(0, str(MN / "02_datos" / "scripts" / "codificacion_v10"))
from cv_comun import id_nota  # noqa: E402

CR = MN / "articulo_2026-12" / "fuentes_externas" / "cruce"
BASE = MN / "02_datos" / "base_v12_ampliada"
N_NUC = 418
T = pd.read_csv(AQUI / "tipo_medio.csv", dtype=str, keep_default_na=False).set_index("medio").tipo
ORDEN = ["dentro del marco", "nacional fuera del marco", "regional", "local pequeño"]


def pub(n):
    n = int(n)
    return "<5" if 1 <= n <= 4 else str(n)


def pct(n, d=N_NUC):
    return f"{100 * n / d:.1f}".replace(".", ",")


v = pd.read_csv(BASE / "victimas_v10.csv", dtype=str, keep_default_na=False)
nuc = v[v.anio.isin(["2024", "2025"])].copy()
SIN64 = set(nuc[nuc.sin_nota_nac == "1"].id_victima)
assert len(nuc) == N_NUC and len(SIN64) == 64

# ---------- todos los 1 (y X) de las 64, por fuente ----------
ev = []
cel = pd.read_csv(BASE / "celdas_v10.csv", dtype=str, keep_default_na=False)
reg = cel[cel.id_victima.isin(SIN64) & (cel.marco == "regional")]
for x in reg.itertuples():
    if x.codigo_celda == "1":
        ev.append(dict(id_victima=x.id_victima, medio=x.medio, codigo="1", fuente="capa regional de la base",
                       catalogo="mapa del sitio (base)", regla="", lectura="protocolo de la base", con_cuerpo=1, solo_titular=0))
d6 = pd.read_csv(CR / "marco_ampliado_2026-12-11" / "d6_codigos_finales.csv", dtype=str, keep_default_na=False)
e5 = pd.read_csv(CR / "lectura_mediacloud_2026-12-11" / "e5_codigos_finales.csv", dtype=str, keep_default_na=False)
f8 = pd.read_csv(AQUI / "f08_codigos_finales.csv", dtype=str, keep_default_na=False) if (AQUI / "f08_codigos_finales.csv").exists() else pd.DataFrame(
    columns=["id_nota", "id_victima", "medio", "regla", "catalogo", "codigo_final", "fuente_codigo", "palabras_cuerpo", "texto_fuente", "origen"])
# pares que este estudio volvió a leer reemplazan a su lectura anterior
releidos = set(zip(f8.id_nota, f8.id_victima))
for D, fuente, cat in ((d6, "lectura GDELT (10 dic)", "GDELT"), (e5, "lectura Media Cloud (11 dic)", None), (f8, "este estudio", None)):
    D = D[D.id_victima.isin(SIN64)]
    for x in D.itertuples():
        if fuente != "este estudio" and (x.id_nota, x.id_victima) in releidos:
            continue
        c = cat or (getattr(x, "catalogo", "") or getattr(x, "fuente", ""))
        ev.append(dict(id_victima=x.id_victima, medio=x.medio, codigo=x.codigo_final, fuente=fuente, catalogo=c, regla=x.regla,
                       lectura=x.fuente_codigo, con_cuerpo=int(int(x.palabras_cuerpo or 0) > 0),
                       solo_titular=int(x.texto_fuente == "solo_titular"), origen=getattr(x, "origen", "")))
E = pd.DataFrame(ev)
E["tipo_medio"] = E.medio.map(T).fillna("sin_clasificar")
assert (E.tipo_medio != "sin_clasificar").all(), sorted(set(E[E.tipo_medio == "sin_clasificar"].medio))
U = E[E.codigo == "1"]

# ---------- escalera (orden declarado) ----------
pasos = [
    ("Once medios, base vigente", lambda u: u.iloc[0:0]),
    ("+ celdas de El Heraldo sin archivo, leídas (GDELT)", lambda u: u[(u.fuente == "lectura GDELT (10 dic)") & (u.tipo_medio == "dentro del marco")]),
    ("+ medios nacionales y regionales del catálogo GDELT", lambda u: u[u.fuente == "lectura GDELT (10 dic)"]),
    ("+ medios del corpus temático de Media Cloud y GDELT locales", lambda u: u[u.fuente == "lectura Media Cloud (11 dic)"]),
    ("+ capa regional de la base (8 medios del proyecto)", lambda u: u[u.fuente == "capa regional de la base"]),
    ("+ este estudio: archivo de Internet, corpus de violencia y mapas locales", lambda u: u[u.fuente == "este estudio"]),
]
ganan, filas = set(), []
for k, (et, f) in enumerate(pasos):
    nuevas = set(f(U).id_victima) - ganan
    ganan |= nuevas
    sin = 64 - len(ganan)
    filas.append({"paso": k, "escalon": et, "ganan_nota": len(nuevas), "sin_nota": sin, "denominador": N_NUC,
                  "porcentaje": pct(sin)})
ESC = pd.DataFrame(filas)
quedan = SIN64 - ganan
# cotas de lectura para el final: víctimas que quedan con algún X, con algún 0 de solo titular, o con candidatas no leídas
X_ = set(E[(E.codigo == "X") & E.id_victima.isin(quedan)].id_victima)
ST = set(E[(E.codigo == "0") & (E.solo_titular == 1) & E.id_victima.isin(quedan)].id_victima)
nl = set()
for f in ("f02a_recuperadas_LOCAL.csv", "f06_bajadas_LOCAL.csv"):
    if (AQUI / f).exists():
        Z = pd.read_csv(AQUI / f, dtype=str, keep_default_na=False)
        Z = Z[Z.id_victima.isin(quedan)]
        nl |= set(Z[Z.http != "200"].id_victima)
cota_X = len(quedan - X_)
cota_todo = len(quedan - X_ - ST - nl)
ESC["cota_si_X_fueran_nota"] = ""
ESC["cota_si_X_titular_y_no_leidas_fueran_nota"] = ""
ESC.loc[ESC.index[-1], "cota_si_X_fueran_nota"] = str(cota_X)
ESC.loc[ESC.index[-1], "cota_si_X_titular_y_no_leidas_fueran_nota"] = str(cota_todo)
# cota del marco de once (las que quedan con alguna celda de los once sin observar contarían como nota)
once = cel[cel.id_victima.isin(quedan) & (cel.marco == "once medios")]
obs_todas = once.groupby("id_victima").codigo_celda.agg(lambda s: all(not c.startswith("NA") for c in s))
cota_once = int(obs_todas.sum())
ESC.to_csv(AQUI / "escalera.csv", index=False)
pd.set_option("display.width", 250)
print(ESC.to_string(index=False))
print("final:", len(quedan), "| con X:", len(X_), "| con 0 de solo titular:", len(ST), "| con candidatas sin leer:", len(nl),
      "| cota si X fueran nota:", cota_X, "| cota amplia:", cota_todo,
      "| de las que quedan, con las once celdas observadas:", cota_once)

# ---------- procedencia por víctima (atribución al tipo de medio más cercano al marco; independiente del orden) ----------
G = U.groupby("id_victima")
fil = []
for i in sorted(ganan):
    u = U[U.id_victima == i]
    tipos = set(u.tipo_medio)
    fil.append({"id_victima": i, "tipo_principal": next(t for t in ORDEN if t in tipos),
                "solo_local": int(tipos == {"local pequeño"}), "tipos": " | ".join(t for t in ORDEN if t in tipos),
                "fuentes": " | ".join(sorted(set(u.fuente))), "catalogos": " | ".join(sorted(set(u.catalogo))),
                "reglas": " | ".join(sorted(set(u.regla) - {""})), "lecturas": " | ".join(sorted(set(u.lectura))),
                "algun_1_con_cuerpo": int(u.con_cuerpo.max()), "medios": " | ".join(sorted(set(u.medio)))})
PV = pd.DataFrame(fil)
VV = nuc[nuc.id_victima.isin(SIN64)][["id_victima", "anio", "rol", "region", "departamento", "victimas_hecho", "capital_dep"]]
ter = pd.read_csv(MN / "articulo_2026-12" / "datos_nuevos" / "B_territorio_2026-12-11" / "victimas_territorio_LOCAL.csv",
                  dtype=str, keep_default_na=False)[["id_victima", "pdet", "ruralidad"]]
VV = VV.merge(ter, on="id_victima", how="left").merge(PV, on="id_victima", how="left")
VV["estado_final"] = ["con nota en el marco ampliado" if i in ganan else "sin nota localizada" for i in VV.id_victima]
VV.to_csv(AQUI / "f09_victimas_LOCAL.csv", index=False)

pro = []
G1 = VV[VV.estado_final != "sin nota localizada"]
for dim in ("tipo_principal", "solo_local", "catalogos", "algun_1_con_cuerpo", "rol", "anio"):
    for k, n in G1[dim].astype(str).value_counts().items():
        pro.append({"grupo": "ganan nota (de las 64)", "total_grupo": len(G1), "dimension": dim, "valor": k, "victimas": pub(n)})
# tipo de medio x fuente de la lectura
for (a, b), n in G1.groupby(["tipo_principal", "fuentes"]).size().items():
    pro.append({"grupo": "ganan nota (de las 64)", "total_grupo": len(G1), "dimension": "tipo_principal x fuentes", "valor": f"{a} x {b}",
                "victimas": pub(n)})
PRO = pd.DataFrame(pro)
PRO.to_csv(AQUI / "procedencia.csv", index=False)
print(PRO.to_string(index=False))

# ---------- por rol y año ----------
ra = []
for (rol, anio), g in nuc.groupby(["rol", "anio"]):
    s0 = g.id_victima.isin(SIN64).sum()
    s1 = g.id_victima.isin(quedan).sum()
    ra.append({"rol": rol, "anio": anio, "victimas": len(g), "sin_nota_once": pub(s0), "pct_once": pct(s0, len(g)),
               "sin_nota_ampliado": pub(s1), "pct_ampliado": pct(s1, len(g))})
RA = pd.DataFrame(ra)
print(RA.to_string(index=False))

# ---------- perfil de las que siguen sin nota (paso 6) ----------
nuc2 = nuc.merge(ter, on="id_victima", how="left")
nuc2["grupo"] = ["sigue sin nota" if i in quedan else ("ganó nota al ampliar" if i in ganan else "con nota en los once")
                 for i in nuc2.id_victima]
nuc2["varias_victimas"] = (pd.to_numeric(nuc2.victimas_hecho, errors="coerce").fillna(1) > 1).map({True: "hecho con varias víctimas", False: "una víctima"})
nuc2["pdet_t"] = nuc2.pdet.map({"1": "PDET", "0": "no PDET", "1.0": "PDET", "0.0": "no PDET"}).fillna("sin dato")
nuc2["capital_t"] = nuc2.capital_dep.map({"1": "capital de departamento", "0": "otro municipio", "True": "capital de departamento",
                                          "False": "otro municipio"}).fillna(nuc2.capital_dep)
per = []
for dim in ("rol", "anio", "region", "pdet_t", "ruralidad", "capital_t", "varias_victimas"):
    tab = pd.crosstab(nuc2[dim].astype(str), nuc2.grupo)
    for val, row in tab.iterrows():
        tot = int(row.sum())
        for gname in ("sigue sin nota", "ganó nota al ampliar", "con nota en los once"):
            n = int(row.get(gname, 0))
            per.append({"dimension": dim, "valor": val, "grupo": gname, "victimas": pub(n), "total_valor": tot,
                        "pct_del_valor": pct(n, tot) if tot else ""})
PER = pd.DataFrame(per)
PER.to_csv(AQUI / "perfil.csv", index=False)
RA.to_csv(AQUI / "escalera_rol_anio.csv", index=False)
print(PER[PER.grupo == "sigue sin nota"].to_string(index=False))
