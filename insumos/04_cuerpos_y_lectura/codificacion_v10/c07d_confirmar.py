# c07d_confirmar.py: confirmacion por el cuerpo (funcion confirmar_por_cuerpo del instrumento v10, triaje automatico, no verdad)
# para todos los pares leidos de un anio. Da la columna nombre_en_cuerpo del contrato de verdad.py (un 1 en una candidata
# ampliada solo vale con el nombre en el cuerpo) y decide que pares de la busqueda ampliada pasan por B y la adjudicacion:
# los que tienen el nombre en el cuerpo. Los ampliados sin nombre quedan en 0 ("no") o X ("identifica sin nombre"), con fuente
# "cuerpo" (regla declarada: regla del protocolo, "ningun 1 sin el nombre").
# Salidas: codificacion_v10\confirmacion_<anio>.csv y pares_leidos_ampl_<anio>.csv (lista para c04).
# Uso: python -I c07d_confirmar.py <anio>
import sys
sys.path.insert(0, __import__("pathlib").Path(__file__).resolve().parent.as_posix())
import pandas as pd
from cv_comun import COD, RAIZ, cargar_victimas
import c04_codificador_B as c04
sys.path.insert(0, str(RAIZ / "02_datos" / "scripts" / "instrumento_v10"))
import instrumento as I

anio = sys.argv[1]
SUF = "_regional" if "--fuente" in sys.argv and sys.argv[sys.argv.index("--fuente") + 1] == "regional" else ""
f = COD / f"pares_base_{anio}{SUF}_ampliadas3.csv"
P = pd.read_csv(f if f.exists() else COD / f"pares_base_{anio}{SUF}.csv", dtype=str).fillna("")
P = P[P.leida.isin(["1", "1.0"])]
V = cargar_victimas()
filas = []
for r in P.itertuples():
    nota = c04.texto_nota(r.id_nota)
    if nota is None:
        continue
    cuerpo = " ".join([nota.get("titulo") or "", nota.get("descripcion") or ""] +
                      [p["t"] for p in nota.get("parrafos", []) if p.get("papel") in ("cuerpo", "pie")])
    v = V.loc[r.id_victima]
    c = I.confirmar_por_cuerpo(cuerpo, v["nombre"], v["municipio"], fecha_hecho=v["fecha"], fecha_nota=nota.get("fecha_publicacion") or None)
    filas.append({"id_nota": r.id_nota, "id_victima": r.id_victima, "tipo": r.tipo, "confirmacion": c["resultado"],
                  "sugerencia": c["sugerencia"], "nombre_en_cuerpo": int(c["resultado"] == "nombre")})
C = pd.DataFrame(filas)
C.to_csv(COD / f"confirmacion_{anio}{SUF}.csv", index=False)
amp = C[(C.tipo == "ampliada") & (C.nombre_en_cuerpo == 1)][["id_nota", "id_victima"]]
amp.to_csv(COD / f"pares_leidos_ampl_{anio}{SUF}.csv", index=False)
print(anio, "pares leidos", len(C), pd.crosstab(C.tipo, C.confirmacion).to_dict(), "ampliados con nombre (a B):", len(amp))
