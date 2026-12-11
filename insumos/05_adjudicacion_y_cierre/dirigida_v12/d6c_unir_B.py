# d6c_unir_B.py: lleva los códigos B de la lectura dirigida a los archivos que lee c07b_pares.py, sin cambiar ningún código del cierre.
#   bloques B y D (2024 y 2025): las ampliadas se AGREGAN al final de pares_B_ampl_<anio>.csv; los pares del instrumento y extra,
#       al final de pares_B_<anio>.csv. Ninguno de esos pares tenía fila (no se habían leído): se comprueba.
#   La Opinión (regional, cinco años): sus filas de pares_B_<anio>_regional.csv se REEMPLAZAN por las nuevas (las del cierre eran
#       códigos sobre un texto vacío). Las demás filas no cambian.
# Siempre parte de los archivos del respaldo (se puede volver a correr sin duplicar). Comprueba versión, huella y modelo de cada fila.
# Salida de conteos: intermedios\dirigida_v12\B_union.json. Uso: python -I d6c_unir_B.py
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import dv_comun as dv

R = dv.RESPALDO / "codificacion_v10"
sal = {}


def nuevas(nombre):
    f = dv.DIRIGIDA / f"pares_B_{nombre}.csv"
    if not f.exists():
        return pd.DataFrame()
    x = pd.read_csv(f, dtype=str, keep_default_na=False)
    assert ((x.B_version == "b_v3") & (x.B_huella == "297fab8f1f") & (x.B_digest == "500a1f067a9f") | (x.codigo_B == "")).all(), f"versión de B en {nombre}"
    return x


for anio in dv.ANIOS:
    x = nuevas(anio)
    L = pd.read_csv(dv.DIRIGIDA / f"lista_B_{anio}.csv", dtype=str)
    d = {"pares_en_la_lista": len(L), "con_fila_de_B": len(x), "sin_codigo_o_con_problemas": int(((x.codigo_B == "") | (x.B_problemas != "")).sum()) if len(x) else 0,
         "codigo_B": x.codigo_B.value_counts().to_dict() if len(x) else {}}
    if len(x):
        x = x.merge(L[["id_nota", "id_victima", "tipo"]], on=["id_nota", "id_victima"], how="left")
        for tipo_amp, arch in ((True, f"pares_B_ampl_{anio}.csv"), (False, f"pares_B_{anio}.csv")):
            g = x[(x.tipo == "ampliada") == tipo_amp].drop(columns="tipo")
            A0 = pd.read_csv(R / arch, dtype=str, keep_default_na=False)
            previos = [pd.read_csv(R / f, dtype=str, keep_default_na=False)[["id_nota", "id_victima"]] for f in
                       (f"pares_B_ampl_{anio}.csv", f"pares_B_resto_{anio}.csv", f"pares_B_{anio}.csv")]
            ya = set(map(tuple, pd.concat(previos).values))
            assert not any((a, b) in ya for a, b in zip(g.id_nota, g.id_victima)), "un par de la lectura dirigida ya tenía B en el cierre"
            assert set(g.columns) <= set(A0.columns) or set(A0.columns) <= set(g.columns), f"columnas distintas en {arch}"
            pd.concat([A0, g.reindex(columns=A0.columns)], ignore_index=True).to_csv(dv.COD / arch, index=False)
            d[arch] = {"filas_cierre": len(A0), "agregadas": len(g)}
    sal[anio] = d
for anio in ("2022", "2023", "2024", "2025", "2026"):
    x = nuevas(f"laopinion_{anio}")
    arch = f"pares_B_{anio}_regional.csv"
    A0 = pd.read_csv(R / arch, dtype=str, keep_default_na=False)
    d = {"filas_cierre": len(A0), "con_fila_de_B": len(x)}
    if len(x):
        k = set(zip(x.id_nota, x.id_victima))
        m = pd.Series([(a, b) in k for a, b in zip(A0.id_nota, A0.id_victima)], index=A0.index)
        viejo = A0[m].set_index(["id_nota", "id_victima"]).codigo_B
        nuevo = x.set_index(["id_nota", "id_victima"]).codigo_B
        d.update(reemplazadas=int(m.sum()), sin_fila_previa=len(x) - int(m.sum()),
                 sin_codigo_o_con_problemas=int(((x.codigo_B == "") | (x.B_problemas != "")).sum()),
                 codigo_B_cierre_sobre_texto_vacio=viejo.value_counts().to_dict(), codigo_B_nuevo=nuevo.value_counts().to_dict(),
                 cambian_de_codigo=int((viejo.reindex(nuevo.index).fillna("") != nuevo).sum()))
        A1 = pd.concat([A0[~m], x.reindex(columns=A0.columns)], ignore_index=True)
        A1.to_csv(dv.COD / arch, index=False)
    sal[f"laopinion_{anio}"] = d
(dv.DIRIGIDA / "B_union.json").write_text(json.dumps(sal, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(sal, indent=1, ensure_ascii=False))
