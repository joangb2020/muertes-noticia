# w00_diseno.py: diseño de la muestra de ventanas víctima por medio y plan de consultas al índice CDX. Sin red.
# Se corre una sola vez ANTES de consultar la Wayback; escribe intermedios\wayback\muestra_ventanas.csv, marco_ventanas.csv,
# plan_consultas.csv y diseno.json. Uso: python -I w00_diseno.py
#
# Marco: celdas (víctima, medio) del instrumento v10 de 2024, 2025 y 2026 con la ventana [t-3, t+21] cubierta por el mapa
# (obs_estricta). Una ventana no observada es un hueco del mapa, no una falla de su sensibilidad, y queda fuera.
# Estratos: medio x año x nota, con nota = 1 si la celda tiene una coincidencia N o P cierta (estado "nota localizada"; y_np = 1).
# Asignación: 200 ventanas por medio; entre años, proporcional al marco; dentro del año, fracción de muestreo de las celdas sin
# nota el doble que la de las celdas con nota (sobremuestreo de celdas sin nota).
# Dentro de cada estrato, probabilidad proporcional a w = 1 + 1 (firmante) + 0,5 (víctima de una de las dos regiones con mayor
# proporción de víctimas sin ninguna nota localizada), por muestreo sistemático sobre un orden aleatorio con semilla fija.
# Probabilidades de inclusión exactas (pi) y peso 1/pi en el archivo.
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from comun_wb import *

N_POR_MEDIO = 200
SOBRE_SIN_NOTA = 2.0
W_FIRMANTE, W_REGION = 1.0, 0.5


def pi_pps(w, n):
    """Probabilidades de inclusión proporcionales a w con suma n, acotadas en 1 (redistribución iterativa)."""
    w = np.asarray(w, float); pi = np.zeros(len(w)); fijos = np.zeros(len(w), bool)
    if n >= len(w): return np.ones(len(w))
    while True:
        resto = n - fijos.sum()
        pi[~fijos] = resto * w[~fijos] / w[~fijos].sum()
        nuevos = (pi > 1) & ~fijos
        if not nuevos.any(): break
        fijos |= nuevos; pi[fijos] = 1.0
    return pi


def sistematico(pi, rng):
    """Muestreo sistemático con probabilidades pi sobre un orden aleatorio. Devuelve índices elegidos."""
    orden = rng.permutation(len(pi))
    c = np.cumsum(pi[orden]); u = rng.uniform(0, 1)
    marcas = u + np.arange(int(round(pi.sum())))
    elegidos = np.searchsorted(c, marcas, side="right")
    return sorted(set(orden[elegidos[elegidos < len(pi)]].tolist()))


def main():
    SAL.mkdir(parents=True, exist_ok=True)
    v = pd.read_csv(DATOS / "intermedios" / "victimas_2016_2026.csv", dtype=str, keep_default_na=False)
    v = v[v.anio.isin([str(a) for a in ANIOS])][["id", "rol", "region", "departamento", "fecha", "anio"]].rename(columns={"id": "id_caso"})
    cel = pd.concat([pd.read_csv(INS / f"celdas_{a}.csv", dtype={"id_caso": str}) for a in ANIOS])
    # víctimas sin ninguna nota localizada en los 11 medios (sin Pulzo); regiones prioritarias = las dos con mayor proporción
    con = cel[cel.medio != "pulzo"].groupby("id_caso").y_np.max().rename("alguna_nota").reset_index()
    vv = v.merge(con, on="id_caso", how="left")
    reg = vv.groupby("region").agg(victimas=("id_caso", "size"), sin_nota=("alguna_nota", lambda s: int((s.fillna(0) == 0).sum())))
    reg["prop_sin_nota"] = (reg.sin_nota / reg.victimas).round(4)
    reg = reg.sort_values(["prop_sin_nota", "sin_nota"], ascending=False)
    prioritarias = list(reg.index[:2])
    print(reg.to_string()); print("regiones prioritarias:", prioritarias)

    marco = cel[cel.medio.isin(MEDIOS) & cel.obs_estricta.astype(bool)][["id_caso", "medio", "anio", "y_np", "estado_instrumento", "n_candidatas", "n_ampliadas"]]
    marco = marco.merge(v[["id_caso", "rol", "region", "departamento", "fecha"]], on="id_caso", how="left")
    marco["nota"] = marco.y_np.astype(int)
    marco["firmante"] = (marco.rol == "Firmante").astype(int)
    marco["region_prioritaria"] = marco.region.isin(prioritarias).astype(int)
    marco["w"] = 1 + W_FIRMANTE * marco.firmante + W_REGION * marco.region_prioritaria
    marco = marco.sort_values(["medio", "anio", "nota", "id_caso"]).reset_index(drop=True)

    filas, asign = [], []
    for k_m, medio in enumerate(MEDIOS):
        mm = marco[marco.medio == medio]
        Nm = len(mm)
        # asignación por año proporcional al marco (restos mayores)
        Ny = mm.groupby("anio").size()
        cuota = N_POR_MEDIO * Ny / Nm
        ny = np.floor(cuota).astype(int)
        falta = N_POR_MEDIO - ny.sum()
        for a in (cuota - ny).sort_values(ascending=False).index[:falta]: ny[a] += 1
        for anio in ANIOS:
            my = mm[mm.anio == anio]
            Nc, Ns = int((my.nota == 1).sum()), int((my.nota == 0).sum())
            n_y = int(ny.get(anio, 0))
            nc = int(round(n_y * Nc / (Nc + SOBRE_SIN_NOTA * Ns))) if (Nc + Ns) else 0
            nc = min(nc, Nc); ns = min(n_y - nc, Ns); nc = min(n_y - ns, Nc)
            for nota, n_h in ((1, nc), (0, ns)):
                s = my[my.nota == nota]
                N_h = len(s)
                asign.append({"medio": medio, "anio": anio, "nota": nota, "N_h": N_h, "n_h": n_h, "prioridad_medio": MEDIOS[medio]})
                if n_h == 0 or N_h == 0: continue
                rng = np.random.default_rng([SEMILLA, k_m, anio, nota])
                pi = pi_pps(s.w.values, n_h)
                idx = sistematico(pi, rng)
                t = s.iloc[idx].copy(); t["pi"] = pi[idx]; t["N_h"] = N_h; t["n_h"] = n_h
                filas.append(t)
    mu = pd.concat(filas).reset_index(drop=True)
    mu["peso"] = 1 / mu.pi
    mu["fecha"] = pd.to_datetime(mu.fecha)
    mu["ventana_desde"] = (mu.fecha + pd.Timedelta(days=VENT[0])).dt.date.astype(str)
    mu["ventana_hasta"] = (mu.fecha + pd.Timedelta(days=VENT[1])).dt.date.astype(str)
    mu["fecha"] = mu.fecha.dt.date.astype(str)
    mu["prioridad_medio"] = mu.medio.map(MEDIOS)
    mu["estrato"] = mu.medio + "_" + mu.anio.astype(str) + "_" + np.where(mu.nota == 1, "con_nota", "sin_nota")
    cols = ["id_caso", "medio", "anio", "fecha", "ventana_desde", "ventana_hasta", "estrato", "nota", "estado_instrumento", "rol", "region",
            "departamento", "firmante", "region_prioritaria", "w", "pi", "peso", "N_h", "n_h", "prioridad_medio"]
    mu = mu[cols].sort_values(["prioridad_medio", "medio", "anio", "fecha", "id_caso"])
    mu.to_csv(SAL / "muestra_ventanas.csv", index=False)
    marco.to_csv(SAL / "marco_ventanas.csv", index=False)
    A = pd.DataFrame(asign); A.to_csv(SAL / "asignacion.csv", index=False)
    print(A.to_string())
    print(mu.groupby(["medio", "anio", "nota"]).size().unstack(fill_value=0))

    # Plan de consultas al CDX: cubre la unión de las ventanas de la muestra (más un día de margen a cada lado, por la fecha de la ruta)
    plan = []
    for medio in MEDIOS:
        s = mu[mu.medio == medio]
        for anio in ANIOS:
            sa = s[s.anio == anio]
            if len(sa) == 0: continue
            if medio in CON_FECHA_EN_URL:
                dias = set()
                for a, b in zip(sa.ventana_desde, sa.ventana_hasta):
                    dias.update(pd.date_range(pd.Timestamp(a) - pd.Timedelta(days=1), pd.Timestamp(b) + pd.Timedelta(days=1)))
                meses = sorted({(d.year, d.month) for d in dias})
                anios = sorted({y for y, _ in meses})
                for p in PREFIJOS[medio]:
                    if "{MM}" in p:
                        for y, m in meses:
                            plan.append({"medio": medio, "anio_tarea": anio, "prefijo": p.format(Y=y, MM=f"{m:02d}"), "desde": "", "hasta": ""})
                    else:
                        for y in anios:
                            plan.append({"medio": medio, "anio_tarea": anio, "prefijo": p.format(Y=y), "desde": "", "hasta": ""})
            else:
                d0 = pd.Timestamp(sa.ventana_desde.min()) - pd.Timedelta(days=1)
                d1 = pd.Timestamp(sa.ventana_hasta.max()) + pd.Timedelta(days=DIAS_DESPUES_CAPTURA)
                d1 = min(d1, pd.Timestamp("2026-11-27"))
                for p in PREFIJOS[medio]:
                    plan.append({"medio": medio, "anio_tarea": anio, "prefijo": p, "desde": d0.strftime("%Y%m%d"), "hasta": d1.strftime("%Y%m%d")})
    P = pd.DataFrame(plan)
    # una consulta de prefijo con fecha en la URL que dos años necesitan (diciembre y enero) se hace una sola vez, en el primer año
    P = P.drop_duplicates(["medio", "prefijo", "desde", "hasta"], keep="first").reset_index(drop=True)
    P["prioridad_medio"] = P.medio.map(MEDIOS)
    P["tarea"] = "wb_" + P.medio + "_" + P.anio_tarea.astype(str)
    P = P.sort_values(["prioridad_medio", "medio", "anio_tarea", "prefijo"], kind="stable").reset_index(drop=True)
    P.insert(0, "id_consulta", [f"q{i:04d}" for i in range(len(P))])
    P.to_csv(SAL / "plan_consultas.csv", index=False)
    print(P.groupby(["medio"]).size())
    json.dump({"semilla": SEMILLA, "n_por_medio": N_POR_MEDIO, "sobremuestreo_sin_nota": SOBRE_SIN_NOTA, "w_firmante": W_FIRMANTE,
               "w_region": W_REGION, "regiones_prioritarias": prioritarias, "regiones": reg.reset_index().to_dict("records"),
               "medios": MEDIOS, "prefijos": PREFIJOS, "ventana": VENT, "dias_despues_captura": DIAS_DESPUES_CAPTURA,
               "marco": "celdas del instrumento v10 con obs_estricta (ventana cubierta por el mapa)",
               "nota": "y_np = 1 (coincidencia N o P cierta)", "ventanas": len(mu), "consultas": len(P)},
              open(SAL / "diseno.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)


if __name__ == "__main__":
    main()
