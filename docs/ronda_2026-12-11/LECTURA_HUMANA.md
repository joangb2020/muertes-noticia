# Diseño de la validación por lectura humana (preparado el 11 de diciembre de 2026, sin aplicar)

Este documento responde: ¿cómo se va a medir el error de la lectura automática con una lectura humana, qué estima cada
parte y cómo se calcula? **No se ha hecho ninguna muestra sistemática de lectura humana** (solo cinco positivos revisados
a mano como ilustración, ver [../LIMITES_Y_VALIDEZ.md](../LIMITES_Y_VALIDEZ.md)): lo que hay es el diseño, la aplicación de lectura
y el guion de cálculo, probado solo con respuestas sintéticas. Guiones y plantilla sin datos:
`analisis/ronda_2026-12-11/lectura_humana/`. La aplicación con los textos y la clave de los casos llevan nombres y texto de
prensa y no están en el repositorio.

## La pregunta y la lectura

Una sola pregunta por par: ¿esta nota informa el asesinato de esta persona? Respuestas: sí; la menciona de paso; no es
ella (o no la nombra); no se puede saber. Para la cobertura, «sí» equivale al código 1 y las dos siguientes al 0. Lectura
ciega: la aplicación no muestra códigos, reglas, estratos ni de qué parte del diseño sale cada caso; el orden es al azar
dentro de cada tanda, así que una tanda a medias es una submuestra al azar. 400 pares únicos (algunos están en dos
partes y se leen una vez), todos con texto; 18 son de solo titular y la aplicación lo avisa.

## Tandas

| Parte | Marco | Leídos | Qué estima |
|---|---|---|---|
| Tanda 1: positivos frágiles | 101 pares de las 91 víctimas con nota en un solo medio (más una víctima cuya nota solo sostienen pares de solo titular o adjudicados) | 101 (censo) | Cuántas víctimas con nota en un solo medio la pierden: la dirección del error hacia arriba de la cifra central |
| Tanda 2, primera parte: descartes de las víctimas sin nota | 109 pares de 33 de las 64 (algún 1, M o X de un lector, nombre en el cuerpo, o hallazgos de la revisión de ceros) | 109 (censo) | Cuántas víctimas sin nota localizada tienen una nota descartada: la dirección hacia abajo |
| Tanda 2, segunda parte: descartes del resto | 330 pares de las demás víctimas | 46 (muestra sistemática) | Notas escondidas en ceros frágiles (pesan en la densidad, no en la cifra central) |
| Tanda 3: muestra aleatoria | 17 164 pares leídos con código | 150, estratificados por código del instrumento y lector (60 unos: 40 de acuerdo de A y B, 10 adjudicados, 10 del archivo de Internet; 90 ceros: 40 sin el nombre en el cuerpo, 30 de acuerdo, 10 adjudicados, 10 del archivo) | Sensibilidad, especificidad y valores predictivos por par, ponderados por el diseño, y acuerdo persona y máquina por medio y por lector |
| Repetidos | | 15 (5 por tanda, en el último tercio, con otro identificador) | Consistencia del lector consigo mismo |
| Segundo lector | | 80 (20 % de cada tanda) | Kappa entre personas |
| Tanda D: búsqueda a mano | 15 de las 64 víctimas sin nota, al azar (semilla 20261211) | 15 víctimas por 11 medios | Notas que el instrumento nunca propuso, la parte que la lectura de pares no puede ver |

En la tanda D, por cada medio se busca en la página del propio medio (buscador, secciones o etiquetas) del día del hecho a
45 días después, y se registra encontré, no encontré o no pude buscar. Esa búsqueda es más generosa que el protocolo y así
debe declararse; la hace una persona, no la librería de descarga.

## Cómo se calcula (`calcular_validacion.py`)

- Lee el CSV que exporta la aplicación y la clave de los casos; escribe cifras, tablas y párrafos de resultado.
- Por par (tanda 3): estimadores ponderados por el inverso de la probabilidad de inclusión de cada estrato; intervalos con
  la distribución de confianza de Clopper y Pearson (en pruebas sintéticas con 200 réplicas, cobertura del 94,5 % en la
  sensibilidad, 99 % en la especificidad y 99,5 % en el valor predictivo).
- La sensibilidad por par queda ancha (unos 0,43 de ancho con 150 pares, por el peso de los 12 704 ceros sin el nombre en el
  cuerpo); por eso el guion informa también la sensibilidad entre pares que nombran a la víctima, y la cifra central se
  corrige por víctima (tandas 1, 2 y D), no con la sensibilidad por par.
- Cifra central corregida: 64, menos las víctimas que salen por la tanda 2, más las que entran por la tanda 1, con «no se
  puede saber» contado en las dos direcciones.
- Tanda D: la proporción de las 15 con nota hallada, llevada a las 64, con intervalo de Jeffreys. Si ninguna de las 15 tiene
  nota, el límite superior de 95 % es de unas 10 víctimas de las 64 (14 con Clopper y Pearson).
- Si la tanda 3 no halla ninguna omisión, el guion no extrapola a los pares no releídos y lo dice.

## Tiempo estimado

Tanda 1, unos 161 minutos; tanda 2, 258 (167 la primera parte); tanda 3, 108; tanda D, unos 248; segundo lector, unos 102.
Son supuestos (20 s más 0,12 s por palabra por caso); la aplicación mide el tiempo real desde el caso 15.

## Límites

- Una sola persona salvo que haya segundo lector; la pregunta única no mide encuadre.
- La primera parte de la tanda 2 cubre 33 de las 64; para las otras 31 solo sirven la tanda 3 y la D.
- Con 15 víctimas, la tanda D descarta un problema grande, no afina.
