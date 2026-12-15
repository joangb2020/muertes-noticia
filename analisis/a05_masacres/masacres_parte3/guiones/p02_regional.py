# p02_regional.py: la capa regional de la base aplicada a las masacres. Sin red.
# Ocho medios regionales y locales de la base (Chocó 7 Días, Proclama del Pacífico, Radio Nacional, Minuto30, La Opinión,
# Periódico del Meta, La Nación, La Última), cada uno solo dentro de su alcance (los departamentos de su región según
# alcance_medios.csv; Radio Nacional, todo el país), como en la capa regional de la base.
# Candidatas: las mismas anclas de m02 (P1, P2, D, S) sobre la dirección de la nota (los mapas regionales no traen titular),
# con la fecha del mapa y los márgenes de fiabilidad de cada medio (intermedios/medios_regionales/fecha_confiable_<año>.csv).
# Observabilidad: cobertura diaria de la base para el medio (cobertura_<medio>_<año>.csv), toda la ventana cubierta.
# Lectura: lector A (m_lector) sobre el cuerpo si ya está en disco (corpus de la base o caché), si no sobre la dirección.
# Sin lector B ni adjudicación: es una lectura solo de reglas y se dice así.
# Salidas: parte3/datos_LOCAL/regional_pares_LOCAL.csv, regional_celdas_LOCAL.csv; parte3/tablas/p02_regional.csv (agregados).
import sys, pathlib, re, hashlib
import numpy as np, pandas as pd
MN = pathlib.Path("<raiz_de_trabajo>")
F14 = MN / "<carpeta_de_estudios>/masacres"; AQ = F14 / "parte3"
sys.path.insert(0, str(MN / "02_datos/scripts/instrumento_v10")); sys.path.insert(0, str(F14 / "guiones"))
import instrumento as I
import m_lector as L, m_texto as T, m_privacidad as PV
import m03_lectura_A as M3

REG = MN / "02_datos/intermedios/medios_regionales"; MAP = MN / "02_datos/crudos/mapas_regionales"
AL = pd.read_csv(REG / "alcance_medios.csv").set_index("medio")
MEDIOS = list(AL.index)
P, MS, OTRAS, muns = M3.masacres_preparadas()
A = pd.read_csv(F14 / "datos_LOCAL/masacres_atributos_LOCAL.csv")
RX_COL = L.RX_COLECTIVO


def alcance(medio):
    r = str(AL.loc[medio, "region"])
    return None if "todo el pais" in r else {x.strip() for x in r.split(";")}


pares, celdas = [], []
for anio in (2022, 2023, 2024, 2025):
    Pa = P[P.anio == anio].reset_index(drop=True)
    casos = pd.DataFrame({"id_caso": Pa.id_masacre, "nombre": "", "municipio": Pa.mun_n, "departamento": Pa.dep_n, "fecha": Pa.fecha})
    prep = I.preparar_casos(casos, "v10"); fc = prep.fechas_c
    fz_all = pd.read_csv(REG / f"fecha_confiable_{anio}.csv").set_index("medio") if (REG / f"fecha_confiable_{anio}.csv").exists() else None
    for medio in MEDIOS:
        reg = alcance(medio)
        dentro = np.array([reg is None or c.dep_n in reg for c in prep.CL])
        fcov = REG / f"cobertura_{medio}_{anio}.csv"
        okd = pd.read_csv(fcov, parse_dates=["dia"]).set_index("dia").cubierto.astype(bool) if fcov.exists() else pd.Series(dtype=bool)
        for i, c in enumerate(prep.CL):
            if dentro[i]:
                celdas.append({"id_masacre": Pa.id_masacre[i], "anio": anio, "medio": medio, "obs": int(I.ventana_cubierta(okd, c.fecha)) if len(okd) else 0})
        fm = MAP / medio / f"{anio}.csv"
        if not fm.exists(): continue
        m = pd.read_csv(fm, dtype=str, keep_default_na=False)
        notas = I.preparar_notas(m[["url", "fecha", "titulo", "fuente_fecha"]], "v10", filtro_violencia=True)
        fz = fz_all.loc[medio] if fz_all is not None and medio in fz_all.index else None
        ma, md = (int(fz.margen_antes), int(fz.margen_despues)) if fz is not None else (1, 30)
        for r in notas.itertuples():
            d = np.datetime64(r.fecha.date(), "D")
            ks = np.flatnonzero((fc >= d - np.timedelta64(I.VENT[1] + md, "D")) & (fc <= d - np.timedelta64(I.VENT[0] - ma, "D")) & dentro)
            if len(ks) == 0: continue
            tx = r.tx; deps = I.deps_en(tx); munsn = I.municipios_en(tx)
            col = bool(RX_COL.search(tx)) or I.numero_victimas(tx) >= 3
            for k in ks:
                c = prep.CL[k]; regla = ""
                if I.municipio_en(tx, c): regla = "P1" if col else "P2"
                elif col and c.dep_n in deps and not {x for x in munsn if x not in c.formas and x not in deps}: regla = "D"
                elif I.RX_MASACRE.search(tx) and not deps and not munsn: regla = "S"
                if regla:
                    pares.append({"id_masacre": Pa.id_masacre[k], "anio": anio, "medio": medio, "url": r.url, "fecha_nota": r.fecha,
                                  "fuente_fecha": r.fuente_fecha, "regla": regla,
                                  "id_nota": hashlib.sha1(I.url_canonica(r.url).encode()).hexdigest()})
        print(anio, medio, "pares", len(pares), flush=True)
E = pd.DataFrame(pares)
# saturación de P2 (más de cinco en la celda), como en m02
n2 = E[E.regla == "P2"].groupby(["id_masacre", "medio"]).size(); sat = set(n2[n2 > 5].index)
E = E[[not (r == "P2" and (k, m) in sat) for r, k, m in zip(E.regla, E.id_masacre, E.medio)]]
out = []
cache = {}
for r in E.itertuples():
    c = MS[r.id_masacre]
    if r.url not in cache:
        cache[r.url] = T.texto(r.url, r.id_nota, r.medio) if T.tiene_texto(r.url, r.id_nota) else None
    t = cache[r.url]
    if t is not None and t["cuerpo"]:
        fp = pd.to_datetime(t["fecha_pagina"], errors="coerce") if t["fecha_pagina"] else pd.NaT
        fecha = fp if pd.notna(fp) else pd.Timestamp(r.fecha_nota)
        cod, mot = L.leer(c, t["titulo"], t["cuerpo"], fecha, bool(pd.notna(fp)), OTRAS[c.id], muns)
        fuente = "cuerpo"
    else:
        cod, mot = L.leer(c, I.slug(r.url).replace("-", " "), [], pd.Timestamp(r.fecha_nota), False, OTRAS[c.id], muns, solo_titular=True)
        fuente = "direccion"
    out.append({"id_masacre": r.id_masacre, "anio": r.anio, "medio": r.medio, "id_nota": r.id_nota, "url": r.url, "regla": r.regla,
                "fuente_texto": fuente, "codigo_A": cod, "motivo": mot})
O = pd.DataFrame(out); O.to_csv(AQ / "datos_LOCAL/regional_pares_LOCAL.csv", index=False)
C = pd.DataFrame(celdas)
u = O[O.codigo_A == "1"].groupby(["id_masacre", "medio"]).size().rename("unos")
pend = O[O.codigo_A.isin(["pendiente", "X"])].groupby(["id_masacre", "medio"]).size().rename("pend")
C = C.join(u, on=["id_masacre", "medio"]).join(pend, on=["id_masacre", "medio"]).fillna({"unos": 0, "pend": 0})
C["y"] = np.where(C.unos > 0, 1, np.where(C.obs == 1, np.where(C.pend > 0, np.nan, 0), np.nan))
C.to_csv(AQ / "datos_LOCAL/regional_celdas_LOCAL.csv", index=False)
g = C.groupby("id_masacre").agg(reg_celdas=("medio", "size"), reg_obs=("y", lambda s: int(s.notna().sum())), reg_unos=("y", lambda s: int((s == 1).sum())))
M = A[["id_masacre", "anio", "grado_sim", "sin_nota_sim"]].merge(g, on="id_masacre", how="left").fillna({"reg_celdas": 0, "reg_obs": 0, "reg_unos": 0})
M.to_csv(AQ / "datos_LOCAL/regional_masacres_LOCAL.csv", index=False)
fil = []
for nm, per in (("2024-2025", [2024, 2025]), ("2022-2023", [2022, 2023]), ("2022-2025", [2022, 2023, 2024, 2025])):
    m = M[M.anio.isin(per)]; c = C[C.anio.isin(per)]
    sn = m[m.sin_nota_sim == 1]
    fil.append({"periodo": nm, "masacres": len(m), "masacres_en_alcance_de_algun_regional": int((m.reg_celdas > 0).sum()),
                "celdas_regionales": len(c), "celdas_regionales_observadas": int(c.obs.sum()),
                "celdas_regionales_con_nota": int((c.y == 1).sum()),
                "masacres_con_nota_regional": int((m.reg_unos > 0).sum()),
                "sin_nota_nacional": len(sn), "sin_nota_nacional_con_nota_regional": int((sn.reg_unos > 0).sum()),
                "sin_nota_nacional_sin_ninguna_celda_regional": int((sn.reg_celdas == 0).sum()),
                "pares_leidos": int(O[O.anio.isin(per)].shape[0]), "pares_con_cuerpo": int((O[O.anio.isin(per)].fuente_texto == "cuerpo").sum()),
                "unos_por_direccion": int(((O.anio.isin(per)) & (O.codigo_A == "1") & (O.fuente_texto == "direccion")).sum())})
R = pd.DataFrame(fil); R.to_csv(AQ / "datos_LOCAL/p02_regional_LOCAL.csv", index=False)
RP = R.map(lambda v: "<5" if PV.pequeno(v) else v); RP.to_csv(AQ / "tablas/p02_regional.csv", index=False)
pm = C.groupby("medio").agg(celdas=("y", "size"), obs=("obs", "sum"), unos=("y", lambda s: int((s == 1).sum()))).reset_index()
PV.enmascarar(pm, ["celdas", "obs", "unos"], False, False).to_csv(AQ / "tablas/p02_regional_por_medio.csv", index=False)
print(R.T.to_string())
