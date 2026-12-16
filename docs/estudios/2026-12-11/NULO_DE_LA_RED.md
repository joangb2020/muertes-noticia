# Verificación: el nulo de la red y las pruebas conjuntas (12 de diciembre de 2026)

Este documento responde: ¿el muestreador del nulo de márgenes fijos visita todas las redes posibles y con la misma
probabilidad? ¿Cambian las colas y los valores p si se usa una cadena que sí lo hace? ¿Qué contrastes son firmes y cuáles
quedan al borde? ¿Son válidas la corrección de Westfall y Young y la prueba global? ¿Qué era una familia declarada antes de
recalcular y qué se añadió después? Responde a observaciones de dos revisiones externas sobre
[REANALISIS.md](REANALISIS.md) y da las cifras de red que usa la versión final del artículo.

Solo agregados; ningún archivo lleva datos por víctima. Guiones y tablas: `analisis/a02_red/nulo_lazos/`
(`v2_comun.R`, `v2_nucleos.cpp`, `v2_01_verifica.R`, `v2_01b_nucleo_exacto.R`, `v2_02_cadena.R`, `v2_03_tablas.R`;
tablas en `tablas/`; las salidas de consola no se incluyen). Máscara simétrica de El Heraldo en todo, como en el reanálisis. Con las
20 000 redes de bola curva del reanálisis, `v2_03_tablas.R` reproduce exactamente sus p, Holm y Westfall y Young
(diferencia máxima 5e-16), así que las comparaciones usan el mismo código.

## Resumen

1. **La referencia es la cadena de ciclos.** Además de los intercambios entre dos medios, voltea lazos sin cuerdas (ciclos
   que alternan celdas con 1 y con 0 entre g medios y g víctimas, todas observadas). En 100 casos pequeños enumerables su
   núcleo de transición exacto es simétrico, deja invariante la distribución uniforme y conecta todo el conjunto; la bola
   curva (el curveball restringido de `analisis/a02_red/margenes_fijos/`) deja el conjunto partido en dos en 7 de ellos.
2. **Con 20 000 redes de cada cadena nada cambia en los datos reales**: medias, cuantiles extremos y valores p coinciden
   dentro del error de Monte Carlo. La diferencia de 0,36 aristas en la cercanía que dio el reanálisis no se reproduce.
3. **Firmes**: homofilia por hecho, homofilia por región y cercanía regional. **Al borde**: la homofilia por región sin los
   dos diarios regionales y la co-cobertura entre pares de medios medida con G².
4. **Pruebas conjuntas**: Holm es la corrección de referencia; Westfall y Young solo dentro de la red por víctima; la
   prueba global, sobre los quince estadísticos de esa red.
5. **Familia declarada, no registro previo**: la familia de 24 se fijó antes del reanálisis pero se eligió durante la
   exploración de los mismos datos; la cercanía, la G² y la suma restringida son posteriores.

## 1. La cadena de ciclos está bien hecha

Tres comprobaciones en casos pequeños donde se puede enumerar todo el conjunto de matrices con esos márgenes y esa
máscara: 101 casos de 3 × 3 a 6 × 7, de 2 a 198 matrices, 62 de ellos con lazos sin cuerdas de grado 3 o más
(`tablas/v2_01_casos.csv`, `v2_01_simulaciones.csv`, `v2_01b_nucleo_exacto.csv`).

1. **Los lazos que enumera el guion son todos los que hay**: en los 101 casos coinciden con los ciclos inducidos de
   longitud 2g (g de 3 en adelante) del grafo de celdas observadas, contados por fuerza bruta.
2. **Soporte completo**: con intercambios 2 × 2 más lazos el grafo de movimientos tiene una sola componente en los 101
   casos; con solo intercambios 2 × 2 (lo que alcanza la bola curva) el conjunto se parte en dos en 7 casos (dos
   contraejemplos construidos y cinco generados al azar). Simulando desde tres inicios, la cadena de ciclos visitó todas las
   matrices, en la versión de R y en la de C++.
3. **Distribución estacionaria uniforme, exacta** (100 casos de hasta 250 matrices): los núcleos de una propuesta 2 × 2, de
   una propuesta de lazo y de un paso de la bola curva son simétricos y doblemente estocásticos (error máximo 1e-14). Un
   paso de la cadena de ciclos (tres propuestas 2 × 2 y una de lazo) tiene una sola clase comunicante en los 100 casos; la
   bola curva, dos en 7. Las transiciones simuladas coinciden con la fila exacta del núcleo (prueba G en 98 casos).

Respaldo teórico: la diferencia entre dos matrices con los mismos márgenes y la misma máscara se descompone en ciclos
alternantes sobre celdas observadas; un ciclo con cuerda se parte en dos más cortos, uno de ellos aplicable; por inducción,
voltear ciclos sin cuerdas conecta el conjunto, y como las propuestas son simétricas la cadena es uniforme en él. La
verificación exacta es en casos pequeños; en los datos reales la evidencia es empírica.

## 2. Las dos cadenas con 20 000 redes en los datos reales

`v2_02_cadena.R`: cuatro cadenas por muestreador, 5 000 redes cada una. Bola curva como en el reanálisis (3 000 pasos de
calentamiento, 30 entre redes). Lazos: 60 000 pasos de calentamiento y 3 000 entre redes (cada paso, tres propuestas 2 × 2
y una de lazo); autocorrelación de retardo uno entre −0,10 y 0,09. Inicios: lo observado y tres redes alejadas de ello
(comparten del 40 % al 72 % de las aristas), los mismos para los dos muestreadores. Márgenes por año y celdas sin observar
intactos en las ocho cadenas; R-hat de 0,9999 a 1,0005. La máscara tiene lazos de grado tres o más (278 en 2024 y 23 274
en 2025 con la víctima como nodo).

**Medias y colas** (`tablas/v2_03_lazos_frente_curveball.csv`, `v2_03_colas.csv`): en los 36 estadísticos, las medias nulas
de las dos cadenas difieren 1,2 errores de Monte Carlo como máximo; la fracción de redes de ciclos más allá de los
cuantiles 0,5 % y 99,5 % de la bola curva va de 0,34 % a 0,69 % en los estadísticos continuos; los cuantiles 0,1 % y
99,9 % coinciden salvo en la homofilia por región, cuya cola es apenas más ancha con lazos (percentil 99,9 de 0,2279
frente a 0,2275), lejos de lo observado (0,2328). Los valores p difieren 2,6 errores como máximo, lo mismo que dos
corridas de la bola curva entre sí. En la cercanía, la media nula es 20,85 aristas con lazos y 20,83 con bola curva (0,7
errores): la diferencia de 0,36 aristas del reanálisis venía de 2 000 redes de ciclos poco mezcladas (100 pasos entre
redes).

**Firmes y al borde** (`tablas/v2_03_contrastes.csv`; tres corridas de 20 000 redes: la bola curva del reanálisis, la bola
curva y la cadena de ciclos de esta verificación):

| Contraste | Observado | Media nula (lazos) | z (lazos) | Redes que llegan, de 20 000 (bola curva / lazos) | p en las tres corridas | Lectura |
|---|---|---|---|---|---|---|
| Homofilia por hecho | 0,00223 | 0,00181 | 6,83 | 0 / 0 | 0,0001 | firme |
| Homofilia por región | 0,2328 | 0,2233 | 7,25 | 0 / 0 | 0,0001 | firme |
| Cercanía regional (aristas en su región) | 44 | 20,85 | 7,74 | 0 / 0 | 0,0001 | firme |
| Región sin los dos diarios regionales | 0,2346 | 0,2304 | 3,32 | 22 / 22 | 0,0021 a 0,0023 | al borde |
| G² de pares, víctima | 30,9 | 15,53 | 3,91 | 21 / 21 | 0,0019 a 0,0022 | al borde |
| S de pares, víctima | 108,8 | 55,0 | 3,82 | 37 / 41 | 0,0038 a 0,0042 | no pasa |
| NODF entre medios | 68,33 | 61,98 | 1,72 | 44 / 54 | 0,0044 a 0,0055 | no pasa |

Ninguna de 60 000 redes nulas (tres corridas) llega a los tres firmes; la cota del 95 % de su p de dos colas, con el
tamaño efectivo de la cadena de ciclos, va de 0,0003 a 0,0005, bajo el umbral de Bonferroni de la familia de 25
(0,0020). Pasan Bonferroni, Holm y Westfall y Young en todas sus versiones. Los dos al borde cambian de decisión con el
ruido de Monte Carlo: la región sin los regionales pasa Holm en una de las tres corridas; la G² pasa Bonferroni en una y
Holm en las tres. Se tratan como indicios, no como resultados que pasan. La tabla completa de la familia, con la cadena de
lazos, es la del suplemento del artículo; la sensibilidad a la máscara sigue en [REANALISIS.md](REANALISIS.md).

## 3. Westfall y Young y la prueba global

**Qué hacía el reanálisis.** Corría ocho subcadenas propias (víctima por año, hecho por año, nueve medios, nueve medios con
hechos de una víctima) y juntaba los p de la réplica b de cada una como si salieran de una misma red. Las del hecho no se
derivan de la red por víctima: emparejar por índice impone independencia entre bloques (correlación media entre los p de
réplica, 0,02). Eso no es un nulo conjunto.

**Dos nulos coherentes** (`v2_03_tablas.R`; `tablas/v2_03_correcciones.csv`):

- **Derivado**: en cada réplica, las matrices por hecho y de nueve medios salen de la misma red por víctima. Es un nulo
  conjunto, pero cambia la hipótesis de los estadísticos del hecho y de nueve medios (ya no fija los grados de los
  hechos), así que no sirve de referencia para ellos. Muestra que para la red por víctima el emparejamiento era
  conservador.
- **Por bloques**: Westfall y Young solo entre los estadísticos de una misma matriz simulada (quince de la red por víctima,
  dieciséis con la cercanía; siete del hecho; uno y uno de nueve medios), cada bloque al nivel 0,05 por su fracción de la
  familia. Es válido sin suponer nada sobre la dependencia entre bloques.

| Familia de 25, cadena de ciclos | Bonferroni | Holm | Westfall y Young emparejado | Westfall y Young por bloques |
|---|---|---|---|---|
| Con S para los pares de medios | 3 | 3 | 4 | 3 |
| Con G² en lugar de S | 3 | 5 | 5 | 4 |

Los tres firmes pasan en todas las columnas. La región sin regionales pasa Westfall y Young emparejado pero no por bloques
(está sola en su bloque, con umbral 0,0020).

**Prueba global** (`tablas/v2_03_global.csv`): número de contrastes con p menor que 0,05.

| Nulo | Observados | Media nula | Percentil 99 | Máximo en 20 000 |
|---|---|---|---|---|
| Familia de 24, emparejada por índice (reanálisis) | 16 de 24 | 1,1 | 5 | 10 |
| Familia de 24, derivada, lazos | 18 de 24 | 1,1 | 7 | 14 |
| Solo la red por víctima, lazos | 10 de 15 | 0,7 | 4 | 8 |

Emparejar por índice estrecha la distribución nula del conteo (máximo 10 frente a 14 o 15 con el nulo derivado): para la
prueba global es anticonservador, aunque aquí no cambia la conclusión. La versión coherente es la de la red por víctima:
**10 de los 15 estadísticos tienen p menor que 0,05; en 20 000 redes nulas ese número tiene media 0,7 y máximo 8.**

## 4. Qué era familia declarada y qué posterior

Por las fechas de modificación de los guiones y las bitácoras del proyecto:

| Cuándo | Qué quedó fijado |
|---|---|
| 2 de diciembre de 2026 | Nulo del capítulo de red: 1 000 redes en general, 500 en las homofilias y en la región sin regionales, 300 en la modularidad; las homofilias por hecho y por región ya se calculan |
| 3 de diciembre | La lista de los 24 contrastes que el capítulo muestra contra el nulo (la familia de 24); con la base de entonces, cinco pasan Bonferroni |
| 5 de diciembre | Base ampliada: de 24 contrastes, 12 bajo 0,05 y ninguno bajo el umbral de Bonferroni |
| 10 de diciembre | La cercanía regional, como prueba dirigida fuera de la familia, después de conocer la homofilia por región |
| 11 de diciembre, antes de la primera réplica del reanálisis | Familia de 24; de 25 con la cercanía; variante con G²; suma restringida a pares con esperado de 5 o más como sensibilidad; modularidad con la mejor de cinco corridas; máscara simétrica como principal |

Lectura: la familia de 24 se fijó en el código antes del reanálisis, pero sus estadísticos se eligieron durante el
análisis exploratorio de los mismos datos: es una familia declarada, no un registro previo. Lo que el reanálisis tiene de
confirmatorio es recalcular con más resolución una familia ya fijada. La cercanía regional, la G² y la suma restringida se
añadieron después de ver resultados: son descomposiciones y sensibilidades posteriores, con ajuste por multiplicidad pero
sin estatus confirmatorio.

**Por qué antes ningún contraste pasaba.** Con 500 redes el menor p posible de dos colas es 2/501 = 0,0040 y con 300,
0,0066: las seis homofilias y la modularidad no podían pasar el umbral de Bonferroni (0,0021). Con 1 000 redes el mínimo es
0,0020, apenas bajo el umbral: los otros 17 contrastes solo podían pasar si ninguna red llegaba (así pasaron cinco el 3 de
diciembre). El reanálisis cambió además la máscara de El Heraldo, pasó de una cadena a cuatro, calculó todo sobre las
mismas redes y dio a la modularidad el mismo esfuerzo en lo observado y en el nulo; el calentamiento y el espaciado (3 000
y 30) no cambiaron. Con la máscara original y 20 000 redes también pasan Bonferroni la homofilia por hecho, por región y
por región sin regionales: para las homofilias, lo que impedía pasar era la resolución; para las sumas de pares, la
máscara y el ruido de Monte Carlo.

## Límites

- La verificación exacta es en casos pequeños; en los datos reales la evidencia es empírica (dos muestreadores, inicios
  dispersos, R-hat, colas). No hay prueba de mezcla rápida en el conjunto real.
- No existe una sola red simulada que fije a la vez los grados de las víctimas y los de los hechos: por eso la
  recomendación es Holm y Westfall y Young por bloques, no un nulo conjunto de toda la familia.
- La autocorrelación entre réplicas hace que el error por lotes subestime algo; se informa junto al rango entre cadenas.
- Las cadenas arrancan en lo observado o en redes alcanzables desde ello; no es el método en paralelo de Besag y Clifford.

## De dónde sale cada cifra

| Cifra | Guion | Tabla |
|---|---|---|
| Lazos completos, soporte, núcleo exacto, 7 de 100 | `v2_01_verifica.R`, `v2_01b_nucleo_exacto.R` | `tablas/v2_01_casos.csv`, `v2_01_simulaciones.csv`, `v2_01b_nucleo_exacto.csv` |
| Cadenas, R-hat, inicios, lazos en la máscara | `v2_02_cadena.R` | salida de consola del guion (no incluida) |
| Medias, colas, p, firmes y al borde | `v2_03_tablas.R` | `tablas/v2_03_contrastes.csv`, `v2_03_lazos_frente_curveball.csv`, `v2_03_colas.csv` |
| Correcciones y prueba global | `v2_03_tablas.R` | `tablas/v2_03_correcciones.csv`, `v2_03_global.csv` |
