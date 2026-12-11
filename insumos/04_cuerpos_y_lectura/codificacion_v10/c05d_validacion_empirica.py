# c05d_validacion_empirica.py: conjunto de prueba adicional para A y B con las decisiones de la validacion empirica adversarial
# (00_revision\construccion\validacion_empirica\decisiones.csv y datos\decisiones_censo_aristas.csv). Son lectura automatica
# (otro modelo de lenguaje sobre fragmentos de la cache), no humana. Se usan solo como prueba: se excluye toda nota que este en
# la particion de desarrollo de eval_pares.csv.
# Unidad: par (URL de la evidencia, victima). Etiqueta: 1 (decision 1, 1h o 1e), M, 0 (nota de otra persona u otro hecho).
# Pasos: preparar (registra las URL en urls_corpus sin red; correr c02 despues) y evaluar (A y B v3 sobre los pares).
# Uso: python -I c05d_validacion_empirica.py preparar | evaluar
import sys, json
sys.path.insert(0, __import__("pathlib").Path(__file__).resolve().parent.as_posix())
import pandas as pd
from cv_comun import RAIZ, COD, id_nota, url_canonica, medio_de, cargar_victimas
VE = RAIZ / "00_revision" / "construccion" / "validacion_empirica"
CAL = COD / "calibracion"

if sys.argv[1] == "preparar":
    D = pd.read_csv(VE / "decisiones.csv", dtype=str)
    C = pd.read_csv(VE / "datos" / "decisiones_censo_aristas.csv", dtype=str)
    X = pd.concat([D[["id", "medio", "anio", "decision_modelo", "evidencia"]].assign(origen="decisiones"),
                   C[["id", "medio", "anio", "decision_modelo", "evidencia"]].assign(origen="censo_aristas")])
    X = X[X.evidencia.notna() & (X.evidencia.str.len() > 5)]
    X["etiqueta"] = X.decision_modelo.map({"1": "1", "1h": "1", "1e": "1", "M": "M", "0": "0"})
    X = X[X.etiqueta.notna()]
    X["url"] = "https://" + X.evidencia.str.replace(r"^https?://", "", regex=True)
    X["id_nota"] = X.url.map(id_nota)
    dev = set(pd.read_csv(COD / "eval_pares.csv", dtype=str).query("particion == 'desarrollo'").id_nota)
    X = X[~X.id_nota.isin(dev)].rename(columns={"id": "id_victima"}).drop_duplicates(["id_nota", "id_victima"])
    X.drop(columns=["evidencia"]).to_csv(CAL / "val_empirica_pares.csv", index=False)
    import c01_corpus_bajar as c01
    c01.registrar_urls(X[["url"]].assign(medio=X.url.map(medio_de), prioridad=9, origen="val_empirica"))
    print(len(X), X.etiqueta.value_counts().to_dict(), "en cache de la libreria:", int(X.url.map(c01.en_cache).sum()))
else:
    P = pd.read_csv(CAL / "val_empirica_pares.csv", dtype=str)
    A = pd.read_csv(CAL / "val_empirica_A.csv", dtype=str); B = pd.read_csv(CAL / "val_empirica_B.csv", dtype=str)
    M = P.merge(A[["id_nota", "id_victima", "codigo_A"]], on=["id_nota", "id_victima"]).merge(
        B[["id_nota", "id_victima", "codigo_B", "B_codigo_crudo"]], on=["id_nota", "id_victima"])
    M = M[M.codigo_B.fillna("") != ""]
    res = {"pares": len(M), "por_etiqueta": M.etiqueta.value_counts().to_dict()}
    for c in ("codigo_A", "codigo_B", "B_codigo_crudo"):
        res[c] = {"confusion_etiqueta_filas": pd.crosstab(M.etiqueta, M[c]).to_dict(orient="index"),
                  "sensibilidad_1": [int(((M.etiqueta == "1") & (M[c] == "1")).sum()), int((M.etiqueta == "1").sum())],
                  "falsos_1_entre_0": [int(((M.etiqueta == "0") & (M[c] == "1")).sum()), int((M.etiqueta == "0").sum())]}
    res["censo_aristas_0"] = {c: pd.crosstab(M[(M.origen == "censo_aristas") & (M.etiqueta == "0")][c], "n").to_dict()["n"] if len(M[(M.origen == "censo_aristas") & (M.etiqueta == "0")]) else {}
                              for c in ("codigo_A", "codigo_B")}
    json.dump(res, open(CAL / "val_empirica_resultado.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=str)
    print(json.dumps(res, indent=1, ensure_ascii=False, default=str))
