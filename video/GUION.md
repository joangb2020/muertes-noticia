# Guion del video «¿Qué muertes son noticia?»

Video: `Muertes_Noticia_video.mp4`, 1920 x 1080, 30 cuadros, H.264 y AAC. Duración: 2:29,50 (149,5 s).

El video va con música generada por código (`codigo/musica.py`) y con los subtítulos dibujados en cada escena; el
archivo `subtitulos.srt` los trae aparte. Este texto es la locución, con la ventana de cada frase: si se lee al ritmo
de los subtítulos, cabe. Para mezclar una locución grabada: grabar todo en un solo archivo WAV siguiendo los tiempos
de la tabla y correr `python codigo/montaje.py --voz ruta.wav --salida Muertes_Noticia_video_voz.mp4` (la música baja
sola cuando habla la voz).

| Escena | Entra | Frase (locución y subtítulo) | Ventana | Fuente de la cifra |
|---|---|---|---|---|
| 01 La pregunta | 0:00,60 | Indepaz lista a los líderes sociales y firmantes de paz asesinados en Colombia. | 4,2 s | `README.md`; `datos/base/victimas_v10.csv` |
|  | 0:05,00 | En 2024 y 2025 son 418. ¿Cuáles de esas muertes llegaron a la prensa digital? | 4,7 s | `datos/base/victimas_v10.csv`; `analisis/cifras_ancla.py` (`resultados/cifras_ancla.json`) |
| 02 La red | 0:10,30 | Buscamos cada una en el archivo de once medios digitales. | 3,8 s | `README.md`; `datos/base/victimas_v10.csv` |
|  | 0:14,30 | Cada víctima frente a cada medio es una celda: 4 598 en total. | 4,3 s | `datos/base/celdas_v10.csv`; `analisis/cifras_ancla.py` (`resultados/cifras_ancla.json`) |
|  | 0:18,80 | Si se localiza al menos una nota, hay arista: son 1 075. | 4,5 s | `datos/base/celdas_v10.csv`; `analisis/cifras_ancla.py` (`resultados/cifras_ancla.json`) |
| 03 La cifra | 0:23,80 | 64 víctimas, el 15,3 %, quedan sin nota localizada en los once medios. | 4,3 s | `analisis/cifras_ancla.py` (`resultados/cifras_ancla.json`) |
|  | 0:28,30 | En 36 de ellas falta algún archivo que no se pudo observar. | 3,8 s | `analisis/cifras_ancla.py` (`resultados/cifras_ancla.json`) |
|  | 0:32,30 | Por eso la cifra va con dos cotas: entre 6,7 % y 15,3 %. | 4,0 s | `analisis/cifras_ancla.py` (`resultados/cifras_ancla.json`) |
| 04 Más medios | 0:36,80 | Leer más a fondo bajó la cifra de 77 a 65; el último paso, de 65 a 64. | 4,1 s | `datos/base/comparacion_resumen.json`, clave `nucleo` (77, 65, 64) |
|  | 0:41,10 | Sumar medios la baja más: con marcos cada vez más amplios, 38, el 9,1 %. | 4,3 s | `analisis/ronda_2026-12-11/marco_ampliado/escalera.csv`; `docs/ronda_2026-12-11/MARCO_AMPLIADO.md` |
|  | 0:45,60 | Ampliar el marco cambia lo que se mide. | 3,2 s | `analisis/ronda_2026-12-11/marco_ampliado/escalera.csv`; `docs/ronda_2026-12-11/MARCO_AMPLIADO.md` (26 ganan nota: 11 regionales, 8 nacionales fuera del marco, 6 locales) |
| 05 Límites | 0:49,30 | Prensa y lista no son independientes: un tercio de las notas nombra a Indepaz. | 4,7 s | `analisis/texto/` (requiere el corpus local); valores en `video/datos/agregados.json` |
|  | 0:54,30 | Puede haber notas que el instrumento no halló: se revisan los ceros y se suman medios. | 5,5 s | `docs/ronda_2026-12-11/REVISION_DE_CEROS.md` (22 celdas, 0,67 %; 61 es un escenario, no la base); `analisis/ronda_2026-12-11/marco_ampliado/escalera.csv`; `docs/ronda_2026-12-11/MARCO_AMPLIADO.md` |
| 06 Frente al azar | 1:00,30 | ¿Y si la cobertura fuera al azar? | 2,5 s | `analisis/red/04_modelos_simples.R`; `video/codigo/datos_video.py` (2 000 redes) |
|  | 1:03,00 | Con una sola probabilidad habría 22 víctimas sin nota y 10 muy cubiertas. | 4,2 s | `analisis/red/04_modelos_simples.R`; `video/codigo/datos_video.py` (2 000 redes) |
|  | 1:07,40 | Hay 64 y 43: unas muertes son mucho más noticia que otras. | 3,0 s | `analisis/cifras_ancla.py` (`resultados/cifras_ancla.json`) |
|  | 1:10,60 | Sobre los grados quedan dos señales firmes: el mismo hecho y la región. | 4,2 s | `analisis/ronda_2026-12-11/reanalisis/cifras_canonicas.csv`; `docs/ronda_2026-12-11/REANALISIS.md` (20 000 redes; pasan Bonferroni, Holm y Westfall y Young) |
| 07 Cercanía | 1:15,30 | Una de esas señales es la cercanía regional. | 3,5 s | `analisis/ronda_2026-12-11/reanalisis/cifras_canonicas.csv`; `docs/ronda_2026-12-11/REANALISIS.md` |
|  | 1:19,00 | De las notas de El Heraldo y Vanguardia, el 28,2 % va a víctimas de su región; con los mismos grados, el 13,4 %. | 7,8 s | `analisis/ronda_2026-12-11/reanalisis/cifras_canonicas.csv`; `docs/ronda_2026-12-11/REANALISIS.md` (44 de 156 aristas; 20 000 redes; razón de odds 9,1, de 5,0 a 17,6) |
| 08 El texto como red | 1:27,30 | Ahora el texto, también como red: cada palabra es un nodo. | 3,7 s | `analisis/texto/` (requiere el corpus local); valores en `video/datos/agregados.json` |
|  | 1:31,20 | Dos palabras se unen si aparecen juntas en más notas de lo que daría el azar. | 4,8 s | `analisis/texto/` (requiere el corpus local); valores en `video/datos/agregados.json` |
|  | 1:36,20 | Una comunidad: palabras muy unidas entre sí y poco con el resto. Salen seis. | 4,8 s | `analisis/texto/` (requiere el corpus local); valores en `video/datos/agregados.json` |
|  | 1:41,20 | Las notas de firmantes usan más el vocabulario del conflicto armado: 34 % frente a 16 %. | 5,6 s | `analisis/texto/` (requiere el corpus local); valores en `video/datos/agregados.json` |
| 09 El hecho manda | 1:47,30 | ¿Qué acerca a dos notas? Sobre todo, el hecho que cuentan. | 4,1 s | `analisis/texto/` (requiere el corpus local); valores en `video/datos/agregados.json` |
|  | 1:51,60 | Cerca del 40 % de sus vecinos cuenta el mismo hecho; al azar, menos del 1 %. | 4,4 s | `analisis/texto/` (requiere el corpus local); valores en `video/datos/agregados.json` |
|  | 1:56,20 | El medio que las publica casi no las separa. | 2,6 s | `analisis/texto/` (requiere el corpus local); valores en `video/datos/agregados.json` |
| 10 Lo que sigue | 1:59,30 | Masacres: quien muere en una tiene casi el doble de medios, 4,8 frente a 2,5. | 4,3 s | `docs/ronda_2026-12-11/MASACRES.md` (cruce descriptivo) |
|  | 2:03,80 | Grupos armados como tercer modo: ¿se cubre menos donde hay más control? | 3,8 s | `docs/ronda_2026-12-11/GRUPOS_ARMADOS.md` |
|  | 2:07,80 | Y un registro oficial de muertes, que no nace de la prensa. | 3,9 s | `docs/LIMITES_Y_VALIDEZ.md`, sección 5 |
| 11 Lo que se sostiene | 2:12,30 | Tres cosas se sostienen. | 2,3 s | `analisis/cifras_ancla.py` (`resultados/cifras_ancla.json`); `analisis/ronda_2026-12-11/marco_ampliado/escalera.csv`; `docs/ronda_2026-12-11/MARCO_AMPLIADO.md`; `analisis/ronda_2026-12-11/reanalisis/cifras_canonicas.csv`; `docs/ronda_2026-12-11/REANALISIS.md` |
| tarjeta final | 2:25,50 | (sin voz) | 4,0 s | |

En la escena 11 la pantalla lleva el texto completo; si se graba voz, después de «Tres cosas se sostienen» se leen las
tarjetas a medida que entran (2:13,00; 2:16,20; 2:19,80):

- «Selección: entre 6,7 % y 15,3 % de las víctimas no tiene nota localizada en once medios. Con marcos de medios más
  amplios baja a 38, el 9,1 %.»
- «Red: los grados explican el anidamiento y la asortatividad. Por encima quedan dos dependencias firmes: el mismo
  hecho se cubre junto y los regionales cubren su región, 28,2 % frente a 13,4 %.»
- «Texto: la prensa repite a Indepaz y comparte poco texto. Lo que más acerca a dos notas es el hecho que cuentan, no
  el medio.»

## Qué muestra cada escena

1. **La pregunta.** Título; 418 puntos anónimos que se encienden con contador; 348 líderes sociales y 70 firmantes.
2. **La red.** Once medios en columna (de más a menos notas) y las 418 víctimas en siete bandas según cuántos medios
   las cubren (6 o más, 5, 4, 3, 2, 1 y 0). Una víctima con sus 11 celdas; contador de 4 598 celdas; luego las 1 075
   aristas reales se encienden y cada medio crece con sus notas; densidad 0,248.
3. **La cifra.** Las aristas se apagan y la banda de 0 queda en ámbar: 64, 15,3 %. Las 64 se separan en 28 (once
   medios observados) y 36 (algún archivo sin observar); escala de 0 % a 20 % con el tramo de 6,7 % a 15,3 %.
4. **Más medios.** Barras: 77, 65 y 64 al leer más a fondo los mismos once medios; 63, 47, 43, 40 y 38 (9,1 %) con
   marcos cada vez más amplios y el mismo protocolo; «ampliar el marco cambia lo que se mide»; de las 26 que ganan
   nota, 11 por regionales, 8 por nacionales fuera del marco y 6 por locales pequeños.
5. **Límites.** Anillo del 34,8 % de notas que nombran a Indepaz; rejilla de celdas con una lupa que recorre los ceros
   (3 268); una línea: la revisión halló 22 ceros que eran nota (0,67 %), 64 bajaría a 61; columna nueva de medios.
6. **Frente al azar.** Histograma real de medios por víctima (64, 91, 72, 72, 48, 28 y 43) frente al esperado con una
   sola probabilidad (media de 2 000 redes; 22 sin nota y 10 con seis o más). Cierra con dos columnas: lo que explican
   los grados (anidamiento, asortatividad) y lo que pasa la corrección por comparaciones múltiples con 20 000 redes
   (las víctimas de un mismo hecho se cubren juntas; los diarios regionales cubren más a su región).
7. **Cercanía.** 156 puntos (aristas de El Heraldo y Vanguardia), 44 en verde azulado (posición ilustrativa, conteos
   reales); barras de 28,2 % frente a 13,4 % esperado con los mismos grados; ninguna de 20 000 redes llega; razón de
   odds 9,1 (5,0 a 17,6).
8. **El texto como red.** Esquema de tres notas (marcado «esquema») para explicar nodo y arista; luego la red real de
   148 términos y 828 aristas con sus seis comunidades, modularidad 0,482 frente a hasta 0,271; la comunidad del
   conflicto armado resaltada y sus barras de 34 % (firmantes) frente a 16 % (líderes). Solo se rotulan palabras
   comunes; ningún lugar.
9. **El hecho manda.** Mapa real de las 1 142 notas; una nota con sus diez vecinos más cercanos en el dibujo
   (ilustración: las cifras se miden en 100 dimensiones); barras de 40,9 % frente a 0,8 %; color por tipo de medio.
10. **Lo que sigue.** Tres tarjetas: masacres (22 de 418; 4,8 frente a 2,5 medios; descriptivo), grupos armados como
    tercer modo (presencia no es autoría) y un registro oficial de muertes.
11. **Lo que se sostiene.** Las tres cosas, con las cifras corregidas, y la nota de que las cotas no corrigen las
    notas que el instrumento no halla.
12. **Tarjeta final.** Título, autor, programa y universidad, diciembre de 2026, y la nota de datos.

## Cifras y de dónde salen

| Cifra | Dónde | Fuente |
|---|---|---|
| 418; 348 y 70; 2024 y 2025 | 1 | `datos/base/victimas_v10.csv`; `analisis/cifras_ancla.py` |
| once medios; 4 598 celdas; 1 075 con nota; densidad 0,248 | 2 | `datos/base/celdas_v10.csv`; `analisis/cifras_ancla.py`; comprobado en `codigo/datos_video.py` |
| grados de los medios (239, 192, 183, 157, 101, 88, 49, 37, 25, 3, 1) | 2 (tamaño de nodo) | `datos/base/celdas_v10.csv`; `codigo/datos_video.py` |
| 64 (15,3 %); 28 y 36; 6,7 % a 15,3 % | 3 | `analisis/cifras_ancla.py` (`resultados/cifras_ancla.json`) |
| 77, 65, 64 | 4 | `datos/base/comparacion_resumen.json`, clave `nucleo` |
| 63, 47, 43, 40 y 38 (9,1 %); 26 que ganan nota: 11, 8 y 6 | 4 y 11 | `analisis/ronda_2026-12-11/marco_ampliado/escalera.csv`; `docs/ronda_2026-12-11/MARCO_AMPLIADO.md` |
| 34,8 %; 3 268 ceros | 5 | `analisis/texto/` (requiere el corpus local); `analisis/cifras_ancla.py` |
| 22 ceros que eran nota (0,67 %); 61 | 5 | `docs/ronda_2026-12-11/REVISION_DE_CEROS.md` (61 es un escenario, no la base) |
| 64, 91, 72, 72, 48, 28, 43; 22 y 10 al azar | 6 | `analisis/red/04_modelos_simples.R`; reproducido en `codigo/datos_video.py` (2 000 redes) |
| lo que explican los grados y lo que pasa la corrección | 6 y 11 | `docs/ronda_2026-12-11/REANALISIS.md` |
| 44 de 156 aristas; 28,2 % y 13,4 %; 20 000 redes; 9,1 (5,0 a 17,6) | 7 y 11 | `analisis/ronda_2026-12-11/reanalisis/cifras_canonicas.csv` (claves `cercAristas`, `cercAristasSuRegion`, `cercPctAristas`, `cercPctAristasNulo`, `cercOR`, `cercORinfHechos`, `cercORsupHechos`) |
| 148 términos, 828 aristas, seis comunidades, 0,482 y 0,271; 34 % y 16 % | 8 | `analisis/texto/` (requiere el corpus local); valores en `datos/agregados.json` |
| 1 142 notas; 40,9 % y 0,8 % | 9 | `analisis/texto/` (requiere el corpus local); valores en `datos/agregados.json` |
| 22 de 418; 4,8 y 2,5 | 10 | `docs/ronda_2026-12-11/MASACRES.md` |
| 6,7 % y 15,3 % | 11 | `analisis/cifras_ancla.py` |

Ningún nombre de víctima, titular, municipio ni fecha de un hecho. Los únicos medios con nombre son los once del
marco. Sin logos ni fotografías.
