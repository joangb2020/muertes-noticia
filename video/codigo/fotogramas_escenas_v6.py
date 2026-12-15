"""Fotogramas de control del corte final: uno por escena (a 0,7 s del final de la escena, cuando ya está todo en
pantalla y antes del fundido) a 1920 x 1080, más dos hojas de contacto.
Uso: python -I -X utf8 fotogramas_escenas_v6.py ..\\Muertes_Noticia_video_v6.mp4
Escribe ..\\fotogramas\\escenas<sufijo>\\eNN_<rótulo>.png y hoja_escenas_1.png, hoja_escenas_2.png."""
import json, os, subprocess, sys

A = os.path.dirname(os.path.abspath(__file__))
v = sys.argv[1]
suf = os.path.splitext(os.path.basename(v))[0].replace("Muertes_Noticia_video_v6", "")
OUT = os.path.join(A, "..", "fotogramas", "escenas" + suf)
os.makedirs(OUT, exist_ok=True)
G = json.load(open(os.path.join(A, "guion_v6.json"), encoding="utf-8"))
t0, fs = 0.0, []
for e in G["escenas"]:
    t = t0 + e["dur"] - (0.7 if e["frases"] else 1.2)
    nombre = f"{e['clave']}_{(e['rotulo'] or 'final').replace(' ', '_')}.png"
    p = os.path.join(OUT, nombre)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", v, "-frames:v", "1", p], check=True)
    fs.append(p)
    t0 += e["dur"]
mitad = (len(fs) + 1) // 2
for k, grupo in enumerate([fs[:mitad], fs[mitad:]], 1):
    subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(A, "hoja.py"), os.path.join(OUT, f"hoja_escenas_{k}.png"), *grupo], check=True)
print(f"{len(fs)} fotogramas por escena en {OUT}")
