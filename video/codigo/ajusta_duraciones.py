"""Después del render: si alguna escena duró más que la ventana de su voz (animaciones que no caben), la alarga en
guion.json a su duración real y rehace la pista de voz completa con las escenas en su nuevo sitio.
Imprime CAMBIO si tocó algo (hacer.py vuelve a renderizar para que la barra de avance y la música cuadren).
Uso: python -I -X utf8 ajusta_duraciones.py"""
import json, math, os
import numpy as np
import soundfile as sf

A = os.path.dirname(os.path.abspath(__file__))
TMP = __import__("os").environ.get("MN_VIDEO_TMP", __import__("os").path.join(__import__("tempfile").gettempdir(), "muertes_noticia_video")).replace(chr(92), "/")
G = json.load(open(os.path.join(A, "guion.json"), encoding="utf-8"))
R = json.load(open(TMP + "/duraciones_reales.json", encoding="utf-8"))
cambio = []
for e in G["escenas"]:
    r = R.get(e["clave"])
    if r is not None and r > e["dur"] + 0.04:
        nuevo = math.ceil(r * 30) / 30
        cambio.append(f"{e['clave']}: {e['dur']} -> {nuevo:.2f} s (+{nuevo - e['dur']:.2f})")
        e["dur"] = round(nuevo, 2)
if cambio:
    json.dump(G, open(os.path.join(A, "guion.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    SR, LEAD = 48000, 0.4
    tot = sum(e["dur"] for e in G["escenas"])
    V = np.zeros(int(tot * SR) + SR)
    t0 = 0.0
    for e in G["escenas"]:
        w = f"{TMP}/voz/{e['clave']}.wav"
        if e["frases"] and os.path.exists(w):
            x, _ = sf.read(w)
            i = int((t0 + LEAD) * SR)
            V[i:i + len(x)] += x
        t0 += e["dur"]
    sf.write(TMP + "/voz_total.wav", V[:int(tot * SR)], SR)
    print("CAMBIO", "; ".join(cambio), f"; total {tot:.1f} s")
else:
    print("sin cambios: todas las escenas caben en la ventana de su voz")
