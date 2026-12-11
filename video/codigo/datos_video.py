"""Datos del video: regenera desde datos/base la red anónima que dibujan las escenas y comprueba los agregados.

Escribe ..\\datos\\red_anonima_LOCAL.json: la matriz víctima por medio del núcleo (418 x 11) en orden barajado (semilla
20261211) y SIN identificadores (1 nota, 0 cero, -1 sin observar). Lleva una fila por víctima: por eso lleva LOCAL en el
nombre y no se versiona.

Comprueba con assert, contra ..\\datos\\agregados.json, los conteos, los grados de los medios, la distribución de
medios por víctima y las dos simulaciones de los modelos sencillos (una probabilidad y una por medio; 2 000 redes,
semilla 41). Los agregados del texto de las notas (red de términos, mapa de las notas) se calcularon con el corpus
local, que no está en el repositorio: aquí solo se leen de agregados.json.

Uso (desde la raíz del repositorio): python -I -X utf8 video/codigo/datos_video.py
"""
import csv, json, os
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
OUT = os.path.join(AQUI, "..", "datos")
A = json.load(open(os.path.join(OUT, "agregados.json"), encoding="utf-8"))

# orden de los medios en el video (de más a menos notas) y su clave en la base
CLAVES = ["caracol", "infobae", "blu", "espectador", "heraldo", "vanguardia", "colombiainforma", "lasilla", "cambio",
          "las2orillas", "verdadabierta"]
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
assert nota.sum() == A["con_nota"] == 1075 and (M == 0).sum() == A["ceros"] == 3268 and (M == -1).sum() == A["sin_observar"] == 255
grado = nota.sum(1)
assert (grado == 0).sum() == A["sin_nota"] == 64 and ((grado == 0) & obs.all(1)).sum() == A["sin_nota_obs"] == 28
assert [int(x) for x in nota.sum(0)] == A["grado_medio"]
hist = {str(k): int((grado == k).sum()) for k in range(0, 6)}
hist["6+"] = int((grado >= 6).sum())
assert hist == A["hist_grado"], hist
assert round(float(nota.sum() / obs.sum()), 6) == round(A["densidad"], 6)

# los dos modelos sencillos, con la misma semilla y el mismo orden de sorteos
rs = np.random.default_rng(41)
p1 = nota.sum() / obs.sum(); pm = nota.sum(0) / obs.sum(0)
sin1, alto1, sin2, alto2 = [], [], [], []
for _ in range(2000):
    X = (rs.random(M.shape) < p1) & obs
    g = X.sum(1); sin1.append((g == 0).sum()); alto1.append((g >= 6).sum())
    X = (rs.random(M.shape) < pm[None, :]) & obs
    g = X.sum(1); sin2.append((g == 0).sum()); alto2.append((g >= 6).sum())
assert abs(float(np.mean(sin1)) - A["modelos"]["una_probabilidad"]["sin_nota"]) < 1e-9
assert abs(float(np.mean(sin2)) - A["modelos"]["probabilidad_por_medio"]["sin_nota"]) < 1e-9

json.dump({"medios": A["medios"], "M": M.tolist()}, open(os.path.join(OUT, "red_anonima_LOCAL.json"), "w", encoding="utf-8"))
print("red anónima regenerada; agregados comprobados")
