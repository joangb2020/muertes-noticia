"""Montaje del video.
1) subtitulos.srt desde guion.json (los subtítulos ya van dibujados en las escenas; el SRT es para quien lo pida);
2) une las 12 escenas de Manim (1080p30), cada una recortada a su duración exacta del guion;
3) pone la música (musica.py) y, si se da --voz archivo.wav, la voz con la música atenuada debajo (sidechain),
   normaliza el audio y escribe ..\\Muertes_Noticia_video.mp4 (H.264, AAC 48 kHz);
4) comprueba con ffprobe duración, tamaño, cuadros por segundo y audio.
Uso: python -I -X utf8 montaje.py [--voz ruta.wav] [--salida nombre.mp4]
"""
import json, os, subprocess, sys
import tempfile as _tf
TMPV = os.environ.get("MN_VIDEO_TMP", os.path.join(_tf.gettempdir(), "muertes_noticia_video")).replace("\\", "/")

AQUI = os.path.dirname(os.path.abspath(__file__))
VID = os.path.abspath(os.path.join(AQUI, ".."))
TMP = TMPV + ""
MEDIA = TMP + "/media/videos/escenas/1080p30"
G = json.load(open(os.path.join(AQUI, "guion.json"), encoding="utf-8"))
args = sys.argv[1:]
voz = args[args.index("--voz") + 1] if "--voz" in args else None
salida = args[args.index("--salida") + 1] if "--salida" in args else "Muertes_Noticia_video.mp4"
final = os.path.join(VID, salida)


def hms(x):
    ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


# 1. subtítulos
srt, n, t0 = [], 0, 0.0
for e in G["escenas"]:
    for fr in e["frases"]:
        n += 1
        srt += [str(n), f"{hms(t0 + fr['t'])} --> {hms(t0 + fr['fin'])}", fr["texto"], ""]
    t0 += e["dur"]
TOTAL = t0
SRTN = "subtitulos_" + os.path.splitext(salida)[0].replace("Muertes_Noticia_video_", "") + ".srt"
open(os.path.join(VID, SRTN), "w", encoding="utf-8").write("\n".join(srt))
print(f"subtítulos: {n} frases; total {TOTAL:.2f} s")

# 2 y 3. video y audio
ins, fc = [], []
for k, e in enumerate(G["escenas"]):
    v = f"{MEDIA}/{e['clase']}.mp4"
    if not os.path.exists(v):
        raise SystemExit(f"falta {v}")
    ins += ["-i", v]
    fc.append(f"[{k}:v]trim=duration={e['dur']},setpts=PTS-STARTPTS,fps=30[v{k}]")
ne = len(G["escenas"])
fc.append("".join(f"[v{k}]" for k in range(ne)) + f"concat=n={ne}:v=1:a=0,format=yuv420p[v]")
musica = TMP + "/musica.wav"
ins += ["-i", musica]
im = ne
if voz:
    ins += ["-i", voz]
    fc += [f"[{ne + 1}:a]aresample=48000,asplit=2[voz][sc]", f"[{im}:a]volume=1.0[m]",
           "[m][sc]sidechaincompress=threshold=0.02:ratio=6:attack=25:release=600[md]",
           "[voz][md]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-16:TP=-1.5:LRA=11[a]"]
else:
    fc += [f"[{im}:a]anull[a]"]
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-r", "30", "-pix_fmt", "yuv420p", "-profile:v", "high",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-t", f"{TOTAL}", "-movflags", "+faststart", final], check=True)


# 4. comprobaciones
def pr(sel, ent):
    return subprocess.run(["ffprobe", "-v", "error", "-select_streams", sel, "-show_entries", ent, "-of", "csv=p=0", final],
                          capture_output=True, text=True).stdout.strip()


d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", final], capture_output=True, text=True).stdout)
wh, fps, vc = pr("v:0", "stream=width,height"), pr("v:0", "stream=r_frame_rate"), pr("v:0", "stream=codec_name")
ac = pr("a:0", "stream=codec_name,sample_rate,channels")
print(f"{final}: {d:.2f} s, {wh}, {fps}, {vc}, audio {ac}, {os.path.getsize(final) / 1e6:.1f} MB")
assert 100 <= d <= 150 and wh == "1920,1080" and fps == "30/1" and vc == "h264" and ac.startswith("aac"), "no cumple el formato"
print("OK")
