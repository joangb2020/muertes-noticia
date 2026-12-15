"""Regenera desde datos/base la red anónima que dibujan las escenas de la matriz y del recuento.

Escribe ..\\datos\\red_anonima_LOCAL.json: la matriz víctima por medio del núcleo (418 x 11) en orden barajado (semilla
20261211) y SIN identificadores (1 nota, 0 cero, -1 sin observar; régimen de la base). Lleva una fila por víctima: por
eso lleva LOCAL en el nombre y no se versiona. Comprueba con assert los recuentos de la base (1 075, 3 268, 255, 64 y 28).

Uso (desde la raíz del repositorio): python -I -X utf8 video/codigo/red_anonima_v6.py
"""
import csv, json, os
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
OUT = os.path.join(AQUI, "..", "datos")

# orden de los medios en el video (de más a menos notas) y su clave en la base
CLAVES = ["caracol", "infobae", "blu", "espectador", "heraldo", "vanguardia", "colombiainforma", "lasilla", "cambio",
          "las2orillas", "verdadabierta"]
with open(os.path.join(RAIZ, "datos", "base", "medios_v10.csv"), encoding="utf-8", newline="") as h:
    NOMBRE = {r["medio"]: r["nombre"] for r in csv.DictReader(h)}
with open(os.path.join(RAIZ, "datos", "base", "celdas_v10.csv"), encoding="utf-8", newline="") as h:
    C = [r for r in csv.DictReader(h) if r["marco"] == "once medios" and r["anio"] in ("2024", "2025") and r["capa"] == "nacional"]
vids = sorted({r["id_victima"] for r in C})
rng = np.random.default_rng(20261211)
rng.shuffle(vids)                                   # orden sin sentido: los puntos son anónimos
iv = {v: i for i, v in enumerate(vids)}
im = {m: j for j, m in enumerate(CLAVES)}
M = np.zeros((len(vids), len(CLAVES)), dtype=np.int8)
for r in C:
    c = r["codigo_celda"]
    M[iv[r["id_victima"]], im[r["medio"]]] = 1 if c == "1" else (-1 if c.startswith("NA") else 0)
assert M.shape == (418, 11)
nota, obs = (M == 1), (M != -1)
assert nota.sum() == 1075 and (M == 0).sum() == 3268 and (M == -1).sum() == 255
grado = nota.sum(1)
assert (grado == 0).sum() == 64 and ((grado == 0) & obs.all(1)).sum() == 28

json.dump({"medios": [NOMBRE[m] for m in CLAVES], "M": M.tolist()},
          open(os.path.join(OUT, "red_anonima_LOCAL.json"), "w", encoding="utf-8"))
print("red anónima regenerada; recuentos comprobados")
