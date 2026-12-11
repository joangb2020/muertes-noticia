# c08_muestra_lectura.py: muestra estratificada para la lectura humana (Joan), sin texto ni codigos automaticos.
# Diseno fijado por la protocolo (05_simulaciones\informe_parcial.md): 280 pares nota y victima mas 5 % de margen, por
# regla del instrumento v10 y dificultad: N facil 75, N dificil 18, P facil 50, P dificil 44, R facil 75, R dificil 18.
#   regla: N, P o R del instrumento; candidatas extra: apellido raro -> N, municipio sin rol -> P; ampliadas por su ancla mas
#          cercana: prioridad 1 (apellido) -> N, 2 (municipio) -> P, 3 a 5 (rol, oficio, departamento) -> R.
#   dificil: el codigo A difiere del codigo B (en ampliadas sin el nombre en el cuerpo, sin B, el codigo de la regla del cuerpo).
# Dentro de cada estrato: probabilidad proporcional a un peso (3 si A, B o el codigo del cuerpo dan X; 2 si la victima es firmante;
# 1 en otro caso), muestreo sistematico sobre la lista ordenada por anio, medio y region (los anios quedan en proporcion).
# peso = inverso aproximado de la probabilidad de inclusion. Los ultimos casos de cada estrato (5 %) van al lote "margen".
# Bloque opcional: 80 ventanas de ausencia (victima por medio) de victimas sin nota confirmada hasta hoy, con la ventana del medio
# observada, estratificadas por medio y region. La aplicacion (06_lectura_humana\generar_casos.py) arma los titulares del mapa.
# Pool: los pares leidos que B ya codifico al momento de correr (ver muestra_lectura_resumen.json); semilla 20261127.
# Salidas: codificacion_v10\muestra_lectura_humana.csv y muestra_lectura_resumen.json.
import sys, json, os, math
sys.path.insert(0, __import__("pathlib").Path(__file__).resolve().parent.as_posix())
import numpy as np, pandas as pd
from cv_comun import COD, INST, SEMILLA, cargar_victimas
import b_modelo as B

DISENO = {("N", False): 75, ("N", True): 18, ("P", False): 50, ("P", True): 44, ("R", False): 75, ("R", True): 18}
MARGEN = 0.05
rng = np.random.default_rng(SEMILLA)


def pps_sistematica(g, n):
    """n filas con probabilidad proporcional a g.w, sistematica sobre el orden dado (anio, medio, region)."""
    if n >= len(g):
        return g.assign(pi=1.0)
    g = g.copy(); W = g.w.sum()
    pi = np.minimum(1.0, n * g.w / W)
    # filas con pi = 1 entran seguras; el resto, sistematica
    seguras = g[pi >= 1]; resto = g[pi < 1]
    k = n - len(seguras)
    cum = np.cumsum(resto.w.to_numpy()); paso = cum[-1] / k; ini = rng.random() * paso
    idx = np.searchsorted(cum, ini + paso * np.arange(k))
    sel = resto.iloc[np.unique(idx)]
    out = pd.concat([seguras, sel])
    out["pi"] = np.minimum(1.0, n * out.w / W)
    return out


if __name__ == "__main__":
    V = cargar_victimas()
    ver = B.cargar_version("b_v3")
    carpeta = COD / "b_crudo_LOCAL" / f"b_v3_{ver['huella']}_qwen3-8b"
    hechos = {f[:-5]: f for f in os.listdir(carpeta)}
    filas = []
    for anio, f in (("2024", "pares_base_2024_ampliadas3.csv"), ("2025", "pares_base_2025_ampliadas3.csv"), ("2026", "pares_base_2026.csv")):
        P = pd.read_csv(COD / f, dtype=str).fillna("")
        P = P[P.leida.isin(["1", "1.0"])].assign(anio=anio)
        fc = COD / f"confirmacion_{anio}.csv"
        if fc.exists():
            P = P.merge(pd.read_csv(fc, dtype=str)[["id_nota", "id_victima", "confirmacion"]], on=["id_nota", "id_victima"], how="left")
        else:
            P["confirmacion"] = ""
        filas.append(P)
    P = pd.concat(filas).fillna("")
    clave = P.id_nota.str[:16] + "_" + P.id_victima
    codB = {}
    for k in clave[clave.isin(hechos)]:
        js = json.loads((carpeta / hechos[k]).read_text(encoding="utf-8"))["salida"]
        c = js.get("codigo", ""); codB[k] = "X" if c == "1" and js.get("nombra") == "no" else c
    P["codigo_B"] = clave.map(codB).fillna("")
    sin_nombre_amp = (P.tipo == "ampliada") & P.confirmacion.isin(["no", "identifica_sin_nombre"])
    P["codigo_ref"] = np.where(P.codigo_B != "", P.codigo_B, np.where(sin_nombre_amp, np.where(P.confirmacion == "no", "0", "X"), ""))
    pool = P[P.codigo_ref != ""].copy()
    pa = pd.to_numeric(pool.prioridad_ampliada, errors="coerce") if "prioridad_ampliada" in pool else pd.Series(np.nan, index=pool.index)
    ext_n = pool.get("motivo", pd.Series("", index=pool.index)).fillna("").str.contains("apellido")
    pool["regla_m"] = np.select([pool.tipo == "instrumento", (pool.tipo == "extra") & ext_n, pool.tipo == "extra", pa == 1, pa == 2],
                                [pool.regla, "N", "P", "N", "P"], default="R")
    pool.loc[~pool.regla_m.isin(["N", "P", "R"]), "regla_m"] = "R"
    pool["dificil"] = pool.codigo_A != pool.codigo_ref
    pool["region"] = pool.id_victima.map(V.region); pool["rol"] = pool.id_victima.map(V.rol)
    pool["w"] = np.where((pool.codigo_A == "X") | (pool.codigo_ref == "X"), 3.0, np.where(pool.id_victima.str.startswith("F"), 2.0, 1.0))
    pool = pool.drop_duplicates(["id_nota", "id_victima"])
    sel, est = [], []
    for (regla, dif), n in DISENO.items():
        g = pool[(pool.regla_m == regla) & (pool.dificil == dif)].sort_values(["anio", "medio", "region", "id_nota"])
        n_tot = math.ceil(n * (1 + MARGEN))
        s = pps_sistematica(g, n_tot)
        s = s.sample(frac=1, random_state=SEMILLA)
        s["lote"] = ["principal" if k < n else "margen" for k in range(len(s))]
        s["estrato"] = f"{regla} {'dificil' if dif else 'facil'}"
        s["peso"] = (1 / s.pi).round(3)
        sel.append(s)
        est.append({"estrato": f"{regla} {'dificil' if dif else 'facil'}", "N_pool": len(g), "n_diseno": n, "n_con_margen": n_tot, "n_sacado": len(s),
                    "faltan": max(0, n_tot - len(s)), "x": int((s.w == 3).sum()), "firmantes": int(s.id_victima.str.startswith("F").sum()),
                    "por_anio": s.anio.value_counts().to_dict()})
    M = pd.concat(sel)
    M = M.assign(tipo_candidata=M.tipo, tipo="par")
    # bloque opcional de ausencias: victimas sin ningun 1 provisional (A o B) en ninguna celda, ventana del medio observada
    uno = pool[(pool.codigo_A == "1") | (pool.codigo_ref == "1")].id_victima.unique().tolist()
    uno += P[P.codigo_A == "1"].id_victima.unique().tolist()
    A = []
    for anio in ("2024", "2025", "2026"):
        C = pd.read_csv(INST / f"celdas_{anio}.csv", dtype=str)
        C = C[C.obs_estricta.isin(["1", "True", "true", "1.0"]) & ~C.id_caso.isin(set(uno))].assign(anio=anio)
        A.append(C[["id_caso", "medio", "anio"]])
    A = pd.concat(A).rename(columns={"id_caso": "id_victima"})
    A["region"] = A.id_victima.map(V.region)
    A = A.assign(w=1.0).sort_values(["medio", "region", "anio", "id_victima"])
    Sa = pps_sistematica(A, 80).sample(frac=1, random_state=SEMILLA)
    Sa = Sa.assign(tipo="ausencia", lote="opcional", estrato="ausencia " + Sa.medio, peso=(1 / Sa.pi).round(3), id_nota="")
    cols = ["tipo", "lote", "estrato", "peso", "id_nota", "id_victima", "medio", "anio", "tipo_candidata"]
    out = pd.concat([M.reindex(columns=cols), Sa.reindex(columns=cols)])
    out = out.sample(frac=1, random_state=SEMILLA)                          # orden de lectura aleatorio
    out["orden"] = out.groupby("tipo").cumcount() + 1
    out.to_csv(COD / "muestra_lectura_humana.csv", index=False)
    res = {"pool_pares_codificados_por_B_o_regla_del_cuerpo": len(pool), "pares_leidos_total": len(P),
           "pares_principal": int(((out.tipo == "par") & (out.lote == "principal")).sum()), "pares_margen": int(((out.tipo == "par") & (out.lote == "margen")).sum()),
           "ausencias_opcional": int((out.tipo == "ausencia").sum()), "victimas_sin_1_provisional": int(A.id_victima.nunique()),
           "estratos": est, "por_medio": M.medio.value_counts().to_dict(), "por_rol": M.rol.value_counts().to_dict(),
           "por_region": M.region.value_counts().to_dict(), "por_anio": M.anio.value_counts().to_dict(),
           "por_tipo_de_candidata": M.tipo_candidata.value_counts().to_dict(),
           "nota": "muestra sacada de los pares que B ya habia codificado al correr; B seguia corriendo sobre el resto"}
    json.dump(res, open(COD / "muestra_lectura_resumen.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=str)
    print(json.dumps({k: v for k, v in res.items() if k != "estratos"}, indent=1, ensure_ascii=False, default=str))
    print(pd.DataFrame(est)[["estrato", "N_pool", "n_con_margen", "n_sacado", "faltan", "x", "firmantes"]].to_string(index=False))
