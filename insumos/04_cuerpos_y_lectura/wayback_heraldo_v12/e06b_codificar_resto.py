# e06b_codificar_resto.py: sin red. Codifica A (y la confirmación por el cuerpo) en los pares del conjunto cuya nota ya se leyó
# (texto en texto_LOCAL) pero que no se codificaron porque su propia prioridad pasa de 3 (la nota se bajó por otro par).
# Como en c07, una nota con texto se lee para todos sus pares. Agrega filas a pares_A.csv. Uso: python -I e06b_codificar_resto.py
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from e06_paginas import *


def main():
    E = pd.read_csv(SAL / "evidencia_LOCAL.csv", dtype=str, keep_default_na=False)
    PA = pd.read_csv(F_PARES, dtype=str, keep_default_na=False) if F_PARES.exists() else pd.DataFrame(columns=["id_nota", "id_victima"])
    hechos = set(zip(PA.id_nota, PA.id_victima))
    V = cargar_victimas(); O = Otras(V)
    filas, notas = [], 0
    for idn, g in E.groupby("id_nota"):
        t = leer_texto(idn)
        if t is None or not t.get("fuente_texto"): continue
        falta = g[[(idn, v) not in hechos for v in g.id_victima]].drop_duplicates("id_victima")
        if not len(falta): continue
        notas += 1
        filas += codificar(idn, t, falta, V, O)
    if filas:
        pd.DataFrame(filas).to_csv(F_PARES, mode="a", header=not F_PARES.exists(), index=False)
    A = pd.DataFrame(filas)
    print("notas con pares nuevos:", notas, "| pares codificados:", len(filas), "|", A.codigo_A.value_counts().to_dict() if len(A) else {})


if __name__ == "__main__":
    main()
