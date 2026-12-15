# f03_mc_violencia.py: termina el corpus EXTENDIDO de violencia de Media Cloud para el núcleo (junio de 2024 a enero de
# 2026), que m9_corpus_violencia.py dejó en mayo de 2024. Misma consulta (mc_violencia.QV: diez raíces de violencia letal
# en el texto, sin nombres, municipios ni fechas de un hecho), mismas fuentes (320 colombianas menos Infobae), mismos
# campos y la misma partición paciente de m9; pero escribe SOLO en esta carpeta (no toca los archivos de mediacloud\).
# El token lo lee mc_comun desde su archivo: este guion no lo abre ni lo imprime.
# Topes: 1 500 llamadas a la API en total para este estudio (contando reintentos), guardadas en f03_llamadas.txt entre corridas.
# Salidas: mcv_AAAA_LOCAL.csv (títulos y direcciones de terceros: no compartir), mcv_estado.json, mcv_huecos.txt.
# Uso: python f03_mc_violencia.py   (se puede relanzar: sigue donde iba)
import calendar
import csv
import datetime as dt
import json
import pathlib
import sys
import time

AQUI = pathlib.Path(__file__).resolve().parent
MC = pathlib.Path(r"<raiz_de_trabajo>\articulo_2026-12\fuentes_externas\mediacloud")
sys.path.insert(0, str(MC))
from mc_comun import LLAMADAS, busqueda, pedir_con   # noqa: E402
from mc_tema import CAMPOS                           # noqa: E402
from mc_violencia import QV, SID                     # noqa: E402

TOPE = 1500
ESPERAS = (0, 20, 45, 90)
est_f, hue_f, cnt_f = AQUI / "mcv_estado.json", AQUI / "mcv_huecos.txt", AQUI / "f03_llamadas.txt"
estado = json.loads(est_f.read_text(encoding="utf-8")) if est_f.exists() else {}
huecos = sorted(set(hue_f.read_text(encoding="utf-8").split())) if hue_f.exists() else []
previas = int(cnt_f.read_text().strip()) if cnt_f.exists() else 0
seguidos, pausas = [0], [0]


def usadas():
    return previas + LLAMADAS[0]


def guardar_cuenta():
    cnt_f.write_text(str(usadas()))


def ventana(ini, fin):
    filas, tok = [], None
    while True:
        if usadas() >= TOPE:
            raise SystemExit("tope de llamadas")
        notas, tok = pedir_con(ESPERAS, busqueda.story_list, QV, ini, fin, page_size=1000, pagination_token=tok,
                               source_ids=SID)
        guardar_cuenta()
        filas += [[s.get(k) for k in CAMPOS] for s in notas]
        if not tok or not notas:
            return filas


def bajar(ini, fin, nuevos):
    try:
        filas = ventana(ini, fin)
        seguidos[0], pausas[0] = 0, 0
        return filas
    except RuntimeError:
        guardar_cuenta()
        seguidos[0] += 1
        if seguidos[0] >= 5:
            pausas[0] += 1
            if pausas[0] >= 3:
                print("el servidor no responde tras tres esperas largas. Se detiene; relanzar más tarde.", flush=True)
                sys.exit(3)
            print(f"   {seguidos[0]} ventanas seguidas sin respuesta: espera de 30 min ({dt.datetime.now():%H:%M})", flush=True)
            time.sleep(1800)
            seguidos[0] = 0
        dias = (fin - ini).days + 1
        if dias == 1:
            nuevos.append(ini.isoformat())
            print(f"   SIN RESPUESTA el día {ini}", flush=True)
            return []
        paso = 7 if dias > 7 else 1
        print(f"   se parte {ini} a {fin} en tramos de {paso} día(s)", flush=True)
        filas, a = [], ini
        while a <= fin:
            b = min(a + dt.timedelta(days=paso - 1), fin)
            filas += bajar(a, b, nuevos)
            a = b + dt.timedelta(days=1)
        return filas


meses = [(2024, m) for m in range(6, 13)] + [(2025, m) for m in range(1, 13)] + [(2026, 1)]
print(f"{len(SID)} fuentes | meses ya hechos: {len(estado)} de {len(meses)} | llamadas previas: {previas}", flush=True)
for anio, mes in meses:
    clave = f"{anio}-{mes:02d}"
    if clave in estado:
        continue
    salida = AQUI / f"mcv_{anio}_LOCAL.csv"
    if not salida.exists():
        with open(salida, "w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerow(CAMPOS)
    fin_mes = 25 if (anio, mes) == (2026, 1) else calendar.monthrange(anio, mes)[1]
    ini, fin = dt.date(anio, mes, 1), dt.date(anio, mes, fin_mes)
    nuevos = []
    filas = bajar(ini, fin, nuevos)
    with open(salida, "a", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows(filas)
    huecos = sorted(set(huecos) | set(nuevos))
    estado[clave] = {"n": len(filas), "huecos": len(nuevos)}
    est_f.write_text(json.dumps(estado), encoding="utf-8")
    hue_f.write_text("".join(h + "\n" for h in huecos), encoding="utf-8")
    guardar_cuenta()
    print(f"{clave}: {len(filas)} notas, {len(nuevos)} días sin respuesta | llamadas {usadas()} | {dt.datetime.now():%H:%M}",
          flush=True)
print(f"fin | días sin respuesta: {len(huecos)} | llamadas: {usadas()}")
