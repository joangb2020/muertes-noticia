# Diseño de la validación por lectura humana (versión 2, 12 de diciembre de 2026, sin aplicar)

Este documento responde: ¿cómo se va a medir el error de la lectura automática con una lectura humana, qué estima cada
parte y cómo se calcula? **No se ha hecho ninguna muestra sistemática de lectura humana** (solo cinco positivos revisados
a mano como ilustración, ver [../LIMITES_Y_VALIDEZ.md](../LIMITES_Y_VALIDEZ.md)): lo que hay es el diseño, la aplicación de lectura
y el guion de cálculo, probados solo con respuestas sintéticas. El informe de entrega no afirma ninguna lectura humana
([`../ronda_2026-12-12/DECISIONES_DE_ENTREGA.md`](../ronda_2026-12-12/DECISIONES_DE_ENTREGA.md), punto 4).

Guiones y plantillas sin datos: `analisis/ronda_2026-12-11/lectura_humana/`. La versión vigente es la 2:
`app_plantilla_v2.html` (plantilla de la aplicación), `g03_generar_v2.py` (arma la aplicación con los mismos casos y el mismo
lote de la versión 1, sin volver a muestrear) y `calcular_validacion_v2.py` (lee las respuestas exportadas y escribe cifras,
tablas y párrafos). La versión 1 (`app_plantilla.html`, `calcular_validacion.py`) queda como estaba y no se usa. La
aplicación con los textos y la clave de los casos llevan nombres y texto de prensa y no están en el repositorio.

## Qué corrige la versión 2

Una revisión externa del diseño señaló que la búsqueda a mano empezaba el día del hecho, que no separaba las notas
posteriores a la ventana y que podía hacerse después de ver las candidatas de la misma víctima. La versión 2 corrige:

1. **Búsqueda independiente desde t−3.** Va desde tres días antes del hecho hasta 45 días después, con las fechas exactas
   de cada víctima en pantalla.
2. **Ventana separada.** Cada nota hallada lleva su fecha de publicación, y la aplicación la clasifica sola: «dentro de la
   ventana del estudio» (de t−3 a t+21), «posterior», «anterior» o «sin fecha». Solo la primera cuenta para la cifra; la
   posterior se informa aparte; anterior o sin fecha cuentan como no evaluables.
3. **La búsqueda antes de las candidatas.** Las 15 víctimas de la búsqueda tienen 39 casos en las tandas (2 en la 1, 33 en
   la 2 y 4 en la 3). Esos casos esperan y aparecen solo cuando la búsqueda de su víctima está completa; cada respuesta
   guarda si la búsqueda ya estaba hecha, y el cálculo cuenta las violaciones (deben ser cero).
4. **«No evaluable» como respuesta propia.** En la búsqueda reemplaza a «no pude buscar» y no se cuenta como «no hallada»;
   en las tandas, la respuesta x se rotula «No evaluable», queda fuera de las proporciones y se cuenta en las dos
   direcciones del rango.
5. **Unión por víctima.** Cifra corregida = 64 − |salen por la tanda 2 ∪ salen por la búsqueda| + entran por la tanda 1:
   una víctima que sale por las dos vías cuenta una vez.
6. **Población finita.** La búsqueda se lleva a las 64 con un intervalo hipergeométrico exacto: si ninguna de las 15 tiene
   nota en la ventana, el límite superior es de 12 víctimas de las 64; con 8 buscadas, de 22. La sensibilidad de la tanda 3
   se rotula «entre pares ya codificados por el instrumento», no la del sistema completo.

## La pregunta y la lectura

Una sola pregunta por par: ¿esta nota informa el asesinato de esta persona? Respuestas: sí; la menciona de paso; no es
ella (o no la nombra); no evaluable con este texto. Para la cobertura, «sí» equivale al código 1 y las dos siguientes al 0.
Lectura ciega: la aplicación no muestra códigos, reglas, estratos ni de qué parte del diseño sale cada caso; el orden es al
azar dentro de cada tanda, así que una tanda a medias es una submuestra al azar. 400 pares únicos (algunos están en dos
partes y se leen una vez), todos con texto; 18 son de solo titular y la aplicación lo avisa. Con señuelos y repetidos, la
aplicación tiene 415 casos: 136 en la tanda 1, 190 en la 2 y 89 en la 3.

## Tandas

| Parte | Marco | Leídos | Qué estima |
|---|---|---|---|
| Búsqueda independiente | 15 de las 64 víctimas sin nota, al azar (semilla 20261211), en los once medios (154 búsquedas en medios con archivo para la fecha) | 15 víctimas | Notas que el instrumento nunca propuso, la parte que la lectura de pares no puede ver |
| Tanda 1: positivos frágiles | 101 pares de las 91 víctimas con nota en un solo medio (más una víctima cuya nota solo sostienen pares de solo titular o adjudicados) | 101 (censo) | Cuántas víctimas con nota en un solo medio la pierden: la dirección del error hacia arriba de la cifra central |
| Tanda 2, primera parte: descartes de las víctimas sin nota | 109 pares de 33 de las 64 (algún 1, M o X de un lector, nombre en el cuerpo, o hallazgos de la revisión de ceros) | 109 (censo) | Cuántas víctimas sin nota localizada tienen una nota descartada: la dirección hacia abajo |
| Tanda 2, segunda parte: descartes del resto | 330 pares de las demás víctimas | 46 (muestra sistemática) | Notas escondidas en ceros frágiles (pesan en la densidad, no en la cifra central) |
| Tanda 3: muestra aleatoria | 17 164 pares leídos con código | 150, estratificados por código del instrumento y lector (60 unos: 40 de acuerdo de A y B, 10 adjudicados, 10 del archivo de Internet; 90 ceros: 40 sin el nombre en el cuerpo, 30 de acuerdo, 10 adjudicados, 10 del archivo) | Sensibilidad, especificidad y valores predictivos entre pares ya codificados por el instrumento, ponderados por el diseño |
| Repetidos | | 15 (5 por tanda, en el último tercio, con otro identificador) | Consistencia del lector consigo mismo |
| Segundo lector | | 80 (20 % de cada tanda) | Kappa entre personas |

En la búsqueda, por cada medio se busca en la página del propio medio (buscador, secciones o etiquetas) el nombre completo
y luego un apellido con el municipio. Esa búsqueda es más generosa que el protocolo y así debe declararse; la hace una
persona, no la librería de descarga.

## Plan de lectura: 9 h 36 min

| Paso | Qué | Casos | Tiempo |
|---|---|---|---|
| 1 | Búsqueda independiente | 15 víctimas, 154 búsquedas | 4 h 08 min |
| 2 | Tanda 1 | 136 | 2 h 41 min |
| 3 | Tanda 2, primera parte | 124 | 2 h 47 min |
| | Total | | 9 h 36 min |

La búsqueda va primero porque las mismas 15 víctimas tienen casos en las tandas. La tanda 3 (1 h 48 min) y el resto de la
tanda 2 (1 h 31 min) quedan para después. Los tiempos son supuestos (20 s más 0,12 s por palabra por caso); la aplicación
mide el tiempo real.

## Cómo se calcula (`calcular_validacion_v2.py`)

- Lee los CSV que exporta la aplicación y la clave de los casos; escribe cifras, tablas y párrafos de resultado.
- Por par (tanda 3): estimadores ponderados por el inverso de la probabilidad de inclusión de cada estrato; intervalos con
  la distribución de confianza de Clopper y Pearson. La sensibilidad por par queda ancha (unos 0,43 de ancho con 150 pares,
  por el peso de los 12 704 ceros sin el nombre en el cuerpo); por eso se informa también entre pares que nombran a la
  víctima, y la cifra central se corrige por víctima, no con la sensibilidad por par.
- Cifra central corregida por unión por víctima (punto 5 de arriba), con «no evaluable» contado en las dos direcciones.
- Búsqueda: proporción de las 15 con nota dentro de la ventana, llevada a las 64 con intervalo hipergeométrico exacto; las
  notas posteriores a la ventana se cuentan aparte.
- Si la tanda 3 no halla ninguna omisión, el guion no extrapola a los pares no releídos y lo dice.

**Pruebas.** Con la aplicación en un navegador sin ventana: 13 comprobaciones correctas, ninguna petición fuera del archivo,
ningún error, y sin desplazamiento horizontal en una pantalla de 420 px. Con respuestas sintéticas de estados conocidos: 8
de 8 correctas, incluida una víctima que sale por las dos vías y se cuenta una vez. Ninguna lectura real se ha hecho.

## Límites

- Una sola persona salvo que haya segundo lector; la pregunta única no mide encuadre.
- La primera parte de la tanda 2 cubre 33 de las 64; para las otras 31 solo sirven la tanda 3 y la búsqueda.
- Con 15 víctimas, la búsqueda descarta un problema grande, no afina.
