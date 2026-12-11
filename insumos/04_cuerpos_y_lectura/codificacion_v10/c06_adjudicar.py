# c06_adjudicar.py: adjudicacion ciega de los desacuerdos entre el codificador A y el B.
#   preparar <pares.csv> <tanda> [--por-lote 30]: toma los pares con codigo_A distinto de codigo_B, sortea (semilla fija) cual
#       codigo se rotula P y cual Q, y escribe lotes legibles con el texto limpio numerado, la ficha de la victima, las otras
#       victimas cercanas y los dos codigos P y Q, sin decir de que codificador viene cada uno ni dar sus campos o motivos.
#       Lotes en codificacion_v10\adjudicacion_LOCAL\<tanda>\lote_<k>.md (traen texto de notas y nombres: no se redistribuyen).
#       La clave (que rotulo es A y cual B) va aparte, en codificacion_v10\adjudicacion_clave\<tanda>.csv.
#   unir <tanda>: lee respuestas_lote_<k>.csv (par, codigo_final, eleccion, parrafo, motivo), las cruza con la clave y escribe
#       codificacion_v10\adjudicacion_clave\<tanda>_adjudicado.csv (id_nota, id_victima, codigo_adjudicado, gana, parrafo).
# El adjudicador es automatico (un modelo de lenguaje con prompts\adjudicador_v1.md) y se declara asi.
import sys, re, json
sys.path.insert(0, __import__("pathlib").Path(__file__).resolve().parent.as_posix())
import numpy as np, pandas as pd
from cv_comun import COD, SEMILLA, cargar_victimas, norm
import b_modelo as B
import c04_codificador_B as c04

DIR = COD / "adjudicacion_LOCAL"; CLAVE = COD / "adjudicacion_clave"
DIR.mkdir(exist_ok=True); CLAVE.mkdir(exist_ok=True)


def preparar(f, tanda, por_lote=30):
    P = pd.read_csv(f, dtype=str).fillna("")
    D = P[(P.codigo_A != "") & (P.codigo_B != "") & (P.codigo_A != P.codigo_B)].drop_duplicates(["id_nota", "id_victima"]).copy()
    rng = np.random.default_rng(SEMILLA)
    D = D.sample(frac=1, random_state=SEMILLA).reset_index(drop=True)       # orden barajado
    D["par"] = [f"{tanda}_{k:04d}" for k in range(len(D))]
    D["P_es"] = np.where(rng.random(len(D)) < 0.5, "A", "B")
    D["codigo_P"] = np.where(D.P_es == "A", D.codigo_A, D.codigo_B)
    D["codigo_Q"] = np.where(D.P_es == "A", D.codigo_B, D.codigo_A)
    D[["par", "id_nota", "id_victima", "P_es", "codigo_A", "codigo_B"]].to_csv(CLAVE / f"{tanda}.csv", index=False)
    V = cargar_victimas()
    (DIR / tanda).mkdir(exist_ok=True)
    nl = 0
    for k0 in range(0, len(D), por_lote):
        g = D.iloc[k0:k0 + por_lote]; nl += 1
        lin = [f"# Lote {nl} de la tanda {tanda}: {len(g)} pares para adjudicar", "",
               "Instrucción: `02_datos\\scripts\\codificacion_v10\\prompts\\adjudicador_v1.md`. Libro de códigos: `03_documentacion\\libro_de_codigos_v10.md`.",
               f"Respuestas: `respuestas_lote_{nl}.csv` en esta carpeta, columnas `par,codigo_final,eleccion,parrafo,motivo`.", ""]
        for r in g.itertuples():
            nota = c04.texto_nota(r.id_nota); vic = V.loc[r.id_victima]
            nota = dict(nota, medio_nombre=c04.NOMBRE_MEDIO.get(nota.get("medio", ""), nota.get("medio", "")))
            claves = [t for t in norm(vic["nombre"]).split() if len(t) > 3] + [norm(vic["municipio"])] + c04.VERBOS
            msg, _ = B.mensaje_usuario(nota, vic, c04.otras_victimas(V, vic), claves, "usuario_v2")
            msg = msg.split("Codifica la relación entre esta nota")[0]
            lin += [f"## Par {r.par}", "", "```", msg.strip(), "```", "", f"**Código P: {r.codigo_P}** · **Código Q: {r.codigo_Q}**", "", "---", ""]
        (DIR / tanda / f"lote_{nl}.md").write_text("\n".join(lin), encoding="utf-8")
    print("desacuerdos", len(D), "lotes", nl, "carpeta", DIR / tanda)
    print(pd.crosstab(D.codigo_A, D.codigo_B))
    return D


def unir(tanda):
    K = pd.read_csv(CLAVE / f"{tanda}.csv", dtype=str)
    R = []
    for f in sorted((DIR / tanda).glob("respuestas_lote_*.csv")):
        x = pd.read_csv(f, dtype=str, engine="python", on_bad_lines="warn")
        x.columns = [c.strip().lower() for c in x.columns]
        R.append(x)
    R = pd.concat(R).drop_duplicates("par", keep="last")
    R["codigo_final"] = R.codigo_final.astype(str).str.strip().str.upper().str.replace(".0", "", regex=False)
    M = K.merge(R, on="par", how="left")
    M["eleccion"] = M.eleccion.fillna("").str.strip().str.upper()
    M["gana"] = np.select([M.codigo_final == M.codigo_A, M.codigo_final == M.codigo_B], ["A", "B"], default="otro")
    M.loc[M.codigo_final.isna() | (M.codigo_final == "NAN"), "gana"] = "sin_respuesta"
    # coherencia: la letra elegida debe corresponder al codigo final
    M["coherente"] = [(e == "OTRO") or (e == "P" and g == pe) or (e == "Q" and g != pe and g in ("A", "B"))
                      for e, g, pe in zip(M.eleccion, M.gana, M.P_es)]
    M.rename(columns={"codigo_final": "codigo_adjudicado"})[["par", "id_nota", "id_victima", "codigo_A", "codigo_B", "codigo_adjudicado", "gana",
                                                            "eleccion", "coherente", "parrafo", "motivo"]].to_csv(CLAVE / f"{tanda}_adjudicado.csv", index=False)
    print("pares", len(M), M.gana.value_counts().to_dict(), "incoherentes", int((~M.coherente).sum()))
    return M


if __name__ == "__main__":
    if sys.argv[1] == "preparar":
        pl = int(sys.argv[sys.argv.index("--por-lote") + 1]) if "--por-lote" in sys.argv else 30
        preparar(sys.argv[2], sys.argv[3], pl)
    else:
        unir(sys.argv[2])
