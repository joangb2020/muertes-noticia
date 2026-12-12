"""Arma el video v5 de punta a punta.

Sin voz (provisional): python -I -X utf8 hacer.py sin_voz
Con voz (pistas ..\\voz\\e01.mp3 ... e11.mp3 y e04b.mp3): python -I -X utf8 hacer.py voz [--atempo 1.05]
  1. sincroniza los tiempos con la voz (cada frase entra con su audio; respiro de 0,45 s);
  2. renderiza; si alguna escena necesita más tiempo que su voz para sus animaciones, ajusta_duraciones.py la alarga
     (y corre la voz de las siguientes) y se renderiza otra vez, para que barra de avance, música y voz cuadren;
  3. música, montaje con la voz encima y la música atenuada debajo, medición de sonoridad del archivo final,
     revisión de un cuadro cada 3 s y transcripción del mp4 final por escena.
Un solo proceso de render a la vez. Manim y faster-whisper se llaman sin -I (dependencias en el sitio de usuario).
"""
import os, subprocess, sys

A = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
TMP = __import__("os").environ.get("MN_VIDEO_TMP", __import__("os").path.join(__import__("tempfile").gettempdir(), "muertes_noticia_video")).replace(chr(92), "/")
args = sys.argv[1:]
modo = args[0] if args else "sin_voz"
extra = args[1:]


def run(*a, iso=True, salida=False):
    print(">>", " ".join(a), flush=True)
    r = subprocess.run([PY] + (["-I"] if iso else []) + ["-X", "utf8", *a], check=True, cwd=A,
                       capture_output=salida, text=salida, encoding="utf-8" if salida else None)
    if salida:
        print(r.stdout, flush=True)
        return r.stdout


def render():
    p = TMP + "/duraciones_reales.json"
    if os.path.exists(p):
        os.remove(p)
    run("render.py")


# los datos agregados se copiaron de la versión 5 (datos\\); datos_video.py no se vuelve a correr
run("guion_base.py")
salida = "Muertes_Noticia_video.mp4" if modo == "voz" else "Muertes_Noticia_video_sin_voz.mp4"
if modo == "voz":
    run("sincroniza_voz.py", *extra, iso=False)
render()
if modo == "voz":
    for _ in range(2):
        if "CAMBIO" not in run("ajusta_duraciones.py", salida=True):
            break
        render()
run("guion_md.py")
run("musica.py")
if modo == "voz":
    run("montaje.py", "--voz", TMP + "/voz_total.wav", "--salida", salida)
else:
    run("montaje.py", "--salida", salida)
r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", os.path.join(A, "..", salida), "-af", "ebur128", "-f", "null", "-"],
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
print("sonoridad del archivo final:", [l.strip() for l in r.stderr.splitlines() if l.strip().startswith(("I:", "LRA:", "Peak:"))][-3:])
run("revision.py", os.path.join("..", salida))
if modo == "voz":
    run("verifica_voz.py", os.path.join("..", salida), iso=False)
print("listo:", salida)
