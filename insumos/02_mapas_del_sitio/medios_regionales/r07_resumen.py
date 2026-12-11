# r07_resumen.py: tablas de control del frente de medios regionales (sin red). Escribe en intermedios/medios_regionales/:
#   resumen_cobertura.csv     medio, anio, URL del mapa en el periodo, mediana diaria, dias del periodo, dias cubiertos, primer y
#                             ultimo dia cubierto, fuente de la fecha del mapa
#   resumen_estados.csv       medio, anio y numero de celdas por estado (incluye "fuera de alcance")
#   resumen_sin_nota_nacional.csv  por anio: victimas, victimas sin nota en los medios nacionales, y de ellas cuantas tienen en algun
#                             regional (dentro de su alcance) una coincidencia del instrumento (positivo o ambigua) y cuantas un positivo
#   resumen_peticiones.csv    tarea, peticiones de red, respuestas 200, otras, vetadas, lecturas de cache
#   resumen_fechas.csv        medio: muestra, iguales, distintas, proporcion igual, y las mismas cifras en los cuerpos bajados
#   victimas_regional_sin_nacional.csv  id, anio y medios regionales con candidata (solo identificadores)
# "Sin nota en los nacionales": 2024 y 2025, ninguna celda de los once medios de la v9 con nota confirmada por lectura (z_relectura,
# z_validacion o z_reglas = 1; misma regla que 00_revision/fuentes/scripts/r06_victimas_por_region.py). 2022, 2023 y 2026: ninguna
# celda nacional con positivo del instrumento (y = 1, sin lectura) en intermedios/instrumento_v10/celdas_<anio>.csv o, si no existe,
# en intermedios/medios_nacionales/celdas_<anio>_provisional.csv.
import sys, glob, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
from comun_reg import MEDIOS, MAPAS, INTER, DATOS, V9DATA, ANIOS, PERIODOS

# ---------------------------------------------------------------- cobertura
filas = []
for anio in ANIOS:
    for medio in MEDIOS:
        f = INTER / f"cobertura_{medio}_{anio}.csv"
        if not f.exists():
            continue
        c = pd.read_csv(f)
        cub = c[c.cubierto == 1]
        filas.append({"medio": medio, "anio": anio, "url_periodo": int(c.url_mapa.sum()), "mediana_diaria": float(c.url_mapa.median()),
                      "dias_periodo": len(c), "dias_cubiertos": int(c.cubierto.sum()), "dias_hueco": int(c.hueco.sum()),
                      "dias_hueco_archivo": int(c.hueco_archivo.sum()), "dias_cubiertos_regla_volumen": int(c.cubierto_regla_volumen.sum()),
                      "regla": c.regla.iloc[0],
                      "primer_dia_cubierto": cub.dia.min() if len(cub) else "", "ultimo_dia_cubierto": cub.dia.max() if len(cub) else "",
                      "fuente_fecha_mapa": c.fuente_fecha_mapa.iloc[0]})
pd.DataFrame(filas).to_csv(INTER / "resumen_cobertura.csv", index=False)

# ---------------------------------------------------------------- estados
est = []
cel_all = []
for anio in ANIOS:
    f = INTER / f"celdas_{anio}.csv"
    if f.exists():
        c = pd.read_csv(f)
        cel_all.append(c)
        t = c.groupby(["medio", "estado"]).size().unstack(fill_value=0).reset_index()
        t.insert(1, "anio", anio)
        est.append(t)
if est:
    pd.concat(est).fillna(0).to_csv(INTER / "resumen_estados.csv", index=False)

# ---------------------------------------------------------------- victimas sin nota nacional con candidata regional
def con_nota_nacional(anio):
    if anio in (2024, 2025):
        c = pd.read_csv(V9DATA / "celdas.csv")
        c = c[(c.medio != "laultima") & (c.anio == anio)]
        z = c[["z_relectura", "z_validacion", "z_reglas"]].bfill(axis=1).iloc[:, 0]
        return c.assign(conf=(z == 1).astype(int)).groupby("id").conf.max(), "lectura de la v9 (z = 1)"
    for f, col, fuente in ((DATOS / "intermedios" / "instrumento_v10" / f"celdas_{anio}.csv", "y", "instrumento v10, positivo sin leer"),
                           (DATOS / "intermedios" / "medios_nacionales" / f"celdas_{anio}_provisional.csv", "y", "frente nacional, reglas v9, positivo sin leer")):
        if f.exists():
            c = pd.read_csv(f)
            return c.groupby("id_caso")[col].max(), fuente
    return None, "sin datos nacionales"


v = pd.read_csv(DATOS / "intermedios" / "victimas_2016_2026.csv", dtype=str, keep_default_na=False)
res, lista = [], []
cel = pd.concat(cel_all) if cel_all else pd.DataFrame()
for anio in ANIOS:
    if not len(cel) or anio not in set(cel.anio):
        continue
    ids = sorted(set(cel[cel.anio == anio].id_caso))                      # todas las victimas del anio
    c = cel[(cel.anio == anio) & (cel.alcance == "dentro")]              # celdas dentro del alcance de cada medio
    nac, fuente = con_nota_nacional(anio)
    cand = c[(c.y == 1) | (c.incierta == 1)].groupby("id_caso").medio.apply(lambda s: ";".join(sorted(set(s))))
    pos = c[c.y == 1].groupby("id_caso").medio.apply(lambda s: ";".join(sorted(set(s))))
    if nac is None:
        res.append({"anio": anio, "victimas": len(ids), "fuente_nacional": fuente}); continue
    sin = [i for i in ids if nac.get(i, 0) != 1]
    alcanzadas = set(c.id_caso)                                           # victimas dentro del alcance de algun regional
    res.append({"anio": anio, "victimas": len(ids), "fuente_nacional": fuente, "sin_nota_nacional": len(sin),
                "sin_nota_nacional_en_alcance_regional": sum(1 for i in sin if i in alcanzadas),
                "sin_nota_nacional_con_candidata_regional": sum(1 for i in sin if i in cand.index),
                "sin_nota_nacional_con_positivo_regional": sum(1 for i in sin if i in pos.index),
                "con_nota_nacional_con_positivo_regional": sum(1 for i in ids if nac.get(i, 0) == 1 and i in pos.index),
                # lo mismo sin Radio Nacional (radio publica de alcance nacional)
                "sin_rn_en_alcance": sum(1 for i in sin if i in set(c[c.medio != "radionacional"].id_caso)),
                "sin_rn_con_candidata": sum(1 for i in sin if i in cand.index and cand[i] != "radionacional"),
                "sin_rn_con_positivo": sum(1 for i in sin if i in pos.index and pos[i] != "radionacional")})
    for i in sin:
        if i in cand.index:
            lista.append({"id": i, "anio": anio, "medios_candidata": cand[i], "medios_positivo": pos.get(i, "")})
pd.DataFrame(res).to_csv(INTER / "resumen_sin_nota_nacional.csv", index=False)
pd.DataFrame(lista).to_csv(INTER / "victimas_regional_sin_nacional.csv", index=False)
print(pd.DataFrame(res).to_string())

# ---------------------------------------------------------------- peticiones por tarea
pet = []
for f in sorted(glob.glob(str(DATOS / "bitacoras" / "reg_*.csv"))):
    b = pd.read_csv(f, dtype=str, keep_default_na=False)
    red = b[b.desde_cache == "0"]
    pet.append({"tarea": pathlib.Path(f).stem, "peticiones_red": len(red), "http_200": int((red.http == "200").sum()),
                "otras_respuestas": int((red.http != "200").sum()), "vetadas_o_robots": int((b.http == "-1").sum()),
                "robots_txt": int(red.motivo.str.contains("robots").sum()), "primera": b.t.min(), "ultima": b.t.max(),
                "mb": round(pd.to_numeric(red.bytes, errors="coerce").sum() / 1e6, 1)})
P = pd.DataFrame(pet)
P.to_csv(INTER / "resumen_peticiones.csv", index=False)
print(P.to_string()); print("total peticiones de red:", int(P.peticiones_red.sum()) if len(P) else 0)

# ---------------------------------------------------------------- fechas
fe = []
for medio in MEDIOS:
    f = INTER / f"fechas_muestra_{medio}.csv"
    d = {"medio": medio}
    if f.exists():
        s = pd.read_csv(f)
        s = s[s.dif_dias.notna()]
        d.update({"muestra": len(s), "muestra_igual": int((s.dif_dias == 0).sum()), "muestra_mapa_posterior": int((s.dif_dias > 0).sum()),
                  "muestra_mapa_anterior": int((s.dif_dias < 0).sum()), "muestra_prop_igual": round((s.dif_dias == 0).mean(), 3) if len(s) else None})
    cu = [pd.read_csv(x) for x in glob.glob(str(INTER / f"cuerpos_{medio}_*.csv"))]
    if cu:
        c = pd.concat(cu).drop_duplicates("url")
        c = c[c.dif_dias_mapa_pagina.notna()]
        d.update({"cuerpos": len(c), "cuerpos_igual": int((c.dif_dias_mapa_pagina == 0).sum()),
                  "cuerpos_mapa_posterior": int((c.dif_dias_mapa_pagina > 0).sum()), "cuerpos_mapa_anterior": int((c.dif_dias_mapa_pagina < 0).sum()),
                  "cuerpos_prop_igual": round((c.dif_dias_mapa_pagina == 0).mean(), 3) if len(c) else None})
    fe.append(d)
pd.DataFrame(fe).to_csv(INTER / "resumen_fechas.csv", index=False)
print(pd.DataFrame(fe).to_string())

# ---------------------------------------------------------------- La Ultima: v10 de esta fase frente a la capa de la v9
EXT = V9DATA.parents[1] / "ext2024" / "resultados"
cmp_ = []
for anio in (2024, 2025):
    f9, f10 = EXT / f"laultima_celdas_{anio}.csv", INTER / f"celdas_{anio}.csv"
    if not (f9.exists() and f10.exists()):
        continue
    a = pd.read_csv(f9)[["id_caso", "y", "incierta", "estado"]]
    b = pd.read_csv(f10)
    b = b[b.medio == "laultima"][["id_caso", "y", "incierta", "estado_instrumento", "alcance"]]
    m = a.merge(b, on="id_caso", suffixes=("_v9", "_v10"))
    zf = pd.read_csv(EXT / "laultima_z.csv") if (EXT / "laultima_z.csv").exists() else None
    d = {"anio": anio, "celdas_comunes": len(m), "y_v9": int(m.y_v9.sum()), "y_v10": int(m.y_v10.sum()),
         "y_ambos": int(((m.y_v9 == 1) & (m.y_v10 == 1)).sum()), "solo_v9": int(((m.y_v9 == 1) & (m.y_v10 == 0)).sum()),
         "solo_v10": int(((m.y_v9 == 0) & (m.y_v10 == 1)).sum()), "y_v10_dentro_alcance": int(m[m.alcance == "dentro"].y_v10.sum())}
    if zf is not None:
        z = m.merge(zf, on="id_caso", how="left")
        d.update({"z_relectura_v9_igual_1": int((z.z_relectura == 1).sum()), "de_ellas_y_v10": int(((z.z_relectura == 1) & (z.y_v10 == 1)).sum()),
                  "de_ellas_candidata_v10": int(((z.z_relectura == 1) & ((z.y_v10 == 1) | (z.incierta_v10 == 1))).sum())})
    cmp_.append(d)
pd.DataFrame(cmp_).to_csv(INTER / "laultima_v9_frente_v10.csv", index=False)
print(pd.DataFrame(cmp_).to_string())
