# interfaz_v9.py: instrumento.py en modo v9 con la interfaz de la batería. Debe fallar exactamente en las mismas pruebas que la copia
# fiel de la batería (fallos_conocidos_v9.txt): esa es la prueba de regresión del modo v9 frente a la suite.
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import instrumento as I
import verdad as V

MODO = "v9"
VERSION = I.VERSION + " | interfaz v9"
norm = norm_comun = norm_emparejar_v2 = norm_a02 = I.norm_v9
key = I.key
GIVENK = I.GIVENK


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
verdad_celda_2024 = V.verdad_v9_2024
verdad_relectura_2025 = V.verdad_v9_relectura_2025
verdad_reglas_2025 = V.verdad_v9_reglas_2025
