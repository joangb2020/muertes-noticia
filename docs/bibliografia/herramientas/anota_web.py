"""Anota en ../bitacora_red.csv las lecturas de páginas y las búsquedas web que no pasan por red.py. La herramienta no da la hora exacta: se anota el día y el orden.
Uso: python -I -X utf8 anota_web.py lote.txt   (cada línea: servicio<TAB>consulta_o_direccion<TAB>estado<TAB>propósito)
"""
import csv
import os
import sys

BIT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bitacora_red.csv")
with open(sys.argv[1], encoding="utf-8") as f, open(BIT, "a", newline="", encoding="utf-8") as g:
    w = csv.writer(g)
    for i, linea in enumerate(l for l in f.read().splitlines() if l.strip()):
        s, u, e, p = linea.split("\t")
        w.writerow(["2026-12-11 (orden %02d; hora no registrada)" % (i + 1), s, u, e, p])
print("anotadas")
