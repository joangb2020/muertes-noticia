"""Comprueba que el audio final del video v5 tiene voz en todas las escenas que la llevan.
Transcribe el mp4 con faster-whisper small (local) y cuenta, por escena de guion.json, las palabras oídas.
Escribe ..\\voz\\verificacion_mp4.txt. Uso: python -X utf8 verifica_voz.py ..\\Muertes_Noticia_video.mp4"""
import json, os, subprocess, sys

A = os.path.dirname(os.path.abspath(__file__))
TMP = __import__("os").environ.get("MN_VIDEO_TMP", __import__("os").path.join(__import__("tempfile").gettempdir(), "muertes_noticia_video")).replace(chr(92), "/")
v = sys.argv[1]
wav = TMP + "/final_audio.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
os.environ.setdefault("HF_HUB_OFFLINE", "1")
from faster_whisper import WhisperModel
M = WhisperModel(os.environ.get("MN_WHISPER", "small"), device="cpu", compute_type="int8")
segs, _ = M.transcribe(wav, language="es", word_timestamps=True, beam_size=5, vad_filter=True)
pal = [w for s in segs for w in s.words]
G = json.load(open(os.path.join(A, "guion.json"), encoding="utf-8"))
t0, rep, falta = 0.0, [], []
for e in G["escenas"]:
    ws = [w.word.strip() for w in pal if t0 <= w.start < t0 + e["dur"]]
    rep.append(f"{e['clave']} ({t0:.1f} a {t0 + e['dur']:.1f} s): {len(ws)} palabras: {' '.join(ws)}")
    if e["frases"] and len(ws) < 4:
        falta.append(e["clave"])
    t0 += e["dur"]
out = os.path.join(A, "..", "voz", "verificacion_mp4.txt")
os.makedirs(os.path.dirname(out), exist_ok=True)
open(out, "w", encoding="utf-8").write("\n".join(rep) + f"\n\nEscenas con voz esperada y sin voz oída: {falta or 'ninguna'}\n")
print("\n".join(rep))
print("sin voz:", falta or "ninguna")
