# w00b_bloque2.py: segundo bloque de la muestra (regla del protocolo: 275 ventanas por medio para media amplitud
# de 0,05 si el mapa trae el 95 % de las notas). No toca las 200 ventanas del primer bloque (muestra_ventanas.csv de w00_diseno.py).
# Sin red. Se corre antes de mirar ningún resultado sobre notas de víctimas.
# Regla: la asignación de 275 por medio se calcula con la misma regla del primer bloque (años proporcionales al marco, fracción de
# muestreo de las celdas sin nota el doble que la de las celdas con nota); el segundo bloque toma en cada estrato la diferencia
# n275_h - n200_h entre las celdas que no salieron en el primero, con la misma probabilidad proporcional a w y la misma semilla
# (clave [semilla, medio, año, nota, 2]).
# Probabilidad de inclusión del conjunto de 275: pi = pi1 + (1 - pi1) * pi2, con pi2 calculada sobre las celdas que quedaron fuera
# del primer bloque (aproximación: pi2 depende del primer bloque realizado). Para el primer bloque solo, pi1 es exacta.
# Escribe muestra_ventanas.csv con la columna bloque (1 o 2) y peso_275, y agrega a plan_consultas.csv las consultas que el segundo
# bloque necesite y que no estén. Uso: python -I w00b_bloque2.py
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from comun_wb import *
from w00_diseno import pi_pps, sistematico, SOBRE_SIN_NOTA

N_TOTAL = 275


def asignar(mm, n_total):
    Nm = len(mm); Ny = mm.groupby("anio").size()
    cuota = n_total * Ny / Nm; ny = np.floor(cuota).astype(int)
    for a in (cuota - ny).sort_values(ascending=False).index[:n_total - ny.sum()]: ny[a] += 1
    out = {}
    for anio in ANIOS:
        my = mm[mm.anio == anio]
        Nc, Ns = int((my.nota == 1).sum()), int((my.nota == 0).sum())
        n_y = int(ny.get(anio, 0))
        nc = int(round(n_y * Nc / (Nc + SOBRE_SIN_NOTA * Ns))) if (Nc + Ns) else 0
        nc = min(nc, Nc); ns = min(n_y - nc, Ns); nc = min(n_y - ns, Nc)
        out[(anio, 1)] = nc; out[(anio, 0)] = ns
    return out


def main():
    mu = pd.read_csv(SAL / "muestra_ventanas.csv", dtype={"id_caso": str})
    if "bloque" in mu and (mu.bloque == 2).any():
        print("el segundo bloque ya existe; no se rehace"); return
    mu["bloque"] = 1
    marco = pd.read_csv(SAL / "marco_ventanas.csv", dtype={"id_caso": str})
    ya = set(zip(mu.id_caso, mu.medio))
    nuevas, asign = [], []
    for k_m, medio in enumerate(MEDIOS):
        mm = marco[marco.medio == medio]
        a200 = mu[mu.medio == medio].groupby(["anio", "nota"]).size().to_dict()
        a275 = asignar(mm, N_TOTAL)
        for anio in ANIOS:
            for nota in (1, 0):
                s = mm[(mm.anio == anio) & (mm.nota == nota)]
                resto = s[[(i, medio) not in ya for i in s.id_caso]]
                n2 = max(0, min(a275[(anio, nota)] - a200.get((anio, nota), 0), len(resto)))
                asign.append({"medio": medio, "anio": anio, "nota": nota, "N_h": len(s), "n200": a200.get((anio, nota), 0),
                              "n275": a275[(anio, nota)], "n_bloque2": n2, "restantes": len(resto)})
                if n2 == 0 or len(resto) == 0: continue
                rng = np.random.default_rng([SEMILLA, k_m, anio, nota, 2])
                pi2 = pi_pps(resto.w.values, n2)
                idx = sistematico(pi2, rng)
                t = resto.iloc[idx].copy(); t["pi2"] = pi2[idx]; t["N_h"] = len(s); t["n_h"] = n2
                nuevas.append(t)
                # pi2 de las celdas del primer bloque de este estrato (para el peso del conjunto de 275): se calcula para todas las
                # restantes y se guarda; las del primer bloque no la necesitan (pi = pi1 + (1 - pi1) * 0 si salieron en el primero).
    B = pd.concat(nuevas).reset_index(drop=True)
    B["fecha"] = pd.to_datetime(B.fecha)
    B["ventana_desde"] = (B.fecha + pd.Timedelta(days=VENT[0])).dt.date.astype(str)
    B["ventana_hasta"] = (B.fecha + pd.Timedelta(days=VENT[1])).dt.date.astype(str)
    B["fecha"] = B.fecha.dt.date.astype(str)
    B["prioridad_medio"] = B.medio.map(MEDIOS)
    B["estrato"] = B.medio + "_" + B.anio.astype(str) + "_" + np.where(B.nota == 1, "con_nota", "sin_nota")
    # pi1 de las celdas nuevas: la que tenían en el primer bloque (recalculada con la misma función sobre el estrato completo)
    pi1 = {}
    for k_m, medio in enumerate(MEDIOS):
        for anio in ANIOS:
            for nota in (1, 0):
                s = marco[(marco.medio == medio) & (marco.anio == anio) & (marco.nota == nota)]
                n1 = int(((mu.medio == medio) & (mu.anio == anio) & (mu.nota == nota)).sum())
                if len(s) == 0: continue
                p = pi_pps(s.w.values, n1) if n1 else np.zeros(len(s))
                pi1.update({(i, medio): v for i, v in zip(s.id_caso, p)})
    B["pi"] = [pi1.get((i, m), 0.0) for i, m in zip(B.id_caso, B.medio)]
    B["peso"] = np.nan   # el bloque 2 no tiene peso propio en el diseño de 200
    B["bloque"] = 2
    B["pi_275"] = B.pi + (1 - B.pi) * B.pi2
    mu["pi_275"] = mu.pi   # aproximación conservadora: las del primer bloque entran con su pi1 (salieron en el primero)
    # corrección: para las del primer bloque, la probabilidad de estar en el conjunto de 275 es pi1 + (1 - pi1) * pi2_media del estrato
    # (pi2 de una celda del primer bloque si hubiera quedado fuera: n2 * w / (suma de w de las restantes + w), acotada en 1)
    for (medio, anio, nota), g in B.groupby(["medio", "anio", "nota"]):
        sel = (mu.medio == medio) & (mu.anio == anio) & (mu.nota == nota)
        s = marco[(marco.medio == medio) & (marco.anio == anio) & (marco.nota == nota)]
        resto_w = s[[(i, medio) not in ya for i in s.id_caso]].w.sum()
        p2 = np.minimum(1.0, len(g) * mu.loc[sel, "w"] / (resto_w + mu.loc[sel, "w"]))
        mu.loc[sel, "pi_275"] = mu.loc[sel, "pi"] + (1 - mu.loc[sel, "pi"]) * p2
    cols = list(pd.read_csv(SAL / "muestra_ventanas.csv", nrows=1).columns) + ["bloque", "pi2", "pi_275"]
    mu["pi2"] = np.nan
    T = pd.concat([mu, B])[cols]
    T["peso_275"] = 1 / T.pi_275
    T = T.sort_values(["prioridad_medio", "medio", "anio", "fecha", "id_caso"])
    T.to_csv(SAL / "muestra_ventanas.csv", index=False)
    pd.DataFrame(asign).to_csv(SAL / "asignacion_bloque2.csv", index=False)
    print(pd.DataFrame(asign).groupby("medio")[["n200", "n275", "n_bloque2"]].sum())
    # consultas extra que el bloque 2 necesite
    plan = pd.read_csv(SAL / "plan_consultas.csv", dtype=str, keep_default_na=False)
    extra = []
    for medio in MEDIOS:
        s = B[B.medio == medio]
        for anio in ANIOS:
            sa = s[s.anio == anio]
            if len(sa) == 0: continue
            if medio in CON_FECHA_EN_URL:
                dias = set()
                for a, b in zip(sa.ventana_desde, sa.ventana_hasta):
                    dias.update(pd.date_range(pd.Timestamp(a) - pd.Timedelta(days=1), pd.Timestamp(b) + pd.Timedelta(days=1)))
                meses = sorted({(d.year, d.month) for d in dias})
                ya_pref = set(plan[plan.medio == medio].prefijo)
                for p in PREFIJOS[medio]:
                    for y, m in meses:
                        pm, py = p.format(Y=y, MM=f"{m:02d}"), p.format(Y=y, MM="")
                        if pm in ya_pref or py in ya_pref: continue
                        # un año que el primer bloque no pidió: se pide solo el mes (prefijo .../AAAA/MM/), no el año entero
                        q = pm if "{MM}" in p else py + f"{m:02d}/"
                        extra.append({"medio": medio, "anio_tarea": anio, "prefijo": q, "desde": "", "hasta": ""})
            else:
                # sin fecha en la URL: los listados de un medio se unen, así que basta que la unión de los rangos de captura de sus
                # consultas cubra [inicio de la ventana - 1, fin + 30] (hasta el 27-nov-2026, día de la consulta)
                qs = plan[plan.medio == medio]
                d0 = (pd.Timestamp(sa.ventana_desde.min()) - pd.Timedelta(days=1)).strftime("%Y%m%d")
                d1 = min(pd.Timestamp(sa.ventana_hasta.max()) + pd.Timedelta(days=DIAS_DESPUES_CAPTURA), pd.Timestamp("2026-11-27")).strftime("%Y%m%d")
                for p in PREFIJOS[medio]:
                    qp = qs[qs.prefijo == p]
                    if len(qp) == 0: continue
                    if d0 < qp.desde.min():
                        extra.append({"medio": medio, "anio_tarea": anio, "prefijo": p, "desde": d0, "hasta": qp.desde.min()})
                    if d1 > qp.hasta.max() and (pd.Timestamp(d1) - pd.Timestamp(qp.hasta.max())).days > 7:
                        extra.append({"medio": medio, "anio_tarea": anio, "prefijo": p, "desde": qp.hasta.max(), "hasta": d1})
    if extra:
        E = pd.DataFrame(extra).drop_duplicates(["medio", "prefijo", "desde", "hasta"])
        E["prioridad_medio"] = E.medio.map(MEDIOS); E["tarea"] = "wb_" + E.medio + "_" + E.anio_tarea.astype(str)
        n0 = len(plan)
        E.insert(0, "id_consulta", [f"q{n0 + i:04d}" for i in range(len(E))])
        E["bloque"] = 2
        plan["bloque"] = plan.get("bloque", 1)
        pd.concat([plan, E.astype(str)]).to_csv(SAL / "plan_consultas.csv", index=False)
        print("consultas nuevas para el bloque 2:"); print(E.to_string())
    else:
        print("el bloque 2 no necesita consultas nuevas")


if __name__ == "__main__":
    main()
