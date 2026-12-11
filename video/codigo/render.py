"""Renderiza escenas del video una por una (un solo proceso a la vez) y saca fotogramas de revisión.

Uso:
  python -I -X utf8 render.py [previa] [e01 e02 ...]      (sin claves: todas)
  python -I -X utf8 render.py [previa] cuadros e03 2.0 6.5  (fotogramas de una escena ya renderizada, en segundos)
Manim se llama sin -I porque una de sus dependencias está en el sitio de usuario.
Salidas: <MN_VIDEO_TMP>/media{_previa}/videos/escenas/<res>/<Clase>.mp4
Fotogramas: ..\\fotogramas\\previas\\<clave>_<t>.png
"""
import json, os, subprocess, sys, time
import tempfile as _tf
TMPV = os.environ.get("MN_VIDEO_TMP", os.path.join(_tf.gettempdir(), "muertes_noticia_video")).replace("\\", "/")

AQUI = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
G = json.load(open(os.path.join(AQUI, "guion.json"), encoding="utf-8"))
ESC = {e["clave"]: e for e in G["escenas"]}
args = sys.argv[1:]
previa = "previa" in args
args = [a for a in args if a != "previa"]
MEDIA = TMPV + "/media" + ("_previa" if previa else "")
FOT = os.path.join(AQUI, "..", "fotogramas", "previas")
os.makedirs(FOT, exist_ok=True)


def video(clave, previa_=previa):
    m = TMPV + "/media" + ("_previa" if previa_ else "")
    return f"{m}/videos/escenas/{'540p15' if previa_ else '1080p30'}/{ESC[clave]['clase']}.mp4"


def cuadros(clave, ts, previa_=previa):
    v = video(clave, previa_)
    out = []
    for t in ts:
        p = os.path.join(FOT, f"{clave}_{t:05.2f}{'_p' if previa_ else ''}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", v, "-frames:v", "1", p], check=True)
        out.append(p)
    return out


if args and args[0] == "cuadros":
    print("\n".join(cuadros(args[1], [float(x) for x in args[2:]])))
    sys.exit()

claves = args or [e["clave"] for e in G["escenas"]]
env = dict(os.environ)
if previa:
    env["VIDEO_PREVIA"] = "1"
for k in claves:
    t0 = time.time()
    r = subprocess.run([PY, "-X", "utf8", "-m", "manim", "render", "--media_dir", MEDIA, "--disable_caching", "-v", "WARNING",
                        "--progress_bar", "none", os.path.join(AQUI, "escenas.py"), ESC[k]["clase"]], env=env, cwd=AQUI)
    if r.returncode != 0:
        raise SystemExit(f"falló {k}")
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video(k)],
                             capture_output=True, text=True).stdout)
    print(f"{k}: {d:.2f} s (guion {ESC[k]['dur']}) en {time.time() - t0:.0f} s de render", flush=True)
