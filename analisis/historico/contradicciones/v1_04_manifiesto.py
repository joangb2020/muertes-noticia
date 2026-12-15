# V1, paso 04: arma MANIFIESTO_CANONICO.csv (cifras del resumen, de las tablas principales del artículo A y de la tabla de
# intervalos del suplemento) con su guion, salida, máscara, unidad de remuestreo, réplicas y fecha de la salida.
# Comprueba contra reanalisis/cifras_canonicas.csv las cifras que tienen clave allí. Solo lectura fuera de V1.
# Uso: python -I -X utf8 v1_04_manifiesto.py
import csv, datetime, os
MN = "<raiz_de_trabajo>/"
R = MN + "<carpeta_de_estudios>/"
F9 = R + "reanalisis/"
OUT = R + "verificaciones/contradicciones/MANIFIESTO_CANONICO.csv"
canon = {r["clave"]: r for r in csv.DictReader(open(F9 + "cifras_canonicas.csv", encoding="utf-8"))}

def fecha(rel):
    p = MN + rel
    return datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime("%Y-%m-%d %H:%M") if os.path.exists(p) else "no hallado"

def chk(clave, esperado, tol=0.051):
    v = float(canon[clave]["valor"]); assert abs(v - esperado) <= tol, (clave, v, esperado); return clave

C08 = ("<carpeta_de_estudios>/reanalisis/08_cifras_canonicas.py", "<carpeta_de_estudios>/reanalisis/salidas/08_cifras.txt")
C06 = ("<carpeta_de_estudios>/reanalisis/06_flujo_lectura.py", "<carpeta_de_estudios>/reanalisis/salidas/06_flujo_lectura.txt")
C07 = ("<carpeta_de_estudios>/reanalisis/07_direccion_error.py", "<carpeta_de_estudios>/reanalisis/salidas/07_direccion_error.txt")
CNUL = ("<carpeta_de_estudios>/reanalisis/01_nulo_familia.R + 02_familia_tabla.R", "<carpeta_de_estudios>/reanalisis/tablas/familia_simetrica_contrastes.csv")
CCER = ("<carpeta_de_estudios>/reanalisis/03_cercania.R", "<carpeta_de_estudios>/reanalisis/salidas/03_cercania.txt")
CMOD = ("<carpeta_de_estudios>/reanalisis/05_modelos_validacion.R", "<carpeta_de_estudios>/reanalisis/salidas/05_modelos.txt")
CESC = ("<carpeta_de_estudios>/marco_ampliado/f09_escalera.py", "<carpeta_de_estudios>/marco_ampliado/escalera.csv")
CCAP = ("entrega_v14 (c11, p3 estimadores; no recalculado por F9 salvo Chao)", "entrega_v14/data/c11/cifras_captura.csv")
CGOF = ("repositorio_pipeline (modelos, bondad de ajuste)", "repositorio_pipeline/resultados/modelos/tabla_gof_larga.csv")
CPDET = ("<carpeta_de_estudios>/reanalisis/09_brechas_error_diferencial.py", "<carpeta_de_estudios>/reanalisis/salidas/09_brechas.txt")
CTER = ("articulo_2026-12/datos_nuevos/B_territorio_2026-12-11/t04_contrastes.py", "articulo_2026-12/datos_nuevos/B_territorio_2026-12-11/t04_contrastes.json")
CKAP = ("<carpeta_de_estudios>/reanalisis/06b_kappa.py", "<carpeta_de_estudios>/reanalisis/salidas/06b_kappa.txt")
CF3 = ("<carpeta_de_estudios>/revision_de_ceros/f9_censo_cuerpos.py", "<carpeta_de_estudios>/revision_de_ceros/f9_salida.txt")

ORIG, SIM, NA = "original (255 sin observar)", "simétrica de El Heraldo (288 sin observar)", "no aplica"
filas = []
def f(lugar, cifra, valor, fuente, mascara=NA, unidad=NA, replicas=NA, clave="", estado="vigente", nota=""):
    filas.append(dict(lugar=lugar, cifra=cifra, valor=valor, guion=fuente[0], salida=fuente[1], mascara=mascara,
                      unidad_remuestreo=unidad, replicas=replicas, fecha_salida=fecha(fuente[1]), clave_canonica=clave,
                      estado_en_F11=estado, nota=nota))

# --- Resumen (a0_resumen.tex)
f("resumen", "víctimas del núcleo", "418", C08, clave=chk("victimas", 418))
f("resumen", "víctimas sin nota localizada (protocolo)", "64 (15,3 %)", C08, ORIG, clave=chk("sinNota", 64))
f("resumen", "celdas sin observar", "255", C08, ORIG, clave=chk("sinObservar", 255))
f("resumen", "cota inferior por completaciones", "28", C08, ORIG, clave=chk("cotaInferior", 28))
f("resumen", "escenarios de error de lectura", "53 a 68", C07, ORIG, nota="sin tocar celdas sin observar; con ellas 25 a 68")
f("resumen", "sin nota en el marco M6", "38 (9,1 %)", CESC, nota="escenario de fuentes y búsqueda ampliadas; sin cota inferior propia (extremo 0)")
f("resumen", "cercanía: aristas de los dos diarios en su región", "44 de 156 (28,2 %)", CCER, SIM, clave=chk("cercPctAristas", 28.2))
f("resumen", "cercanía: esperado por el nulo", "13,4 % (media 20,9 aristas)", CNUL, SIM, "no aplica (nulo)", "20 000 redes, 4 cadenas de 5 000", clave=chk("cercPctAristasNulo", 13.4))
f("resumen", "captura y recaptura: rango de estimadores", "6,1 a 96,3", CCAP, "celdas sin observar como cero", nota="Mt 6,1; Rasch 96,3; Chao 52,3 reproducido por F9")
# --- Tabla 1 (a2_datos.tex, tab:flujo)
f("Tabla 1", "pares candidatos", "21 477", C06, clave=chk("paresCandidatos", 21477))
f("Tabla 1", "notas candidatas distintas", "6 539", C06, clave=chk("notasCandidatas", 6539))
f("Tabla 1", "sin leer: archivo de Internet no bajado", "2 210", ("V1 v1_01_flujo.py", "<carpeta_de_estudios>/verificaciones/contradicciones/v1_01_flujo_LOCAL.txt"))
f("Tabla 1", "sin leer: otros (rótulo actual «celda ya confirmada con un 1»)", "1 728 = 1 372 en celdas que ya tienen nota + 260 en celdas sin observar (sin archivo o sin decidir) + 96 en ceros por corte", ("V1 v1_01_flujo.py", "<carpeta_de_estudios>/verificaciones/contradicciones/v1_01_flujo_LOCAL.txt"), estado="rótulo incorrecto", nota="los 7 con texto sin leer están dentro de los 1 728: la tabla los suma dos veces (2 210 + 1 728 + 7 = 3 945 frente a 3 938)")
f("Tabla 1", "pares leídos por el lector de reglas", "17 539", C06, clave=chk("paresLeidos", 17539))
f("Tabla 1", "leídos también por el segundo lector", "4 286", C06, clave=chk("paresLectorB", 4286))
f("Tabla 1", "leídos solo por el lector de reglas", "13 253 = 12 704 de la búsqueda ampliada (fuente cuerpo) + 549 de la copia del archivo de Internet", ("V1 v1_01_flujo.py", "<carpeta_de_estudios>/verificaciones/contradicciones/v1_01_flujo_LOCAL.txt"), clave=chk("paresSoloLectorA", 13253), estado="descripción incompleta", nota="código final: 13 222 en 0 y 31 en X; 1 764 de los 13 253 son de solo titular")
f("Tabla 1", "desacuerdos (cuatro códigos)", "769", C06, clave=chk("desacuerdos", 769))
f("Tabla 1", "con código final del adjudicador", "390 (A 232, B 113, otro 45)", C06, clave=chk("adjudicadosConCodigoFinal", 390))
f("Tabla 1", "desacuerdos sin código final", "375 (356 sin adjudicar, 19 pendientes del archivo)", C06, clave=chk("leidosSinCodigoFinal", 375), nota="4 313 pares sin código final en total = 375 leídos + 3 938 no leídos")
f("Tabla 1", "códigos finales 1; M; 0; X", "1 373; 31; 15 646; 114", C06, clave=chk("paresCodigoUno", 1373))
f("Tabla 1", "pares en 1 por acuerdo; adjudicador; archivo", "1 277; 56; 40", C07)
f("Tabla 1", "celdas; con nota; ceros leído, sin candidatas, corte; sin archivo, sin decidir", "4 598; 1 075; 2 193, 975, 100; 209, 46", C08, ORIG, clave=chk("celdasNota", 1075))
# --- Tabla 3 (a4_cifra.tex, tab:marcos)
for paso, v in (("M1", "64 (15,3)"), ("M2", "63 (15,1)"), ("M3", "47 (11,2)"), ("M4", "43 (10,3)"), ("M5", "40 (9,6)"), ("M6", "38 (9,1); 35 si X fueran nota; 24 si además titulares y no leídas")):
    f("Tabla 3", f"sin nota en el marco {paso}", v, CESC, nota="escenarios acumulados de fuentes y búsqueda (V3 revisa el protocolo de cada paso)")
# --- Tabla 4 (a5_red.tex, tab:contrastes), máscara simétrica, 20 000 redes
for nom, v, k in (("NODF todos los pares", "56,21 frente a 56,97; z −2,6; p 0,017", "redNodfVictimaP"),
                  ("NODF entre medios", "68,33 frente a 61,99; z 1,7; p 0,0044", ""),
                  ("asortatividad", "−0,267 frente a −0,290; p 0,064", ""),
                  ("modularidad (mejor de cinco)", "0,251 frente a 0,244; p 0,034", ""),
                  ("homofilia por hecho", "0,0022 frente a 0,0018; z 6,8; p 0,0001", ""),
                  ("homofilia por región", "0,233 frente a 0,223; z 7,3; p 0,0001", ""),
                  ("cercanía regional", "44 frente a 20,9; z 7,7; p 0,0001", "redCercaniaZ"),
                  ("homofilia por región sin los dos regionales", "0,2346 frente a 0,2304; z 3,3; p 0,0021", ""),
                  ("homofilia por rol", "0,720 frente a 0,724; p 0,30", ""),
                  ("homofilia por sector", "0,212 frente a 0,209; p 0,20", ""),
                  ("solo alternativos", "7 frente a 2,6; p 0,025", ""),
                  ("S (suma de z² frente al nulo de grados)", "108,8 frente a 55,0; z 3,8; p 0,0041", "")):
    f("Tabla 4", nom, v, CNUL, SIM, "no aplica (nulo)", "20 000 redes, 4 cadenas de 5 000, calentamiento 3 000, cada 30 pasos", clave=k)
f("Tabla 4 (texto)", "prueba global", "16 de 24 con p < 0,05; nulo: media 1,1, p95 4, máximo 10", CNUL, SIM, "no aplica (nulo)", "20 000 redes")
# --- Tabla 5 (a6_modelos.tex, tab:gof)
f("Tabla 5", "bondad de ajuste M0 a M4h (sin nota, seis o más, NODF, coincidencia, asociación)", "ver tabla; observado 64, 43, 56,7, 0,98, 898", CGOF, ORIG, "no aplica (simulación sin reajuste)", "500 redes por modelo", estado="máscara original; sin reajuste", nota="NODF 56,7 es de la máscara original; con la simétrica 56,21")
f("§6 Predicción", "AUC por hechos completos", "promedio por pliegue: M1 y M2 0,807, M4h 0,812; agrupado: 0,796 y 0,807", CMOD, ORIG, "hechos (pliegues fijos)", "10 pliegues; diferencias con 1 000 remuestreos de hechos, semilla 20261214", estado="mezcla escalas", nota="las diferencias pareadas (0,0002 y 0,010) son del AUC agrupado, no del promedio por pliegue")
f("§6 Predicción", "log-verosimilitud predictiva de fila, M2 − M1", "+199 (141 a 262)", CMOD, ORIG, "hechos", "1 000", nota="M2 (medio y propensión) frente a M1 (medio); no es un modelo de hecho y región")
# --- Tabla S1 (s1_incertidumbre.tex, s:tab:incertidumbre)
f("Tabla S1", "cifra central", "28 a 64", C08, ORIG, "ninguna (cotas)", "no aplica")
f("Tabla S1", "brecha PDET", "9,1 puntos (1,2 a 17,0)", CPDET, ORIG, "municipios (207)", "5 000, semilla 20261216", clave=chk("pdetBrecha", 9.1), nota="por hechos: 2,3 a 16,2 (B_territorio); permutación 10 000, p 0,024")
f("Tabla S1", "contrastes de red", "ver Tabla 4", CNUL, SIM, "no aplica (nulo)", "20 000 redes en 4 cadenas de 5 000 para los 25 contrastes; comprobación con la cadena de lazos, 2 000", estado="DESFASADO en S1 (dice 1 000, 500, 300 y 5 000)")
f("Tabla S1", "cercanía, modelo condicional", "OR 9,1 (4,98 a 17,6)", CCER, SIM, "hechos (cada copia de un hecho es un estrato propio)", "1 000, semilla 20261212", clave=chk("cercORsupHechos", 17.6), estado="DESFASADO en S1 (dice víctimas, 200)", nota="por víctimas, 200 réplicas: 5,24 a 15,5 (sensibilidad); Wald 5,02 a 16,5; máscara original 8,98 (5,08 a 16,8)")
f("Tabla S1", "área bajo la curva fuera de muestra", "diferencias pareadas M2 − M1 0,0002 (−0,0003 a 0,0007); M4h − M2 0,010 (−0,002 a 0,023)", CMOD, ORIG, "hechos", "1 000, semilla 20261214", estado="DESFASADO en S1 (dice 200)")
f("Tabla S1", "kappa del lector B frente al de reglas", "0,851 (0,801 a 0,894); cuatro códigos 0,670 (0,584 a 0,763)", CKAP, NA, "hechos", "2 000, semilla 20261217", clave=chk("kappaBinarioSup", 0.894, 0.001), estado="falta en S1")
f("Tabla S1", "revisión de ceros: muestra", "3 de 264 (0,95 %; 0,16 a 3,0 %); sin búsqueda en cuerpos 0 de 264 (superior 1,7 %, Kish 211,8)", CF3, ORIG, "diseño estratificado (33 estratos)", "no aplica", estado="falta en S1")
f("Tabla S1", "bondad de ajuste de modelos", "500 redes simuladas por modelo, sin reajuste", CGOF, ORIG, "no aplica", "500")
with open(OUT, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(filas[0].keys())); w.writeheader(); w.writerows(filas)
print("filas:", len(filas), "->", OUT)
