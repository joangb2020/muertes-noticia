"""Revisión del corte final: un fotograma cada 3 s (y los cuadros clave que se pidan) en hojas de 6 cuadros.
Uso: python -I -X utf8 revision.py [ruta.mp4] [--clave t1 t2 ...]
Escribe ..\\fotogramas\\final\\t###.png (960 de ancho), hoja_##.png y, con --clave, k_###.png a 1920 x 1080."""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, ".."))
args = sys.argv[1:]
clave = []
if "--clave" in args:
    i = args.index("--clave"); clave = [float(x) for x in args[i + 1:]]; args = args[:i]
v = args[0] if args else os.path.join(RAIZ, "Muertes_Noticia_video_v4.mp4")
OUT = os.path.join(RAIZ, "fotogramas", "final" + os.path.splitext(os.path.basename(v))[0].replace("Muertes_Noticia_video_v4", "").replace("Muertes_Noticia_video", "")); os.makedirs(OUT, exist_ok=True)
d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", v], capture_output=True, text=True).stdout)
ts = [t for t in range(0, int(d) + 1, 3) if t < d - 0.1]
fs = []
for t in ts:
    p = os.path.join(OUT, f"t{t:03d}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t + 0.5 if t == 0 else t), "-i", v, "-frames:v", "1", "-vf", "scale=960:-1", p], check=True)
    fs.append((t, p))
for t in clave:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", v, "-frames:v", "1", os.path.join(OUT, f"k_{t:06.2f}.png")], check=True)
fnt = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 22)
for h in range(0, len(fs), 6):
    grupo = fs[h:h + 6]
    hoja = Image.new("RGB", (2 * 960 + 6, 3 * 540 + 12), (60, 60, 60))
    dr = ImageDraw.Draw(hoja)
    for k, (t, p) in enumerate(grupo):
        x, y = (k % 2) * 966, (k // 2) * 546
        hoja.paste(Image.open(p).convert("RGB"), (x, y))
        dr.rectangle([x, y, x + 90, y + 28], fill=(0, 0, 0)); dr.text((x + 5, y + 3), f"{t} s", fill=(255, 255, 0), font=fnt)
    hoja.save(os.path.join(OUT, f"hoja_{h // 6 + 1:02d}.png"))
print(f"{len(fs)} fotogramas, {(len(fs) + 5) // 6} hojas en {OUT}")
