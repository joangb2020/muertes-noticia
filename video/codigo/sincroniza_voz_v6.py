"""Ajusta los tiempos del video v6 a la voz (los tiempos se ajustan a la voz, no al revés).

Entrada: ..\\voz_v6\\<escena>.mp3, una pista por escena con las frases de ..\\locucion_v6.json en orden.
Pasos:
1. Decodifica cada pista, quita el silencio de los bordes y, si se pide, la acelera con --atempo (1,00 por defecto).
2. La transcribe con faster-whisper small (local, sin red) con tiempos por palabra; guarda la transcripción en
   ..\\voz_v6\\transcripciones.txt para comprobar que dice el guion con las cifras bien leídas.
3. Parte la pista en sus frases por las pausas más largas entre palabras (tantas como frases menos una).
4. Reescribe guion_v6.json: cada frase entra a los 0,4 s de la escena más el comienzo de su audio y su subtítulo dura
   lo que su audio más 0,45 s; la escena dura 0,4 s + la pista + su cola.
5. Escribe la carpeta de MN_VIDEO_TMP/voz_v6_total.wav con cada pista en su sitio, para montaje_v6.py --voz.
Uso: python -I -X utf8 sincroniza_voz_v6.py [--atempo 1.08]
"""
import json, os, re, subprocess, sys
import numpy as np
import soundfile as sf

A = os.path.dirname(os.path.abspath(__file__))
F7 = os.path.abspath(os.path.join(A, ".."))
TMP = os.environ.get("MN_VIDEO_TMP") or os.path.join(__import__("tempfile").gettempdir(), "mn_video")
os.makedirs(TMP + "/voz", exist_ok=True)
args = sys.argv[1:]
ATEMPO = float(args[args.index("--atempo") + 1]) if "--atempo" in args else 1.0
LEAD, SR = 0.4, 48000
G = json.load(open(os.path.join(A, "guion_v6.json"), encoding="utf-8"))
os.environ.setdefault("HF_HUB_OFFLINE", "1")
from faster_whisper import WhisperModel
M = WhisperModel(os.environ.get("WHISPER_SMALL", "small"), device="cpu", compute_type="int8")

rep, pistas = [], {}
for e in G["escenas"]:
    if not e["frases"]:
        continue
    vozdir = args[args.index("--dir") + 1] if "--dir" in args else os.path.join(F7, "voz_v6")   # --dir solo para pruebas
    mp3 = os.path.join(vozdir, f"{e['clave']}.mp3")
    if not os.path.exists(mp3):
        raise SystemExit(f"falta {mp3}")
    wav = f"{TMP}/voz/{e['clave']}.wav"
    af = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse"
    if abs(ATEMPO - 1) > 1e-3:
        af += f",atempo={ATEMPO}"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-af", af, "-ar", str(SR), "-ac", "1", wav], check=True)
    x, _ = sf.read(wav)
    dur = len(x) / SR
    segs, _ = M.transcribe(wav, language="es", word_timestamps=True, beam_size=5)
    pal = [w for s in segs for w in s.words]
    texto = " ".join(w.word.strip() for w in pal)
    n = len(e["frases"])
    # cortes: para cada frontera, el lugar esperado por la proporción de caracteres de la locución, y dentro de
    # +-1,6 s de ese lugar, la pausa más larga entre palabras (una frase puede tener varias oraciones dentro)
    largos = [len(f["locucion"]) for f in e["frases"]]
    t_ini, t_fin = pal[0].start, pal[-1].end
    cortes = []
    for k in range(1, n):
        objetivo = t_ini + (t_fin - t_ini) * sum(largos[:k]) / sum(largos)
        cand = [i for i in range(len(pal) - 1) if abs((pal[i].end + pal[i + 1].start) / 2 - objetivo) <= 1.6
                and (not cortes or i > cortes[-1])]
        if not cand:
            cand = [min(range(len(pal) - 1), key=lambda i: abs(pal[i].end - objetivo))]
        cortes.append(max(cand, key=lambda i: (pal[i + 1].start - pal[i].end) - 0.05 * abs((pal[i].end + pal[i + 1].start) / 2 - objetivo)))
    ini = [pal[0].start] + [pal[i + 1].start for i in cortes]
    fin = [pal[i].end for i in cortes] + [pal[-1].end]
    ld = e.get("lead", LEAD)                 # pausa antes de la voz (e09 enseña primero las proporciones)
    for k, fr in enumerate(e["frases"]):
        fr["t"] = round(ld + max(0.0, ini[k] - 0.05), 2)
        fr["fin"] = round(ld + min(dur, fin[k]) + 0.45, 2)
        if k + 1 < n:
            fr["fin"] = min(fr["fin"], round(ld + max(0.0, ini[k + 1] - 0.05) - 0.1, 2))   # sin cruces entre bloques
    # la escena dura lo asignado en el dictamen, o más si la voz no cabe
    e["dur"] = round(max(e.get("asignar", 0), ld + dur + e.get("cola", 0.8)), 2)
    pistas[e["clave"]] = (wav, dur)
    rep.append(f"## {e['clave']} ({dur:.2f} s; atempo {ATEMPO})\nGUION: {' '.join(f['locucion'] for f in e['frases'])}\nOÍDO:  {texto}\n"
               + "".join(f"  frase {k + 1}: {fr['t']:.2f} a {fr['fin']:.2f} s\n" for k, fr in enumerate(e["frases"])))
G["nota"] = f"Tiempos sincronizados con la voz (atempo {ATEMPO})."
json.dump(G, open(os.path.join(A, "guion_v6.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(os.path.join(vozdir, "transcripciones.txt"), "w", encoding="utf-8").write("\n".join(rep))
# pista completa de voz
tot = sum(e["dur"] for e in G["escenas"])
V = np.zeros(int(tot * SR) + SR)
t0 = 0.0
for e in G["escenas"]:
    if e["clave"] in pistas:
        x, _ = sf.read(pistas[e["clave"]][0])
        i = int((t0 + e.get("lead", LEAD)) * SR)
        V[i:i + len(x)] += x
    t0 += e["dur"]
sf.write(TMP + "/voz_v6_total.wav", V[:int(tot * SR)], SR)
print(f"total {tot:.1f} s; voz en {len(pistas)} escenas; transcripciones en voz_v6\\transcripciones.txt")
