"""Compila el documento extendido y resume el resultado.

Uso: python compilar.py
Escribe las tablas largas desde las salidas versionadas (tablas/hacer_tablas.py), corre pdflatex, biber y pdflatex dos
veces en esta carpeta, copia el PDF como documento_extendido.pdf, escribe macros_usadas.txt y resume páginas, errores,
referencias o citas indefinidas y cajas desbordadas.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
BASE = "extendido"
NOMBRE_ENTREGA = "documento_extendido.pdf"


def correr(orden: list[str]) -> int:
    r = subprocess.run(orden, cwd=AQUI, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return r.returncode


def macros_usadas() -> list[str]:
    definidas = set()
    for f in [AQUI.parent.parent / "cifras" / "cifras.tex",
              AQUI / "tablas" / "generadas" / "cifras_extendido.tex"]:
        if f.exists():
            definidas |= set(re.findall(r"\\(?:new|provide|renew)command\{\\(\w+)\}", f.read_text(encoding="utf-8")))
    usadas = set()
    for f in [AQUI / (BASE + ".tex"), *sorted((AQUI / "partes").glob("*.tex")),
              *sorted((AQUI / "tablas" / "generadas").glob("tab_*.tex"))]:
        usadas |= set(re.findall(r"\\([A-Za-z]+)", f.read_text(encoding="utf-8")))
    return sorted(usadas & definidas)


def main() -> int:
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(AQUI / "tablas" / "hacer_tablas.py")])
    if r.returncode != 0:
        print("Falló hacer_tablas.py")
        return 1
    pasos = [["pdflatex", "-interaction=nonstopmode", "-halt-on-error", BASE + ".tex"],
             ["biber", BASE],
             ["pdflatex", "-interaction=nonstopmode", BASE + ".tex"],
             ["pdflatex", "-interaction=nonstopmode", BASE + ".tex"]]
    import time
    inicio = time.time()
    for i, p in enumerate(pasos):
        # la primera pasada se detiene en el primer error; las siguientes se juzgan por el registro
        if correr(p) != 0 and (i == 0 or p[0] != "pdflatex"):
            print("Falló:", " ".join(p))
            return 1
    pdf_nuevo = AQUI / (BASE + ".pdf")
    if not pdf_nuevo.exists() or pdf_nuevo.stat().st_mtime < inicio:
        print("Falló: la compilación no dejó un PDF nuevo")
        return 1
    log = (AQUI / (BASE + ".log")).read_text(encoding="utf-8", errors="replace")
    errores = [l for l in log.splitlines() if l.startswith("!")]
    indefinidas = re.findall(r"(?:Reference|Citation) `([^']+)' .*undefined", log)
    desbordes = re.findall(r"Overfull \\hbox \(([\d.]+)pt too wide\)[^\n]*lines (\d+)--(\d+)", log)
    import pymupdf
    pdf = AQUI / (BASE + ".pdf")
    paginas = pymupdf.open(pdf).page_count
    shutil.copyfile(pdf, AQUI / NOMBRE_ENTREGA)
    m = macros_usadas()
    (AQUI / "macros_usadas.txt").write_text("\n".join(m) + "\n", encoding="utf-8")
    print(f"Páginas: {paginas}")
    print(f"Errores: {len(errores)}", *errores[:10], sep="\n  ")
    print(f"Referencias o citas indefinidas: {sorted(set(indefinidas))}")
    print(f"Cajas desbordadas: {len(desbordes)}", *[f"{a} pt, líneas {b}-{c}" for a, b, c in desbordes[:15]], sep="\n  ")
    print(f"Macros de cifras usadas: {len(m)}")
    return 1 if errores or indefinidas else 0


if __name__ == "__main__":
    sys.exit(main())
