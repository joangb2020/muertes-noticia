# m_celdas.py: estado de cada celda masacre por medio (módulo; sin red ni escritura). Igual que f4_celdas, con dos cambios:
#   - máscara: «actual» (la de la base: un 1 hallado en el archivo de Internet vuelve nota una celda sin archivo) o
#     «simetrica» (la principal de F9: toda celda sin archivo queda sin observar, haya o no un 1 del archivo);
#   - la regla N (nombre) cuenta como regla con lugar (no es corte).
# Estados: con nota (1); cero leído, cero sin candidatas, cero por corte (0); sin archivo, sin decidir (NA).
import pandas as pd


def estados(cob, lect, cand, mascara="simetrica"):
    """cob: id_masacre, anio, medio, obs. lect: pares con columna codigo (final) y regla. cand: candidatas con saturada."""
    sat = set(map(tuple, cand[cand.saturada == 1][["id_masacre", "medio"]].values))
    g = {k: v for k, v in lect.groupby(["id_masacre", "medio"])}
    out = []
    for r in cob.itertuples():
        k = (r.id_masacre, r.medio)
        x = g.get(k)
        n1 = 0 if x is None else int((x.codigo == "1").sum())
        if not r.obs and (mascara == "simetrica" or not n1):
            e = "sin archivo"
        elif n1:
            e = "con nota"
        elif x is None:
            e = "cero por corte" if k in sat else "cero sin candidatas"
        else:
            ns = x[x.regla != "S"]
            if (ns.codigo.isin(["X", "pendiente", ""])).any():
                e = "sin decidir"
            elif (x[x.regla == "S"].codigo.isin(["X", "pendiente", ""])).any() or k in sat:
                e = "cero por corte"
            else:
                e = "cero leído"
        out.append({"id_masacre": r.id_masacre, "anio": r.anio, "medio": r.medio, "obs": r.obs, "estado": e,
                    "y": 1 if e == "con nota" else (None if e in ("sin archivo", "sin decidir") else 0),
                    "n_candidatas": 0 if x is None else len(x), "n_unos": n1})
    return pd.DataFrame(out)
