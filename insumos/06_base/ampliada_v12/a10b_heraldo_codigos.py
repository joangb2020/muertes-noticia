# a10b_heraldo_codigos.py: código final de los pares de El Heraldo de 2024 leídos en el archivo de Internet,
# desacuerdos A frente a B y, si hace falta, sublote de adjudicación. Sin red y sin modelo de lenguaje.
#   1. Une la salida de B (intermedios\ampliada_v12\heraldo_E4\pares_B_heraldo.csv) con pares_candidatos.csv de E2.
#   2. Código final del par como c07b_pares.py: acuerdo A = B -> "doble"; desacuerdo con adjudicación válida -> "adjudicado"
#      (adjudicacion_clave\t2024_ampliada_heraldo_adjudicado.csv, si existe); desacuerdo sin ella -> "pendiente_adjudicacion";
#      sin B -> "pendiente_B"; ampliadas sin el nombre en el cuerpo -> "cuerpo" (ya lo trae E2). Un 1 con fuera_ventana = 1 no
#      vuelve 1 la celda (como F en c07b).
#   3. Clases de los desacuerdos sin adjudicar (como base_comun.clase_desacuerdos, para estas celdas): c1 = un 1 en juego (A o B),
#      dentro de ventana, en una celda que no queda 1 por otro par; c2 = ninguno posible (la celda de El Heraldo sin hallazgo sigue
#      NA_sin_archivo, nunca cero); c3 = el resto (incluye un 1 en juego fuera de ventana: no puede volver 1 la celda).
#   4. Con --lotes: tanda t2024_ampliada_heraldo con c06_adjudicar.preparar (rótulos P y Q al azar con semilla fija, clave aparte) y
#      sublotes heraldo_c1_NN (y heraldo_c3_NN, optativo) en adjudicacion_LOCAL\ampliada\, mismo formato que a7_lotes.py (máximo
#      30 pares), agregados a sublotes.csv. Se niega si la tanda ya existe.
#   5. Escribe heraldo_E4\pares_heraldo_final.csv (entrada de a9_base_ampliada.py --heraldo) y heraldo_E4\resumen_codigos.json.
# Uso: python -I a10b_heraldo_codigos.py [--lotes]
import sys, json, pathlib, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import av_comun as av
sys.path.insert(0, str(av.CIERRE)); sys.path.insert(0, str(av.CV))
import numpy as np, pandas as pd

WB = av.INT / "wayback_heraldo_v12"; OUT = av.AMPLIADA / "heraldo_E4"
CLAVE = av.COD / "adjudicacion_clave"; DIRL = av.COD / "adjudicacion_LOCAL"; DIRA = DIRL / "ampliada"
TANDA = "t2024_ampliada_heraldo"; POR_LOTE = 30
lee = lambda f: pd.read_csv(f, dtype=str, keep_default_na=False)

P = lee(WB / "pares_candidatos.csv")
Bo = lee(OUT / "pares_B_heraldo.csv")
assert Bo.duplicated(["id_nota", "id_victima"]).sum() == 0
P = P.drop(columns=["codigo_B"]).merge(Bo[["id_nota", "id_victima", "codigo_B", "B_problemas", "B_version", "B_huella", "B_modelo", "B_digest"]],
                                         on=["id_nota", "id_victima"], how="left").fillna("")
assert set(zip(Bo.id_nota, Bo.id_victima)) == set(zip(P[P.va_a_B == "1"].id_nota, P[P.va_a_B == "1"].id_victima)), "B no es la lista de E2"
fa = CLAVE / f"{TANDA}_adjudicado.csv"
J = lee(fa) if fa.exists() else pd.DataFrame(columns=["id_nota", "id_victima", "codigo_adjudicado", "par"])
J = J[J.codigo_adjudicado.isin(["1", "M", "0", "X"])].drop_duplicates(["id_nota", "id_victima"], keep="last")
P = P.merge(J[["id_nota", "id_victima", "codigo_adjudicado", "par"]].rename(columns={"par": "adj_par"}), on=["id_nota", "id_victima"], how="left").fillna("")

vaB = P.va_a_B == "1"
acuerdo = vaB & (P.codigo_A != "") & (P.codigo_A == P.codigo_B)
desac = vaB & (P.codigo_A != "") & (P.codigo_B != "") & (P.codigo_A != P.codigo_B)
P.loc[acuerdo, "fuente_codigo"] = "doble"; P.loc[acuerdo, "codigo_final"] = P.codigo_A
P.loc[desac & (P.codigo_adjudicado != ""), "fuente_codigo"] = "adjudicado"
P.loc[desac & (P.codigo_adjudicado != ""), "codigo_final"] = P.codigo_adjudicado
P.loc[desac & (P.codigo_adjudicado == ""), ["fuente_codigo", "codigo_final"]] = ["pendiente_adjudicacion", ""]
P.loc[vaB & (P.codigo_B == ""), ["fuente_codigo", "codigo_final"]] = ["pendiente_B", ""]
assert (P[~vaB & (P.leida == "1")].fuente_codigo == "cuerpo").all()

en_v = P.fuera_ventana != "1"
celda_1 = set(P[(P.codigo_final == "1") & en_v].id_victima)
D = P[P.fuente_codigo == "pendiente_adjudicacion"].copy()
pa = pd.to_numeric(D.prioridad_ampliada, errors="coerce")
uno = (D.codigo_A == "1") | (D.codigo_B == "1")
cuenta = (D.tipo != "ampliada") | (pa <= 3)
D["celda_hoy"] = np.where(D.id_victima.isin(celda_1), "1", "NA_sin_archivo")
D["clase"] = np.where(uno & cuenta & (D.fuera_ventana != "1") & ~D.id_victima.isin(celda_1), "c1", "c3")
D["anio"] = "2024"; D["capa"] = "nacional"; D["medio"] = "heraldo"

# celdas con A = 1 (regla de parada de c07 en E2): si su 1 no queda, las candidatas que no se bajaron quedan sin leer (nunca cero)
celA1 = set(P[(P.codigo_A == "1") & en_v].id_victima)
parada = P[P.estado_lectura == "celda_ya_con_A1"]
res = {"fecha": dt.datetime.now().isoformat(timespec="seconds"), "pares": len(P), "pares_leidos": int((P.leida == "1").sum()),
       "pares_a_B": int(vaB.sum()), "B_codigo": Bo.codigo_B.value_counts().to_dict(), "B_con_problemas": int((Bo.B_problemas != "").sum()),
       "cruce_A_B": {f"A {a} B {b}": int(n) for (a, b), n in P[vaB].groupby(["codigo_A", "codigo_B"]).size().items()},
       "fuente_codigo": P.fuente_codigo.replace("", "(sin leer)").value_counts().to_dict(),
       "codigo_final": P.codigo_final.replace("", "(sin código)").value_counts().to_dict(),
       "desacuerdos_sin_adjudicar": len(D), "clases": D.clase.value_counts().to_dict(),
       "celdas_con_A1_en_ventana": len(celA1), "pares_A1": int((P.codigo_A == "1").sum()),
       "celdas_que_quedan_1": len(celda_1), "celdas_con_A1_que_no_quedan_1_hoy": len(celA1 - celda_1),
       "de_esas_con_un_1_pendiente_de_adjudicar": len((celA1 - celda_1) & set(D[D.clase == "c1"].id_victima)),
       "pares_no_bajados_por_la_regla_de_parada": len(parada), "celdas_con_pares_no_bajados_por_la_regla_de_parada": parada.id_victima.nunique(),
       "pares_no_bajados_en_celdas_que_no_quedan_1": int((~parada.id_victima.isin(celda_1)).sum()),
       "celdas_con_pares_no_bajados_que_no_quedan_1": int(parada[~parada.id_victima.isin(celda_1)].id_victima.nunique()),
       "celdas_1_de_victimas_sin_nota": int(P[P.id_victima.isin(celda_1)].groupby("id_victima").sin_nota.first().astype(int).sum())}

if "--lotes" in sys.argv and len(D[D.clase == "c1"]):
    import c06_adjudicar as c06
    if (CLAVE / f"{TANDA}.csv").exists():
        sys.exit(f"la tanda {TANDA} ya existe: no se prepara otra vez")
    f = DIRA / f"_ab_{TANDA}.csv"
    D[["id_nota", "id_victima", "codigo_A", "codigo_B"]].to_csv(f, index=False)
    c06.preparar(f, TANDA, POR_LOTE)
    K = lee(CLAVE / f"{TANDA}.csv")[["id_nota", "id_victima", "par"]]
    D = D.merge(K, on=["id_nota", "id_victima"], how="left"); assert D.par.notna().all()
    sec = {}
    for fl in sorted((DIRL / TANDA).glob("lote_*.md")):
        t = fl.read_text(encoding="utf-8")
        for s in t.split("\n## Par ")[1:]:
            par = s.split("\n", 1)[0].strip(); s = s.rstrip()
            if s.endswith("---"):
                s = s[:-3].rstrip()
            sec[par] = (fl.stem, "## Par " + s + "\n")
    fm = DIRA / "sublotes.csv"; M0 = lee(fm)
    filas = []
    for cl in ("c1", "c3"):
        g = D[D.clase == cl].sort_values("par")
        for n, k0 in enumerate(range(0, len(g), POR_LOTE), start=1):
            gg = g.iloc[k0:k0 + POR_LOTE]; nombre = f"heraldo_{cl}_{n:02d}"
            lin = [f"# Sublote {nombre} de la ampliación de la v12: {len(gg)} pares para adjudicar", "",
                   "Instrucción: `02_datos\\scripts\\codificacion_v10\\prompts\\adjudicador_v1.md`. Libro de códigos: `03_documentacion\\libro_de_codigos_v10.md`.",
                   f"Respuestas: `respuestas_{nombre}.csv` en esta carpeta, columnas `par,codigo_final,eleccion,parrafo,motivo` (una fila por par, en el orden de abajo).",
                   "Cada sección es copia exacta de la que escribió `c06_adjudicar.py preparar` en su lote original (rótulos P y Q sin cambios).", ""]
            for r in gg.itertuples():
                lote, texto = sec[r.par]
                lin += [texto, "---", ""]
                filas.append({"id_nota": r.id_nota, "id_victima": r.id_victima, "par": r.par, "tanda": TANDA, "lote_original": lote, "sublote": nombre,
                              "clase": cl, "anio": "2024", "capa": "nacional", "medio": "heraldo", "codigo_A": r.codigo_A, "codigo_B": r.codigo_B,
                              "celda_hoy": r.celda_hoy, "preparado": dt.datetime.now().isoformat(timespec="seconds")})
            (DIRA / f"{nombre}.md").write_text("\n".join(lin), encoding="utf-8")
    M = pd.DataFrame(filas)
    pd.concat([M0, M], ignore_index=True)[M0.columns].to_csv(fm, index=False)
    res["sublotes"] = M.groupby("sublote").size().to_dict()

D.drop(columns=[c for c in ("par",) if c in D.columns]).to_csv(OUT / "desacuerdos_heraldo.csv", index=False)
P.to_csv(OUT / "pares_heraldo_final.csv", index=False, encoding="utf-8")
(OUT / "resumen_codigos.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(res, indent=1, ensure_ascii=False))
