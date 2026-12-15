"""Guion del video v6: el orden, los nombres y las cifras del artículo corto (articulo/corto).

Escribe:
- guion_v6.json: escenas con sus frases (subtítulo «texto», lectura «locucion», «fuente» y «cifras») y tiempos
  PROVISIONALES estimados con la tasa de habla medida en la 5.1 (18,36 caracteres de locución por segundo, ya con el
  atempo 1,08); sincroniza_voz_v6.py los reemplaza por los del audio real.
- ..\\locucion_v6.json: una entrada por escena con el texto que se envía al servicio de voz (solo la locución: cifras
  agregadas y nombres de medios; nada personal) y el nombre de archivo esperado en ..\\voz_v6\\.
El subtítulo dice lo mismo que la voz, con las cifras en dígitos y coma decimal. En la locución se escribe como se dice:
«Indepás», «ene o de efe» (NODF), «Jolm» (Holm), «valor pe», «zeta» y «ods».
«cifras» de cada frase: pares (clave del registro, texto dicho y escrito); comprobar_cifras_v6.py los compara con
cifras/cifras.csv y resultados/cifras_generadas/cifras_sensibilidad.csv. Las cifras que solo se
escriben en pantalla se comprueban en datos_v6.py (agregados_v6.json) y se listan en comprobar_cifras_v6.py.
Uso: python -I -X utf8 guion_v6_base.py
"""
import json, os

A = os.path.dirname(os.path.abspath(__file__))
CPS = 18.36          # caracteres de locución por segundo en la 5.1 (179,2 s de voz para 3 289 caracteres, atempo 1,08)
LEAD = 0.4

# Desde el dictamen externo del 2026-12-15: la locución es el texto exacto del dictamen y cada «frase» es un bloque de
# subtítulo (hasta 84 caracteres, dos renglones de unos 42; cortes por sintaxis). Cada escena dura lo asignado en el
# dictamen («Asignar s»), o más si la voz no cabe; «lead» es la pausa antes de la voz (e09 enseña primero las proporciones).
ASIGNAR = {"e01": 13, "e02": 10, "e03": 17, "e04": 10, "e05": 29, "e06": 16, "e07": 15, "e08": 27, "e09": 23,
           "e10": 16, "e11": 15, "e12": 13}
LEADS = {"e09": 4.2}

# (clave, clase, num, rótulo, frases [(subtítulo, locución, fuente, [(clave, texto)])], cola mínima en segundos)
E = [
 ("e01", "E01Pregunta", "01", "La pregunta", [
   ("Indepaz registra asesinatos de líderes sociales y firmantes de paz en Colombia.",
    "Indepás registra asesinatos de líderes sociales y firmantes de paz en Colombia.",
    "introducción del corto", []),
   ("En 2024 y 2025 se cuentan 418 víctimas distintas.",
    "En dos mil veinticuatro y dos mil veinticinco se cuentan cuatrocientas dieciocho víctimas distintas.",
    "\\nVic (introducción del corto)", [("nVic", "418")]),
   ("¿Para cuántas no se localiza una nota?",
    "¿Para cuántas no se localiza una nota?", "introducción del corto", [])], 0.7),
 ("e02", "E02Matriz", "02", "La matriz", [
   ("Cada celda cruza una víctima con uno de once medios digitales.",
    "Cada celda cruza una víctima con uno de once medios digitales.",
    "\\cifMedios (once); sección 2.1 del corto", []),
   ("Verde indica nota localizada. Gris, cero según el protocolo. Ámbar, dato faltante.",
    "Verde indica nota localizada. Gris, cero según el protocolo. Ámbar, dato faltante.",
    "Figura 1 y sección 2.1 del corto", [])], 0.8),
 ("e03", "E03Cifra", "03", "La cifra y su intervalo", [
   ("Hay 64 víctimas sin nota localizada bajo el protocolo.",
    "Hay sesenta y cuatro víctimas sin nota localizada bajo el protocolo.",
    "\\nSinNota", [("nSinNota", "64")]),
   ("Para 36 faltan datos.",
    "Para treinta y seis faltan datos.",
    "\\cifSinNotaConSinObservar", [("cifSinNotaConSinObservar", "36")]),
   ("Si apareciera una nota para cada una de ellas, quedarían 28.",
    "Si apareciera una nota para cada una de ellas, quedarían veintiocho.",
    "\\nCotaInf (Ecuación 2)", [("nCotaInf", "28")]),
   ("Si no apareciera ninguna, seguirían siendo 64. Son límites de identificación.",
    "Si no apareciera ninguna, seguirían siendo sesenta y cuatro. Son límites de identificación.",
    "\\nSinNota; Tabla 1 del corto", [("nSinNota", "64")])], 1.0),
 ("e04", "E04Sensibilidad", "04", "Cuánto puede moverse", [
   ("Al cambiar las reglas de lectura, el recuento va de 53 a 68.",
    "Al cambiar las reglas de lectura, el recuento va de cincuenta y tres a sesenta y ocho.",
    "\\escAbajo, \\escArriba (Figura 4 del corto)", [("cifEscenarioAbajoMin", "53"), ("cifEscenarioArribaMax", "68")]),
   ("Con los faltantes, de 23 a 68.",
    "Con los faltantes, de veintitrés a sesenta y ocho.",
    "\\senEscenarioMinimo (Figura 4 del corto)", [("senEscenarioMinimo", "23"), ("cifEscenarioArribaMax", "68")])], 1.0),
 ("e05", "E05Nodf", "05", "El anidamiento", [
   ("El grado cuenta conexiones. El NODF mide anidamiento.",
    "El grado cuenta conexiones. El ene o de efe mide anidamiento.", "sección 2.2 del corto", []),
   ("¿Qué fracción de la lista más corta está en la más larga?",
    "¿Qué fracción de la lista más corta está en la más larga?", "sección 2.2 del corto", []),
   ("Los dos medios de la segunda víctima están entre los tres de la primera. Dos de dos.",
    "Los dos medios de la segunda víctima están entre los tres de la primera. Dos de dos.",
    "Figura 2a del corto; juguete_matriz.csv", []),
   ("Los empates de grado aportan cero. Se excluyen los nodos aislados.",
    "Los empates de grado aportan cero. Se excluyen los nodos aislados.", "Figura 2a del corto", []),
   ("Al promediar los 27 pares y multiplicar por 100, resulta 60,19.",
    "Al promediar los veintisiete pares y multiplicar por cien, resulta sesenta coma diecinueve.",
    "\\jugNodfObs; 6 + 21 pares recalculados en datos_v6.py", [("jugNodfObs", "60,19")]),
   ("24 matrices con esos grados alcanzan ese máximo.",
    "Veinticuatro matrices con esos grados alcanzan ese máximo.",
    "\\jugLlegan (de \\jugMatrices en pantalla)", [("jugLlegan", "24")])], 1.4),
 ("e06", "E06Grados", "06", "Lo que producen los grados", [
   ("Se barajan las conexiones sin tocar los faltantes.",
    "Se barajan las conexiones sin tocar los faltantes.", "sección 2.2 del corto (nulo de márgenes fijos)", []),
   ("Fijar un solo lado subestima el anidamiento entre víctimas.",
    "Fijar un solo lado subestima el anidamiento entre víctimas.", "Figura 5a del corto (escalera)", []),
   ("Con los grados de cada víctima y de cada medio por año,",
    "Con los grados de cada víctima y de cada medio por año,", "Figura 5a del corto (escalera)", []),
   ("la media se acerca al valor observado.",
    "la media se acerca al valor observado.", "\\redNodfNulo frente a \\redNodfObs (en pantalla)", []),
   ("El contraste total no supera Holm.",
    "El contraste total no supera Jolm.", "\\redNodfP y p de Holm de nodf_v (en pantalla)", [])], 1.0),
 ("e07", "E07Encima", "07", "Por encima de los grados", [
   ("Ninguna de las 20 000 redes alcanza la coincidencia observada",
    "Ninguna de las veinte mil redes alcanza la coincidencia observada",
    "sección 3.4 del corto; \\nulB (0 de 20 000)", [("nulB", "20 000")]),
   ("por hecho o por región, ni la cercanía al diario.",
    "por hecho o por región, ni la cercanía al diario.", "sección 3.4 del corto", []),
   ("z mide la distancia en desviaciones estándar.",
    "Zeta mide la distancia en desviaciones estándar.", "sección 3.4 del corto", []),
   ("Solo la cercanía supera el doble de lo esperado.",
    "Solo la cercanía supera el doble de lo esperado.",
    "\\anioNucleoCercania frente a \\anioNucleoCercaniaMedia (en pantalla)", [])], 1.0),
 ("e08", "E08Holm", "08", "Comparaciones múltiples", [
   ("Con 25 pruebas aumenta el riesgo de falsas alarmas.",
    "Con veinticinco pruebas aumenta el riesgo de falsas alarmas.", "\\famN; sección 2.3 del corto", [("famN", "25")]),
   ("Bonferroni divide 0,05 entre 25. El límite común queda en 0,002.",
    "Bonferroni divide cero coma cero cinco entre veinticinco. El límite común queda en dos milésimas.",
    "\\famBonf", [("famN", "25"), ("famBonf", "0,002")]),
   ("Holm ordena los valores p de menor a mayor",
    "Jolm ordena los valores pe de menor a mayor", "sección 2.3 del corto", []),
   ("y divide 0,05 por el número de pruebas restantes. Se detiene al primer fallo.",
    "y divide cero coma cero cinco por el número de pruebas restantes. Se detiene al primer fallo.",
    "sección 2.3 del corto", []),
   ("Tres señales superan ambos ajustes. La cuarta depende del método de simulación.",
    "Tres señales superan ambos ajustes. La cuarta depende del método de simulación.",
    "Figura 5b; \\vdPSinRegMin y \\vdPSinRegMax frente a \\famHolmCuarto (en pantalla)", []),
   ("El análisis es exploratorio.",
    "El análisis es exploratorio.", "sección 3.4 del corto", [])], 1.2),
 ("e09", "E09Cercania", "09", "Cercanía regional", [
   ("Para una misma víctima, la coincidencia regional se asocia",
    "Para una misma víctima, la coincidencia regional se asocia", "sección 3.5 del corto", []),
   ("con una razón de odds de 9,1, ajustada por medio.",
    "con una razón de ods de nueve coma uno, ajustada por medio.",
    "\\cifCercOR (forma condicional; sección 3.5 del corto)", [("cifCercOR", "9,1")]),
   ("Se remuestrean hechos completos con reemplazo y se reajusta el modelo 1 000 veces.",
    "Se remuestrean hechos completos con reemplazo y se reajusta el modelo mil veces.",
    "\\cercBoot", [("cercBoot", "1 000")]),
   ("El 95 % central va de 5,0 a 17,6, por encima de 1, referencia de igualdad.",
    "El noventa y cinco por ciento central va de cinco a diecisiete coma seis, por encima de uno, referencia de igualdad.",
    "\\cercORInfHechos, \\cifCercORsupHechos; Tabla 1 del corto", [("cercORInfHechos", "5,0"), ("cifCercORsupHechos", "17,6")])], 1.0),
 ("e10", "E10Mixta", "10", "La logística mixta", [
   ("Sin heterogeneidad se simulan unas 17 víctimas",
    "Sin heterogeneidad se simulan unas diecisiete víctimas", "\\gofMunoSinNota (17,1)", [("gofMunoSinNota", "unas 17")]),
   ("sin nota localizada bajo el protocolo. Con ella, unas 72.",
    "sin nota localizada bajo el protocolo. Con ella, unas setenta y dos.",
    "\\gofMdosSinNota (71,7)", [("gofMdosSinNota", "unas 72")]),
   ("La banda central de 500 simulaciones incluye el recuento,",
    "La banda central de quinientas simulaciones incluye el recuento,",
    "\\gofB; banda \\gofMdosSinNotaLo a \\gofMdosSinNotaHi frente a \\nSinNota (en pantalla)", [("gofB", "500")]),
   ("pero el modelo subestima la coincidencia dentro del hecho.",
    "pero el modelo subestima la coincidencia dentro del hecho.",
    "sección 3.6 del corto (\\cifCoincidenciaFilaIgual de \\cifParesVictimasMismoHecho en pantalla)", [])], 1.0),
 ("e11", "E11Captura", "11", "Captura y recaptura", [
   ("En captura y recaptura, cada medio es una lista.",
    "En captura y recaptura, cada medio es una lista.", "sección 2.4 del corto", []),
   ("Hay notas para 354 víctimas. ¿Cuántas faltarían?",
    "Hay notas para trescientas cincuenta y cuatro víctimas. ¿Cuántas faltarían?",
    "\\nConNota", [("nConNota", "354")]),
   ("Según el modelo, de 6 a 96.",
    "Según el modelo, de seis a noventa y seis.",
    "\\capMt (6,1), \\capRasch (96,3)", [("capMt", "6"), ("capRasch", "96")]),
   ("Cuatro de siete intervalos incluyen el recuento.",
    "Cuatro de siete intervalos incluyen el recuento.", "Figura 6b (4 de 7)", [])], 1.0),
 ("e12", "E12Cierre", "12", "Lo que se sostiene", [
   ("Quedan 64 víctimas sin nota localizada bajo el protocolo.",
    "Quedan sesenta y cuatro víctimas sin nota localizada bajo el protocolo.",
    "\\nSinNota", [("nSinNota", "64")]),
   ("La cercanía regional destaca incluso al fijar los grados.",
    "La cercanía regional destaca incluso al fijar los grados.", "resumen del corto", []),
   ("En captura y recaptura importa cómo se modelan las diferencias entre víctimas.",
    "En captura y recaptura importa cómo se modelan las diferencias entre víctimas.", "resumen y discusión del corto", [])], 1.3),
 ("e13", "E13Final", "", "", [], 3.6),
]

escenas, loc = [], []
for clave, clase, num, rot, frases, cola in E:
    total_c = sum(len(lec) for _, lec, _, _ in frases)
    dvoz = total_c / CPS
    lead = LEADS.get(clave, LEAD)
    t, fr = lead, []
    for sub, lec, fu, cif in frases:
        d = dvoz * len(lec) / total_c
        fr.append({"t": round(t, 2), "fin": round(t + d + 0.2, 2), "texto": sub, "locucion": lec, "fuente": fu,
                   "cifras": [list(x) for x in cif]})
        t += d
    for a_, b_ in zip(fr, fr[1:]):                 # cada bloque termina antes de que empiece el siguiente
        a_["fin"] = min(a_["fin"], round(b_["t"] - 0.1, 2))
    asig = ASIGNAR.get(clave, 0)
    dur = round(max(asig, lead + dvoz + cola), 2) if frases else cola
    escenas.append({"clave": clave, "clase": clase, "num": num, "rotulo": rot, "dur": dur, "cola": cola, "lead": lead,
                    "asignar": asig, "frases": fr})
    if frases:
        loc.append({"escena": clave, "archivo": f"voz_v6/{clave}.mp3", "texto": " ".join(f["locucion"] for f in fr),
                    "frases": [f["locucion"] for f in fr]})
for e in escenas:
    for f in e["frases"]:
        assert len(f["texto"]) <= 86, (e["clave"], len(f["texto"]), f["texto"])
        assert "—" not in f["texto"] + f["locucion"] and "_" not in f["texto"], f["texto"]
G = {"titulo": "¿Qué muertes son noticia? Video v6", "voz": {"servicio": "edge-tts", "voz": "es-CO-GonzaloNeural", "atempo": 1.08},
     "nota": f"Tiempos provisionales estimados a {CPS} caracteres por segundo (tasa de la 5.1); sincroniza_voz_v6.py los "
             "reemplaza por los del audio real.", "escenas": escenas}
json.dump(G, open(os.path.join(A, "guion_v6.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"voz": G["voz"], "instrucciones": "Una pista mp3 por escena con el campo «texto»; guardar como «archivo» dentro de "
           "video_v6. Los números ya van escritos como se leen. La escena e13 no lleva voz.", "escenas": loc},
          open(os.path.join(A, "..", "locucion_v6.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
tot = sum(e["dur"] for e in escenas)
print(f"total estimado {tot:.1f} s; caracteres de locución {sum(len(l['texto']) for l in loc)}; frases {sum(len(e['frases']) for e in escenas)}")
print(" ".join(f"{e['clave']}={e['dur']}" for e in escenas))
