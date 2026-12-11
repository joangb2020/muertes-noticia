# interfaz_v10.py: el instrumento v10 con la interfaz de la batería de 00_revision\construccion\pruebas (ver su LEEME.md).
# Uso: python -I -m pytest --instrumento=<esta ruta>   (desde la carpeta de la batería). Todo apunta a instrumento.py y verdad.py.
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import instrumento as I
import verdad as V

MODO = "v10"
VERSION = I.VERSION + " | interfaz v10"
norm = norm_comun = norm_emparejar_v2 = norm_a02 = I.norm_v10   # un solo normalizador
key = I.key
GIVENK = I.GIVENK10


def texto(url, titulo): return I.texto(url, titulo, MODO)
def preparar_casos(casos): return I.preparar_casos(casos, MODO)
def info_caso(prep, i): return I.info_caso(prep, i)
def emparejar(notas, prep, filtro_violencia=True): return I.emparejar(notas, prep, filtro_violencia)
def resumir_celda(h, fecha_caso, dias_ok=None): return I.resumir_celda(h, fecha_caso, dias_ok, MODO)
def fecha_de_mapa(bloque): return I.fecha_de_mapa(bloque, MODO)
def estado_celda(obs_estricta, y, incierta): return I.estado_celda(obs_estricta, y, incierta)
estado_celda_2025 = estado_celda
def ventana_cubierta(dias_ok, fecha_caso, a=-3, b=21): return I.ventana_cubierta(dias_ok, fecha_caso, a, b)
ventana_cubierta_2025 = ventana_cubierta
def estado_laultima(y, incierta, cubierta_ventana=True): return I.estado_laultima(y, incierta, cubierta_ventana, MODO)
# Una sola regla de verdad (los tres nombres de la v9 apuntan a ella).
def verdad_celda_2024(codigos, urls, n_cand, col="codigo_final"): return V.z_interfaz(codigos, urls=urls, n_cand=n_cand)
def verdad_relectura_2025(codigos, leidas): return V.z_interfaz(codigos, leidas=leidas)
def verdad_reglas_2025(codigos, n_cand): return V.z_interfaz(codigos, n_cand=n_cand)
