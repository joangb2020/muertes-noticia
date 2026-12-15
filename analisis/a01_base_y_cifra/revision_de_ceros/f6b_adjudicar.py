# f6b_adjudicar.py: adjudicación ciega de los desacuerdos A frente a B de f6, con el procedimiento de
# ..\..\articulo_2026-12\fuentes_externas\cruce\marco_ampliado_2026-12-11\d3_adjudicar.py (rótulos P y Q sorteados con la
# semilla del proyecto, instrucción 02_datos\scripts\codificacion_v10\prompts\adjudicador_v1.md), con carpetas de ESTA
# lectura: adjudicacion_LOCAL\f3 (texto y nombres: no sale de aquí) y adjudicacion_clave.
#   python -I -X utf8 f6b_adjudicar.py preparar   -> lote para el adjudicador
#   python -I -X utf8 f6b_adjudicar.py unir       -> une respuestas y escribe f6_codigos_finales.csv
# Código final del par: el común si A y B coinciden; el de A si B no corrió (sin el nombre en el cuerpo, regla de la
# búsqueda ampliada de la base); el adjudicado si difieren.
import pathlib
import sys

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
AQUI = pathlib.Path(__file__).resolve().parent
MN = pathlib.Path(r"<raiz_de_trabajo>")
sys.path.insert(0, str(MN / "02_datos" / "scripts" / "codificacion_v10"))
import c04_codificador_B as c04  # noqa: E402

TEXTO_ORIGINAL = c04.texto_nota
sys.path.insert(0, str(MN / "articulo_2026-12" / "fuentes_externas" / "cruce" / "marco_ampliado_2026-12-11"))
import d3_adjudicar as D3  # noqa: E402

D3.DIR = AQUI / "adjudicacion_LOCAL"
D3.CLAVE = AQUI / "adjudicacion_clave"
D3.DIR.mkdir(exist_ok=True)
D3.CLAVE.mkdir(exist_ok=True)
TANDA = "f3"

if sys.argv[1] == "preparar":
    # registra los textos del corpus (d3 solo sabe rearmarlos desde la caché web)
    mp = pd.read_csv(AQUI / "f6_mapa_LOCAL.csv", dtype=str)
    for i, u, m in zip(mp.id_nota, mp.url, mp.medio):
        n = TEXTO_ORIGINAL(i)
        n = n if n is not None else D3.M.nota_de_html(u, m)
        if n is not None:
            D3.M.registrar(dict(n, id_nota=i, medio=n.get("medio") or m))
    P = pd.read_csv(AQUI / "f6_pares.csv", dtype=str, keep_default_na=False)
    P[["id_nota", "id_victima", "codigo_A", "codigo_B"]].drop_duplicates(["id_nota", "id_victima"]).to_csv(
        AQUI / "f6_para_adjudicar.csv", index=False)
    vacio = AQUI / "f6_mapa_vacio_LOCAL.csv"
    pd.DataFrame(columns=["id_nota", "url", "medio"]).to_csv(vacio, index=False)
    D3.preparar(AQUI / "f6_para_adjudicar.csv", TANDA, vacio)
else:
    P = pd.read_csv(AQUI / "f6_pares.csv", dtype=str, keep_default_na=False)
    f = D3.CLAVE / f"{TANDA}_adjudicado.csv"
    if (D3.DIR / TANDA / "respuestas_lote_1.csv").exists():
        D3.unir(TANDA)
    if f.exists():
        J = pd.read_csv(f, dtype=str, keep_default_na=False)[["id_nota", "id_victima", "codigo_adjudicado", "gana"]]
        P = P.merge(J, on=["id_nota", "id_victima"], how="left").fillna("")
    else:
        P["codigo_adjudicado"], P["gana"] = "", ""
    igual = (P.codigo_A == P.codigo_B) & (P.codigo_A != "")
    soloA = (P.codigo_B == "") & (P.codigo_A != "")
    P["codigo_final"] = P.codigo_A.where(igual | soloA, P.codigo_adjudicado)
    P["fuente_codigo"] = "adjudicado"
    P.loc[igual, "fuente_codigo"] = "acuerdo"
    P.loc[soloA, "fuente_codigo"] = "solo_A"
    P.loc[P.codigo_final == "", "fuente_codigo"] = "sin_codigo"
    P.to_csv(AQUI / "f6_codigos_finales.csv", index=False)
    print("pares", len(P), "| fuente:", P.fuente_codigo.value_counts().to_dict(), "| código final:", P.codigo_final.value_counts().to_dict())
