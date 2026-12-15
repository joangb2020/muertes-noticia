"""Arma el video v6 («¿Qué muertes son noticia?») con la misma cadena de la 5.1.

Tres órdenes (desde cualquier carpeta; Python 3.14 por ruta completa):
  python -I -X utf8 hacer_v6.py sin_voz   previa sin red: tiempos estimados con la tasa de habla de la 5.1, render,
                                          música, montaje sin voz, fotogramas y comprobación de cifras
  python -I -X utf8 hacer_v6.py voz       ÚNICO PASO CON RED: genera voz_v6\\e01.mp3 ... e12.mp3 con edge-tts
                                          (es-CO-GonzaloNeural, ritmo +0 %) a partir de locucion_v6.json; falla con un
                                          mensaje claro si alguna pista no sale o queda vacía
  python -I -X utf8 hacer_v6.py montar    sin red: sincroniza los tiempos con las pistas reales (atempo 1,08, como la
                                          5.1), renderiza, alarga las escenas cuyas animaciones no caben, música, montaje
                                          con voz, sonoridad, subtítulos sincronizados, fotogramas por escena,
                                          transcripción local de control y comprobación de cifras
Un solo proceso pesado a la vez. Temporales en la carpeta de MN_VIDEO_TMP (también TEMP y TMP de los
procesos hijos: para no llenar el disco del sistema). Manim y faster-whisper se llaman sin -I (dependencias en el sitio de
usuario).
"""
import json, os, subprocess, sys, time

AQUI = os.path.dirname(os.path.abspath(__file__))
COD = os.path.join(AQUI, "codigo")
PY = sys.executable
TMP = os.environ.get("MN_VIDEO_TMP") or os.path.join(__import__("tempfile").gettempdir(), "mn_video")
ATEMPO = "1.08"
os.makedirs(TMP + "/sys", exist_ok=True)
ENV = dict(os.environ, TEMP=TMP + "/sys", TMP=TMP + "/sys", HF_HUB_OFFLINE="1")
modo = sys.argv[1] if len(sys.argv) > 1 else ""
if modo not in ("sin_voz", "voz", "montar"):
    raise SystemExit(__doc__)
T0 = time.time()


def run(*a, iso=True, salida=False):
    print(">>", " ".join(a), flush=True)
    r = subprocess.run([PY] + (["-I"] if iso else []) + ["-X", "utf8", *a], cwd=COD, env=ENV,
                       capture_output=salida, text=salida, encoding="utf-8" if salida else None)
    if salida:
        print(r.stdout, r.stderr, flush=True)
    if r.returncode != 0:
        raise SystemExit(f"FALLÓ: {' '.join(a)} (código {r.returncode})")
    return r.stdout if salida else ""


def render():
    p = TMP + "/duraciones_reales_v6.json"
    if os.path.exists(p):
        os.remove(p)
    run("render_v6.py")


def dur(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True)
    try:
        return float(r.stdout)
    except ValueError:
        return 0.0


if modo == "voz":
    run("guion_v6_base.py")
    loc = json.load(open(os.path.join(AQUI, "locucion_v6.json"), encoding="utf-8"))
    print(">> voz_edge_v6.py (red: solo el texto de locucion_v6.json va al servicio)", flush=True)
    r = subprocess.run([PY, "-I", "-X", "utf8", "voz_edge_v6.py", "es-CO-GonzaloNeural", "+0%"], cwd=COD, env=ENV)
    malas = []
    for e in loc["escenas"]:
        p = os.path.join(AQUI, e["archivo"])
        d = dur(p) if os.path.exists(p) else 0.0
        esperado = len(e["texto"]) / 18.36 * 1.08
        print(f"  {e['escena']}: {d:5.1f} s (esperado cerca de {esperado:4.1f} s) {'' if d > 0.5 else '<- FALTA'}")
        if d <= 0.5:
            malas.append(e["escena"])
    if r.returncode != 0 or malas:
        raise SystemExit(f"LA VOZ NO QUEDÓ COMPLETA: faltan o están vacías {malas or 'algunas pistas'} (código {r.returncode}). "
                         "Revisar la conexión y repetir: python -I -X utf8 hacer_v6.py voz")
    print(f"voz lista: {len(loc['escenas'])} pistas en voz_v6\\ ({time.time() - T0:.0f} s). Siguiente: hacer_v6.py montar")
    sys.exit()

run("datos_v6.py")
run("guion_v6_base.py")
salida = "Muertes_Noticia_video.mp4" if modo == "montar" else "Muertes_Noticia_video_v6_sin_voz.mp4"
if modo == "montar":
    faltan = [e["archivo"] for e in json.load(open(os.path.join(AQUI, "locucion_v6.json"), encoding="utf-8"))["escenas"]
              if not os.path.exists(os.path.join(AQUI, e["archivo"]))]
    if faltan:
        raise SystemExit(f"Faltan pistas de voz {faltan}: correr antes python -I -X utf8 hacer_v6.py voz")
    run("sincroniza_voz_v6.py", "--atempo", ATEMPO, iso=False)
render()
for _ in range(2):
    if "CAMBIO" not in run("ajusta_duraciones_v6.py", salida=True):
        break
    render()
run("guion_md_v6.py")
run("musica_v6.py")
if modo == "montar":
    run("montaje_v6.py", "--voz", TMP + "/voz_v6_total.wav", "--salida", salida)
else:
    run("montaje_v6.py", "--salida", salida)
r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", os.path.join(AQUI, salida), "-af", "ebur128", "-f", "null", "-"],
                   capture_output=True, text=True, encoding="utf-8", errors="replace", env=ENV)
print("sonoridad del archivo final:", [l.strip() for l in r.stderr.splitlines() if l.strip().startswith(("I:", "LRA:", "Peak:"))][-3:])
run("revision_v6.py", os.path.join("..", salida))
run("fotogramas_escenas_v6.py", os.path.join("..", salida))
if modo == "montar":
    run("verifica_voz_v6.py", os.path.join("..", salida), iso=False)
run("comprobar_cifras_v6.py")
print(f"listo: {salida} en {(time.time() - T0) / 60:.1f} min")
