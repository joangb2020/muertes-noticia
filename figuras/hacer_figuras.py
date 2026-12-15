"""Dibuja las figuras del documento corto (y del extendido) en figuras/salida/.

Uso:
  python figuras/hacer_figuras.py              todas
  python figuras/hacer_figuras.py --solo fig03 una (o varias: --solo fig01 fig05)
  python figuras/hacer_figuras.py --corto      solo las siete del corto
Cada figura escribe figNN.pdf (vectorial, fuentes incrustadas), figNN.png (300 ppp) y figNN_datos.csv.
"""
import argparse
import importlib
import os
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(AQUI, "corto"))
sys.path.insert(0, os.path.join(AQUI, "extendido"))

CORTO = [("fig01", "fig01_matriz"), ("fig02", "fig02_embudo"), ("fig03", "fig03_juguete"), ("fig04", "fig04_cifra"),
         ("fig05", "fig05_escalera_holm"), ("fig06", "fig06_modelos_captura"), ("fig07", "fig07_masacres")]
EXTENDIDO = [("ext01", "ext01_grados"), ("ext02", "ext02_escalera_completa"), ("ext03", "ext03_curva_captura"),
             ("ext04", "ext04_panel_masacres"), ("ext06", "ext06_familia_contrastes")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--solo", nargs="*", default=None)
    ap.add_argument("--corto", action="store_true")
    a = ap.parse_args()
    lista = CORTO + ([] if a.corto else EXTENDIDO)
    if a.solo:
        lista = [x for x in lista if x[0] in a.solo]
    fallas = []
    for clave, modulo in lista:
        ruta = os.path.join(AQUI, "corto" if clave.startswith("fig") else "extendido", modulo + ".py")
        if not os.path.exists(ruta):
            print(f"{clave}: sin guion todavía ({modulo}.py)")
            continue
        t = time.time()
        try:
            importlib.import_module(modulo).dibujar()
            print(f"{clave}: lista en {time.time() - t:.1f} s")
        except FileNotFoundError as e:
            print(f"{clave}: falta una entrada: {e}")
            fallas.append(clave)
    import entradas
    print("entradas usadas:")
    for k, v in sorted(entradas.informe_usadas().items()):
        print(f"  {k}: {v}")
    if fallas:
        sys.exit(1)


if __name__ == "__main__":
    main()
