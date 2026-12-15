# calcular_validacion.py: lee el CSV (o los CSV) exportado(s) por lectura_LOCAL.html y produce la validación del instrumento.
# Sin red. Solo lee la base (no la toca), la clave de casos y g01_informe.json.
#
# Qué calcula
#   1. Consistencia del lector consigo mismo (pares repetidos) y acuerdo entre personas (si hay CSV de otro lector): acuerdo
#      observado y kappa de Cohen, con las cuatro respuestas y en binario (sí frente a lo demás).
#   2. Tanda A: de las víctimas con nota en un solo medio, cuántas la pierden (todas sus notas leídas dicen que no).
#   3. Tanda B: de las 64 sin nota, cuántas tienen una nota que el instrumento descartó (alguna respuesta «sí»); en el resto
#      de los ceros frágiles, cuántos pares serían notas, ponderado por el diseño.
#   4. Tanda C: sensibilidad, especificidad, valor predictivo positivo y negativo del instrumento por par, ponderados por el
#      diseño (estratos: código del instrumento por lector). Intervalos: por estrato, distribución de confianza de Clopper y
#      Pearson (mitad Beta(x, n - x + 1), mitad Beta(x + 1, n - x)), propagada por simulación (20 000 extracciones) a las
#      razones; percentiles 2,5 y 97,5. Los intervalos de una proporción suelta son de Jeffreys.
#   5. Acuerdo persona y máquina por estrato y por medio (sin ponderar).
#   6. Cifra central corregida: 64 menos las que salen por B más las que entran por A, con su rango («No se puede saber»
#      contado a favor y en contra), y aparte la extrapolación a lo que no se leyó con las tasas de C.
#   7. Tanda D (búsqueda a mano): proporción de las víctimas buscadas con nota hallada, llevada a las 64.
#   8. Párrafos de validación para el artículo (parrafos_validacion.md), con las cifras puestas.
# Respuesta «sí» = la nota informa el asesinato (equivale al código 1); «de paso», «no es ella» = 0; «no se sabe» = sin dato.
#
# Uso: python -I -X utf8 calcular_validacion.py [--csv A.csv B.csv ...] [--principal lector_1] [--clave ...] [--salida carpeta]
#      Sin --csv toma, por lector, el CSV más reciente de lecturas_exportadas\.
import sys, re, json, math, pathlib, argparse
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import pandas as pd

AQUI = pathlib.Path(__file__).resolve().parent
VALIDAS = {"si", "mencion", "no", "nose", ""}
SIM = 20000


# ------------------------------------------------------------------ utilidades
def coma(x, d=1):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "s. d."
    s = f"{x:,.{d}f}".replace(",", " ").replace(".", ",")
    return s


def pct(x, d=1):
    return "s. d." if x is None or (isinstance(x, float) and math.isnan(x)) else coma(100 * x, d) + " %"


def jeffreys(x, n, rng, k=None):
    """Extracciones de la distribución de confianza de Clopper y Pearson: mitad de Beta(x, n - x + 1) (0 si x = 0) y mitad de
    Beta(x + 1, n - x) (1 si x = n). Más conservadora que la posterior de Jeffreys en estratos con 0 o 1 casos, donde esta
    cubría de menos (pruebas\\p02_cobertura.py). El nombre se conserva por compatibilidad."""
    k = k or SIM
    h = k // 2
    a = rng.beta(x, n - x + 1, h) if x > 0 else np.zeros(h)
    b = rng.beta(x + 1, n - x, k - h) if x < n else np.ones(k - h)
    v = np.concatenate([a, b]); rng.shuffle(v)
    return v


def ic_jeffreys(x, n):
    if n == 0:
        return (float("nan"),) * 3
    from scipy.stats import beta
    return x / n, (beta.ppf(0.025, x + 0.5, n - x + 0.5) if x > 0 else 0.0), (beta.ppf(0.975, x + 0.5, n - x + 0.5) if x < n else 1.0)


def kappa(a, b, cats):
    a, b = list(a), list(b)
    n = len(a)
    if n == 0:
        return float("nan"), float("nan"), 0
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    k = (po - pe) / (1 - pe) if pe < 1 else float("nan")
    return po, k, n


def menor5(n):
    return "<5" if 0 < n < 5 else str(n)


# ------------------------------------------------------------------ carga
def cargar(args):
    clave = pd.read_csv(args.clave, dtype=str, keep_default_na=False)
    inf = json.loads(pathlib.Path(args.informe).read_text(encoding="utf-8"))
    lote = clave.lote.iloc[0]
    if args.csv:
        fs = [pathlib.Path(f) for f in args.csv]
    else:
        d = AQUI / "lecturas_exportadas"
        fs = sorted(d.glob("lecturas_*.csv"), key=lambda f: f.stat().st_mtime) if d.exists() else []
        if not fs:
            sys.exit(f"No hay CSV en {d}. Exporta desde la aplicación y mueve el archivo ahí.")
        ult = {}
        for f in fs:                                     # el más reciente de cada lector
            x = pd.read_csv(f, dtype=str, keep_default_na=False, encoding="utf-8-sig", nrows=1)
            ult[x.lector.iloc[0]] = f
        fs = list(ult.values())
    R = []
    for f in fs:
        x = pd.read_csv(f, dtype=str, keep_default_na=False, encoding="utf-8-sig")
        if set(x.lote) != {lote}:
            sys.exit(f"{f.name}: el lote {set(x.lote)} no es el de la clave ({lote}).")
        malas = set(x[x.tipo == "par"].respuesta) - VALIDAS
        if malas:
            sys.exit(f"{f.name}: respuestas no válidas {malas}.")
        x["archivo"] = f.name
        R.append(x)
    R = pd.concat(R, ignore_index=True)
    if R.duplicated(["lector", "tipo", "id_caso", "medio"]).any():
        sys.exit("Hay filas repetidas para un mismo lector y caso: deja un solo CSV por lector.")
    return clave, inf, lote, R


def y_de(r):
    return {"si": 1.0, "mencion": 0.0, "no": 0.0}.get(r, np.nan)


# ------------------------------------------------------------------ cálculo
def calcular(clave, inf, R, principal, rng, base=True):
    out, tablas = {}, {}
    pares = R[R.tipo == "par"].copy()
    lectores = sorted(pares.lector.unique())
    if principal not in lectores:
        principal = lectores[0]
    out["lector_principal"] = principal
    out["lectores"] = lectores
    J = pares[pares.lector == principal].set_index("id_caso")
    resp = J.respuesta.to_dict()
    out["respondidos"] = int((J.respuesta != "").sum())
    out["casos"] = int(len(J))
    seg = J.segundos.replace("", "0").astype(float)
    tiempos = {}
    for t in ("1", "2", "3"):
        ids = J.index[(J.tanda == t) & (J.respuesta != "")]
        tiempos[t] = {"respondidos": int(len(ids)), "segundos_mediana": float(seg[ids].median()) if len(ids) else None,
                      "minutos_total": round(float(seg[ids].sum()) / 60, 1)}
    out["tiempos"] = tiempos

    # 1. consistencia y acuerdo entre personas
    rep = clave[clave.repetido_de != ""].drop_duplicates("id_caso")
    a = [resp.get(r.repetido_de, "") for r in rep.itertuples()]
    b = [resp.get(r.id_caso, "") for r in rep.itertuples()]
    ok = [(x, y) for x, y in zip(a, b) if x and y]
    po4, k4, n = kappa([x for x, _ in ok], [y for _, y in ok], ["si", "mencion", "no", "nose"])
    bb = [(x == "si", y == "si") for x, y in ok]
    po2, k2, _ = kappa([x for x, _ in bb], [y for _, y in bb], [True, False])
    out["consistencia"] = {"pares": n, "acuerdo_4": po4, "kappa_4": k4, "acuerdo_bin": po2, "kappa_bin": k2}
    out["entre_personas"] = []
    for otro in lectores:
        if otro == principal:
            continue
        O = pares[pares.lector == otro].set_index("id_caso").respuesta.to_dict()
        com = [(resp.get(i, ""), O.get(i, "")) for i in O if not i.startswith("R")]
        com = [(x, y) for x, y in com if x and y]
        po4, k4, n = kappa([x for x, _ in com], [y for _, y in com], ["si", "mencion", "no", "nose"])
        po2, k2, _ = kappa([x == "si" for x, _ in com], [y == "si" for _, y in com], [True, False])
        out["entre_personas"].append({"otro": otro, "pares": n, "acuerdo_4": po4, "kappa_4": k4, "acuerdo_bin": po2, "kappa_bin": k2})

    # respuestas de la persona sobre la clave (sin repetidos)
    K = clave[clave.repetido_de == ""].copy()
    K["resp"] = K.id_caso.map(resp).fillna("")
    K["y"] = K.resp.map(y_de)
    K["ci"] = (K.codigo_instrumento == "1").astype(int)
    K["peso"] = pd.to_numeric(K.peso, errors="coerce").fillna(1.0)

    # 2. tanda A
    A = K[K.marco == "A"]
    va = []
    for v, g in A.groupby("id_victima"):
        r = set(g.resp)
        if "si" in r:
            e = "confirmada"
        elif "" in r:
            e = "sin_leer"
        elif "nose" in r:
            e = "indeterminada"
        else:
            e = "pierde_la_nota"
        va.append({"id_victima": v, "estrato": g.estrato.iloc[0], "estado": e})
    VA = pd.DataFrame(va)
    out["A"] = {"victimas": int(len(VA)), **{k: int(v) for k, v in VA.estado.value_counts().items()}}
    leidos = A[A.resp != ""]
    x, nn = int((leidos.y == 1).sum()), int(leidos.y.notna().sum())
    out["A"]["pares_leidos"] = int(len(leidos))
    out["A"]["vpp_pares"] = ic_jeffreys(x, nn) if nn else None
    entran = VA[VA.estado == "pierde_la_nota"].id_victima.tolist()
    indet_A = VA[VA.estado == "indeterminada"].id_victima.tolist()

    # 3. tanda B
    B = K[K.marco == "B"]
    B64 = B[B.en_64 == "1"]
    vb = []
    for v, g in B64.groupby("id_victima"):
        r = set(g.resp)
        e = "nota_hallada" if "si" in r else ("sin_leer" if "" in r else ("indeterminada" if "nose" in r else "sigue_sin_nota"))
        vb.append({"id_victima": v, "estado": e})
    VB = pd.DataFrame(vb, columns=["id_victima", "estado"])
    out["B64"] = {"victimas_con_pares": int(len(VB)), **{k: int(v) for k, v in VB.estado.value_counts().items()},
                  "pares_leidos": int((B64.resp != "").sum()), "pares_si": int((B64.y == 1).sum())}
    salen = VB[VB.estado == "nota_hallada"].id_victima.tolist()
    indet_B = VB[VB.estado == "indeterminada"].id_victima.tolist()
    Br = B[B.en_64 != "1"]
    filas = []
    tot = np.zeros(SIM)
    for est, g in Br.groupby("estrato"):
        N = float(g.N_estrato.iloc[0] or 0)
        gl = g[g.y.notna()]
        x, n = int((gl.y == 1).sum()), int(len(gl))
        p = jeffreys(x, n, rng) if n else np.zeros(SIM)
        tot += N * p
        filas.append({"estrato": est, "N": int(N), "leidos": n, "si": x, "p": x / n if n else np.nan})
    tablas["B_resto"] = pd.DataFrame(filas)
    out["B_resto"] = {"notas_estimadas": float(np.mean(tot)), "ic": [float(np.percentile(tot, 2.5)), float(np.percentile(tot, 97.5))],
                      "marco_pares": int(tablas["B_resto"].N.sum()) if len(filas) else 0}

    # 4. tanda C: Se, Sp, VPP, VPN ponderados. Estimación puntual con las proporciones observadas; intervalo por simulación
    #    de la posterior de Jeffreys de cada estrato. «sin el estrato sin nombre»: excluye C_0_cuerpo (pares cuyo cuerpo no trae
    #    el nombre, que solo leyó el lector de reglas): es la sensibilidad entre pares que nombran a la víctima.
    Cc = K[K.marco == "C"]
    filas, sims, pts = [], {}, {}
    for est, g in Cc.groupby("estrato"):
        N = float(g.N_estrato.iloc[0])
        gl = g[g.y.notna()]
        x, n = int((gl.y == 1).sum()), int(len(gl))
        sims[est] = (N, jeffreys(x, n, rng) if n else np.full(SIM, np.nan))
        pts[est] = (N, x / n if n else np.nan)
        ci = est.startswith("C_1")
        ac = (gl.y == (1 if ci else 0)).mean() if n else np.nan
        lo_hi = ic_jeffreys(x, n)
        filas.append({"estrato": est, "codigo_instrumento": 1 if ci else 0, "N": int(N), "leidos": n, "si_persona": x,
                      "p_si": x / n if n else np.nan, "ic_inf": lo_hi[1], "ic_sup": lo_hi[2], "acuerdo": ac,
                      "no_se_sabe": int((g.resp == "nose").sum())})
    tablas["C_estratos"] = pd.DataFrame(filas)

    def cuentas(d, excluir=()):
        TP = FP = FN = TN = 0
        for est, (N, p) in d.items():
            if est in excluir:
                continue
            if est.startswith("C_1"):
                TP = TP + N * p; FP = FP + N * (1 - p)
            else:
                FN = FN + N * p; TN = TN + N * (1 - p)
        return TP, FP, FN, TN

    def medidas(excluir=()):
        with np.errstate(invalid="ignore", divide="ignore"):
            r = {}
            for nom, fn in (("sensibilidad", lambda TP, FP, FN, TN: TP / (TP + FN)), ("especificidad", lambda TP, FP, FN, TN: TN / (TN + FP)),
                            ("vpp", lambda TP, FP, FN, TN: TP / (TP + FP)), ("vpn", lambda TP, FP, FN, TN: TN / (TN + FN))):
                v = fn(*cuentas(sims, excluir)); v = v[~np.isnan(v)] if hasattr(v, "__len__") else v
                pt = fn(*cuentas(pts, excluir))
                r[nom] = {"estimacion": float(pt), "ic": [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]} if hasattr(v, "__len__") and len(v) else None
            return r
    out["C"] = medidas() if len(Cc) else {"sensibilidad": None, "especificidad": None, "vpp": None, "vpn": None}
    out["C_nombrados"] = medidas(excluir=("C_0_cuerpo",)) if len(Cc) else None
    TP, FP, FN, TN = cuentas(sims) if len(Cc) else (np.zeros(SIM),) * 4
    # acuerdo por medio (sin ponderar), sobre todo lo leído
    Kl = K[K.y.notna()].drop_duplicates("id_caso")
    am = Kl.groupby("medio").apply(lambda g: pd.Series({"leidos": len(g), "acuerdo": float((g.y == g.ci).mean()),
                                                        "kappa_bin": kappa(g.y.astype(int), g.ci, [0, 1])[1]}), include_groups=False)
    tablas["acuerdo_medio"] = am.reset_index()
    ae = K[K.y.notna()].groupby(["marco", "estrato"]).apply(lambda g: pd.Series({"leidos": len(g), "acuerdo": float((g.y == g.ci).mean())}), include_groups=False)
    tablas["acuerdo_estrato"] = ae.reset_index()

    # 6. cifra central
    sin0 = int(inf["marcos"]["sin_nota"])
    cen = sin0 - len(salen) + len(entran)
    out["cifra"] = {"base": sin0, "salen_por_B": len(salen), "entran_por_A": len(entran), "corregida": cen,
                    "rango_lectura": [cen - len(indet_B), cen + len(indet_A)],
                    "indeterminadas_A": len(indet_A), "indeterminadas_B": len(indet_B),
                    "A_sin_leer": int((VA.estado == "sin_leer").sum()), "B64_sin_leer": int((VB.estado == "sin_leer").sum())}
    # extrapolación con C: pares leídos no revisados de las 64 (ceros comunes) y víctimas con 2 o más medios
    if base and out["C"].get("vpn"):
        try:
            import f10_comun as F
            Cn, Pn = F.nucleo()
            uno = Cn[Cn.codigo_celda == "1"]
            sin = set(Cn.id_victima) - set(uno.id_victima)
            revisados = set(zip(K.id_nota, K.id_victima))
            L = Pn[(Pn.leida == "1") & Pn.id_victima.isin(sin) & (Pn.codigo_final != "1")]
            L = L[[(a, b) not in revisados for a, b in zip(L.id_nota, L.id_victima)]]
            siguen = sorted(sin - set(salen))
            nv = L.groupby("id_victima").size().reindex(siguen, fill_value=0).to_numpy()
            # tasa de omisión por par común: estratos C_0 (sí de la persona entre los ceros del instrumento), ponderada
            q = FN / np.maximum(FN + TN, 1)
            _, _, fn0, tn0 = cuentas(pts)
            q0 = fn0 / max(fn0 + tn0, 1)
            esp = np.array([np.sum(1 - (1 - qq) ** nv) for qq in q[:2000]])
            out["cifra"]["extrapolacion_64"] = {"pares_no_revisados": int(nv.sum()), "omision_por_par": float(q0),
                                                "omision_por_par_ic": [float(np.percentile(q, 2.5)), float(np.percentile(q, 97.5))],
                                                "victimas_que_saldrian": float(np.sum(1 - (1 - q0) ** nv)),
                                                "ic": [float(np.percentile(esp, 2.5)), float(np.percentile(esp, 97.5))]}
            pos = Pn[(Pn.codigo_final == "1") & (Pn.fuera_ventana != "1") & ~Pn.id_victima.isin(sin)]
            n1 = uno.groupby("id_victima").size()
            multi = set(n1[n1 >= 2].index)
            kpos = pos[pos.id_victima.isin(multi)].groupby("id_victima").size().to_numpy()
            fp = FP / np.maximum(TP + FP, 1)
            tp0, fp0, _, _ = cuentas(pts)
            f0 = fp0 / max(tp0 + fp0, 1)
            esp2 = np.array([np.sum(ff ** kpos) for ff in fp[:2000]])
            out["cifra"]["extrapolacion_varios_medios"] = {"victimas": int(len(kpos)), "victimas_que_entrarian": float(np.sum(f0 ** kpos)),
                                                           "ic": [float(np.percentile(esp2, 2.5)), float(np.percentile(esp2, 97.5))],
                                                           "supuesto": "errores independientes entre pares de una misma víctima"}
        except Exception as e:
            out["cifra"]["extrapolacion_error"] = str(e)

    # 7. tanda D
    Dd = R[(R.tipo == "busqueda") & (R.lector == principal)]
    if len(Dd):
        vd = []
        for v, g in Dd.groupby("id_caso"):
            r = set(g.respuesta) - {"sin_archivo"}
            e = "hallada" if "encontre" in r else ("incompleta" if "" in r else ("no_hallada" if r <= {"no_encontre"} else "parcial"))
            vd.append(e)
        vd = pd.Series(vd)
        hechas = vd.isin(["hallada", "no_hallada", "parcial"])
        x, n = int((vd == "hallada").sum()), int(hechas.sum())
        out["D"] = {"victimas": int(len(vd)), "hechas": n, "con_nota_hallada": x}
        if n:
            p, l, h = ic_jeffreys(x, n)
            out["D"].update({"proporcion": p, "ic": [l, h], "llevado_a_64": [sin0 * p, sin0 * l, sin0 * h]})
    return out, tablas


# ------------------------------------------------------------------ párrafos
def parrafos(o, sintetico):
    L = []
    if sintetico:
        L.append("> SINTÉTICO: cifras de una prueba con respuestas inventadas. No usar.\n")
    c, A, B, C = o["cifra"], o["A"], o["B64"], o["C"]
    falta = o["casos"] - o["respondidos"]
    if falta:
        L.append(f"> PARCIAL: faltan {falta} de {o['casos']} casos por responder; las cifras de abajo cambiarán.\n")
    L.append("## Validación por lectura humana\n")
    L.append(f"Una persona del equipo leyó a ciegas {o['respondidos']} pares de nota y víctima, sin ver el código del instrumento, "
             f"con una sola pregunta: si la nota informa el asesinato de esa persona. La lectura tuvo tres partes: la única nota de las "
             f"{A['victimas']} víctimas cuya cobertura descansa en un solo medio o en pares frágiles; lo que el instrumento descartó para las "
             f"{c['base']} víctimas sin nota localizada y una muestra de lo descartado para las demás; y una muestra aleatoria estratificada "
             f"de los pares leídos, con la que se estiman la sensibilidad y la especificidad del instrumento.")
    if C.get("sensibilidad"):
        s, e, v = C["sensibilidad"], C["especificidad"], C["vpp"]
        Cn = o.get("C_nombrados") or {}
        L.append(f"Ponderado por el diseño, el valor predictivo positivo del instrumento fue de {pct(v['estimacion'])} (intervalo de "
                 f"95 %: {pct(v['ic'][0])} a {pct(v['ic'][1])}) y la especificidad de {pct(e['estimacion'], 2)} ({pct(e['ic'][0], 2)} a "
                 f"{pct(e['ic'][1], 2)}). La sensibilidad por par fue de {pct(s['estimacion'])}, con un intervalo amplio "
                 f"({pct(s['ic'][0])} a {pct(s['ic'][1])}), porque la mayor parte de los pares leídos no trae el nombre de la víctima en el "
                 f"cuerpo y una omisión rara en ese grupo pesa mucho." + (
                 f" Entre los pares que sí la nombran, la sensibilidad fue de {pct(Cn['sensibilidad']['estimacion'])} "
                 f"({pct(Cn['sensibilidad']['ic'][0])} a {pct(Cn['sensibilidad']['ic'][1])})." if Cn.get("sensibilidad") else ""))
    L.append(f"Entre las víctimas con nota en un solo medio, {A.get('pierde_la_nota', 0)} quedaron sin nota tras la lectura humana "
             f"y {A.get('indeterminada', 0)} no se pudieron decidir con el texto disponible. Entre las {c['base']} víctimas sin nota "
             f"localizada (bajo el protocolo), la lectura halló una nota en lo descartado para {B.get('nota_hallada', 0)}.")
    L.append(f"Con esa corrección, la cifra pasa de {c['base']} a {c['corregida']} víctimas de la lista sin nota localizada, con un "
             f"rango de {c['rango_lectura'][0]} a {c['rango_lectura'][1]} según cómo se cuenten los casos que no se pudieron decidir.")
    ex = c.get("extrapolacion_64")
    if ex:
        if ex["omision_por_par"] > 0:
            L.append(f"Si la tasa de omisión por par medida en la muestra aleatoria ({pct(ex['omision_por_par'], 2)}) se aplica a los "
                     f"{coma(ex['pares_no_revisados'], 0)} pares de esas víctimas que no se releyeron, cabría esperar que unas "
                     f"{coma(ex['victimas_que_saldrian'])} más tengan una nota que el instrumento descartó (intervalo de 95 %: "
                     f"{coma(ex['ic'][0])} a {coma(ex['ic'][1])}). El cálculo supone errores independientes entre pares y no cubre las "
                     f"notas que nunca fueron candidatas.")
        else:
            L.append(f"La muestra aleatoria no halló ninguna nota entre los ceros comunes del instrumento. Con ese tamaño, la omisión por "
                     f"par podría llegar a {pct(ex['omision_por_par_ic'][1], 2)}, un margen demasiado ancho para llevarlo a los "
                     f"{coma(ex['pares_no_revisados'], 0)} pares de las víctimas sin nota que no se releyeron; por eso esas víctimas se "
                     f"contrastan con la búsqueda a mano.")
    cs = o["consistencia"]
    if cs["pares"]:
        L.append(f"La consistencia del lector consigo mismo, medida en {cs['pares']} pares repetidos sin aviso, fue de "
                 f"{pct(cs['acuerdo_bin'])} de acuerdo (kappa de {coma(cs['kappa_bin'], 2)}).")
    for e in o["entre_personas"]:
        L.append(f"Una segunda persona leyó {e['pares']} de los mismos pares: acuerdo de {pct(e['acuerdo_bin'])} y kappa de "
                 f"{coma(e['kappa_bin'], 2)} entre personas.")
    if not o["entre_personas"]:
        L.append("La lectura es de una sola persona: no hay medida de acuerdo entre personas.")
    if o.get("D", {}).get("hechas"):
        d = o["D"]
        L.append(f"Además, se buscó a mano en las páginas de los once medios una muestra aleatoria de {d['hechas']} de las {c['base']} "
                 f"víctimas sin nota localizada; se halló nota para {d['con_nota_hallada']}, lo que llevado a las {c['base']} da unas "
                 f"{coma(d['llevado_a_64'][0])} ({coma(d['llevado_a_64'][1])} a {coma(d['llevado_a_64'][2])}).")
    return "\n\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", nargs="*")
    ap.add_argument("--principal", default="lector_1")
    ap.add_argument("--clave", default=str(AQUI / "clave_casos_LOCAL.csv"))
    ap.add_argument("--informe", default=str(AQUI / "g01_informe.json"))
    ap.add_argument("--salida", default=str(AQUI / "resultados_validacion"))
    ap.add_argument("--sin-base", action="store_true", help="no extrapola con la base (pruebas rápidas)")
    ap.add_argument("--semilla", type=int, default=20261211)
    a = ap.parse_args()
    clave, inf, lote, R = cargar(a)
    rng = np.random.default_rng(a.semilla)
    o, T = calcular(clave, inf, R, a.principal, rng, base=not a.sin_base)
    sint = (lote.startswith("ENS") or R.archivo.str.contains("SINTETICO|PRUEBA", case=False).any()
            or R.lector.str.contains("SINTETICO|PRUEBA", case=False).any())
    o["lote"], o["sintetico"] = lote, bool(sint)
    sal = pathlib.Path(a.salida); sal.mkdir(parents=True, exist_ok=True)
    (sal / "validacion.json").write_text(json.dumps(o, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    for k, t in T.items():
        t.to_csv(sal / f"{k}.csv", index=False, encoding="utf-8")
    # tabla para el artículo: celdas de 1 a 4 como <5
    am = T["acuerdo_medio"].copy()
    am["leidos"] = am.leidos.astype(int).map(menor5)
    am.to_csv(sal / "acuerdo_medio_para_articulo.csv", index=False, encoding="utf-8")
    (sal / "parrafos_validacion.md").write_text(parrafos(o, sint), encoding="utf-8")
    print(json.dumps({k: o[k] for k in ("lote", "sintetico", "respondidos", "consistencia", "entre_personas", "A", "B64", "B_resto", "C", "cifra") if k in o},
                     ensure_ascii=False, indent=1, default=float))


if __name__ == "__main__":
    main()
