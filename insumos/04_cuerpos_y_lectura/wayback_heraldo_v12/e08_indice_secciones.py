# e08_indice_secciones.py: índice del archivo de Internet para las demás secciones de El Heraldo del piloto (después de judicial),
# en el orden de las coincidencias ciertas del instrumento en el medio (política, cesar, bolívar, la guajira, atlántico, córdoba,
# sucre, magdalena, región caribe). Rango de primera captura: 26-dic-2023 a 20-sep-2024. Usa e05_indice.consulta (caché primero).
# Para si las peticiones usadas llegan a <cupo_indice> (para dejar el resto a las páginas). 20 s entre consultas.
# Uso: python -I e08_indice_secciones.py <cupo_indice> [max_paginas_por_seccion]
import sys, pathlib, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from e2_comun import *
from e05_indice import consulta

SECCIONES = ["politica", "cesar", "bolivar", "la-guajira", "atlantico", "cordoba", "sucre", "magdalena", "region-caribe"]

if __name__ == "__main__":
    cupo = int(sys.argv[1]); maxp = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    r = raspador()
    print("usadas al empezar:", r.n, "| cupo del índice:", cupo, flush=True)
    for s in SECCIONES:
        if r.n >= cupo - 1:
            print("cupo del índice alcanzado antes de", s, flush=True); break
        consulta(r, f"e2_{s}", f"elheraldo.co/{s}/", "20231226", "20240920", maxp, cupo)
        time.sleep(20)
    print("fin: usadas", r.n, flush=True)
