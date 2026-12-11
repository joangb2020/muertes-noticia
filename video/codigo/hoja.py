"""Hoja de contacto: junta fotogramas en una rejilla de dos columnas con el nombre de cada uno.
Uso: python -I -X utf8 hoja.py salida.png a.png b.png ... [--ancho 960]"""
import sys, os
from PIL import Image, ImageDraw, ImageFont

args = sys.argv[1:]
ancho = 960
if "--ancho" in args:
    i = args.index("--ancho"); ancho = int(args[i + 1]); del args[i:i + 2]
out, fs = args[0], args[1:]
ims = [Image.open(f).convert("RGB") for f in fs]
h = int(ancho * 9 / 16)
cols = 2
filas = (len(ims) + cols - 1) // cols
hoja = Image.new("RGB", (cols * ancho + (cols - 1) * 6, filas * h + (filas - 1) * 6), (60, 60, 60))
d = ImageDraw.Draw(hoja)
try:
    fnt = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 18)
except Exception:
    fnt = None
for k, (im, f) in enumerate(zip(ims, fs)):
    im = im.resize((ancho, h))
    x, y = (k % cols) * (ancho + 6), (k // cols) * (h + 6)
    hoja.paste(im, (x, y))
    d.rectangle([x, y, x + 150, y + 24], fill=(0, 0, 0))
    d.text((x + 4, y + 3), os.path.splitext(os.path.basename(f))[0], fill=(255, 255, 0), font=fnt)
hoja.save(out)
print(out)
