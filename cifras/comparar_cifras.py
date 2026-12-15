"""Compara el registro de cifras con la referencia congelada del punto cero.

Dos comparaciones:

1. Cada macro de ``referencia_punto_cero.csv`` debe salir en ``cifras.tex`` con el mismo texto.
2. Cada cifra canónica de la referencia debe tener el mismo valor en ``analisis/a01_base_y_cifra/cifras_canonicas.csv``
   (que es la fuente de las macros canónicas del registro).

Uso: ``python cifras/comparar_cifras.py [RUTA_INFORME.md]``. Sale con código 1 si hay diferencias.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "analisis" / "comun"))
from macros_tex import leer_macros  # noqa: E402

# Únicas excepciones permitidas: las dos claves canónicas renombradas (en la referencia y en el registro van las dos).
RENOMBRADAS = {"escenarioFtresSinNota": "escenarioCensoSinNota", "escenarioFtresCerosFalsos": "escenarioCensoCerosFalsos"}


def comparar() -> dict:
    """Devuelve el resumen de la comparación y la lista de diferencias."""
    with (RAIZ / "cifras" / "referencia_punto_cero.csv").open(encoding="utf-8") as f:
        referencia = list(csv.DictReader(f))
    generadas = dict(leer_macros(RAIZ / "cifras" / "cifras.tex"))
    with (RAIZ / "analisis" / "a01_base_y_cifra" / "cifras_canonicas.csv").open(encoding="utf-8") as f:
        canonicas = {fila["clave"]: fila["valor"] for fila in csv.DictReader(f)}
    diferencias = []
    macros = [r for r in referencia if r["tipo"] == "macro"]
    for r in macros:
        obtenido = generadas.get(r["clave"])
        if obtenido != r["texto"]:
            diferencias.append({"tipo": "macro", "clave": r["clave"], "archivo": r["archivo"], "esperado": r["texto"],
                                "obtenido": "(falta)" if obtenido is None else obtenido})
    filas_canonicas = [r for r in referencia if r["tipo"] == "canonica"]
    for r in filas_canonicas:
        clave = RENOMBRADAS.get(r["clave"], r["clave"])
        obtenido = canonicas.get(clave)
        if obtenido is None or float(obtenido) != float(r["valor"]):
            diferencias.append({"tipo": "canonica", "clave": r["clave"], "archivo": r["archivo"], "esperado": r["valor"],
                                "obtenido": "(falta)" if obtenido is None else obtenido})
    return {"macros": len(macros), "canonicas": len(filas_canonicas), "diferencias": diferencias}


def informe(resultado: dict) -> str:
    """Texto en Markdown del resultado de la comparación."""
    d = resultado["diferencias"]
    lineas = [
        "# Comparación de cifras con el punto cero",
        "",
        "Generado por `cifras/comparar_cifras.py` sobre `cifras/cifras.tex` y `analisis/a01_base_y_cifra/cifras_canonicas.csv`,",
        "frente a `cifras/referencia_punto_cero.csv`.",
        "",
        "| Comparación | Total | Iguales | Distintas |",
        "|---|---|---|---|",
    ]
    for tipo, total in (("macro", resultado["macros"]), ("canonica", resultado["canonicas"])):
        n = sum(x["tipo"] == tipo for x in d)
        nombre = "Macros del documento (nueve archivos)" if tipo == "macro" else "Cifras canónicas (valor)"
        lineas.append(f"| {nombre} | {total} | {total - n} | {n} |")
    lineas += ["", "Excepciones permitidas: `escenarioFtres*` → `escenarioCenso*` (las dos macros se escriben con los dos nombres).", ""]
    if d:
        lineas += ["## Diferencias", "", "| Tipo | Clave | Archivo | Esperado | Obtenido |", "|---|---|---|---|---|"]
        lineas += [f"| {x['tipo']} | `{x['clave']}` | {x['archivo']} | `{x['esperado']}` | `{x['obtenido']}` |" for x in d]
    else:
        lineas.append("Sin diferencias.")
    return "\n".join(lineas) + "\n"


def main() -> int:
    """Compara, imprime el resumen y, si se pide, escribe el informe."""
    resultado = comparar()
    texto = informe(resultado)
    print(texto)
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(texto, encoding="utf-8")
    return 1 if resultado["diferencias"] else 0


if __name__ == "__main__":
    sys.exit(main())
