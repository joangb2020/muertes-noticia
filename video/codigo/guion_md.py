"""Escribe ..\\GUION.md desde guion.json : locución con tiempos globales y la fuente de cada cifra.
Uso: python -I -X utf8 guion_md.py"""
import json, os

AQUI = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(AQUI, "guion.json"), encoding="utf-8"))
INI, t_ = {}, 0.0
for e in G["escenas"]:
    INI[e["clave"]] = t_; t_ += e["dur"]
TOT = t_


def mmss(x):
    m, s = divmod(x, 60)
    return f"{int(m)}:{s:05.2f}".replace(".", ",")


e11 = INI["e11"]
L = ["# Guion del video «¿Qué muertes son noticia?»", "",
     "Video: `Muertes_Noticia_video.mp4`, 1920 x 1080, 30 cuadros, H.264 y AAC. Duración: "
     + mmss(TOT) + " (" + f"{TOT:.1f}".replace(".", ",") + " s).", "",
     "El video va con música generada por código (`codigo/musica.py`) y con los subtítulos dibujados en cada escena; el",
     "archivo `subtitulos.srt` los trae aparte. Este texto es la locución, con la ventana de cada frase: si se lee al ritmo",
     "de los subtítulos, cabe. Para mezclar una locución grabada: grabar todo en un solo archivo WAV siguiendo los tiempos",
     "de la tabla y correr `python codigo/montaje.py --voz ruta.wav --salida Muertes_Noticia_video_voz.mp4` (la música baja",
     "sola cuando habla la voz).", "",
     "| Escena | Entra | Frase (locución y subtítulo) | Ventana | Fuente de la cifra |", "|---|---|---|---|---|"]
for e in G["escenas"]:
    t0 = INI[e["clave"]]
    nom = f"{e['num']} {e['rotulo']}" if e["rotulo"] else "tarjeta final"
    if not e["frases"]:
        L.append(f"| {nom} | {mmss(t0)} | (sin voz) | " + f"{e['dur']:.1f}".replace(".", ",") + " s | |")
    for k, fr in enumerate(e["frases"]):
        ven = f"{fr['fin'] - fr['t']:.1f}".replace(".", ",")
        L.append(f"| {nom if k == 0 else ''} | {mmss(t0 + fr['t'])} | {fr['texto']} | {ven} s | {fr['fuente']} |")
L += ["", "En la escena 11 la pantalla lleva el texto completo; si se graba voz, después de «Tres cosas se sostienen» se leen las",
      f"tarjetas a medida que entran ({mmss(e11 + 1.0)}; {mmss(e11 + 4.2)}; {mmss(e11 + 7.8)}):", "",
      "- «Selección: entre 6,7 % y 15,3 % de las víctimas no tiene nota localizada en once medios. Con marcos de medios más",
      "  amplios baja a 38, el 9,1 %.»",
      "- «Red: los grados explican el anidamiento y la asortatividad. Por encima quedan dos dependencias firmes: el mismo",
      "  hecho se cubre junto y los regionales cubren su región, 28,2 % frente a 13,4 %.»",
      "- «Texto: la prensa repite a Indepaz y comparte poco texto. Lo que más acerca a dos notas es el hecho que cuentan, no",
      "  el medio.»",
      "", "## Qué muestra cada escena", "",
      "1. **La pregunta.** Título; 418 puntos anónimos que se encienden con contador; 348 líderes sociales y 70 firmantes.",
      "2. **La red.** Once medios en columna (de más a menos notas) y las 418 víctimas en siete bandas según cuántos medios",
      "   las cubren (6 o más, 5, 4, 3, 2, 1 y 0). Una víctima con sus 11 celdas; contador de 4 598 celdas; luego las 1 075",
      "   aristas reales se encienden y cada medio crece con sus notas; densidad 0,248.",
      "3. **La cifra.** Las aristas se apagan y la banda de 0 queda en ámbar: 64, 15,3 %. Las 64 se separan en 28 (once",
      "   medios observados) y 36 (algún archivo sin observar); escala de 0 % a 20 % con el tramo de 6,7 % a 15,3 %.",
      "4. **Más medios.** Barras: 77, 65 y 64 al leer más a fondo los mismos once medios; 63, 47, 43, 40 y 38 (9,1 %) con",
      "   marcos cada vez más amplios y el mismo protocolo; «ampliar el marco cambia lo que se mide»; de las 26 que ganan",
      "   nota, 11 por regionales, 8 por nacionales fuera del marco y 6 por locales pequeños.",
      "5. **Límites.** Anillo del 34,8 % de notas que nombran a Indepaz; rejilla de celdas con una lupa que recorre los ceros",
      "   (3 268); una línea: la revisión halló 22 ceros que eran nota (0,67 %), 64 bajaría a 61; columna nueva de medios.",
      "6. **Frente al azar.** Histograma real de medios por víctima (64, 91, 72, 72, 48, 28 y 43) frente al esperado con una",
      "   sola probabilidad (media de 2 000 redes; 22 sin nota y 10 con seis o más). Cierra con dos columnas: lo que explican",
      "   los grados (anidamiento, asortatividad) y lo que pasa la corrección por comparaciones múltiples con 20 000 redes",
      "   (las víctimas de un mismo hecho se cubren juntas; los diarios regionales cubren más a su región).",
      "7. **Cercanía.** 156 puntos (aristas de El Heraldo y Vanguardia), 44 en verde azulado (posición ilustrativa, conteos",
      "   reales); barras de 28,2 % frente a 13,4 % esperado con los mismos grados; ninguna de 20 000 redes llega; razón de",
      "   odds 9,1 (5,0 a 17,6).",
      "8. **El texto como red.** Esquema de tres notas (marcado «esquema») para explicar nodo y arista; luego la red real de",
      "   148 términos y 828 aristas con sus seis comunidades, modularidad 0,482 frente a hasta 0,271; la comunidad del",
      "   conflicto armado resaltada y sus barras de 34 % (firmantes) frente a 16 % (líderes). Solo se rotulan palabras",
      "   comunes; ningún lugar.",
      "9. **El hecho manda.** Mapa real de las 1 142 notas; una nota con sus diez vecinos más cercanos en el dibujo",
      "   (ilustración: las cifras se miden en 100 dimensiones); barras de 40,9 % frente a 0,8 %; color por tipo de medio.",
      "10. **Lo que sigue.** Tres tarjetas: masacres (22 de 418; 4,8 frente a 2,5 medios; descriptivo), grupos armados como",
      "    tercer modo (presencia no es autoría) y un registro oficial de muertes.",
      "11. **Lo que se sostiene.** Las tres cosas, con las cifras corregidas, y la nota de que las cotas no corrigen las",
      "    notas que el instrumento no halla.",
      "12. **Tarjeta final.** Título, autor, programa y universidad, diciembre de 2026, y la nota de datos.",
      "", "## Cifras y de dónde salen", "",
      "| Cifra | Dónde | Fuente |", "|---|---|---|",
      "| 418; 348 y 70; 2024 y 2025 | 1 | `datos/base/victimas_v10.csv`; `analisis/cifras_ancla.py` |",
      "| once medios; 4 598 celdas; 1 075 con nota; densidad 0,248 | 2 | `datos/base/celdas_v10.csv`; `analisis/cifras_ancla.py`; comprobado en `codigo/datos_video.py` |",
      "| grados de los medios (239, 192, 183, 157, 101, 88, 49, 37, 25, 3, 1) | 2 (tamaño de nodo) | `datos/base/celdas_v10.csv`; `codigo/datos_video.py` |",
      "| 64 (15,3 %); 28 y 36; 6,7 % a 15,3 % | 3 | `analisis/cifras_ancla.py` (`resultados/cifras_ancla.json`) |",
      "| 77, 65, 64 | 4 | `datos/base/comparacion_resumen.json`, clave `nucleo` |",
      "| 63, 47, 43, 40 y 38 (9,1 %); 26 que ganan nota: 11, 8 y 6 | 4 y 11 | `analisis/ronda_2026-12-11/marco_ampliado/escalera.csv`; `docs/ronda_2026-12-11/MARCO_AMPLIADO.md` |",
      "| 34,8 %; 3 268 ceros | 5 | `analisis/texto/` (requiere el corpus local); `analisis/cifras_ancla.py` |",
      "| 22 ceros que eran nota (0,67 %); 61 | 5 | `docs/ronda_2026-12-11/REVISION_DE_CEROS.md` (61 es un escenario, no la base) |",
      "| 64, 91, 72, 72, 48, 28, 43; 22 y 10 al azar | 6 | `analisis/red/04_modelos_simples.R`; reproducido en `codigo/datos_video.py` (2 000 redes) |",
      "| lo que explican los grados y lo que pasa la corrección | 6 y 11 | `docs/ronda_2026-12-11/REANALISIS.md` |",
      "| 44 de 156 aristas; 28,2 % y 13,4 %; 20 000 redes; 9,1 (5,0 a 17,6) | 7 y 11 | `analisis/ronda_2026-12-11/reanalisis/cifras_canonicas.csv` (claves `cercAristas`, `cercAristasSuRegion`, `cercPctAristas`, `cercPctAristasNulo`, `cercOR`, `cercORinfHechos`, `cercORsupHechos`) |",
      "| 148 términos, 828 aristas, seis comunidades, 0,482 y 0,271; 34 % y 16 % | 8 | `analisis/texto/` (requiere el corpus local); valores en `datos/agregados.json` |",
      "| 1 142 notas; 40,9 % y 0,8 % | 9 | `analisis/texto/` (requiere el corpus local); valores en `datos/agregados.json` |",
      "| 22 de 418; 4,8 y 2,5 | 10 | `docs/ronda_2026-12-11/MASACRES.md` |",
      "| 6,7 % y 15,3 % | 11 | `analisis/cifras_ancla.py` |",
      "", "Ningún nombre de víctima, titular, municipio ni fecha de un hecho. Los únicos medios con nombre son los once del",
      "marco. Sin logos ni fotografías.", ""]
open(os.path.join(AQUI, "..", "GUION.md"), "w", encoding="utf-8").write("\n".join(L))
print("GUION.md", TOT)
