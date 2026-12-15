# La prensa como sistema de captura: piloto con universo conocido

Documento interno del estudio de captura y recaptura (5 de diciembre de 2026). Solo conteos, proporciones y estimaciones agregadas.
Todas las cifras, con su archivo de origen, están en `cifras_captura.csv`. La réplica con cuatro años y ocho medios
está en `RESULTADOS_CUATRO_ANIOS.md`.

## 1. Pregunta y diseño

Cada uno de los once medios nacionales del núcleo se trata como una lista que captura o no a cada víctima. El
universo se conoce: las 418 víctimas de la lista de referencia en 2024 y 2025. De ellas, 354 tienen al menos una
nota y 64 ninguna. Un analista que solo viera a las 354 y sus historias de captura (qué medios las cubrieron),
¿cuántas víctimas sin nota estimaría con los métodos de sistemas múltiples?

El estimando es exacto: N = 418, luego 64 víctimas sin nota en los datos tal como están. Las 40 celdas sin observar
de las víctimas sin nota permiten un segundo número: si todas esas celdas hubieran sido notas, quedarían 28 sin
nota. Por eso se informa la estimación frente al valor verdadero (64) y frente al rango 28 a 64; una estimación por
encima de 64 sobrestima en cualquier caso.

Guiones en `guiones\`, resultados en `resultados\`, figuras en `figuras\`. R 4.6.2 con Rcapture 1.4-4 y LCMCR
0.4.14 (instalados de CRAN en una biblioteca aparte); Python canónico para la matriz, el descriptivo, la dependencia,
la verificación y las figuras. Semillas fijas en todo.

## 2. Datos (paso 1)

- Matriz 418 × 11 con tres estados, desde `02_datos\base_v12_ampliada\celdas_v10.csv` (solo lectura). Control:
  1 075 celdas con nota, 3 268 ceros, 255 sin observar, 64 víctimas sin nota, 28 de ellas con los once medios
  observados. Coincide, y coincide víctima a víctima con la marca de la base.
- Tres tratamientos de la celda sin observar: (i) como cero; (ii) sin El Heraldo en 2024 (diez listas ese año, once
  en 2025; los dos años se estiman por separado y se suman); (iii) verosimilitud que omite la celda (la lista no
  operó para esa víctima), posible solo en los modelos condicionales con covariable individual (Mt de Huggins y Rasch
  con efecto aleatorio). En ii las víctimas sin nota siguen siendo 64 (ninguna víctima de 2024 tenía nota solo en El
  Heraldo) y la cota baja a 47.
- Versión con los 8 regionales: cada regional opera solo dentro de su alcance (788 celdas dentro, 2 556 fuera; 175
  con nota, 543 ceros, 70 sin observar). Las 418 víctimas tienen al menos un regional en alcance porque Radio Nacional
  es de todo el país. Con las 19 listas, 365 víctimas tienen alguna nota y 53 ninguna (cota 17).

## 3. Descriptivo de captura (paso 2)

| Medios con nota | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 o más |
|---|---|---|---|---|---|---|---|---|
| Víctimas | 64 | 91 | 72 | 72 | 48 | 28 | 24 | 19 |

Curva de acumulación (figura 1): en orden codicioso, el primer medio cubre a 239 víctimas (57,2 %), dos a 303
(72,5 %), tres a 321, cuatro a 336, cinco a 344 (82,3 %); los seis restantes suman 10 (84,7 %). En orden al azar
(2 000 permutaciones), la media es 24,4 % con un medio, 65,5 % con cinco y 84,7 % con once. La curva se aplana pronto:
las últimas víctimas que se suman son pocas por medio, que es la forma de una población heterogénea.

## 4. Estimadores vistos solo con las capturadas (paso 3)

Tabla única. Víctimas sin nota estimadas (valor verdadero 64; rango 28 a 64), con intervalo de 95 % (bootstrap de
seudopoblación de 500 réplicas para Zelterman, cobertura y jackknife; intervalo log-normal de Chao; perfil de
verosimilitud para los log-lineales; método delta log-normal para Huggins y Rasch; intervalo de credibilidad para las
clases latentes).

| Método | i: sin observar como cero | Error | ii: sin El Heraldo 2024 | iii: celda omitida | 19 listas (verdad 53) |
|---|---|---|---|---|---|
| Chao, cota inferior | 52,3 (30,7 a 89,2) | -11,7 | 59,9 (37,1 a 106,3) | | 56,5 (32,8 a 97,4) |
| Zelterman | 91,6 (43,5 a 154,0) | +27,6 | 104,4 (51,7 a 192,1) | | 113,1 (56,2 a 205,8) |
| Cobertura de muestra (Lee y Chao) | 68,5 (44,6 a 94,8) | +4,5 | 74,9 (47,6 a 104,1) | | 61,0 (39,7 a 89,9) |
| Jackknife de orden 1 | 82,7 (61,0 a 107,3) | +18,7 | 85,9 (60,6 a 108,7) | | 81,5 (58,0 a 108,0) |
| Jackknife de orden 2 | 104,2 (66,9 a 141,2) | +40,2 | 109,7 (70,7 a 148,5) | | 106,0 (69,2 a 148,8) |
| Log-lineal M0 | 12,0 (4,9 a 19,7) | -52,0 | 13,9 (6,3 a 22,5) | | |
| Log-lineal Mt | 6,1 (1,2 a 11,4) | -57,9 | 7,1 (2,0 a 13,1) | | |
| Mh Chao | 52,3 (27,5 a 84,1) | -11,7 | 56,9 (31,6 a 93,8) | | |
| Mh Poisson | 14,5 (6,6 a 23,1) | -49,5 | 17,9 (9,1 a 28,0) | | |
| Mh Darroch | 50,8 (30,8 a 74,2) | -13,2 | 56,3 (34,9 a 83,5) | | |
| Mth Chao (Rasch condicional, cota inferior) | 44,5 (22,9 a 72,7) | -19,5 | 49,4 (26,9 a 82,1) | | |
| Mth Poisson | 9,2 (3,0 a 15,9) | -54,8 | 11,4 (4,4 a 19,3) | | |
| Mth Darroch (Rasch condicional, Darroch y otros 1993) | 66,5 (41,2 a 96,9) | +2,5 | 76,9 (48,3 a 115,0) | | |
| Mt + pares por BIC (15 pares) | 48,3 (27,0 a 74,9) | -15,7 | 45,5 (26,1 a 71,6) | | |
| Mt + pares por AIC (25 pares) | 61,3 (35,0 a 94,8) | -2,7 | 64,3 (37,9 a 102,0) | | |
| Mth Darroch + pares por BIC (2 pares) | 70,3 (43,6 a 102,6) | +6,3 | 81,5 (50,5 a 123,9) | | |
| Mth Darroch + pares por AIC (8 pares) | 64,5 (37,7 a 98,1) | +0,5 | 75,5 (44,8 a 119,9) | | |
| Mt condicional (Huggins) | 6,1 (2,7 a 13,7) | -57,9 | 7,1 (3,8 a 16,3) | 6,6 (3,0 a 14,6) | 4,4 (1,7 a 11,1); iii 4,5 |
| Rasch, efecto aleatorio normal, verosimilitud truncada | 96,3 (58,2 a 159,6) | +32,3 | 114,7 (69,1 a 212,6) | 110,0 (65,7 a 184,3) | 60,0 (37,0 a 97,3); iii 90,6 (55,5 a 147,9) |
| Clases latentes bayesianas (LCMCR, K = 10) | 17 (8 a 29) | -47 | 19 (10,4 a 33,2) | | 28 (15 a 47) |

Notas a la tabla:
- En ii la verdad sigue siendo 64 y la cota 47; en la versión de 19 listas la verdad es 53 y la cota 17. En la
  versión de 19 listas no se ajustaron log-lineales (2^19 historias).
- Los intervalos de i cubren el valor verdadero en 13 de 20 métodos; no lo cubren Jackknife 2, M0, Mt, Mh y Mth
  Poisson, Huggins y LCMCR.
- Dentro del rango 28 a 64 caen Chao, Mh Chao, Mh Darroch, Mth Chao, Mt con pares; justo por encima de 64, Mth
  Darroch con y sin pares y la cobertura de muestra.
- Mh Chao y la cota de Chao coinciden (52,28) porque el log-lineal de Chao reproduce la misma cota con t = 11.
- Verificación independiente en Python (statsmodels): Chao 52,279, Mt 6,079 y Mth Darroch 66,524, iguales a R
  (`resultados\p3_verificacion_python.json`). Mt condicional de Huggins (programado aparte) iguala a Mt de Rcapture.
- **Clases latentes**: previa gamma(0,25; 0,25) sobre la concentración, K = 10, 20 000 de calentamiento y 5 000
  muestras. Diagnóstico: K = 2, 5, 10, 20, tres semillas y cadenas de 300 000 iteraciones dan 17; cinco previas de
  la concentración (medias 0,1 a 10) y K = 10 o 30 dan 17 a 19. La subestimación no viene de la previa ni de la
  cadena. Sin los dos medios con menos de cinco capturas, la estimación sube a 39 a 44: las listas casi vacías la
  empujan hacia abajo.
- Rasch truncado: sigma 1,57 (1,77 en iii); sin problemas de borde.

## 5. Cuántas listas hacen falta (paso 4)

Subconjuntos de k medios (todos si son 200 o menos; 200 al azar si son más; clases latentes en 25 por k).
Mediana (y mitad central) de estimado sobre verdadero, figura 3:

| k | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|
| Chao | 0,60 (0,46 a 1,10) | 0,62 (0,47 a 0,88) | 0,60 (0,48 a 0,83) | 0,59 (0,51 a 0,73) | 0,64 (0,55 a 0,74) | 0,68 (0,59 a 0,76) | 0,73 (0,66 a 0,77) | 0,77 (0,75 a 0,80) |
| Mejor log-lineal (AIC) | 0,33 (0,25 a 0,45) | 0,56 (0,37 a 0,84) | 0,63 (0,44 a 1,00) | 0,75 (0,46 a 1,11) | 0,88 (0,58 a 1,21) | 0,94 (0,69 a 1,15) | 1,00 (0,78 a 1,14) | 1,02 (0,97 a 1,06) |
| Clases latentes | 0,31 | 0,42 | 0,39 | 0,38 | 0,38 | 0,31 | 0,35 | 0,30 |

Con pocas listas todo subestima. El mejor log-lineal (que el criterio elige cada vez más como Mth Darroch) deja de
sesgar hacia las 8 a 10 listas; Chao sigue siendo cota inferior (0,77 con diez); las clases latentes no mejoran con
más listas.

## 6. Dependencia entre medios (paso 5)

- 31 de 55 pares tienen todas sus casillas de al menos cinco víctimas y se informan (figura 4).
- Razón de momios marginal: 28 de 31 mayores que 1 con significación; mediana 3,54. A primera vista, los medios
  «se copian».
- Dado el modelo de Rasch (log-lineal de cuasi simetría sobre la tabla completa de 2^11 historias: efecto de medio y
  puntaje libre): ninguna mayor que 1 con significación; 4 menores que 1, todas con Colombia Informa (frente a El
  Espectador, La Silla Vacía, Cambio y El Heraldo); mediana 0,99. Cinco pares llevan el 65 % del cociente de
  verosimilitud; cuatro de ellos son esos pares negativos de Colombia Informa.
- Texto compartido (insumo agregado de la exposición, 2024 y 2025): ninguna relación con la dependencia. Spearman con
  la contención media: -0,04 (marginal) y 0,12 (condicional), 26 pares; con la tasa de texto compartido: 0,03 y 0,35,
  21 pares; p entre 0,12 y 0,89.

## 7. Estratos (paso 6)

Suma de los estimados por estrato frente al estimado sin estratos (error en víctimas sin nota, verdad 64):

| Método | Sin estratos | Por rol | Por año | Por tamaño del hecho |
|---|---|---|---|---|
| Chao | -11,7 | -9,7 | -8,5 | -11,6 |
| Jackknife 1 | +18,7 | +18,7 | +18,7 | +18,7 |
| Mth Darroch | +2,5 | +1,8 | +4,5 | +8,4 |
| Mth Darroch + pares (BIC) | +6,3 | +6,1 | +4,6 | +8,7 |
| Rasch truncado | +32,3 | +31,4 | +40,9 | +45,9 |
| Clases latentes | -47 | -48 | -46 | -48 |

Verdades por estrato: líderes 55 y firmantes 9; 2024 29 y 2025 35. Por tamaño del hecho (386 víctimas en hechos de
una, 32 en hechos de varias) solo se informa la suma, porque el estrato pequeño tiene menos de cinco víctimas sin
nota. Estratificar mueve el error hasta 14 víctimas (entre 0,1 y 13,6), en las dos direcciones, siempre dentro de la mitad del ancho
de los intervalos.

## 8. Calibración por simulación (paso 7)

Rasch con efecto aleatorio normal ajustado a las 418 (las celdas sin observar se omiten): sigma 1,54. El modelo
espera 71,6 víctimas sin nota (hay 64), 80,1 con una sola nota (hay 91) y 73,8 con dos (hay 72). Se simularon 500
matrices de 418 con ese modelo y la misma máscara de celdas sin observar (como cero), y se aplicaron los estimadores
a las filas con alguna captura (pares y clases latentes en las 100 primeras). Figura 5.

| Método | Error simulado: mediana (2,5 % a 97,5 %) | Error observado | Percentil del observado |
|---|---|---|---|
| Chao | -31,2 (-54,8 a -0,1) | -11,7 | 0,92 |
| Cobertura de muestra | -16,7 (-41,0 a 12,7) | +4,5 | 0,94 |
| Jackknife 1 | +1,3 (-21,4 a 27,5) | +18,7 | 0,92 |
| Mt | -66,0 (-82,0 a -51,4) | -57,9 | 0,84 |
| Mth Darroch | -21,7 (-46,4 a 6,3) | +2,5 | 0,95 |
| Mth Darroch + pares (BIC) | -19,8 (-46,0 a 15,7) | +6,3 | 0,94 |
| Rasch truncado | -5,7 (-38,2 a 37,0) | +32,3 | 0,96 |
| Clases latentes | -51 (-69 a -29,5) | -47 | 0,62 |

El observado cae dentro del intervalo simulado en todos los métodos, pero siempre en la parte alta (percentiles 0,84 a
0,96, salvo las clases latentes, 0,62): los datos reales tienen más víctimas con una sola nota y menos sin ninguna
que lo que la cola normal de Rasch implica. No hay rastro de una clase de víctimas invisibles por encima de la
heterogeneidad; hay lo contrario, una cola baja más delgada que la normal, y por eso el Rasch truncado sobrestima.

## 9. Sensibilidad al enlace (paso 8)

La base trae la vía de cada celda con nota: 988 por acuerdo de los dos codificadores, 54 decididas por el
adjudicador, 33 halladas por el archivo de Internet. Quitar las adjudicadas deja 349 víctimas con nota y 69 sin
nota; quitar las del archivo deja la verdad en 64; quitar ambas (87 celdas), 69. Errores frente a la verdad de cada
variante:

| Método | Base | Sin adjudicadas | Sin archivo de Internet | Sin ambas |
|---|---|---|---|---|
| Chao | -11,7 | -14,3 | -10,9 | -13,5 |
| Cobertura de muestra | +4,5 | +5,5 | +6,0 | +7,1 |
| Mth Darroch | +2,5 | +4,1 | 0,0 | +2,0 |
| Mth Darroch + pares (BIC) | +6,3 | +5,9 | +2,6 | +2,8 |
| Rasch truncado | +32,3 | +36,7 | +25,0 | +28,9 |
| Clases latentes | -47 | -51 | -46 | -49 |

El orden y el tamaño de los errores no dependen de las celdas menos seguras.

## 10. Lectura de las hipótesis de `IDEAS.md`

- **H1 (sin heterogeneidad subestiman; con heterogeneidad se acercan): se sostiene a medias.** M0 y Mt dan 12 y 6
  frente a 64: la subestimación sin heterogeneidad es enorme y sale igual en todas las variantes. Pero admitir
  heterogeneidad no basta: la forma importa. Con heterogeneidad de Poisson (Mh y Mth) se sigue en 9 a 15; las clases
  latentes dan 17; la cota de Chao, 52; el jackknife y Zelterman sobrestiman (83 a 104); y el Rasch con cola normal,
  96. Solo la heterogeneidad cuadrática de Darroch (Mth Darroch, 66,5) y la cobertura de muestra (68,5) quedan a
  menos de cinco víctimas. La réplica de cuatro años mantiene el signo de cada familia pero no esa precisión.
- **H2 (dependencia positiva que explica parte del error): no se sostiene.** La dependencia marginal es positiva
  (mediana 3,54), pero dado Rasch desaparece: ninguna razón de momios positiva significativa, y las únicas que quedan
  son negativas y de un medio alternativo (Colombia Informa cubre víctimas distintas de las de los grandes medios).
  No se relaciona con el texto compartido. Añadir pares por criterio de información mueve la estimación pocas
  víctimas (de 66,5 a 64,5 o 70,3). La misma lectura sale con cuatro años y ocho medios.
- **H3 (estratificar reduce el error): no se sostiene.** Por rol, año o tamaño del hecho el error cambia hasta 14
  víctimas en ambas direcciones; Chao mejora un poco (de -11,7 a -8,5 por año), Mth Darroch y Rasch empeoran por
  tamaño del hecho.
- **H4 (el error que queda tras Rasch es pequeño frente al que el modelo predice): se sostiene.** Todos los errores
  observados caen dentro del intervalo simulado y, para los métodos que subestiman, son menores que el típico del
  modelo (Chao -11,7 frente a -31,2). Lo que falla no es una clase oculta ni la dependencia: es la forma de la
  heterogeneidad (cola baja menos pesada que la normal).

## 11. Límites

- **La lista de referencia no es el universo de asesinatos.** Es la lista de Indepaz de líderes sociales y
  firmantes de paz asesinados, que se construye en parte con prensa (además de organizaciones sociales y otras
  fuentes; la base no registra la fuente de cada caso). Una víctima que ninguna prensa cubre tiene, probablemente,
  menos probabilidad de entrar en la lista. Lo que aquí se valida es la capacidad de once medios nacionales para
  recuperar a las víctimas de esa lista que ellos mismos no cubrieron, no el subregistro total de asesinatos; el
  64 es, si acaso, un mínimo del verdadero «fuera de la prensa».
- El instrumento que decide si una nota habla de la víctima es automático (reglas, modelo de lenguaje local y
  adjudicador), sin muestra leída por personas; el paso 8 muestra que las celdas menos seguras no cambian la lectura.
- Dos años y once medios; dos medios casi no capturan (menos de cinco víctimas cada uno) y pesan en las clases
  latentes.
- 255 celdas sin observar (40 en víctimas sin nota); los tres tratamientos dan el mismo orden de métodos.
- La validación es un solo universo: la réplica de cuatro años (otro marco, ocho medios) muestra que el error de un
  mismo método varía entre años de -21 a +31 víctimas.

## 12. Frase de hallazgo

Con un universo conocido de 418 víctimas, once medios nacionales usados como listas permiten estimar a las 64 que
ninguno cubrió solo si el modelo admite heterogeneidad entre víctimas con la forma adecuada: los estimadores sin
heterogeneidad recuperan menos de una quinta parte, las clases latentes bayesianas poco más de un cuarto, y los
mejores (Mth de Darroch y cobertura de muestra) quedan a menos de cinco víctimas en este universo pero se equivocan
entre -21 y +31 por año en una réplica con ocho medios; la dependencia aparente entre medios es heterogeneidad de las
víctimas y no copia, de modo que la prensa sola acota el subregistro, pero no lo fija.

## 13. Archivos

- Datos derivados: `datos\matriz_nucleo.csv`, `covariables.csv`, `via_celdas.csv`, `matriz_regional.csv`,
  `control_paso1.json`; `datos\marco8\`. Identificadores internos; no se comparten.
- Resultados: `resultados\p2_*` a `p8_*`, `m8_*`, `lcmcr_previas.csv`; los que terminan en `_LOCAL` llevan casillas
  por estrato y no se comparten.
- Figuras (PNG a 200 ppp): `fig1_curva_acumulacion`, `fig2_estimaciones`, `fig3_error_segun_k`, `fig4_dependencia`,
  `fig5_error_observado_vs_simulado`, `fig6_cuatro_anios`.
- Guiones: `g01` a `g12` (Python) y `r00` a `r11b` (R); `r_comun.R` y `r_bateria.R` tienen los estimadores.
