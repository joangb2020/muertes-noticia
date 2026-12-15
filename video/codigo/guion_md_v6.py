"""Escribe ..\\GUION_v6.md desde guion_v6.json: por escena, la locución, el subtítulo, el momento de entrada, las cifras
dichas con su clave del registro y la fuente, y qué muestra cada escena.
Uso: python -I -X utf8 guion_md_v6.py"""
import json, os

A = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(A, "guion_v6.json"), encoding="utf-8"))
INI, t_ = {}, 0.0
for e in G["escenas"]:
    INI[e["clave"]] = t_; t_ += e["dur"]
TOT = t_
mmss = lambda x: f"{int(x // 60)}:{x % 60:05.2f}".replace(".", ",")
sinc = "sincronizados con la voz" in G.get("nota", "")
MUESTRA = {
    "e01": "Título; 418 puntos anónimos que se encienden con su contador (348 líderes sociales y 70 firmantes de paz); al pie, con más contraste, «La lista se elabora en parte con prensa: todo lo que sigue es relativo a ella».",
    "e02": "La matriz de la Figura 1 (régimen de la base) con el rótulo «Base del recuento: 418 víctimas × 11 medios = 4 598 celdas»: 11 medios en filas y 418 víctimas en columnas por grado, sin identificadores; leyenda con 1 075, 3 268 y 255 celdas; pie ámbar más grande: sin observar es un dato faltante, no un cero.",
    "e03": "Llave sobre las 64 columnas sin nota; el bloque se amplía: 28 con las once celdas observadas y 36 «con al menos una celda sin observar». Si apareciera una nota para cada una, el contador baja a 28; si no apareciera ninguna, vuelve a 64; el intervalo de identificación de 28 a 64 en un eje de víctimas, «sin nivel de confianza» en letra mayor.",
    "e04": "Las tres primeras franjas de la Figura 4: recuento 64 (15,3 %) con su intervalo de 28 a 64 «al completar los datos faltantes»; reglas de lectura de 53 a 68; reglas de lectura y datos faltantes, de 23 a 68.",
    "e05": "El ejemplo de la Figura 2a (4 medios por 8 víctimas): se señalan los grados; las víctimas de D están entre las de A; la pregunta del NODF; el par 1 y 2 enmarcado, «2/2 = 1»; el empate de las víctimas 2 y 3 aporta 0; la víctima 8, nodo aislado, tachada; la cuenta (6 pares de medios suman 3,75; 21 de víctimas, 12,5; NODF total = 100 × 16,25/27 = 60,19); el histograma de las 188 matrices con esos grados y «24 de 188 llegan a 60,19» en grande; media 55,38.",
    "e06": "Un volteo en el ejemplo (conserva los grados; las celdas sin observar nunca reciben arista) y, al pie, que para la red se excluye el tramo incompleto de El Heraldo (1 042 enlaces y 288 celdas sin observar); la escalera de la Figura 5a con los peldaños «total de enlaces», «grados de los medios por año», «grados de las víctimas» y «ambos», frente al observado 56,20; el NODF total de las 20 000 redes: media 56,97, observado 56,21; «p bilateral ≈ 0,0187 · p de Holm ≈ 0,264».",
    "e07": "Tres filas: cobertura conjunta dentro del hecho (2,23 frente a 1,81 por mil; descansa en 12 hechos con varias víctimas), homofilia por región (0,233 frente a 0,223) y cercanía regional (44 frente a 20,9 aristas); z = 6,8, 7,3 y 7,7 con «0 de 20 000», resaltados con contraste pleno; nota «Cada fila se compara con su propia media simulada»; «cercanía: más del doble de lo esperado».",
    "e08": "La Figura 5b, enseñada con cuatro filas: encabezado «25 pruebas exploratorias»; eje «valor p · escala logarítmica»; la raya de Bonferroni (0,05/25 = 0,002) se ve y se oye; Holm ordena (rangos 1 a 4) y sus umbrales entran uno por uno como muescas sobre cada fila (0,05/25, 0,05/24, 0,05/23, 0,05/22), sin tapar el punto; «se detiene al primer fallo»; los tres primeros pasan; el cuarto, la región sin los dos diarios regionales, en «detalle lineal»: 0,0021 (otra corrida del nulo, pasa) y 0,0023 (cadena de ciclos, no pasa) frente al umbral 0,05/22 ≈ 0,00227; «al borde: no es hallazgo»; la familia es exploratoria.",
    "e09": "Antes de la voz, «Dos diarios · proporciones»: 156 aristas de El Heraldo y Vanguardia, 44 hacia víctimas de su región; barras de 28,2 % frente a 13,4 % con los mismos grados (20 000 redes). Con la voz, el panel se atenúa y entra «Once medios · razón de odds ajustada»: 9,1 en escala logarítmica, referencia en 1 (igualdad), pie «Medios fijos · 1 000 reajustes · percentiles 2,5 y 97,5» e intervalo de 5,0 a 17,6.",
    "e10": "La Figura 6a con solo L₀ («sin diferencias entre víctimas») y Lσ («con diferencias entre víctimas») en dos estadísticos: víctimas sin nota localizada (observado 64; banda de Lσ de 57,5 a 86,0) y coincidencia dentro del hecho; bandas del 95 % central de 500 redes, parámetros fijos, sin reajuste; «Coinciden los medios en 42 de 43 pares. Proporción observada 0,98, simulada 0,10».",
    "e11": "La Figura 6b con el rótulo «Ilustración · 354 con hallazgo en 11 listas · faltantes como no capturas»: los siete estimadores con su intervalo, la franja de identificación de 28 a 64 y la línea del recuento; «Cuatro de siete intervalos incluyen 64»; eje «Estimación de víctimas sin nota localizada bajo el protocolo».",
    "e12": "Tres tarjetas de una oración (recuento, red, modelos) y al pie «Se propone validar una muestra con lectura independiente».",
    "e13": "Tarjeta final, sin voz: título, autor, programa, fecha y la nota de datos («Visualizaciones sin identificadores directos»).",
}
L = ["# Guion del video v6: «¿Qué muertes son noticia?»", "",
     f"Duración: {mmss(TOT)} (" + f"{TOT:.1f}".replace(".", ",") + " s)" + (". Tiempos medidos sobre la voz (atempo 1,08)." if sinc else
     ". **Tiempos provisionales**, estimados con la tasa de habla de la 5.1 (18,36 caracteres de locución por segundo con "
     "atempo 1,08); se fijan al llegar la voz con `hacer_v6.py montar`."), "",
     "Canon del contenido: el artículo corto (`articulo/corto/`) y las figuras 1 a 6 de las siete del artículo. Cifras: "
     "`cifras/cifras.csv` y `resultados/cifras_generadas/cifras_sensibilidad.csv` (comprobación fila por fila en "
     "`comprobacion_cifras_v6.md`). Voz: edge-tts, es-CO-GonzaloNeural, ritmo +0 %, atempo 1,08 (como la 5.1). En la locución "
     "se escribe como se dice: «Indepás», «ene o de efe» (NODF), «Jolm» (Holm), «valor pe», «zeta» y «ods».", "",
     "| Escena | Entra | Locución (lo que lee la voz) | Subtítulo | Cifras dichas (clave del registro) | Fuente |", "|---|---|---|---|---|---|"]
for e in G["escenas"]:
    nom = f"{e['num']} {e['rotulo']}" if e["rotulo"] else "13 tarjeta final"
    if not e["frases"]:
        L.append(f"| {nom} | {mmss(INI[e['clave']])} | (sin voz) | | | |")
    for k, fr in enumerate(e["frases"]):
        cif = "; ".join(f"{t} (`{c}`)" for c, t in fr["cifras"])
        fu = fr["fuente"].replace("\\", "\\\\").replace("|", "/")
        L.append(f"| {nom if k == 0 else ''} | {mmss(INI[e['clave']] + fr['t'])} | {fr['locucion']} | {fr['texto']} | {cif} | {fu} |")
L += ["", "## Qué muestra cada escena", ""]
for e in G["escenas"]:
    nom = f"{e['num']} {e['rotulo']}" if e["rotulo"] else "13 Tarjeta final"
    L.append(f"- **{nom}** ({mmss(INI[e['clave']])} a {mmss(INI[e['clave']] + e['dur'])}). {MUESTRA[e['clave']]}")
L += ["", "Ningún nombre, foto, titular, dirección, municipio ni fecha de un hecho; ningún mapa. Los medios se nombran "
      "porque son instituciones públicas."]
open(os.path.join(A, "..", "GUION_v6.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print(f"GUION_v6.md: {TOT:.1f} s, {sum(len(e['frases']) for e in G['escenas'])} frases")
