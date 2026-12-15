# f08_adjudicar.py: adjudicación ciega de los desacuerdos A frente a B de f07, con el procedimiento de
# marco_ampliado_2026-12-11\d3_adjudicar.py (rótulos P y Q sorteados con la semilla del proyecto, instrucción
# 02_datos\scripts\codificacion_v10\prompts\adjudicador_v1.md), con carpetas de ESTA lectura: adjudicacion_LOCAL\f2
# (texto y nombres: no se comparte) y adjudicacion_clave.
#   python f08_adjudicar.py preparar   -> escribe el lote para el adjudicador
#   python f08_adjudicar.py unir       -> une las respuestas y escribe f08_codigos_finales.csv
import pathlib
import sys

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
AQUI = pathlib.Path(__file__).resolve().parent
MN = pathlib.Path(r"<raiz_de_trabajo>")
sys.path.insert(0, str(MN / "articulo_2026-12" / "fuentes_externas" / "cruce" / "marco_ampliado_2026-12-11"))
import d3_adjudicar as D3   # noqa: E402

D3.DIR = AQUI / "adjudicacion_LOCAL"
D3.CLAVE = AQUI / "adjudicacion_clave"
D3.DIR.mkdir(exist_ok=True)
D3.CLAVE.mkdir(exist_ok=True)
TANDA = "f2"

if sys.argv[1] == "preparar":
    D3.preparar(AQUI / "f07_pares.csv", TANDA, AQUI / "f07_mapa_LOCAL.csv")
else:
    P = pd.read_csv(AQUI / "f07_pares.csv", dtype=str, keep_default_na=False)
    f = D3.CLAVE / f"{TANDA}_adjudicado.csv"
    if (D3.DIR / TANDA / "respuestas_lote_1.csv").exists():
        D3.unir(TANDA)
    if f.exists():
        J = pd.read_csv(f, dtype=str, keep_default_na=False)[["id_nota", "id_victima", "codigo_adjudicado", "gana"]]
        P = P.merge(J, on=["id_nota", "id_victima"], how="left").fillna("")
    else:
        P["codigo_adjudicado"], P["gana"] = "", ""
    igual = (P.codigo_A == P.codigo_B) & (P.codigo_A != "")
    P["codigo_final"] = P.codigo_A.where(igual, P.codigo_adjudicado)
    P["fuente_codigo"] = pd.Series("acuerdo", index=P.index).where(igual, "adjudicado").where(P.codigo_final != "", "sin_codigo")
    P.to_csv(AQUI / "f08_codigos_finales.csv", index=False)
    print("pares", len(P), "| fuente:", P.fuente_codigo.value_counts().to_dict(), "| código final:", P.codigo_final.value_counts().to_dict())
    print(pd.crosstab([P.origen, P.periodo], P.codigo_final))
    U = P[P.codigo_final == "1"]
    print("víctimas con al menos un 1, por origen y periodo:", U.groupby(["origen", "periodo"]).id_victima.nunique().to_dict())
