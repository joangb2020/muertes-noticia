# f4_celdas.py: estado de cada celda masacre por medio a partir de la lectura (módulo; sin red ni escritura).
# Estados, paralelos a los de la base (INSUMOS 9.2):
#   con nota        alguna candidata leída es 1                                                    -> 1
#   cero leído      todas las candidatas de las reglas P1, P2 y D leídas y en 0 o M; las S leídas o sin leer
#                   (las S no tienen lugar en el titular: son el «corte» de esta lectura, como las ampliadas 4 y 5 en la base)
#   cero sin cand.  ventana observada y ninguna candidata (salvo P2 saturadas, que dan «cero por corte»)
#   cero por corte  solo quedan sin leer candidatas S o P2 saturadas
#   sin archivo     la ventana no está cubierta por el archivo del medio y no hay un 1               -> NA
#   sin decidir     queda una X o una candidata P1, P2 o D pendiente (sin cuerpo o con fecha por confirmar) -> NA
import pandas as pd


def estados(cob, lect, cand):
    """cob: id_masacre, medio, obs. lect: pares leídos (codigo). cand: todas las candidatas (con saturada)."""
    sat = set(map(tuple, cand[cand.saturada == 1][["id_masacre", "medio"]].values))
    g = {k: v for k, v in lect.groupby(["id_masacre", "medio"])}
    out = []
    for r in cob.itertuples():
        k = (r.id_masacre, r.medio)
        x = g.get(k)
        n1 = 0 if x is None else int((x.codigo == "1").sum())
        if n1:
            e = "con nota"
        elif not r.obs:
            e = "sin archivo"
        elif x is None:
            e = "cero por corte" if k in sat else "cero sin candidatas"
        else:
            ns = x[x.regla != "S"]
            if (ns.codigo.isin(["X", "pendiente"])).any():
                e = "sin decidir"
            elif (x[x.regla == "S"].codigo.isin(["X", "pendiente"])).any() or k in sat:
                e = "cero por corte"
            else:
                e = "cero leído"
        out.append({"id_masacre": r.id_masacre, "anio": r.anio, "medio": r.medio, "obs": r.obs, "estado": e,
                    "y": 1 if e == "con nota" else (None if e in ("sin archivo", "sin decidir") else 0),
                    "n_candidatas": 0 if x is None else len(x), "n_unos": n1})
    return pd.DataFrame(out)
