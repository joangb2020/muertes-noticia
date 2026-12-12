# p12_por_anio.py: tabla por año, 2022 a 2026, con el panel de medios de cada año. Sin red.
# Panel del año: los medios con el 75 % o más de sus celdas de masacres observadas ese año (máscara simétrica), como los
# paneles de la serie de tiempo de la lista de líderes; los niveles no se comparan entre paneles.
# 2022 a 2025: celdas de la base de masacres (m08, tras la tercera parte). 2026: tubería copiada en parte3/anio2026 (mismos
# lectores y reglas), solo masacres hasta el 2 de octubre de 2026 (el corte de la lista de líderes).
# Por año: masacres, medios del panel, celdas observadas, densidad, masacres sin nota localizada (bajo el protocolo) en el
# panel, «si las sin decidir fueran nota», cota inferior (todas las celdas del panel observadas y resueltas), razón de odds
# de nota frente a los hechos de la lista del mismo año en el mismo panel (logit con efectos fijos de departamento y medio,
# sin departamentos sin variación, errores agrupados por hecho).
# Salidas: parte3/datos_LOCAL/p12_por_anio_LOCAL.csv, parte3/tablas/p12_por_anio.csv («<5»).
import sys, pathlib
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
MN = pathlib.Path("<raiz_de_trabajo>")
F14 = MN / "<carpeta_de_estudios>/masacres"; AQ = F14 / "parte3"; B26 = AQ / "anio2026"
sys.path.insert(0, str(MN / "02_datos/scripts/instrumento_v10")); sys.path.insert(0, str(F14 / "guiones"))
import instrumento as I
import m_celdas as MC, m_privacidad as PV

NOMBRE = {"espectador": "El Espectador", "caracol": "Caracol", "infobae": "Infobae", "blu": "Blu", "cambio": "Cambio", "heraldo": "El Heraldo",
          "vanguardia": "Vanguardia", "lasilla": "La Silla", "las2orillas": "Las2orillas", "colombiainforma": "Colombia Informa", "verdadabierta": "Verdad Abierta"}
# celdas 2022-2025
CE = pd.read_csv(F14 / "datos_LOCAL/base_celdas_masacres_LOCAL.csv")[["id_masacre", "anio", "medio", "estado_sim", "y_sim"]]
P = pd.read_csv(F14 / "datos_LOCAL/masacres_LOCAL.csv")[["id_masacre", "dep_n", "fecha"]]
# celdas 2026
X6 = pd.read_csv(B26 / "datos_LOCAL/pares_final_LOCAL.csv", keep_default_na=False); X6["codigo"] = X6.codigo.replace({"sin_codigo_final": "X"})
E6 = pd.read_csv(B26 / "datos_LOCAL/candidatas_LOCAL.csv", keep_default_na=False, dtype={"wb_timestamp": str})
CO6 = pd.read_csv(B26 / "datos_LOCAL/cobertura_celdas_LOCAL.csv")
P6 = pd.read_csv(B26 / "datos_LOCAL/masacres_LOCAL.csv")[["id_masacre", "dep_n", "fecha"]]
S6 = MC.estados(CO6, X6, E6, "simetrica").rename(columns={"estado": "estado_sim", "y": "y_sim"})
S6 = S6[S6.id_masacre.isin(P6[P6.fecha <= "2026-10-02"].id_masacre)]
S6[["id_masacre", "anio", "medio", "estado_sim", "y_sim"]].to_csv(B26 / "datos_LOCAL/celdas_2026_LOCAL.csv", index=False)
CE = pd.concat([CE, S6[["id_masacre", "anio", "medio", "estado_sim", "y_sim"]]]); P = pd.concat([P, P6])
CE = CE.merge(P[["id_masacre", "dep_n"]], on="id_masacre")
# líderes y firmantes (F8: base con regla de catálogo), hechos que no coinciden con una masacre
VM = pd.concat([pd.read_csv(F14 / "datos_LOCAL/victimas_en_masacre_LOCAL.csv", dtype=str), pd.read_csv(B26 / "datos_LOCAL/victimas_en_masacre_LOCAL.csv", dtype=str)])
F8 = pd.read_csv(MN / "<carpeta_de_estudios>/serie_de_tiempo/datos_LOCAL/celdas_F8_LOCAL.csv", dtype={"id_hecho": str})
F8 = F8[F8.anio.isin([2022, 2023, 2024, 2025, 2026]) & (F8.fecha <= "2026-10-02")].copy(); F8["dep_n"] = F8.departamento.map(I.canon_dep)
H = F8.groupby(["id_hecho", "medio"]).agg(y=("y", lambda s: 1.0 if (s == 1).any() else (np.nan if s.isna().all() else 0.0)),
                                          anio=("anio", "first"), dep_n=("dep_n", "first")).reset_index()
H = H[~H.id_hecho.isin(set(VM.id_hecho))]
fil = []
for a in (2022, 2023, 2024, 2025, 2026):
    c = CE[CE.anio == a]
    frac = c.groupby("medio").y_sim.apply(lambda s: s.notna().mean())
    panel = sorted(frac[frac >= 0.75].index)
    cp = c[c.medio.isin(panel)]
    g = cp.groupby("id_masacre").agg(unos=("y_sim", lambda s: int((s == 1).sum())), obs=("y_sim", lambda s: int(s.notna().sum())),
                                     sind=("estado_sim", lambda s: int((s == "sin decidir").sum())), n=("y_sim", "size"))
    sn = g[g.unos == 0]
    h = H[(H.anio == a) & H.medio.isin(panel)]
    D = pd.concat([cp.assign(masacre=1, nodo=cp.id_masacre, y=cp.y_sim)[["nodo", "masacre", "dep_n", "medio", "y"]],
                   h.assign(masacre=0, nodo="H" + h.id_hecho)[["nodo", "masacre", "dep_n", "medio", "y"]]]).dropna(subset=["y"])
    v = D.groupby("dep_n").y.agg(["min", "max"]); D = D[D.dep_n.isin(v[v["min"] != v["max"]].index)]
    f = smf.logit("y ~ masacre + C(dep_n) + C(medio)", data=D).fit(disp=0, cov_type="cluster", cov_kwds={"groups": pd.factorize(D.nodo)[0]}, maxiter=300)
    b, se = f.params["masacre"], f.bse["masacre"]
    hl = h.dropna(subset=["y"]).groupby("id_hecho").y.max()
    fil.append({"anio": a, "masacres": len(g), "panel": "; ".join(NOMBRE[m] for m in panel), "medios_panel": len(panel),
                "celdas_observadas": int(cp.y_sim.notna().sum()), "densidad": (cp.y_sim == 1).sum() / cp.y_sim.notna().sum(),
                "sin_nota": len(sn), "pct_sin_nota": 100 * len(sn) / len(g), "si_sin_decidir_fueran_1": int((sn.sind == 0).sum()),
                "cota_inferior": int(((sn.obs == sn.n)).sum()), "hechos_lista": int(h.id_hecho.nunique()),
                "hechos_lista_sin_nota_pct": 100 * (hl == 0).mean(),
                "odds_ratio": np.exp(b), "ic_lo": np.exp(b - 1.96 * se), "ic_hi": np.exp(b + 1.96 * se)})
T = pd.DataFrame(fil); T.to_csv(AQ / "datos_LOCAL/p12_por_anio_LOCAL.csv", index=False)
TP = T.copy()
for c in ("sin_nota", "si_sin_decidir_fueran_1", "cota_inferior"): TP[c] = TP[c].map(lambda v: "<5" if PV.pequeno(v) else v)
TP["pct_sin_nota"] = TP.pct_sin_nota.round(1).astype(object); TP.loc[TP.sin_nota.eq("<5"), "pct_sin_nota"] = "<5 masacres"
TP.to_csv(AQ / "tablas/p12_por_anio.csv", index=False)
pd.set_option("display.width", 250); print(T.round(3).to_string())
