# Estudio complementario: reanálisis de la inferencia de red y de las cifras (11 de diciembre de 2026)

Este documento responde: ¿qué cambia en la inferencia de red si los contrastes contra el nulo de márgenes fijos se corren
con 20 000 redes en cuatro cadenas, como una familia declarada y corregida, con una máscara de celdas observadas que no
depende del resultado? ¿Cómo se define y cuánto vale la cercanía regional? ¿Cómo se cuenta el flujo de lectura y cuánto
vale el kappa? Solo agregados. Guiones, tablas, figuras y la tabla de cifras canónicas (`cifras_canonicas.csv` y
`.tex`): `analisis/ronda_2026-12-11/reanalisis/`. Las cifras de red de `resultados/` (máscara actual, 2 000 redes, sin
familia) quedan como corrida exploratoria. Una verificación posterior ([NULO_DE_LA_RED.md](NULO_DE_LA_RED.md)) cambió el
muestreador de referencia a la cadena de lazos, rehízo la corrección de Westfall y Young y la prueba global, y separó lo
declarado de lo posterior: las tablas de contrastes de abajo ya llevan las cifras de la cadena de lazos que usa el
artículo final, iguales a las de la bola curva de este reanálisis dentro del error de Monte Carlo.

## Resumen

1. **Por encima de los grados quedan el hecho y la región.** Con 20 000 redes y la máscara simétrica, pasan Bonferroni,
   Holm y Westfall y Young la homofilia de la co-cobertura por hecho, la homofilia por región y la cercanía regional (z de
   6,8 a 7,7; ninguna de 20 000 redes llega, ni de 60 000 en tres corridas). Los grados explican el anidamiento, la
   asortatividad, los ciclos de cuatro, la modularidad, la Jaccard de capas, el rol y el sector.
2. **La co-cobertura entre pares de medios queda al borde**: la suma de z² declarada no pasa con la máscara simétrica (p
   0,004) y pasa Holm con la actual (p 0,002); la G² (p de 0,0019 a 0,0022 en tres corridas) queda al borde y la suma
   restringida a pares con esperado de 5 o más, añadida después de ver resultados, la sostiene como sensibilidad.
3. **La cercanía regional se mide en aristas**: con la máscara simétrica, 44 de las 156 aristas de El Heraldo y Vanguardia
   (28,2 %) van a víctimas de su región, frente a 13,4 % bajo el nulo; razón de odds condicional 9,1 (5,0 a 17,6 por
   remuestreo de hechos). No depende de la máscara.
4. **La cifra central no se mueve**: 64; de 53 a 68 por escenarios de error de lectura; 25 si además toda celda sin observar
   tuviera nota.

## Cómo se hizo

- **Máscara simétrica (principal)**: las 143 celdas de El Heraldo de víctimas de 2024 con hecho anterior al 6 de
  septiembre pasan a sin observar, hallada o no la nota (1 042 unos, 3 268 ceros, 288 sin observar; densidad 0,242; 64 sin
  nota). La máscara actual (la de `datos/`) se corre como sensibilidad.
- **Nulo**: el intercambio de dos filas de medios en columnas observadas en las dos y del mismo año, en cadena:
  calentamiento de 3 000 pasos y 30 pasos entre redes guardadas; cuatro cadenas de 5 000 redes por máscara (semillas
  20262211 a 20265211 la simétrica, 20362211 a 20365211 la actual); márgenes y celdas sin observar comprobados al final de
  cada cadena. R-hat de 0,9999 a 1,0004; autocorrelación de retardo 1 de 0,02 a 0,34. Este es el muestreador de bola
  curva; la referencia del artículo final es la cadena de lazos, con 60 000 pasos de calentamiento y 3 000 entre redes
  ([NULO_DE_LA_RED.md](NULO_DE_LA_RED.md)).
- **Familia declarada antes de correr el reanálisis** (la del código previo, tal cual; elegida durante el análisis
  exploratorio de los mismos datos, así que no es un registro previo): 24 contrastes con la víctima y con el hecho
  como nodo (NODF total, entre víctimas y entre medios; asortatividad; ciclos de cuatro; víctimas solo en alternativos;
  Jaccard de capas; sumas de z² de pares de medios, total y por año; homofilia de la co-cobertura por hecho, región, rol y
  sector; región sin los dos regionales; modularidad), más la cercanía regional (25), y una variante con la G² de Poisson
  por par en lugar de la suma de z²; la cercanía, la G² y la suma restringida se añadieron después de ver resultados y son
  descomposiciones y sensibilidades posteriores. Valor p de dos colas (1 + c)/(B + 1) por cola, doblado, con tope 1;
  mínimo 0,0001, bajo 0,05/25 = 0,002. Correcciones de Bonferroni y Holm (la de referencia), y Westfall y Young por
  mínimo p con pasos descendentes. El reanálisis juntaba por índice de réplica cadenas independientes de la víctima, del
  hecho y de nueve medios, lo que no es un nulo conjunto; en la versión final Westfall y Young se aplica por bloques, solo
  entre estadísticos de una misma matriz simulada ([NULO_DE_LA_RED.md](NULO_DE_LA_RED.md)).

## Contrastes, por corrección y por máscara

Máscara simétrica, 20 000 redes de la cadena de lazos en cuatro cadenas de 5 000, como en el artículo final (los 25
contrastes, con p ajustados y error de Monte Carlo, en `analisis/ronda_2026-12-11/verificaciones/nulo/tablas/v2_03_contrastes.csv`
y `v2_03_correcciones.csv`; la corrida de bola curva de este reanálisis, en `tablas/familia_simetrica_contrastes.csv` y
`familia_simetrica_correcciones.csv`). B: Bonferroni; H: Holm, la de referencia; WY: Westfall y Young por bloques. «Al
borde»: la decisión cambia entre corridas.

| Contraste | Observado | Media nula | z | p | B | H | WY |
|---|---|---|---|---|---|---|---|
| Homofilia por hecho | 0,00223 | 0,00181 | 6,83 | 0,0001 | pasa | pasa | pasa |
| Homofilia por región | 0,2328 | 0,2233 | 7,25 | 0,0001 | pasa | pasa | pasa |
| Cercanía regional (aristas en su región) | 44 | 20,9 | 7,74 | 0,0001 | pasa | pasa | pasa |
| Región sin los dos regionales | 0,2346 | 0,2304 | 3,32 | 0,0023 (0,0021 a 0,0023 en tres corridas) | al borde | al borde | al borde |
| Suma de z² de pares (víctima) | 108,8 | 55,0 | 3,82 | 0,0042 | no | no | no |
| NODF entre medios | 68,33 | 61,98 | 1,72 | 0,0055 | no | no | no |
| NODF total (víctima) | 56,21 | 56,97 | −2,58 | 0,019 | no | no | no |
| Víctimas solo en alternativos | 7 | 2,6 | 2,84 | 0,026 | no | no | no |
| Modularidad (Louvain, mejor de cinco semillas en observado y nulo) | 0,2512 | 0,2444 | 1,95 | 0,036 | no | no | no |
| Ciclos de cuatro (víctima) | 57 451 | 56 117 | 1,91 | 0,062 | no | no | no |
| Asortatividad (víctima) | −0,267 | −0,290 | 1,82 | 0,065 | no | no | no |
| Homofilia por sector | 0,2115 | 0,2087 | 1,30 | 0,20 | no | no | no |
| Homofilia por rol | 0,7196 | 0,7236 | −1,06 | 0,29 | no | no | no |
| Jaccard de capas comercial y alternativa | 0,213 | 0,206 | 0,88 | 0,39 | no | no | no |

Cuántos pasan en la familia de 25 con la cadena de lazos: Bonferroni 3, Holm 3, Westfall y Young por bloques 3; con la G²
en lugar de la suma de z², 3, 5 y 4 (la G² queda al borde: p de 0,0019 a 0,0022 en tres corridas). Prueba global, solo
sobre los quince estadísticos de la red por víctima, que salen de una misma red simulada: 10 de 15 con p menor que 0,05,
frente a una media nula de 0,7 y un máximo de 8 en 20 000 redes. El «16 de 24 frente a un máximo de 10» que daba este
reanálisis emparejaba por índice cadenas independientes y no es un nulo conjunto
([NULO_DE_LA_RED.md](NULO_DE_LA_RED.md), sección 3).

Comparación de máscaras (bola curva de este reanálisis, 20 000 redes cada una; la máscara actual queda como
sensibilidad):

| Contraste | z simétrica | p simétrica | z actual | p actual | Corrección que pasa con la actual (25) |
|---|---|---|---|---|---|
| Homofilia por hecho | 6,82 | 0,0001 | 6,89 | 0,0001 | las tres |
| Homofilia por región | 7,27 | 0,0001 | 8,59 | 0,0001 | las tres |
| Cercanía regional | 7,70 | 0,0001 | 7,90 | 0,0001 | las tres |
| Región sin los dos regionales | 3,33 | 0,0021 | 3,35 | 0,0018 | las tres |
| Suma de z² de pares (víctima) | 3,78 | 0,0041 | 3,89 | 0,0021 | Holm y Westfall y Young |
| Suma de z² de pares, 2024 (víctima) | 3,46 | 0,0068 | 1,67 | 0,130 | ninguna |
| NODF total (víctima) | −2,61 | 0,017 | −2,38 | 0,026 | ninguna |
| NODF entre medios | 1,72 | 0,0044 | 1,57 | 0,019 | ninguna |
| Modularidad, mejor de cinco | 1,95 | 0,034 | 1,44 | 0,155 | ninguna |
| Modularidad, semilla 1 (la del código) | 2,16 | 0,017 | 1,78 | 0,086 | fuera de la familia |
| Distancia de las aristas nacionales a Bogotá (fuera de la familia) | −3,47 | 0,0006 | −3,82 | 0,0003 | |

Con la máscara actual pasan Bonferroni 4, Holm 5 y Westfall y Young (emparejado por índice de réplica) 6 de 25. El núcleo del resultado (hecho, región,
cercanía) no depende de la máscara; la co-cobertura de pares de medios en 2024 sí (los 33 unos de El Heraldo
seleccionados por el resultado la debilitan). La tabla con la máscara actual es `tablas/familia_actual_correcciones.csv`.

**Por qué en la corrida previa ningún contraste pasaba la corrección.** Con 500 redes el menor p posible de dos colas es
2/501 = 0,0040, y con 300, 0,0066: las homofilias y la modularidad no podían pasar el umbral de Bonferroni (0,0021). Con
1 000 redes el mínimo es 0,0020: los demás solo podían pasar si ninguna red llegaba. El reanálisis cambió además la
máscara, el número de cadenas (de una a cuatro), el cálculo sobre las mismas redes y el esfuerzo de la modularidad; el
calentamiento y el espaciado no cambiaron. Con la máscara original y 20 000 redes las homofilias también pasan, de modo
que para ellas el cambio se debe a la resolución ([NULO_DE_LA_RED.md](NULO_DE_LA_RED.md), sección 4).

**Dos sumas de z²**: la «suma de z² frente al nulo de grados» (cada par de medios estandarizado con la media y la
desviación del nulo; la de la familia) y la «suma de z² frente a independencia» (aproximación hipergeométrica, 898, la del
cuadro de modelos). En `resultados/` la primera se informa con p de una cola; aquí, de dos.

## Lo que hace el código del nulo y de los estadísticos

| Tema | Lo que hace el código |
|---|---|
| Intercambio | Toma dos **medios** y reparte al azar entre ellos las víctimas que tiene uno y no el otro, solo en columnas observadas en los dos y del mismo año (curveball restringido). Conserva el grado de cada medio y de cada víctima por año y la posición de cada celda sin observar |
| Cadena | En `analisis/red/02_nulo_margenes_fijos.R` de este repositorio: sin calentamiento, 400 pasos por año desde la observada en cada red. En el reanálisis: 3 000 de calentamiento y 30 entre redes, cuatro cadenas |
| Número de redes | Corrida previa: 1 000 en general, 500 en las homofilias, 300 en la modularidad. Reanálisis: 20 000 para los 25 contrastes, todos sobre las mismas redes |
| Homofilia | De la co-cobertura por hecho, región, rol y sector; el año queda fuera porque el nulo lo conserva |
| Comprobación de márgenes | Al final de cada cadena: intactos en las ocho |
| Modularidad | Louvain de `igraph` sobre la bipartita como red de un modo (optimiza Newman); se evalúa Barber en esa partición; mismo esfuerzo en observado y nulo (semilla 1 y mejor de cinco) |
| Coincidencia dentro del hecho | Proporción de pares de víctimas del mismo hecho con la fila idéntica en las celdas observadas por las dos: 42 de 43 |
| Distancia a Bogotá de las aristas nacionales | 353,2 km frente a 357,8 en el nulo (z −3,45 con la cadena de lazos; −3,47 con la bola curva): en buena parte mecánica, acoplada a la cercanía |
| Previa Beta(87, 1) del modelo bayesiano | Cuenta 86 de 86; 4 de esas celdas son ceros en la base: 82 de 86 (o 82 de 82) |

**¿Muestrea bien el nulo?** El curveball restringido no es irreducible para toda máscara: con tres medios y tres víctimas
observadas cada una por dos medios hay dos matrices posibles y el curveball visita una sola. Por eso la referencia del
artículo final es una cadena que además voltea lazos sin cuerdas: en 100 casos pequeños enumerables su núcleo exacto es
simétrico, uniforme y conexo, mientras el curveball deja el conjunto partido en 7. Con 20 000 redes de cada cadena en los
datos reales, medias, colas y valores p coinciden dentro del error de Monte Carlo y ninguna decisión cambia. La
diferencia de 0,36 aristas en la cercanía (20,52 frente a 20,87) que daba aquí una primera comparación con 2 000 redes
de lazos poco mezcladas no se reproduce: con 20 000 redes de cada una, 20,85 frente a 20,83 ([NULO_DE_LA_RED.md](NULO_DE_LA_RED.md)).

## Cercanía regional

| | Máscara simétrica (principal) | Máscara actual |
|---|---|---|
| Aristas de El Heraldo / de Vanguardia | 55 / 101 | 88 / 101 |
| Aristas hacia su región / total | 44 / 156 (28,2 %) | 57 / 189 (30,2 %) |
| Esperado por el nulo (media de 20 000 redes) | 20,9 (13,4 %) | 30,7 (16,2 %) |
| Víctimas distintas con nota en alguno de los dos | 136 | 149 |

Modelo: logit condicional por víctima con efectos fijos de medio, η_ij = β r_ij + γ_j, con r_ij = 1 si j es El Heraldo y
la víctima es del Caribe o j es Vanguardia y la víctima es del Nororiente; verosimilitud condicional exacta, idéntica a
`survival::clogit(method = "exact")`. OR 9,10 (Wald 5,02 a 16,5; remuestreo de 1 000 hechos 4,98 a 17,6) con la máscara
simétrica y 8,98 con la actual; 9,48 solo 2024 y 9,60 solo 2025; 8,66 con región = 250 km de la sede; de 7,12 a 16,3
dejando fuera un medio. La OR condicional y la razón de proporciones de aristas (unas 2,1 veces) miden cosas distintas.

## Flujo de lectura y kappa

| Etapa | Pares |
|---|---|
| Pares candidatos (6 539 notas) | 21 477 |
| Con texto descargado (cuerpo 14 736, copia del archivo de Internet 662, solo titular 2 148) | 17 546 |
| Con texto pero no leídos (incluidos en los 3 938 sin leer) | 7 |
| Leídos por el lector de reglas (A) | 17 539 |
| Sin leer (2 210 del archivo de Internet no bajados; 1 728 más: 1 372 en celdas que ya tienen nota, 260 en celdas sin observar y 96 en ceros por corte) | 3 938 |
| Leídos también por el modelo local (B) | 4 286 |
| Leídos sin B (12 704 de la búsqueda ampliada sin el nombre en el cuerpo y 549 de la copia del archivo de Internet; código final 13 222 en 0 y 31 en X) | 13 253 |
| Desacuerdos A y B (cuatro códigos) | 769 (287 en la decisión binaria) |
| Desacuerdos con código del adjudicador | 390 (A 232, B 113, otro 45) |
| Desacuerdos sin código final | 375 (ninguno cambia el estado de una celda) |
| Pares con código final 1 | 1 373 (1 196 notas) |
| Celdas con nota | 1 075 |

**Kappa, calculado por guion** (`06b_kappa.py`): sobre los 4 286 pares del núcleo con código de A y de B (406 víctimas, 386
hechos; 3 269 de primera pasada, 703 extra, 181 ampliadas con el nombre en el cuerpo y 133 del archivo de Internet).
Binario (1 frente a M, 0 y X): **0,851**, intervalo de 95 % por remuestreo de hechos (2 000 réplicas, semilla 20261217) de
0,801 a 0,894; acuerdo 0,933, acuerdo por azar 0,551. Cuatro códigos: **0,670** (0,584 a 0,763); acuerdo 0,821. No se
calcula sobre los 13 253 pares leídos sin B.

## Dirección del error de la cifra central

| Escenario | Sin nota |
|---|---|
| La base | 64 |
| Se retiran los unos adjudicados | 68 |
| Se retiran los unos del archivo de Internet o los de solo titular | 64 |
| Todo par pendiente con un voto de 1 pasa a 1 | 64 |
| Además toda X pasa a 1 | 59 |
| Además todo par de solo titular con el nombre detectado pasa a 1 | 55 |
| Además toda M pasa a 1 | 53 |
| Además toda celda sin observar es nota | 25 |
| Cota inferior del protocolo | 28 |

## Otros resultados

- **Brecha PDET**: 19,6 % sin nota frente a 10,6 % (9,1 puntos; intervalo por remuestreo de 207 municipios, 5 000
  réplicas, de 1,2 a 17,0). La borraría un error diferencial de unas 20 víctimas PDET; los indicadores de error medibles
  difieren uno o dos puntos entre grupos. Firmantes y líderes: −2,9 puntos, sin brecha que defender.
- **Modelos**: el AUC de 0,442 de M0 es un efecto de juntar predicciones de pliegues (dentro de cada pliegue vale 0,5);
  promediado dentro de pliegue, M1 y M2 0,807 y M4h 0,812; con las predicciones de los diez pliegues juntas (AUC
  agrupado), M1 y M2 0,796 y M4h 0,807. Las diferencias pareadas se calculan sobre el AUC agrupado: M2 − M1 0,0002
  (−0,0003 a 0,0007) y M4h − M2 0,010 (−0,002 a 0,023), con 1 000 remuestreos de hechos. Por víctima completa, el modelo
  con propensión de la víctima (M2) gana frente al de solo efecto de medio (M1) 199 unidades de log-verosimilitud
  predictiva de la fila (141 a 262), con la máscara original y sin reajuste paramétrico; no es un modelo de hecho y región
  (`05_modelos_validacion.R`; `tablas/05_auc_por_pliegue.csv`, `05_auc_diferencias_pareadas.csv`,
  `05_logver_fila_diferencias.csv`).
- **Cota sin El Heraldo de 2024**: 47 es correcto (de las 30 celdas que deciden la cota en El Heraldo, 21 son de 2024).
- **Captura y recaptura**: Chao con once medios 52,3; sin El Heraldo 51,4 frente a 67: la subestimación no se debe a sus
  celdas sin observar.
- **Réplica de cuatro años con La Silla Vacía sin observar en 2022 y hasta septiembre de 2023**: el núcleo no tiene
  ninguna celda afectada; fuera de él, en 2022 ninguna víctima queda con los ocho medios observados.

## Lo que no se corrió

- La bondad de ajuste con bootstrap paramétrico que reajusta el modelo en cada red simulada quedó descrita, no corrida. El
  modelo con cercanía y efecto de hecho (M2c y M2ch) se corrió después:
  [`../ronda_2026-12-12/MODELOS_DOS_MASCARAS.md`](../ronda_2026-12-12/MODELOS_DOS_MASCARAS.md).
- El modelo bayesiano no se recalculó (previa de sensibilidad, cadenas de 60 000), ni el AIC de los ERGM, ni el universo
  simulado de captura y recaptura; de captura solo se verificó la cota de Chao.
- Las cadenas arrancan en la matriz observada; no es el método en paralelo de Besag y Clifford. Las cadenas del hecho
  como nodo avanzan a la vez que las de la víctima y se emparejan por índice de réplica: eso no es un nulo conjunto; resultó
  conservador para Westfall y Young en la red por víctima y anticonservador para la prueba global. La versión final usa
  Holm de referencia, Westfall y Young por bloques y la prueba global solo en la red por víctima
  ([NULO_DE_LA_RED.md](NULO_DE_LA_RED.md)).
- Aquí los modelos usan la máscara original (255 celdas sin observar). Con la máscara simétrica se corrieron después, sin
  que cambie ninguna conclusión (la ganancia de M2 sobre M1 por víctima completa pasa de 199 a 186, de 129 a 249):
  [`../ronda_2026-12-12/MODELOS_DOS_MASCARAS.md`](../ronda_2026-12-12/MODELOS_DOS_MASCARAS.md). El ajuste con efecto de hecho
  es singular en los diez pliegues de la validación cruzada (aviso en la salida de `05_modelos_validacion.R`): queda en la
  frontera porque la varianza se va entera al efecto de hecho. Un efecto de hecho no mejora la predicción puntuando
  víctimas sueltas (−1,6), pero sí puntuando el bloque completo de cada hecho (+22,7, de 3,2 a 52,9).
- Toda la lectura es automática; ningún resultado tiene validación humana.
