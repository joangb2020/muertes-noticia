# c09b_validar_reutilizacion.py: validacion del umbral de "replica" de c09 con una muestra estratificada por tramo de contencion.
#   mostrar: sortea (semilla fija) hasta 6 pares por tramo y muestra en consola el inicio de cada cuerpo y el pasaje comun mas
#            largo (solo consola: el texto no se guarda).
#   guardar <etiquetas>: escribe corpus_v10\reutilizacion_validacion.csv con la etiqueta del lector automatico por par
#            (R replica o texto copiado de una fuente comun; T mismo tema con redaccion propia; P plantilla o texto ajeno).
# Uso: python -I c09b_validar_reutilizacion.py mostrar | guardar "k1=R,k2=T,..."
import sys, difflib
sys.path.insert(0, __import__("pathlib").Path(__file__).resolve().parent.as_posix())
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import numpy as np, pandas as pd
from cv_comun import CORPUS, SEMILLA, leer_texto

TRAMOS = [(0.2, 0.35), (0.35, 0.5), (0.5, 0.8), (0.8, 1.01)]
R = pd.read_csv(CORPUS / "reutilizacion_pares.csv")
R["tramo"] = pd.cut(R.contencion, [t[0] for t in TRAMOS] + [1.01], right=False, labels=[f"{a}-{b}" for a, b in TRAMOS])
M = pd.concat([g.sample(min(6, len(g)), random_state=SEMILLA) for _, g in R.groupby("tramo", observed=True)]).reset_index(drop=True)
M["k"] = [f"r{k:02d}" for k in range(len(M))]


def cuerpo(i):
    t = leer_texto(i)
    return " ".join(p["t"] for p in t["parrafos"] if p["papel"] == "cuerpo") if t else ""


if sys.argv[1] == "mostrar":
    for r in M.itertuples():
        a, b = cuerpo(r.id_nota_1), cuerpo(r.id_nota_2)
        sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
        m = sm.find_longest_match(0, len(a), 0, len(b))
        print(f"== {r.k} tramo {r.tramo} jac {r.jaccard} con {r.contencion} {r.medio_1}->{r.medio_2} {r.fecha_1}/{r.fecha_2}")
        print("  A:", a[:220]); print("  B:", b[:220]); print("  comun:", a[m.a:m.a + min(m.size, 260)])
else:
    et = dict(x.split("=") for x in sys.argv[2].split(","))
    M["etiqueta_lector"] = M.k.map(et)
    M[["k", "id_nota_1", "id_nota_2", "medio_1", "medio_2", "jaccard", "contencion", "tramo", "etiqueta_lector"]].to_csv(
        CORPUS / "reutilizacion_validacion.csv", index=False)
    print(pd.crosstab(M.tramo, M.etiqueta_lector))
