"""Música original del video, sintetizada aquí mismo (sin material de terceros).

Pad lento y sobrio en re menor (Dm9, Bbmaj7, Gm9, A7sus4), una voz por acorde con desafinación leve en L y R,
bajo en re, campanas suaves en los momentos en que entra una cifra (tiempos tomados de guion.json), y
reverberación por convolución con una cola de ruido. Entrada de 2 s y salida de 4 s.
Escribe <MN_VIDEO_TMP>/musica.wav (48 kHz, estéreo) a -18 LUFS.
Uso: python -I -X utf8 musica.py
"""
import json, os, subprocess
import numpy as np
from scipy.signal import fftconvolve
from scipy.io import wavfile
import tempfile as _tf
TMPV = os.environ.get("MN_VIDEO_TMP", os.path.join(_tf.gettempdir(), "muertes_noticia_video")).replace("\\", "/")

AQUI = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(AQUI, "guion.json"), encoding="utf-8"))
INI, t_ = {}, 0.0
for e in G["escenas"]:
    INI[e["clave"]] = t_; t_ += e["dur"]
DUR = t_
SR = 48000
N = int(DUR * SR)
rng = np.random.default_rng(2026)
t = np.arange(N) / SR
hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)

# acordes (MIDI): Dm9, Bbmaj7, Gm9, A7sus4; 12 s cada uno, fundidos cruzados de 4 s
CH = [[50, 57, 62, 65, 69, 76], [46, 53, 57, 62, 65, 69], [43, 50, 57, 58, 62, 65], [45, 52, 57, 62, 64, 67]]
SEG, XF = 12.0, 4.0
L = np.zeros(N); R = np.zeros(N)
brillo = 0.35 + 0.25 * np.sin(2 * np.pi * t / 29.0 - 1.0)
for k in range(int(np.ceil(DUR / SEG)) + 1):
    a, b = k * SEG - XF / 2, (k + 1) * SEG + XF / 2
    i0, i1 = max(0, int(a * SR)), min(N, int(b * SR))
    if i0 >= i1:
        continue
    tt = t[i0:i1]
    env = np.clip(np.minimum((tt - a) / XF, (b - tt) / XF), 0, 1); env = np.sin(env * np.pi / 2) ** 2
    for j, m in enumerate(CH[k % 4]):
        f = hz(m)
        for lado, det in ((L, -0.08), (R, 0.08)):
            ff = f * 2 ** ((det + rng.normal(0, 0.02)) / 12)
            ph = rng.uniform(0, 2 * np.pi)
            s = np.zeros(len(tt))
            for h, amp in ((1, 1.0), (2, 0.28), (3, 0.10), (4, 0.04)):
                s += amp * (brillo[i0:i1] if h > 1 else 1) * np.sin(2 * np.pi * ff * h * tt + ph * h)
            lado[i0:i1] += env * s * (0.8 if j == 0 else 0.45) / 6
bajo = 0.30 * np.sin(2 * np.pi * hz(38) * t + 0.3 * np.sin(2 * np.pi * t / 11)) + 0.08 * np.sin(2 * np.pi * hz(50) * t)
L += bajo; R += bajo

# campanas en las cifras: (escena, segundo dentro de la escena)
MARCAS = [("e01", 7.0), ("e02", 7.4), ("e02", 12.2), ("e03", 1.9), ("e03", 11.0), ("e04", 2.6), ("e04", 8.1),
          ("e05", 2.0), ("e05", 9.8), ("e06", 6.0), ("e06", 8.6), ("e07", 6.6), ("e08", 9.6), ("e08", 16.6),
          ("e09", 6.2), ("e10", 0.6), ("e10", 5.0), ("e10", 9.0), ("e11", 1.3), ("e11", 5.0), ("e11", 9.1), ("e12", 0.4)]
NOTAS = [74, 69, 72, 77, 74, 76, 69, 72, 74, 77, 81, 76]
cam = np.zeros((2, N))
for q, (k, s_) in enumerate(MARCAS):
    t0 = INI[k] + s_
    i = int(t0 * SR); n = int(3.0 * SR)
    tt = np.arange(min(n, N - i)) / SR
    m = NOTAS[q % len(NOTAS)]
    tono = (np.sin(2 * np.pi * hz(m) * tt) + 0.25 * np.sin(2 * np.pi * hz(m) * 2.0 * tt) * np.exp(-tt * 4)
            + 0.12 * np.sin(2 * np.pi * hz(m) * 3.01 * tt) * np.exp(-tt * 6)) * np.exp(-tt * 1.4) * (1 - np.exp(-tt * 300))
    p = 0.35 + 0.3 * rng.random()
    cam[0, i:i + len(tt)] += tono * np.sqrt(1 - p) * 0.16
    cam[1, i:i + len(tt)] += tono * np.sqrt(p) * 0.16
L += cam[0]; R += cam[1]

# reverberación: cola de ruido de 3,5 s, mezcla 40 %
ir_n = int(3.5 * SR); ti = np.arange(ir_n) / SR
irL = rng.normal(0, 1, ir_n) * np.exp(-ti * 2.0); irR = rng.normal(0, 1, ir_n) * np.exp(-ti * 2.0)
irL /= np.sqrt((irL ** 2).sum()); irR /= np.sqrt((irR ** 2).sum())
L = 0.6 * L + 0.4 * fftconvolve(L, irL)[:N]; R = 0.6 * R + 0.4 * fftconvolve(R, irR)[:N]
fade = np.ones(N); fi, fo = int(2 * SR), int(4 * SR)
fade[:fi] = np.linspace(0, 1, fi) ** 2; fade[-fo:] = np.linspace(1, 0, fo) ** 2
X = np.stack([L * fade, R * fade], 1); X /= np.abs(X).max() * 1.05
TMP = TMPV + ""
os.makedirs(TMP, exist_ok=True)
crudo = TMP + "/musica_crudo.wav"
wavfile.write(crudo, SR, (X * 32767).astype(np.int16))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", crudo, "-af", "highpass=f=32,lowpass=f=9000,loudnorm=I=-18:TP=-2:LRA=8",
                "-ar", str(SR), "-t", f"{DUR}", TMP + "/musica.wav"], check=True)
print(f"musica.wav: {DUR:.1f} s, -18 LUFS")
