"""Guion de la versión 5.1: 64 (15,3 %) con sus cotas como cifra del protocolo; 53 (cota 17) al sumar la capa regional;
38 (9,1 %) solo como escenario acumulado de fuentes y búsqueda; frases corregidas; escena corta de masacres.

Escribe:
- guion.json: escenas con sus frases (subtítulo «texto», lectura «locucion», «fuente») y tiempos PROVISIONALES
  estimados a 15 caracteres por segundo de locución; sincroniza_voz.py los reemplaza por los del audio real.
- ..\\locucion.json: una entrada por escena con el texto que se envía al servicio de voz (las frases de la escena,
  una tras otra) y el nombre de archivo esperado en ..\\voz\\.
El subtítulo dice lo mismo que la voz, con las cifras en dígitos y coma decimal. En la locución, «Indepaz» se escribe
«Indepás», «PDET» se escribe «pedet» y «odds» se escribe «ods», como se dicen.
Cifras: manifiesto de cifras del estudio (64, 28, 38, 44 de 156, 13,4 %), contraste de marco con el protocolo
de cada capa (53, cota 17), análisis de masacres (14 de 154; 2,69; 3,50, 3,46 y 0,76), suplemento, sección del
texto (9 a 18 puntos), perfil del escenario acumulado y diapositivas de la exposición.
Uso: python -I -X utf8 guion_base.py
"""
import json, os

A = os.path.dirname(os.path.abspath(__file__))
MANI = "manifiesto de cifras"
FU_ESC = "escenarios acumulados de fuentes y búsqueda; " + MANI + " (38, escenario acumulado, sin cota propia)"
FU_PERFIL = "perfil del escenario acumulado"
FU_MARCO = "contraste de marco con el protocolo de cada capa (53 = 12,7 %, cota 17 = 4,1 %)"
FU_RED = "reanálisis de la red (nulo de márgenes fijos); " + MANI
FU_MAS = "análisis de masacres (base, red y contraste por tipo de medio); " + MANI + " (tabla de masacres del suplemento)"

# (clave, clase, num, rótulo, frases [(subtítulo, locución, fuente)], cola en segundos tras la última frase)
E = [
 ("e01", "E01Pregunta", "01", "La pregunta", [
   ("Indepaz lista a los líderes sociales y firmantes de paz asesinados en Colombia.",
    "Indepás lista a los líderes sociales y firmantes de paz asesinados en Colombia.", "diapositiva 1"),
   ("Entre 2024 y 2025 son 418. ¿Cuáles llegaron a la prensa?",
    "Entre dos mil veinticuatro y dos mil veinticinco son cuatrocientas dieciocho. ¿Cuáles llegaron a la prensa?",
    "diapositivas 1 y 3")], 0.6),
 ("e02", "E02Red", "02", "La red", [
   ("Las buscamos en el archivo de once medios digitales.",
    "Las buscamos en el archivo de once medios digitales.", "diapositiva 1"),
   ("Cada víctima frente a cada medio es una celda: 4 598.",
    "Cada víctima frente a cada medio es una celda: cuatro mil quinientas noventa y ocho.", "diapositiva 4"),
   ("Si hay al menos una nota localizada, hay arista: 1 075.",
    "Si hay al menos una nota localizada, hay una arista: mil setenta y cinco.", "diapositiva 4")], 0.8),
 ("e03", "E03Cifra", "03", "Los once medios", [
   ("En los once medios, 64 quedan sin nota localizada: el 15,3 %.",
    "En los once medios, sesenta y cuatro quedan sin nota localizada: el quince coma tres por ciento.", MANI + " (64)"),
   ("A 36 de ellas les falta algún archivo sin observar.",
    "A treinta y seis de ellas les falta algún archivo sin observar.", "diapositiva 9"),
   ("Por eso, en los once medios, la cifra va de 6,7 % a 15,3 %.",
    "Por eso, en los once medios, la cifra va del seis coma siete al quince coma tres por ciento.", MANI + " (cota 28)")], 0.6),
 ("e04", "E04Escalera", "04", "Fuentes y búsqueda", [
   ("Leer más a fondo la bajó de 77 a 65; el último paso, a 64.",
    "Leer más a fondo la bajó de setenta y siete a sesenta y cinco; el último paso, a sesenta y cuatro.",
    "diapositiva 10 (77, 65, 64)"),
   ("Al sumar la capa regional de la base quedan 53, con una cota de 17 por lo no observado.",
    "Al sumar la capa regional de la base quedan cincuenta y tres, con una cota de diecisiete por lo no observado.", FU_MARCO),
   ("Con catálogos externos, archivo web y medios locales, el escenario acumulado llega a 38: el 9,1 %, sin cota propia.",
    "Con catálogos externos, archivo web y medios locales, el escenario acumulado llega a treinta y ocho: el nueve coma uno por ciento, sin cota propia.",
    FU_ESC)], 1.6),
 ("e04b", "E04bQuienes", "05", "El escenario de 38", [
   ("En ese escenario, en los municipios PDET sigue sin nota localizada el 13,2 %; en los demás, el 4,5 %.",
    "En ese escenario, en los municipios pedet sigue sin nota localizada el trece coma dos por ciento; en los demás, el cuatro coma cinco.",
    FU_PERFIL),
   ("En las capitales, el 3,5 %; fuera de ellas, el 10,0 %. Ninguna murió en un hecho con varias víctimas.",
    "En las capitales, el tres coma cinco; fuera de ellas, el diez. Ninguna murió en un hecho con varias víctimas.", FU_PERFIL)], 0.8),
 ("e05", "E05Limites", "06", "Límites", [
   ("Prensa y lista no son independientes: aproximadamente un tercio de las notas menciona a Indepaz.",
    "La prensa y la lista no son independientes: aproximadamente un tercio de las notas menciona a Indepás.", "diapositiva 22 (34,8 %)"),
   ("Puede haber notas que el instrumento no halló: se revisan los ceros y se suman medios.",
    "Y puede haber notas que el instrumento no halló: por eso se revisan los ceros y se suman medios.",
    "diapositivas 44, 45 y 58; revisión de ceros (22 celdas, 0,67 %) y escenario de 61")], 0.8),
 ("e06", "E06Azar", "07", "Frente al azar", [
   ("En la red de los once medios, ¿y si la cobertura fuera al azar?",
    "En la red de los once medios, ¿y si la cobertura fuera al azar?", "diapositiva 41"),
   ("Habría 22 víctimas sin nota y 10 muy cubiertas.",
    "Habría veintidós víctimas sin nota y diez muy cubiertas.", "diapositiva 41; reproducido con datos_video.py (2 000 redes)"),
   ("Hay 64 y 43: unas muertes son mucho más noticia que otras.",
    "Hay sesenta y cuatro y cuarenta y tres: unas muertes son mucho más noticia que otras.", "diapositivas 41 y 42"),
   ("Sobre los grados persisten dos señales: el mismo hecho y la región.",
    "Sobre los grados persisten dos señales: el mismo hecho y la región.", FU_RED + " (Tabla 5: hecho z 6,8; región z 7,3)")], 0.8),
 ("e07", "E07Cercania", "08", "Cercanía", [
   ("Una es la cercanía regional.", "Una es la cercanía regional.", FU_RED),
   ("De 156 enlaces víctima y medio de los dos diarios, 44 van a víctimas de su región: el 28,2 %.",
    "De ciento cincuenta y seis enlaces víctima y medio de los dos diarios, cuarenta y cuatro van a víctimas de su región: el veintiocho coma dos por ciento.",
    FU_RED + " (44 de 156)"),
   ("Con los mismos grados se esperaría el 13,4 %.",
    "Con los mismos grados se esperaría el trece coma cuatro.", FU_RED + " (20 000 redes; razón de odds 9,1, de 5,0 a 17,6)")], 1.4),
 ("e08", "E08Palabras", "09", "El texto como red", [
   ("Ahora el texto como red: cada palabra es un nodo.",
    "Ahora el texto como red: cada palabra es un nodo.", "diapositiva 33"),
   ("Dos palabras se unen si aparecen juntas más de lo que daría el azar.",
    "Dos palabras se unen si aparecen juntas más de lo que daría el azar.", "diapositiva 33"),
   ("Una comunidad es un grupo de palabras muy unidas entre sí. Salen seis.",
    "Una comunidad es un grupo de palabras muy unidas entre sí. Salen seis.",
    "diapositiva 33 (modularidad 0,482; hasta 0,271 en redes recableadas)"),
   ("Las notas de firmantes usan más el vocabulario del conflicto armado: de 9 a 18 puntos más, según cómo se defina.",
    "Las notas de firmantes usan más el vocabulario del conflicto armado: de nueve a dieciocho puntos más, según cómo se defina.",
    "suplemento, sección del texto (brecha de 9 a 18 puntos según la definición); 34 % frente a 16 % con la comunidad de la figura")], 1.0),
 ("e09", "E09Notas", "10", "El hecho manda", [
   ("¿Qué acerca a dos notas? Sobre todo, el hecho que cuentan.",
    "¿Qué acerca a dos notas? Sobre todo, el hecho que cuentan.", "diapositivas 31 y 32"),
   ("Cerca del 40 % de sus vecinos cuenta el mismo hecho; al azar, menos del 1 %.",
    "Cerca del cuarenta por ciento de sus vecinos cuenta el mismo hecho; al azar, menos del uno.",
    "diapositiva 31; datos_mapa_semantico.json (40,9 % frente a 0,8 %)"),
   ("Compartir hecho se asocia más con parecerse que compartir medio.",
    "Compartir hecho se asocia más con parecerse que compartir medio.", "diapositivas 31, 32 y 58")], 1.0),
 ("e09b", "E09bMasacres", "11", "Masacres", [
   ("En la lista hay 154 masacres de 2024 y 2025; con la misma red, 14 quedan sin nota localizada.",
    "En la lista hay ciento cincuenta y cuatro masacres de dos mil veinticuatro y dos mil veinticinco; con la misma red, catorce quedan sin nota localizada.",
    FU_MAS + " (14 de 154, 9,1 %)"),
   ("Frente al asesinato de un líder o firmante, la razón de odds es 2,69.",
    "Frente al asesinato de un líder o firmante, la razón de ods es dos coma sesenta y nueve.",
    FU_MAS + " (2,69; 2,10 a 3,45)"),
   ("Unas tres veces y media en comerciales y regionales; sin brecha en los alternativos.",
    "Unas tres veces y media en comerciales y regionales; sin brecha en los alternativos.",
    FU_MAS + " (3,50; 3,46; 0,76 con 0,44 a 1,31)")], 1.4),
 ("e10", "E10Sigue", "12", "Lo que sigue", [
   ("Lo que sigue: los grupos armados, como tercer modo de la red.",
    "Lo que sigue: los grupos armados, como tercer modo de la red.", "diapositiva 56"),
   ("Y un registro oficial de muertes, que no nace de la prensa.",
    "Y un registro oficial de muertes, que no nace de la prensa.", "diapositiva 22")], 1.0),
 ("e11", "E11Cierre", "13", "Lo que se sostiene", [
   ("Tres cosas se sostienen.", "Tres cosas se sostienen.", "diapositiva 58 con las cifras del manifiesto"),
   ("Bajo el protocolo, 64 víctimas, el 15,3 %, quedan sin nota localizada; 38 es un escenario ampliado.",
    "Bajo el protocolo, sesenta y cuatro víctimas, el quince coma tres por ciento, quedan sin nota localizada; treinta y ocho es un escenario ampliado.",
    MANI + " (64, cotas 28 a 64; 38 como escenario)"),
   ("Los grados explican el anidamiento; el hecho y la región son señales que persisten.",
    "Los grados explican el anidamiento; el hecho y la región son señales que persisten.", FU_RED),
   ("Aproximadamente un tercio de las notas menciona a Indepaz; compartir hecho se asocia más con parecerse que compartir medio.",
    "Aproximadamente un tercio de las notas menciona a Indepás; compartir hecho se asocia más con parecerse que compartir medio.",
    "diapositivas 22 y 58")], 2.0),
 ("e12", "E12Final", "", "", [], 3.6),
]
CPS, LEAD, GAP = 15.0, 0.4, 0.5
escenas, loc = [], []
for clave, clase, num, rot, frases, cola in E:
    t, fr = LEAD, []
    for sub, lec, fu in frases:
        d = len(lec) / CPS
        fr.append({"t": round(t, 2), "fin": round(t + d + 0.3, 2), "texto": sub, "locucion": lec, "fuente": fu})
        t += d + GAP
    dur = round(t - GAP + cola, 2) if frases else cola
    escenas.append({"clave": clave, "clase": clase, "num": num, "rotulo": rot, "dur": dur, "cola": cola, "frases": fr})
    if frases:
        loc.append({"escena": clave, "archivo": f"voz/{clave}.mp3", "texto": " ".join(f["locucion"] for f in fr),
                    "frases": [f["locucion"] for f in fr]})
G = {"titulo": "¿Qué muertes son noticia? Video v5.1", "voz": {"servicio": "edge-tts", "voz": "es-CO-GonzaloNeural"},
     "nota": "Tiempos provisionales hasta sincronizar con la voz (sincroniza_voz.py).", "escenas": escenas}
json.dump(G, open(os.path.join(A, "guion.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"voz": G["voz"], "instrucciones": "Una pista mp3 por escena con el campo «texto»; guardar como «archivo» dentro de la carpeta del video. "
           "Los números ya van escritos como se leen. La escena e12 no lleva voz.", "escenas": loc},
          open(os.path.join(A, "..", "locucion.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
tot = sum(e["dur"] for e in escenas)
print(f"total provisional {tot:.1f} s; caracteres de locución {sum(len(l['texto']) for l in loc)}")
print(" ".join(f"{e['clave']}={e['dur']}" for e in escenas))
