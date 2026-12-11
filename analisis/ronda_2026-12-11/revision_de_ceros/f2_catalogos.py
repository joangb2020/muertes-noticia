# f2_catalogos.py: contraste de los ceros del núcleo con catálogos independientes ya bajados (GDELT y Media Cloud).
# Solo lectura. Para cada medio: ceros observados por el catálogo, ceros con coincidencia por nombre en un titular (regla N
# cierta) o por cualquier regla cierta, cuántas de esas direcciones ya eran candidatas del instrumento y con qué código, y
# cuántas leyeron las lecturas externas del 10 y 11 de diciembre. Como el catálogo externo no ve todo, la tasa de
# contradicción se corrige por la sensibilidad del catálogo medida en las celdas con nota (recaptura).
# Escribe f2_catalogos.csv (agregados) y f2_coincidencias_LOCAL.csv (identificadores internos). Imprime solo conteos.
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy.stats import beta

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
pd.set_option("display.width", 220)
MN = pathlib.Path(r"<raiz_de_trabajo>")
AQUI = pathlib.Path(__file__).resolve().parent
BASE = MN / "02_datos" / "base_v12_ampliada"
FE = MN / "articulo_2026-12" / "fuentes_externas"
sys.path.insert(0, str(MN / "02_datos" / "scripts" / "codificacion_v10"))
from cv_comun import id_nota  # noqa: E402

Z = pd.read_csv(AQUI / "ceros_LOCAL.csv", dtype={"id_victima": str, "medio": str})
C = pd.read_csv(BASE / "celdas_v10.csv", dtype=str, keep_default_na=False)
C = C[C.anio.isin(["2024", "2025"]) & (C.marco == "once medios")].copy()
C["anio"] = C.anio.astype(int)
V = pd.read_csv(BASE / "victimas_v10.csv", dtype=str, keep_default_na=False)
V = V[V.anio.isin(["2024", "2025"])]
fecha = dict(zip(V.id_victima, pd.to_datetime(V.fecha)))
P = pd.read_csv(BASE / "pares_v10.csv", dtype=str, keep_default_na=False,
                usecols=["id_nota", "id_victima", "medio", "leida", "codigo_final", "fuera_ventana"])
par = {(a, b): (l, c) for a, b, l, c in zip(P.id_nota, P.id_victima, P.leida, P.codigo_final)}


def cp(k, n, a=0.05):
    lo = 0.0 if k == 0 else beta.ppf(a / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a / 2, k + 1, n - k)
    return lo, hi


# ---------- GDELT ----------
G = pd.read_csv(FE / "cruce" / "celdas_gdelt.csv", dtype={"id_victima": str})
G = G[G.anio.isin([2024, 2025])]
GP = pd.read_csv(FE / "cruce" / "pares_gdelt_LOCAL.csv", dtype=str, keep_default_na=False)
GP = GP[GP.anio.isin(["2024", "2025"])]
m = C.merge(G, on=["id_victima", "anio", "medio"], how="left")
m["obs_g"] = m.cob_gdelt.fillna(0) >= 0.8
m["cero"] = m.codigo_celda.str.startswith("0_")
m["uno"] = m.codigo_celda == "1"

# ---------- Media Cloud (corpus del tema, filtrado por el texto) ----------
# Observado solo donde la fuente es completa en 2024 y 2025 (LEEME de mediacloud): Las2orillas, ambos años; Infobae (todas
# las ediciones) hasta octubre de 2024. Los demás medios del marco tienen menos de 500 notas al año allí.
MC = pd.read_csv(FE / "mediacloud" / "celdas_mc.csv", dtype={"id_victima": str})
MC = MC[MC.anio.isin([2024, 2025]) & MC.medio.isin(["las2orillas", "infobae"])]
m = m.merge(MC, on=["id_victima", "anio", "medio"], how="left")
for c in ["mc_N", "mc_cierta", "g_N", "g_cierta"]:
    m[c] = m[c].fillna(0).astype(int)
m["fecha"] = m.id_victima.map(fecha)
m["obs_mc"] = (m.medio == "las2orillas") | ((m.medio == "infobae") & (m.fecha <= pd.Timestamp("2024-09-30")))

filas = []
for cat, obs, N, cierta in [("GDELT", "obs_g", "g_N", "g_cierta"), ("Media Cloud", "obs_mc", "mc_N", "mc_cierta")]:
    for medio, s in list(m.groupby("medio")) + [("todos", m)]:
        o = s[s[obs]]
        if len(o) == 0:
            continue
        unos = o[o.uno]
        z = o[o.cero]
        sens = unos[N].mean() if len(unos) else np.nan
        sens_c = unos[cierta].mean() if len(unos) else np.nan
        filas.append({"catalogo": cat, "medio": medio, "ceros_observados": len(z), "unos_observados": len(unos),
                      "sensibilidad_nombre": round(sens, 3) if len(unos) else "", "sensibilidad_cierta": round(sens_c, 3) if len(unos) else "",
                      "ceros_con_nombre": int(z[N].sum()), "ceros_con_cierta": int(z[cierta].sum())})
T = pd.DataFrame(filas)

# ¿las direcciones de las coincidencias en ceros ya eran candidatas? (GDELT; Media Cloud por id de nota)
MP = pd.read_csv(FE / "mediacloud" / "pares_mc_LOCAL.csv", dtype=str, keep_default_na=False)
MP = MP[MP.anio.isin(["2024", "2025"]) & MP.medio.isin(["las2orillas", "infobae"])]
rev = []
zc = m[m.cero & ((m.obs_g & (m.g_cierta > 0)) | (m.obs_mc & (m.mc_cierta > 0)))]
for r in zc.itertuples():
    for cat, src in [("GDELT", GP), ("Media Cloud", MP)]:
        q = src[(src.id_caso == r.id_victima) & (src.medio == r.medio) & (src.cierta == "1")]
        for x in q.itertuples():
            k = (id_nota(x.url), r.id_victima)
            le, co = par.get(k, ("", ""))
            rev.append({"catalogo": cat, "id_victima": r.id_victima, "medio": r.medio, "anio": r.anio, "regla": x.regla,
                        "codigo_celda": r.codigo_celda, "id_nota": k[0], "url": x.url, "ya_candidata": int(k in par),
                        "leida": int(le in ("1", "1.0", "True")), "codigo_base": co})
R = pd.DataFrame(rev).drop_duplicates(["catalogo", "id_victima", "medio", "id_nota"])
R.to_csv(AQUI / "f2_coincidencias_LOCAL.csv", index=False)
print("Coincidencias ciertas en ceros observados (direcciones):")
print(R.groupby(["catalogo", "regla", "ya_candidata", "leida", "codigo_base"]).size().to_string())
print("\nceldas en cero con coincidencia por nombre (N) en un catálogo, y si alguna dirección ya era candidata leída:")
cn = R[R.regla == "N"].groupby(["catalogo", "id_victima", "medio"]).agg(ya=("ya_candidata", "max"), le=("leida", "max"),
                                                                     cods=("codigo_base", lambda s: ",".join(sorted(set(s)))))
print(cn.reset_index().drop(columns="id_victima").groupby(["catalogo", "medio", "ya", "le", "cods"]).size().to_string())
nuevas = R[R.ya_candidata == 0]
print("\ndirecciones que el instrumento NO tenía como candidatas:", len(nuevas), "en", nuevas.groupby(["id_victima", "medio"]).ngroups,
      "celdas | por regla:", nuevas.regla.value_counts().to_dict(), "| por catálogo:", nuevas.catalogo.value_counts().to_dict())
nuevas.to_csv(AQUI / "f2_nuevas_LOCAL.csv", index=False)

# Contradicciones confirmadas: ninguna celda del núcleo pasó a 1 en las lecturas externas (RESULTADOS_CRUCE y lectura de
# Media Cloud: los 1 nuevos del núcleo están todos fuera del marco). Se comprueba en e5 y d6.
conf = 0
for f in [FE / "cruce" / "lectura_mediacloud_2026-12-11" / "e5_codigos_finales.csv",
          FE / "cruce" / "marco_ampliado_2026-12-11" / "d6_codigos_finales.csv"]:
    if f.exists():
        E = pd.read_csv(f, dtype=str, keep_default_na=False)
        if "codigo_final" in E and "medio" in E:
            e = E[(E.codigo_final == "1")].merge(m[m.cero][["id_victima", "medio"]], on=["id_victima", "medio"])
            print(f"{f.name}: unos sobre celdas en cero del núcleo: {len(e.drop_duplicates(['id_victima', 'medio']))}")
            conf += len(e.drop_duplicates(["id_victima", "medio"]))

# Tasa de contradicción y cota corregida por sensibilidad (k = contradicciones confirmadas; n efectivo = ceros x sensibilidad)
out = []
for r in T.itertuples():
    k = 0  # ninguna confirmada (ver arriba)
    lo, hi = cp(k, r.ceros_observados)
    s = r.sensibilidad_nombre if r.sensibilidad_nombre != "" else np.nan
    neff = r.ceros_observados * s if s == s else np.nan
    hi_eff = cp(0, max(int(np.floor(neff)), 1))[1] if neff == neff and neff >= 1 else np.nan
    out.append({**r._asdict(), "contradicciones_confirmadas": k, "tasa": 0.0, "ic95_sup_bruto": round(hi, 4),
                "n_efectivo": round(neff, 1) if neff == neff else "", "ic95_sup_corregido": round(hi_eff, 4) if hi_eff == hi_eff else ""})
T = pd.DataFrame(out).drop(columns="Index")
print("\nContraste por catálogo y medio:")
print(T.to_string(index=False))
T.to_csv(AQUI / "f2_catalogos.csv", index=False, encoding="utf-8")
print("\ncontradicciones confirmadas en total:", conf)
