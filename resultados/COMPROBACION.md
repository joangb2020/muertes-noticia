# Comprobación: cifra de referencia frente a cifra obtenida desde este repositorio

> **Documento histórico (corrida del 2026-12-11).** Usa el mando anterior, `correr_calculos.py`, que ya no existe; el
> mando vigente es `reproducir.py` (ver [`../docs/REPRODUCIR.md`](../docs/REPRODUCIR.md)) y la comparación vigente con
> las cifras de referencia está en [`COMPARACION_CIFRAS.md`](COMPARACION_CIFRAS.md). Las rutas y los nombres de etapa
> de este documento son los de entonces.

Corrida del 11 de diciembre de 2026 con `correr_calculos.py`, etapa por etapa, leyendo solo `datos/`, en una máquina
con Windows 11, Python 3.14.10 y R 4.6.2 (versiones en `entorno/`). Las cifras de referencia son las de los informes de
cálculo del proyecto, producidas con el mismo código antes de ordenarlo en este repositorio (y, para la red, con un
recálculo independiente en R). Tiempos en `tiempos.csv` (la primera corrida del ERGM sale con código 1 porque el mando
lo llamaba en modo completo, que incluye la validación cruzada; ver la sección 3); salida completa de cada guion en
`<etapa>_<guion>.txt`. Todos los cálculos corrieron con el número completo de simulaciones; los más largos (M0 a M4
con validación cruzada, por celdas y por hechos) tardaron 8,5 minutos cada uno.

Coincide: «sí» si la cifra es la misma con los decimales del informe; «sí, idéntica» si además el archivo de salida es
igual byte a byte o celda a celda al de referencia; «no» si difiere, con las dos cifras.

## 1. Cifras ancla del núcleo (`comprobar.py`, `analisis/a01_base_y_cifra/cifras_ancla.py`)

| Cálculo | Referencia | Obtenida | Coincide | Tiempo |
|---|---|---|---|---|
| Víctimas 2024 y 2025; líderes; firmantes | 418; 348; 70 | 418; 348; 70 | sí | 0,2 s |
| Hechos | 398 | 398 | sí | |
| Celdas; con nota; en cero; sin observar | 4 598; 1 075; 3 268; 255 | 4 598; 1 075; 3 268; 255 | sí | |
| Víctimas sin nota localizada (cota alta) | 64 (15,3 %) | 64 (15,3 %) | sí | |
| Cota inferior (sin nota y once medios observados) | 28 (6,7 %) | 28 (6,7 %) | sí | |
| Víctimas con un solo medio; con seis o más | 91; 43 | 91; 43 | sí | |
| Huellas SHA-256 de los 12 archivos de `datos/base` | manifiesto | 12 de 12 iguales | sí | |

## 2. Red y nulo de márgenes fijos (`analisis/a02_red/margenes_fijos/`)

| Cálculo | Referencia | Obtenida | Coincide | Tiempo |
|---|---|---|---|---|
| Conteos de la base, cotas, grados, sexo, hechos, mapa, componente, suma de medios, tres lecturas (`01_base_red.R`) | salida de referencia | salida igual línea a línea | sí, idéntica | 1 s |
| Componente: víctimas; medios | 354; 11 | 354; 11 | sí | |
| Puntos de articulación (medios) | 8 | 8 | sí | |
| Cinco medios mayores: víctimas; resto | 344; 10 | 344; 10 | sí | |
| Lo que suma el último medio (puntos) | 1,98 | 1,98 | sí | |
| Nulo por víctima, 2 000 redes, semilla 20261210: matriz de redes nulas | caché de referencia | igual elemento a elemento | sí, idéntica | 70 s |
| NODF total: observado; nulo; p | 56,74; 57,41; 0,028 | 56,74; 57,41; 0,028 | sí | |
| NODF entre medios: observado; nulo; p | 71,61; 64,94 a 65,27; 0,008 a 0,016 | 71,61; 65,27; 0,013 | sí | |
| Asortatividad: observada; nulo; p | −0,274; −0,293; 0,104 | −0,274; −0,293; 0,104 | sí | |
| Víctimas cubiertas solo por alternativos: observado; nulo; p | 7; 2,44; 0,021 | 7; 2,44; 0,021 | sí | |
| Pares de medios conectados | 53 de 55 | 53 de 55 | sí | |
| Pares con \|z\| > 2; suma de z²; nulo; p | 8; 106,8; 54,95; 0,0015 | 8; 106,77; 54,97; 0,0015 | sí | |
| Par más separado; par más unido | −4,35; 2,63 | −4,35; 2,63 | sí | |
| Nulo con el hecho como nodo, 2 000 redes: NODF observado; nulo; p | 56,38; 56,99; 0,040 | 56,38; 56,99; **0,058** | **no** (p): misma estadística observada y mismo nulo medio; el p difiere entre corridas de Monte Carlo. La corrida de referencia no deja registrada su semilla; con la semilla por defecto del guion sale 0,058. En el informe de referencia ya iba de 0,040 a 0,050 según la regla de colapso, y 0,068 en la versión anterior: queda a uno u otro lado de 0,05 según la corrida | 90 s |
| Nulo con el hecho como nodo: NODF entre medios, p | 0,022 | 0,010 | no (Monte Carlo, mismo sentido) | |
| Modularidad de Barber (Louvain): 20 semillas; semilla 1; nulo de 300; p | 0,2346 a 0,2401; 0,2378; 0,2335; 0,339 | 0,2346 a 0,2401; 0,2378; 0,2335; 0,339 | sí, idéntica | 10 s |
| Una probabilidad por medio: sin nota; seis o más | 15,7 (9 a 23); 4,9 (1 a 10) | 15,7 (9 a 23); 4,9 (1 a 10) | sí | |
| Erdős-Rényi: sin nota; seis o más | 22,4 (14 a 31); 10,4 (5 a 17) | 22,4 (14 a 31); 10,4 (5 a 17) | sí, idéntica | 8 s |
| Captura y recaptura: Chao; Darroch; independencia | 52,3; 66,5; 6,1 | 52,3; 66,5; 6,1 | sí | |
| Razón de momios mediana entre medios (418 víctimas) | 3,5 | 3,5 | sí | |

## 3. Familia de modelos y bondad de ajuste (`analisis/a03_modelos/modelos/`)

500 redes simuladas por modelo con la máscara de las 255 celdas sin observar.

| Cálculo | Referencia | Obtenida | Coincide | Tiempo |
|---|---|---|---|---|
| Cuadro de valores p de bondad de ajuste (`tabla_gof_p.csv`), M0 a M7 y bayesianos por hecho | tabla de referencia | celda a celda igual | sí, idéntica | ver abajo |
| Cuadro largo (medias, cuantiles y p por lote, `tabla_gof_larga.csv`) | tabla de referencia | celda a celda igual | sí, idéntica | |
| M2 sociabilidad: sin nota (p); seis o más (p) | 0,40; 0,91 | 0,403; 0,914 | sí | 507 s (M0 a M4 con validación cruzada) |
| M4h cobertura por hecho: sin nota (p) | 0,38 | 0,375 | sí | 158 s |
| M5 bloques: grupos elegidos por ICL | 2 de víctimas por 4 de medios | 2 por 4 | sí | 43 s |
| M6 latente propio, posiciones de los medios | tabla de referencia | igual | sí, idéntica | 192 s |
| M7 ERGM E1 y E2 (gwb1degree 0,5): bondad de ajuste | tabla de referencia | igual | sí, idéntica | 439 s |
| B2h bayesiano por hecho: Se posterior | 0,992 (0,972 a 0,9998) | 0,992 (0,972 a 0,9998) | sí | 349 s (tres variantes) |
| B2h: víctimas sin cobertura en los once medios | 58,9 (54 a 63) | 58,91 (54 a 63) | sí | |
| B3h (Se sin información): Se; sin cobertura | 0,979; 58,0 (52 a 62) | 0,979; 58,0 (52 a 62) | sí | |
| B2h: hecho colectivo; ruralidad; PDET (probit) | +0,70 (0,13 a 1,25); −0,19 (−0,41 a 0,02); −0,12 (−0,32 a 0,09) | +0,70 (0,13 a 1,25); −0,19 (−0,41 a 0,02); −0,12 (−0,32 a 0,09) | sí | |
| B2h: desviación de la sociabilidad del hecho | 0,86 (0,76 a 0,97) | 0,86 (0,76 a 0,97) | sí | |
| Resumen posterior completo de B1h a B3h (`bayes_hecho_resumen.csv`) | tabla de referencia | igual | sí, idéntica | |
| Bayesianos por víctima B0 a B3: resumen posterior (`bayes_resumen.csv`) y filas del cuadro | tabla de referencia | igual | sí, idéntica | 155 s |
| Predicción fuera de muestra, 10 pliegues por celdas y por hechos completos (`tabla_prediccion.csv`) | tabla de referencia | celda a celda igual | sí, idéntica | 515 s la más larga (M0 a M4 por hechos) |
| AUC-ROC por hechos completos: M1; M2; M4h | 0,796; 0,796; 0,807 | 0,796; 0,796; 0,807 | sí | |

La validación cruzada del ERGM (modo `cv` de `04_ergm.R`) no corre con la versión instalada de `ergm` (4.12.0):
`predict` ya no acepta el argumento `newdata`. La corrida de referencia tampoco la usaba (el cuadro no tiene fila de
predicción para el ERGM), y el mando corre ese guion en modo `ajuste`.

## 4. Sensibilidad de los valores de ajuste de la red (`analisis/a03_modelos/sensibilidad/`)

| Cálculo | Referencia | Obtenida | Coincide | Tiempo |
|---|---|---|---|---|
| Número de bloques del SBM: modelos que explora el paquete, ajuste propio de 15 combinaciones y bondad de ajuste por K (tres tablas) | tablas de referencia | iguales | sí, idénticas | 49 s |
| SBM 3 x 4 propio: estadísticos que pasan, de seis | 6 | 6 | sí | |
| Espacio latente d = 3: sin nota (p); seis o más (p); suma de z² | 41,5 (0,008); 27,9 (0,012); 326 | 41,5 (0,008); 27,9 (0,012); 326 | sí, idéntica | 26 s |
| Espacio latente: AUC por hechos con d = 1, 2 y 3 | 0,796; 0,795; 0,796 | 0,796; 0,795; 0,796 | sí, idéntica | |
| ERGM con decaimiento 1: AIC; sin nota (p); seis o más (p); NODF (p) | 3 453; 82 (0,020); 28 (0,010); 56,1 (0,73) | 3 453; 81,9 (0,020); 28,2 (0,010); 56,1 (0,73) | sí (solo cambia la columna de segundos de ajuste) | 210 s |
| ERGM con decaimiento 2: AIC; sin nota (p); seis o más (p); NODF (p); suma de z² (p) | 3 391; 77 (0,14); 39 (0,58); 58,2 (0,36); 745 (0,17) | 3 391; 77,3 (0,14); 39,0 (0,58); 58,2 (0,36); 745 (0,17) | sí (solo cambia la columna de segundos de ajuste) | 219 s |
| Validación cruzada por hechos, 5 y 10 pliegues, semillas 2026, 7 y 99: AUC de M1 y M2 | 0,796 a 0,801 | 0,796 a 0,801 (las doce filas de la tabla) | sí, idéntica | 379 s |

El decaimiento 0,25 del ERGM (que en la referencia se cortó a los 5 minutos sin converger) y 0,5 (que se lee del ajuste
de `analisis/a03_modelos/modelos/04_ergm.R`) no los corre el mando. Los guiones de sensibilidad del umbral de víctimas muy
cubiertas en la prueba sin ellas y del umbral de la proyección víctima a víctima dependen de un nulo que no está en
este repositorio y no se incluyeron.

## 5. Bloques estocásticos (`analisis/a03_modelos/bloques/`)

| Cálculo | Referencia | Obtenida | Coincide | Tiempo |
|---|---|---|---|---|
| Reajuste de M5 con semilla 5: bloques; partición de los medios | 2 x 4; tabla de referencia | 2 x 4; igual | sí, idéntica | 5 s |
| Bloques condicionados a los grados con la covariable de M2: tabla de bloques, medios y composición | tablas de referencia | iguales | sí, idénticas | 249 s |
| Bloques condicionados a los grados observados: tabla de bloques, medios y composición | tablas de referencia | iguales | sí, idénticas | 8 s |
| Razón de Pearson (plug-in) de M1, M2 y M6: tabla | tabla de referencia | igual | sí, idéntica | 2 s |
| Estabilidad de M5, 200 réplicas por hechos: ARI de víctimas, mediana (p10 a p90); réplicas con 2 x 4; partición de medios idéntica | 0,834 (0,714 a 0,967); 178 de 200; 46 de 200 | 0,834 (0,714 a 0,967); 178 de 200; tabla de medios igual a la de referencia | sí, idéntica | 340 s (dos procesos de 100 réplicas) |
| Celdas sin observar por medio y partición con las NA como 1; M5 con las NA como 0 y como 1 | tablas de referencia | iguales | sí, idénticas | 77 s y 16 s |

No corridos por el mando, por duración: estabilidad de la partición condicionada a los grados (unos 90 s por réplica),
exploración amplia del ICL, variante con indicador de celdas sin observar y figura.

## Resumen

Todas las etapas de la ruta verificada corren desde el repositorio, leyendo solo `datos/`. De las cifras comparadas,
una no coincide: el valor p del anidamiento con el hecho como nodo (0,058 frente a 0,040), junto con el p del
anidamiento entre medios de esa misma corrida (0,010 frente a 0,022); las dos son variación de Monte Carlo de una
corrida cuya semilla no quedó registrada, con el mismo observado y el mismo nulo medio. La validación cruzada del ERGM
no corre con la versión instalada de `ergm` y no forma parte del cuadro de referencia.
