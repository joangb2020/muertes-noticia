# verdad.py: una sola función de verdad por celda víctima por medio, igual para todos los años (corrección 2 del informe del
# instrumento; INS-01, INS-02, INS-05, AUS-01, PRU-09, PRU-10). No decide nada sin lectura: una celda solo tiene z cuando se leyó.
#
# CONTRATO DE ENTRADA (lo llena el frente de codificación; una fila por par nota y víctima):
#   candidatas: id_caso, medio, url_canonica, tipo ("instrumento" o "extra"), [regla, cierta, prioridad]
#               Todas las URL candidatas de la celda en la ventana [t-3, t+21]: coincidencias del instrumento (N, P, R, ciertas o no)
#               y candidatas extra (violencia + municipio sin rol, apellido raro, fecha por confirmar). La cobertura previa
#               [t-30, t-4] NO entra aquí: es otra variable.
#   codigos:    id_caso, url_canonica, codigo, fuente, [version]
#               codigo: "1" nota sustantiva de la víctima; "M" mención; "0" otra cosa; "X" identidad dudosa (va a adjudicación
#               humana); "F" fuera de ventana por la fecha de la propia nota. fuente: "humano", "adjudicado", "B", "A"... Con varias
#               filas por par, gana la de mayor prioridad en `prioridad_fuentes`.
#   celdas:     id_caso, medio, obs_estricta (ventana cubierta), estado_instrumento.
# CONTRATO DE SALIDA (una fila por celda): estado_verdad, z (1, 0 o vacío), n_candidatas, n_leidas, n_pendientes, n_x, fuente_z.
#
# ESTADOS (en este orden de precedencia):
#   leida_con_nota         alguna candidata leída es "1" (z = 1). Vale también en ventana no observada: la nota existe.
#   no_observada           la ventana no está cubierta por el archivo del medio: una ausencia no informa (z vacío).
#   sin_candidatas         ninguna candidata: falla de la búsqueda, no un 0 (z vacío; INS-02, AUS-01).
#   leida_sin_nota         TODAS las candidatas se leyeron y ninguna es 1 (todas 0, M o F) (z = 0).
#   ambigua                el instrumento solo dio coincidencias inciertas y quedan candidatas sin leer o con X (z vacío).
#   candidatas_pendientes  quedan candidatas sin leer o con X (z vacío).
import math
import numpy as np, pandas as pd

ESTADOS = ("leida_con_nota", "no_observada", "sin_candidatas", "leida_sin_nota", "ambigua", "candidatas_pendientes")
NEGATIVOS = {"0", "M", "F"}
VALIDOS = {"1", "0", "M", "X", "F"}
PRIORIDAD_FUENTES = ("humano", "adjudicado", "doble", "B", "A")


def _codigo(c):
    if c is None or (isinstance(c, float) and math.isnan(c)): return None
    s = str(c).strip().upper()
    if s in ("1.0", "0.0"): s = s[0]
    return s if s in VALIDOS else None


def verdad_celda(codigos, observada=True, ambigua=False):
    """codigos: un código por candidata DISTINTA de la celda (None o vacío si no se leyó). Devuelve (estado, z)."""
    cs = [_codigo(c) for c in codigos]
    if "1" in cs: return "leida_con_nota", 1
    if not observada: return "no_observada", np.nan
    if len(cs) == 0: return "sin_candidatas", np.nan
    if all(c in NEGATIVOS for c in cs): return "leida_sin_nota", 0
    return ("ambigua" if ambigua else "candidatas_pendientes"), np.nan


def z_de(codigos):
    return verdad_celda(codigos)[1]


def z_interfaz(codigos, urls=None, n_cand=None, leidas=None):
    """Arma la lista por candidata distinta para la interfaz de la batería: las URL repetidas cuentan una vez y las candidatas que
    faltan hasta n_cand cuentan como no leídas; con `leidas`, un código de una URL no leída no cuenta."""
    cs = list(codigos)
    if leidas is not None:
        cs = [c if str(l) == "1" else None for c, l in zip(cs, leidas)]
    if urls is not None:
        por_url = {}
        for u, c in zip(urls, cs):
            c = _codigo(c)
            if u not in por_url or (por_url[u] is None and c is not None) or c == "1": por_url[u] = c
        cs = list(por_url.values())
    if n_cand is not None and n_cand > len(cs):
        cs = cs + [None] * (n_cand - len(cs))
    if not cs: return np.nan
    return z_de(cs)


def elegir_codigo(g, prioridad_fuentes=PRIORIDAD_FUENTES):
    """De varias lecturas de un mismo par, la de la fuente de mayor prioridad (un código no válido no cuenta)."""
    g = g[g.codigo.map(_codigo).notna()]
    if len(g) == 0: return None, ""
    rk = {f: k for k, f in enumerate(prioridad_fuentes)}
    g = g.assign(_r=g.fuente.map(lambda f: rk.get(f, len(rk)))).sort_values("_r")
    return _codigo(g.codigo.iloc[0]), g.fuente.iloc[0]


def verdad_celdas(celdas, candidatas, codigos, prioridad_fuentes=PRIORIDAD_FUENTES, fuentes_validas=None, tipos_requeridos=None,
                  prioridad_max_ampliada=None):
    """Aplica verdad_celda a todas las celdas. fuentes_validas: si se da, solo esas fuentes cuentan como lectura.
    Búsqueda ampliada (VAL-02): las candidatas de tipo "ampliada" son candidatas como las demás, así que una celda con alguna sin leer
    no es "leída sin nota" (un "positivo descartado" deja de ser 0 mientras quede una ampliada sin leer); y en ellas un "1" solo vale
    si la fila de códigos trae nombre_en_cuerpo = 1 (nunca 1 sin nombre): si no, pasa a X. tipos_requeridos: tipos de candidata que
    cuentan para la celda (por defecto, todos). prioridad_max_ampliada: si se da, solo las ampliadas hasta esa prioridad cuentan (la
    decisión de hasta dónde leer se declara; por defecto se exigen todas)."""
    cod = codigos.copy()
    if fuentes_validas is not None: cod = cod[cod.fuente.isin(fuentes_validas)]
    cand = candidatas.copy()
    if tipos_requeridos is not None and "tipo" in cand: cand = cand[cand.tipo.isin(tipos_requeridos)]
    if prioridad_max_ampliada is not None and "prioridad_ampliada" in cand:   # lectura declarada solo hasta esa prioridad de la ampliada
        cand = cand[(cand.tipo != "ampliada") | (cand.prioridad_ampliada <= prioridad_max_ampliada)]
    if "tipo" in cand:
        amp = set(map(tuple, cand[cand.tipo == "ampliada"][["id_caso", "url_canonica"]].values))
        if amp:
            con = cod["nombre_en_cuerpo"] if "nombre_en_cuerpo" in cod else pd.Series(0, index=cod.index)
            sin_nombre = [(i, u) in amp and _codigo(c) == "1" and str(n) not in ("1", "1.0", "True")
                          for i, u, c, n in zip(cod.id_caso, cod.url_canonica, cod.codigo, con)]
            cod.loc[sin_nombre, "codigo"] = "X"
    par = {}
    for (i, u), g in cod.groupby(["id_caso", "url_canonica"]):
        par[(i, u)] = elegir_codigo(g, prioridad_fuentes)
    cand = cand.drop_duplicates(["id_caso", "medio", "url_canonica"])
    por_celda = {k: list(g.url_canonica) for k, g in cand.groupby(["id_caso", "medio"])}
    filas = []
    for r in celdas.itertuples():
        us = por_celda.get((r.id_caso, r.medio), [])
        lect = [par.get((r.id_caso, u), (None, "")) for u in us]
        cs = [c for c, _ in lect]
        est, z = verdad_celda(cs, bool(r.obs_estricta), r.estado_instrumento == "lectura ambigua")
        fz = ""
        if z == 1: fz = "+".join(sorted({f for c, f in lect if c == "1"}))
        elif z == 0: fz = "+".join(sorted({f for _, f in lect}))
        filas.append({"id_caso": r.id_caso, "medio": r.medio, "estado_verdad": est, "z": z, "n_candidatas": len(us),
                      "n_leidas": sum(c is not None for c in cs), "n_pendientes": sum(c is None for c in cs),
                      "n_x": sum(c == "X" for c in cs), "fuente_z": fz})
    return pd.DataFrame(filas)


# ----------------------------------------------------------------------------------------------- reglas de la v9 (solo regresión)
def zc_a05(g, col="codigo_final", tot=None):  # copia v9: EXT a05_codificar_2024.py líneas 59 a 63
            c = g[col].tolist()
            if "1" in c: return 1
            if all(x in ("0", "M", "F") for x in c) and g.url.nunique() >= tot.loc[g.name]: return 0
            return np.nan


def zc_07(g):  # copia v9: V9 07_unir_codigos.py líneas 31 a 35
        c = g.codigo_final[g.leida == "1"].tolist()
        if "1" in c: return 1
        if c and all(x in ("0", "M", "F") for x in c): return 0
        return np.nan


def zr_06(c):  # copia v9: V9 06_rasgos_texto.py líneas 89 a 93
    c = list(c)
    if "1" in c: return 1
    if c and all(x in ("0", "M") for x in c): return 0
    return np.nan


def verdad_v9_2024(codigos, urls, n_cand, col="codigo_final"):
    g = pd.DataFrame({col: list(codigos), "url": list(urls)}); g.name = "celda"
    return zc_a05(g, col, tot=pd.Series({"celda": n_cand}))


def verdad_v9_relectura_2025(codigos, leidas):
    return zc_07(pd.DataFrame({"codigo_final": list(codigos), "leida": list(leidas)}))


def verdad_v9_reglas_2025(codigos, n_cand):
    z = zr_06(codigos)
    if z == 0 and len(codigos) < n_cand: z = np.nan
    return z


# ----------------------------------------------------------------------------------------------- tasa de notas fuera del corte
def tasa_omitida(m, A=None):
    """Tasa de notas fuera del corte de lectura (prioridades 4 y 5 de la búsqueda ampliada).
    Diseño de URL (el vigente; m con columna z): una fila por URL de la muestra con estrato, N_h, n_h y z = número de pares de esa URL
    que resultan nota de la víctima (con su nombre en el cuerpo) en celdas sin nota confirmada al leer hasta el corte; las URL del corte
    van con N_h = n_h = 1. T = sum_h (N_h/n_h) sum z es el estimador de Horvitz-Thompson, insesgado, del total de pares nota omitidos;
    V(T) = sum_h N_h^2 (1 - n_h/N_h) s2_h(z) / n_h. A = número de celdas sin nota hasta el corte, conocido por el censo del corte:
    R = T / A (notas omitidas por celda sin nota) es insesgado para ese cociente y es cota superior de la proporción de celdas con
    alguna nota omitida (son iguales si ninguna celda tiene dos notas omitidas).
    Diseño de celdas (m con columnas a y b; el anterior, se conserva): estimador de razón estratificado R = sum w b / sum w a."""
    m = m.copy(); m["w"] = m.N_h / m.n_h
    if "z" in m:
        T = float((m.w * m.z).sum()); v = 0.0
        for _, g in m.groupby("estrato"):
            N, n = float(g.N_h.iloc[0]), len(g)
            if n > 1 and N > n: v += N ** 2 * (1 - n / N) * g.z.var(ddof=1) / n
        eeT = float(np.sqrt(v))
        out = {"T": T, "ee_T": eeT, "ic95_T": (max(0.0, T - 1.96 * eeT), T + 1.96 * eeT)}
        if A: out.update({"R": T / A, "ee": eeT / A, "ic95": (max(0.0, (T - 1.96 * eeT) / A), (T + 1.96 * eeT) / A), "A": A})
        return out
    A_ = float((m.w * m.a).sum()); B_ = float((m.w * m.b).sum())
    if A_ == 0: return {"R": np.nan, "ee": np.nan, "ic95": (np.nan, np.nan), "A": A_, "B": B_}
    R = B_ / A_
    m["e"] = m.b - R * m.a
    v = 0.0
    for _, g in m.groupby("estrato"):
        N, n = float(g.N_h.iloc[0]), len(g)
        if n > 1: v += N ** 2 * (1 - n / N) * g.e.var(ddof=1) / n
    ee = float(np.sqrt(v) / A_)
    return {"R": R, "ee": ee, "ic95": (max(0.0, R - 1.96 * ee), R + 1.96 * ee), "A": A_, "B": B_}
