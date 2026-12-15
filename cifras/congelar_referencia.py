"""Congela la referencia de cifras del informe del 15 de diciembre (punto cero).

Lee las macros de los nueve archivos ``cifras_*.tex`` de la fuente LaTeX del informe y las 462 cifras canónicas
del reanálisis, y escribe ``cifras/referencia_punto_cero.csv``. Se corre una sola vez: la referencia queda
congelada en git y la prueba de identidad compara contra ella.

Uso: ``python cifras/congelar_referencia.py RUTA_FUENTE_LATEX``. La ruta de la fuente se pasa como argumento
porque vive fuera del repositorio; sin argumento, el guion termina con un mensaje.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "analisis" / "comun"))

from macros_tex import leer_macros  # noqa: E402

ARCHIVOS = [
    "cifras_canonicas.tex",
    "cifras_f11.tex",
    "cifras_grupos.tex",
    "cifras_externos.tex",
    "cifras_v2.tex",
    "cifras_masacres.tex",
    "cifras_masacres_p3.tex",
    "cifras_g1.tex",
    "cifras_anios.tex",
]
CANONICAS = RAIZ / "analisis" / "a01_base_y_cifra" / "cifras_canonicas.csv"
SALIDA = RAIZ / "cifras" / "referencia_punto_cero.csv"


def main() -> None:
    """Escribe la referencia congelada con las macros y las cifras canónicas."""
    if len(sys.argv) < 2:
        sys.exit("Falta la ruta de la fuente LaTeX del punto cero.")
    fuente = Path(sys.argv[1])
    filas = []
    for nombre in ARCHIVOS:
        for orden, (macro, texto) in enumerate(leer_macros(fuente / nombre)):
            filas.append({"tipo": "macro", "clave": macro, "texto": texto, "valor": "", "archivo": nombre,
                          "orden": orden})
    with CANONICAS.open(encoding="utf-8") as f:
        for orden, fila in enumerate(csv.DictReader(f)):
            filas.append({"tipo": "canonica", "clave": fila["clave"], "texto": "", "valor": fila["valor"],
                          "archivo": "cifras_canonicas.csv", "orden": orden})
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    with SALIDA.open("w", encoding="utf-8", newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=["tipo", "clave", "texto", "valor", "archivo", "orden"])
        escritor.writeheader()
        escritor.writerows(filas)
    macros = sum(1 for fila in filas if fila["tipo"] == "macro")
    print(f"macros: {macros}; canónicas: {len(filas) - macros}; salida: {SALIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
