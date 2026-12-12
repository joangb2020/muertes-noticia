# m_privacidad.py: reglas de privacidad de lo que sale de datos_LOCAL (módulo; sin red).
#  - ids_publicos(): identificador público al azar por masacre (permutación con semilla fija 20261220, sin año ni orden de
#    fecha). La correspondencia con el id interno queda en datos_LOCAL/correspondencia_ids_LOCAL.csv.
#  - enmascarar(df, cols, filas_con_total, cols_con_total): «<5» en toda casilla de 1 a 4 de las columnas de conteo y
#    supresión secundaria: si en una fila (o columna) cuyo total se publica en otra parte queda una sola casilla enmascarada,
#    se enmascara también la casilla no nula más pequeña de esa fila (o columna), hasta que ninguna se despeje por resta.
#  - par_seguro(n, k): True si ni k ni n - k están entre 1 y 4 (para frases y tablas del tipo «k de n»).
import pathlib
import numpy as np, pandas as pd
AQUI = pathlib.Path("<raiz_de_trabajo>/<carpeta_de_estudios_2>/masacres_parte3/anio2026")
MASCARA = "<5"


def ids_publicos():
    f = AQUI / "datos_LOCAL/correspondencia_ids_LOCAL.csv"
    if f.exists():
        return pd.read_csv(f).set_index("id_masacre").id_publico.to_dict()
    P = pd.read_csv(AQUI / "datos_LOCAL/masacres_LOCAL.csv")
    rng = np.random.default_rng(20261220)
    num = rng.permutation(len(P)) + 1
    m = pd.DataFrame({"id_masacre": P.id_masacre, "id_publico": [f"MS{n:03d}" for n in num]})
    m.to_csv(f, index=False)
    return m.set_index("id_masacre").id_publico.to_dict()


def pequeno(v):
    try:
        x = float(v)
    except (TypeError, ValueError):
        return False
    return 1 <= x <= 4 and float(x).is_integer()


def par_seguro(n, k):
    return not (pequeno(k) or pequeno(n - k))


def enmascarar(df, cols, filas_con_total=True, cols_con_total=True):
    """Devuelve una copia con «<5» en las casillas de 1 a 4 de cols y supresión secundaria por filas y columnas."""
    D = df.copy()
    V = D[cols].apply(pd.to_numeric, errors="coerce")
    M = V.map(pequeno).values.astype(bool)
    vals = V.values.astype(float)
    cambio = True
    while cambio:
        cambio = False
        lineas = []
        if filas_con_total: lineas += [("f", i) for i in range(M.shape[0])]
        if cols_con_total: lineas += [("c", j) for j in range(M.shape[1])]
        for t, i in lineas:
            m = M[i, :] if t == "f" else M[:, i]
            v = vals[i, :] if t == "f" else vals[:, i]
            if m.sum() == 1:
                cand = [(v[k], k) for k in range(len(v)) if not m[k] and v[k] > 0 and np.isfinite(v[k])]
                if not cand:     # si las demás son ceros, también se enmascara un cero (si no, la casilla se despeja)
                    cand = [(v[k], k) for k in range(len(v)) if not m[k] and np.isfinite(v[k])]
                if cand:
                    _, k = min(cand)
                    if t == "f": M[i, k] = True
                    else: M[k, i] = True
                    cambio = True
    D[cols] = D[cols].astype(object)
    for j, c in enumerate(cols):
        D.loc[M[:, j], c] = MASCARA
    return D
