# f4_unir.py: junta las respuestas de los sublotes del cierre de la v10 con sus claves (1 de diciembre de 2026).
#   1. Valida cada respuestas_<sublote>.csv de adjudicacion_LOCAL\cierre\: una fila por par del sublote, código 1, M, 0 o X,
#      elección P, Q u OTRO. Los problemas quedan en adjudicacion_clave\cierre_validacion.csv.
#   2. Reparte las filas por tanda (adjudicacion_LOCAL\<tanda>\respuestas_lote_cierre_<sublote>.csv) y corre
#      c06_adjudicar.py unir <tanda> en cada tanda con respuestas (escribe adjudicacion_clave\<tanda>_adjudicado.csv).
#   3. Registro: adjudicacion_clave\cierre_registro.csv con par, tanda, lote original, sublote, clase, veredicto, quién adjudicó
#      (adjudicador automático, modelo) y la fecha del archivo de respuestas.
# Uso: python -I f4_unir.py [--modelo claude-opus-5-5]
import sys, pathlib, datetime as dt, io
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "codificacion_v10"))
import pandas as pd
import base_comun as bc
import c06_adjudicar as c06

DIRL = bc.COD / "adjudicacion_LOCAL"; CLAVE = bc.COD / "adjudicacion_clave"; CIERRE = DIRL / "cierre"
modelo = sys.argv[sys.argv.index("--modelo") + 1] if "--modelo" in sys.argv else "claude-opus-5-5"
M = pd.read_csv(CIERRE / "sublotes.csv", dtype=str)
R, val = [], []
for s, g in M.groupby("sublote"):
    f = CIERRE / f"respuestas_{s}.csv"
    if not f.exists():
        continue
    x = pd.read_csv(f, dtype=str, engine="python", on_bad_lines="warn", encoding="utf-8-sig")
    x.columns = [c.strip().lower() for c in x.columns]
    x["par"] = x.par.str.strip()
    x["codigo_final"] = x.codigo_final.astype(str).str.strip().str.upper().str.replace(".0", "", regex=False)
    x["eleccion"] = x.eleccion.fillna("").astype(str).str.strip().str.upper()
    x = x.drop_duplicates("par", keep="last")
    faltan = sorted(set(g.par) - set(x.par)); sobran = sorted(set(x.par) - set(g.par))
    malos = x[~x.codigo_final.isin(["1", "M", "0", "X"]) | ~x.eleccion.isin(["P", "Q", "OTRO"])]
    for p in faltan: val.append({"sublote": s, "par": p, "problema": "sin respuesta"})
    for p in sobran: val.append({"sublote": s, "par": p, "problema": "par que no es del sublote"})
    for p in malos.par: val.append({"sublote": s, "par": p, "problema": "código o elección no válidos"})
    x = x[x.par.isin(g.par) & x.codigo_final.isin(["1", "M", "0", "X"])]
    x["sublote"] = s
    x["fecha_respuesta"] = dt.datetime.fromtimestamp(f.stat().st_mtime).isoformat(timespec="seconds")
    R.append(x)
R = pd.concat(R, ignore_index=True)
R = R.merge(M[["par", "tanda", "lote_original", "clase", "anio", "capa", "medio"]], on="par", how="left")
for t, g in R.groupby("tanda"):
    for s, gg in g.groupby("sublote"):
        gg[["par", "codigo_final", "eleccion", "parrafo", "motivo"]].to_csv(DIRL / t / f"respuestas_lote_cierre_{s}.csv", index=False)
    print(t, end=": "); c06.unir(t)
U = pd.concat([pd.read_csv(CLAVE / f"{t}_adjudicado.csv", dtype=str) for t in R.tanda.unique()])
reg = R.merge(U[["par", "codigo_A", "codigo_B", "codigo_adjudicado", "gana", "coherente"]], on="par", how="left")
reg["adjudicador"] = "adjudicador automático (modelo de lenguaje), lectura automática con prompts\\adjudicador_v1.md"
reg["modelo"] = modelo
reg = reg[["par", "tanda", "lote_original", "sublote", "clase", "anio", "capa", "medio", "codigo_A", "codigo_B", "codigo_adjudicado", "eleccion",
           "gana", "coherente", "parrafo", "motivo", "adjudicador", "modelo", "fecha_respuesta"]]
reg.to_csv(CLAVE / "cierre_registro.csv", index=False)
pd.DataFrame(val, columns=["sublote", "par", "problema"]).to_csv(CLAVE / "cierre_validacion.csv", index=False)
print("adjudicados", len(reg), reg.groupby("clase").size().to_dict(), "gana", reg.gana.value_counts().to_dict(),
      "incoherentes", int((reg.coherente.astype(str) == "False").sum()), "problemas", len(val))
print(pd.crosstab([reg.codigo_A, reg.codigo_B], reg.codigo_adjudicado).to_string())
