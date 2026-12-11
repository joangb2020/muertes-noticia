# c07_ciclo.py: lectura secuencial por celda de las candidatas del instrumento v10 de un anio, dentro del tope de red.
# Por que: el instrumento v10 propone todas las candidatas de cada celda (unas 2 000 URL por anio, 1 400 nuevas en 2025) y el
# saldo de la tarea no alcanza para bajarlas todas. Una celda con una nota sustantiva ya tiene z = 1 (verdad.py), asi que se
# lee por celda en orden de prioridad del instrumento (1 N cierta, 2 P cierta, 3 R cierta, 4 incierta, 5 extra; la 6,
# cobertura previa, es otra variable y no entra) y se deja de leer una celda cuando una candidata leida tiene un 1
# provisional (codigo A o codigo B igual a 1). Las celdas que la adjudicacion reabra vuelven a entrar en la vuelta siguiente.
# Cada vuelta: registra las candidatas, extrae (c02, plantillas congeladas), codifica A en los pares legibles, decide que
# celdas siguen abiertas y baja la mejor candidata no leida de cada una (c01, libreria del proyecto).
# Salidas: codificacion_v10\pares_base_<anio>.csv (todos los pares de la evidencia con su estado de lectura y A),
#          codificacion_v10\ciclo_<anio>.json (vueltas, URL bajadas, celdas abiertas).
# Uso: python -I c07_ciclo.py <anio> [--vueltas 4] [--sin-red] [--tope-anio N] [--ampliadas 3] [--fuente regional]
import sys, json, datetime as dt
sys.path.insert(0, __import__("pathlib").Path(__file__).resolve().parent.as_posix())
import pandas as pd
from cv_comun import INST, COD, CORPUS, id_nota, cargar_victimas, peticiones_usadas, TOPE_TOTAL
import c01_corpus_bajar as c01
import c02_corpus_extraer as c02
from c03_codificador_A import codificar_A, Otras
import c04_codificador_B as c04


CAND = {}
DIR_INST, F_CAND, SUF_FUENTE = INST, "candidatas_a_leer_{anio}.csv", ""   # --fuente regional cambia los tres
TOPE_ANIO = None
AMPLIADAS = 0          # prioridad maxima de la busqueda ampliada que se lee (0: no se lee)
MUESTRA_P45 = False    # agrega la muestra de prioridades 4 y 5 del instrumento (si el saldo de red alcanza)


def usadas_anio(anio):
    n = 0
    for f in (COD.parent.parent / "bitacoras").glob(f"corpus_cand{anio}_*.csv"):
        n += int((pd.read_csv(f, dtype=str).desde_cache == "0").sum())
    return n


def cargar_pares(anio):
    E = pd.read_csv(DIR_INST / f"evidencia_{anio}.csv", dtype=str)
    C = pd.read_csv(DIR_INST / F_CAND.format(anio=anio), dtype=str)
    CAND[anio] = C
    E = E[E.tipo.isin(["instrumento", "extra"])].copy()
    if "alcance" in E.columns:                                  # medios regionales: solo pares dentro del alcance del medio
        E = E[E.alcance == "dentro"]
    pr = dict(zip(C.url_canonica, C.prioridad.astype(int)))
    E["prioridad"] = E.url_canonica.map(pr).fillna(5).astype(int)
    E = E[E.prioridad <= 5]
    E["prioridad_ampliada"] = ""
    if AMPLIADAS:
        # busqueda ampliada por cuerpo del instrumento (VAL-02): una fila por URL con sus victimas (ids); se lee despues de la primera
        # pasada (prioridad 10 + la suya) y solo hasta la prioridad AMPLIADAS, mas la muestra de prioridades 4 y 5 si existe
        A = pd.read_csv(INST / f"candidatas_ampliadas_{anio}.csv", dtype=str)
        A["p"] = A.prioridad.astype(float).astype(int)
        sel = A[A.p <= AMPLIADAS]
        fm = INST / f"muestra_ampliadas_p45_{anio}.csv"
        if fm.exists() and MUESTRA_P45:
            Mu = pd.read_csv(fm, dtype=str)
            sel = pd.concat([sel, A[A.url_canonica.isin(set(Mu.url_canonica)) & (A.p > AMPLIADAS)]])
        sel = sel.assign(id_caso=sel.ids.str.split(";")).explode("id_caso")
        # solo las celdas objetivo: las que la primera pasada dejo sin un 1 provisional (A o B); en las demas la verdad ya es 1
        fb = COD / f"pares_base_{anio}{SUF_FUENTE}.csv"
        if fb.exists():
            Bp = pd.read_csv(fb, dtype=str)
            cb = codigos_previos(Bp)
            uno = (Bp.codigo_A == "1").to_numpy() | [cb.get((a, b), "") == "1" for a, b in zip(Bp.id_nota, Bp.id_victima)]
            cerradas = set(map(tuple, Bp[uno][["id_victima", "medio"]].values))
            sel = sel[[(i, m) not in cerradas for i, m in zip(sel.id_caso, sel.medio)]]
        sel = sel[~sel.set_index(["id_caso", "url_canonica"]).index.isin(E.set_index(["id_caso", "url_canonica"]).index)]
        sel = sel.assign(tipo="ampliada", regla="", cierta="", prioridad=10 + sel.p, prioridad_ampliada=sel.p.astype(str))
        E = pd.concat([E, sel[["id_caso", "medio", "url", "url_canonica", "tipo", "regla", "cierta", "fecha", "fuente_fecha", "prioridad",
                               "prioridad_ampliada"]]], ignore_index=True)
    E["id_nota"] = E.url.map(id_nota)
    E = E.rename(columns={"id_caso": "id_victima"})
    # un par por nota y victima; se queda la fila de mayor prioridad
    return E.sort_values("prioridad").drop_duplicates(["id_nota", "id_victima"]).reset_index(drop=True)


def codigos_previos(P):
    """Codigo B ya calculado (cualquier corrida guardada en pares_B_<anio>.csv) para cerrar celdas."""
    out = {}
    for f in COD.glob("pares_B_*.csv"):
        B = pd.read_csv(f, dtype=str)
        out.update({(a, b): c for a, b, c in zip(B.id_nota, B.id_victima, B.codigo_B)})
    return out


def vuelta(anio, P, V, O, con_red=True, max_bajar=None):
    # 1. registrar candidatas (sin red) y extraer lo que haya en cache
    U = P.drop_duplicates("id_nota")[["url", "medio", "prioridad"]].assign(origen=f"cand_{anio}{SUF_FUENTE}")
    c01.registrar_urls(U)
    N = c02.construir()
    legible = set(N.id_nota[N.fuente_texto.fillna("") != ""])
    P["leida"] = P.id_nota.isin(legible).astype(int)
    # 2. codigo A en los pares legibles
    A = []
    for r in P[P.leida == 1].itertuples():
        nota = c04.texto_nota(r.id_nota)
        if nota is None or r.id_victima not in V.index:
            continue
        A.append({"id_nota": r.id_nota, "id_victima": r.id_victima, **codificar_A(nota, V.loc[r.id_victima], O)})
    A = pd.DataFrame(A)
    Q = P.drop(columns=[c for c in P.columns if c.startswith("A_") or c == "codigo_A"]).merge(A, on=["id_nota", "id_victima"], how="left")
    cb = codigos_previos(Q)
    Q["codigo_B_previo"] = [cb.get((a, b), "") for a, b in zip(Q.id_nota, Q.id_victima)]
    # 3. celdas abiertas: ninguna candidata leida con 1 provisional (A o B)
    Q["uno"] = ((Q.codigo_A == "1") | (Q.codigo_B_previo == "1")) & (Q.leida == 1)
    cel = Q.groupby(["id_victima", "medio"]).agg(uno=("uno", "any"), pend=("leida", lambda s: int((s == 0).sum())))
    abiertas = cel[(~cel.uno) & (cel.pend > 0)].index
    # orden (regla del protocolo): celdas cuyo estado depende de una sola candidata pendiente, luego URL con fecha por
    # confirmar, luego prioridad del instrumento. Si el saldo no alcanza, se corta por este orden (no proporcional por medio).
    intentadas = set()                                       # URL ya pedidas (error http, vetadas): no se repiten
    for f in (COD.parent.parent / "bitacoras").glob("corpus_*.csv"):
        intentadas |= set(pd.read_csv(f, dtype=str).url)
    sig = Q[(Q.leida == 0) & Q.set_index(["id_victima", "medio"]).index.isin(abiertas) & ~Q.url.isin(intentadas)].copy()
    sig["n_pend"] = [cel.loc[(a, b), "pend"] for a, b in zip(sig.id_victima, sig.medio)]
    sig["una_sola"] = (sig.n_pend == 1).astype(int)
    rf = dict(zip(CAND[anio].url_canonica, CAND[anio].requiere_fecha.fillna("0").astype(str)))
    sig["req_fecha"] = sig.url_canonica.map(rf).eq("1").astype(int)
    sig = sig.sort_values(["una_sola", "req_fecha", "prioridad"], ascending=[False, False, True])
    sig = sig.groupby(["id_victima", "medio"]).head(1).drop_duplicates("id_nota")
    saldo = TOPE_TOTAL - peticiones_usadas() - 40          # margen para robots.txt y reintentos
    if TOPE_ANIO:                                           # reparto del saldo entre anios
        saldo = min(saldo, TOPE_ANIO - usadas_anio(anio))
    sig = sig.head(max(saldo, 0))
    if max_bajar:
        sig = sig.head(max_bajar)
    info = {"pares": len(Q), "pares_leidos": int(Q.leida.sum()), "celdas": len(cel), "celdas_con_1": int(cel.uno.sum()),
            "celdas_abiertas_con_pendientes": len(abiertas), "urls_siguiente": len(sig),
            "urls_siguiente_celda_una_sola": int(sig.una_sola.sum()) if len(sig) else 0,
            "urls_pendientes_en_celdas_abiertas": int(((Q.leida == 0) & Q.set_index(["id_victima", "medio"]).index.isin(abiertas)).sum())}
    R = pd.DataFrame()
    if con_red and len(sig):
        R = c01.bajar_lista(sig[["url", "medio", "prioridad"]].assign(origen=f"cand_{anio}"), f"cand{anio}")
        info["bajadas_http"] = R.http.astype(str).value_counts().to_dict() if len(R) else {}
        info["tope"] = int((R.motivo == "tope").sum()) if len(R) else 0
    return Q, info, R


if __name__ == "__main__":
    anio = sys.argv[1]
    vueltas = int(sys.argv[sys.argv.index("--vueltas") + 1]) if "--vueltas" in sys.argv else 4
    con_red = "--sin-red" not in sys.argv
    MUESTRA_P45 = "--muestra-p45" in sys.argv
    if "--fuente" in sys.argv and sys.argv[sys.argv.index("--fuente") + 1] == "regional":
        from cv_comun import DATOS
        DIR_INST, F_CAND, SUF_FUENTE = DATOS / "intermedios" / "medios_regionales", "candidatas_{anio}.csv", "_regional"
    if "--ampliadas" in sys.argv:
        AMPLIADAS = int(sys.argv[sys.argv.index("--ampliadas") + 1])
    if "--tope-anio" in sys.argv:
        TOPE_ANIO = int(sys.argv[sys.argv.index("--tope-anio") + 1])
    V = cargar_victimas(); O = Otras(V)
    P = cargar_pares(anio)
    hist = []
    for k in range(vueltas):
        Q, info, R = vuelta(anio, P, V, O, con_red=con_red)
        info.update(vuelta=k + 1, t=dt.datetime.now().isoformat(timespec="seconds"), peticiones_tarea=peticiones_usadas())
        hist.append(info); print(json.dumps(info, ensure_ascii=False), flush=True)
        if not con_red or info["urls_siguiente"] == 0 or info.get("tope", 0) > 0 or peticiones_usadas() >= TOPE_TOTAL - 40 or                 (TOPE_ANIO and usadas_anio(anio) >= TOPE_ANIO):
            break
    Q, info, _ = vuelta(anio, P, V, O, con_red=False)          # estado final sin bajar mas
    info.update(vuelta="final", t=dt.datetime.now().isoformat(timespec="seconds"), peticiones_tarea=peticiones_usadas()); hist.append(info)
    suf = SUF_FUENTE + (f"_ampliadas{AMPLIADAS}" if AMPLIADAS else "")
    Q.drop(columns=["uno", "codigo_B_previo"]).to_csv(COD / f"pares_base_{anio}{suf}.csv", index=False)
    json.dump(hist, open(COD / f"ciclo_{anio}{suf}.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(json.dumps(info, ensure_ascii=False))
