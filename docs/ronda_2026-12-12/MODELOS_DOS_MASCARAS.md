# Los modelos con las dos máscaras, el modelo con cercanía y los medios que nombran a Indepaz (12 de diciembre de 2026)

Este documento responde: ¿cambian las conclusiones de la familia de modelos si se ajusta con la máscara de la red (la que no
mira el resultado) en lugar de la máscara de la base?, ¿qué aporta un término de cercanía regional?, ¿qué quiere decir que
un efecto de hecho «no mejora la predicción»?, y ¿cuántos medios nombran a Indepaz? Es la versión que usa el informe de
entrega (`articulo/informe_15/informe_15.pdf`: sección 6.2 del cuerpo, apartado «Las dos máscaras y el modelo con cercanía»
del suplemento con su tabla comparativa, y sección 10.3 para Indepaz).

Solo agregados. Guiones en `analisis/ronda_2026-12-12/modelos_dos_mascaras/guiones/`: `01_modelos_mascara.R` (un solo guion
para las dos máscaras: `Rscript 01_modelos_mascara.R simetrica` o `actual`; reúne el ajuste, la bondad de ajuste y la
validación cruzada), `02_indepaz_medios.py` y `04_tabla_comparativa.py`. La validación cruzada de referencia es
`analisis/ronda_2026-12-11/reanalisis/05_modelos_validacion.R`, que se usó sin cambios. Tablas en `tablas/` (`01_<máscara>_*.csv`,
`02_indepaz_por_medio.csv`, `04_comparacion_mascaras.csv`, con la tabla completa de 90 filas). Requieren la base de trabajo.

## Las dos máscaras

- **Máscara de la base (original):** 255 celdas sin observar; en El Heraldo de 2024, antes del 6 de septiembre, las celdas con
  nota hallada en la copia del archivo de Internet cuentan como observadas (33 celdas, todas con nota).
- **Máscara de la red (simétrica):** esas 33 celdas pasan a sin observar porque están observadas por valer uno; quedan
  1 042 unos, 3 268 ceros, 4 310 celdas observadas y 288 sin observar. Es la principal del análisis de la red.

**Control.** Con la máscara de la base el guion reproduce lo publicado: 1 075 unos, 3 268 ceros y 255 sin observar; los
mismos pliegues; la misma bondad de ajuste (M2: 71 sin nota, 42 con seis medios o más, 779 de asociación); AUC medio de
pliegues de 0,807 para M1 y M2, y la log-verosimilitud predictiva de fila M2 − M1 = +199,2 (141,3 a 261,7).

## Qué cambia con la máscara de la red

Tabla `tablas/04_comparacion_mascaras.csv` (`guiones/04_tabla_comparativa.py`). Bondad de ajuste: media de 500 redes
simuladas por modelo, sin reajuste; asterisco: p ≤ 0,05 (Monte Carlo de dos colas); «(c)»: lo impone el modelo.
Intervalos de predicción: 1 000 remuestreos de hechos completos.

| | Máscara de la base (255) | Máscara de la red (288) |
|---|---|---|
| AIC de M0, M1, M2 | 4 863; 3 794; 3 397 | 4 770; 3 712; 3 342 |
| AIC de M3, M4 | 3 381; 3 362 | 3 327; 3 308 |
| AIC de M2c, M2ch | 3 341; 3 305 | 3 295; 3 259 |
| Varianza de la víctima en M2 | 2,37 | 2,30 |
| Observado: sin nota; seis medios o más; NODF | 64; 43; 56,7 | 64; 37; 56,2 |
| M2 simulado: sin nota; seis o más; NODF | 71; 42; 58,4 | 72; 38; 58,5 |
| Coincidencia dentro del hecho, observada | 0,98 (42 de 43 pares) | 0,98 (42 de 43 pares) |
| Coincidencia simulada: M2; M2ch; M4h | 0,10*; 0,19*; 1,00 (c) | 0,10*; 0,18*; 1,00 (c) |
| Asociación entre pares de medios: observada; M2 | 898; 779 | 837; 733 |
| Aristas de los dos regionales hacia su región: observada; M2; M2c | 57; 30*; 60 | 44; 24*; 50 |
| AUC medio de pliegues: M1; M2; M4h; M2c | 0,807; 0,807; 0,812; 0,814 | 0,810; 0,810; 0,815; 0,814 |
| AUC agrupado, M2 − M1 | 0,0002 (−0,0003 a 0,0007) | 0,0003 (−0,0006 a 0,0012) |
| Log-verosimilitud predictiva de fila, M2 − M1 | +199,2 (141,3 a 261,7); mejor en 226 de 418 víctimas | +185,5 (129,1 a 249,0); mejor en 221 de 418 |

**Ninguna conclusión cambia.** Bajan los niveles que dependen de las notas de El Heraldo (víctimas con seis medios o más, de
43 a 37; asociación entre pares, de 898 a 837; aristas de cercanía, de 57 a 44), y la ganancia de M2 sobre M1 por víctima
completa pasa de 199 a 186 (129 a 249). Las 64 víctimas sin nota localizada (bajo el protocolo) son las mismas. Por celda, M1
y M2 siguen siendo indistinguibles. La lectura de la bondad de ajuste es la misma: M0 y M1 fallan en todo; M2 reproduce las
colas del grado, el anidamiento y la asociación; ningún modelo por víctima reproduce la coincidencia dentro del hecho.

**Convergencia** (`tablas/01_*_ajuste.csv`, `01_*_segundo_optimizador.csv`, `01_*_convergencia_pliegues.csv`). M1 a M3 y
M2c convergen sin avisos en las dos máscaras. M4, M4s y M2ch quedan en la frontera del espacio de parámetros en el ajuste
completo y en los diez pliegues: con 386 hechos de una sola víctima y 12 colectivos, la varianza se va entera al efecto de
hecho y los dos efectos no se separan. Son otra parametrización de la misma heterogeneidad, salvo en los hechos colectivos.
Un segundo optimizador (Nelder y Mead) llega a log-verosimilitudes de 0,01 a 0,46 unidades menores, con el mismo signo y
tamaño de los coeficientes; se conserva el primer ajuste.

## El modelo con cercanía regional

`logit p_ij = γ_j + β r_ij + θ_i`, con `r_ij = 1` si el medio es El Heraldo y la víctima es del Caribe, o el medio es
Vanguardia y la víctima es del Nororiente (M2c); M2ch le suma un efecto de hecho.

| | Máscara de la base | Máscara de la red |
|---|---|---|
| Razón de odds de la cercanía en M2c (Wald, 95 %) | 8,43 (4,84 a 14,67) | 8,10 (4,52 a 14,51) |
| Razón de odds en M2ch | 8,60 (5,06 a 14,60) | 8,23 (4,72 a 14,34) |
| Aristas de cercanía simuladas: M2; M2c (observadas) | 30*; 60 (57) | 24*; 50 (44) |
| Fila, M2c − M2 | +26,2 (9,8 a 42,2) | +21,8 (6,3 a 37,0) |
| De esa ganancia, en las 115 víctimas del Caribe y el Nororiente | +20,2 | +17,1 |
| AUC agrupado, M2c − M2 | 0,0056 (0,0010 a 0,0105) | 0,0033 (−0,0011 a 0,0079) |

1. La razón de odds es algo menor que la del logit condicional de la red (9,1, de 5,0 a 17,6) porque aquí el efecto de la
   víctima es aleatorio y no condicionado. Es el único término con el que el modelo reproduce las notas de los dos diarios
   regionales sobre víctimas de su región: con la máscara de la red, 50 simuladas frente a 44 observadas; sin él, 24.
2. Mejora la predicción de víctimas nuevas fuera de muestra, por víctima completa (+21,8, de 6,3 a 37,0, con la máscara de
   la red), y la ganancia está donde debe estar: en las víctimas de las dos regiones.

## El efecto de hecho: por fila y por bloque

| | Máscara de la base | Máscara de la red |
|---|---|---|
| Fila, M4s − M2 | −1,6 (−5,8 a 1,8) | −1,5 (−5,7 a 1,8) |
| Bloque del hecho, M4s − M2 | +22,7 (3,2 a 52,9) | +22,6 (3,2 a 53,0) |
| Fila, M2ch − M2c | −1,6 (−5,6 a 1,8) | −1,5 (−5,4 a 1,8) |
| Bloque del hecho, M2ch − M2c | +23,1 (3,5 a 53,1) | +23,0 (3,3 a 53,2) |
| Bloque del hecho, M2ch − M2 | +49,3 (22,5 a 83,6) | +44,8 (18,2 a 79,4) |

Puntuar el bloque completo de cada hecho cambia la lectura del efecto de hecho. Puntuando víctimas sueltas no aporta nada
(−1,5); puntuando juntas las filas de las víctimas de un mismo ataque mejora la predicción en unas 23 unidades (de 3 a 53).
La frase «un efecto de hecho adicional no mejora la predicción» vale solo por víctima suelta. Aun así, ningún modelo por
víctima, ni con efecto de hecho, reproduce la coincidencia dentro del hecho (0,18 simulado frente a 0,98 observado), y los
modelos con efecto de hecho quedan en la frontera, de modo que no separan víctima de hecho. Esa evidencia descansa en 12
hechos colectivos.

## Cuántos medios nombran a Indepaz

Guion `guiones/02_indepaz_medios.py` (réplica en Python del cálculo del texto: nota sustantiva = par con código final 1
dentro de la ventana, sin el medio nacional fuera del marco; universo de notas de 80 palabras o más; la misma expresión en
el cuerpo o el titular); tabla `tablas/02_indepaz_por_medio.csv` (casillas de 1 a 4 como «<5»). Con la base ampliada
reproduce las 2 935 notas y el 34,8 %.

| Número | Qué es |
|---|---|
| 19 | Medios con alguna nota sustantiva de 2022 a 2026 |
| 18 | Medios con alguna nota de 80 palabras o más: los que aportan a las 2 935 (uno solo tiene notas más cortas) |
| 17 | Medios que nombran a Indepaz al menos una vez (el que no, uno regional con menos de cinco notas) |
| 14 | Medios con 20 notas o más: el umbral de la figura del texto |
| 13 | Medios que muestra la figura (se omite uno con menos de cinco notas que lo nombran) |

Frase del informe: en 2 935 notas de 80 palabras o más de 18 medios sobre víctimas de la lista de 2022 a 2026, el 34,8 %
nombra a Indepaz, y 17 de los 18 medios lo hacen al menos una vez. La prensa y la lista no son fuentes independientes.

## Límites

- La simulación de la bondad de ajuste no reajusta el modelo en cada red: sus valores p son aproximados en las dos
  direcciones.
- La propensión de la víctima mezcla cobertura y detectabilidad; los modelos no dicen qué la produce.
- La evidencia sobre víctima frente a hecho descansa en 12 hechos colectivos, y los modelos con efecto de hecho quedan en la
  frontera.
- Lectura de las notas toda automática, sin validación humana.

## De dónde sale cada cifra

| Cifra | Guion | Tabla |
|---|---|---|
| AIC, bondad de ajuste, convergencia, por máscara | `guiones/01_modelos_mascara.R` | `tablas/01_<máscara>_ajuste.csv`, `_bondad_ajuste.csv`, `_segundo_optimizador.csv`, `_convergencia_pliegues.csv` |
| AUC por pliegue y agrupado, diferencias | `guiones/01_modelos_mascara.R` | `tablas/01_<máscara>_auc*.csv` |
| Log-verosimilitud predictiva por fila y por bloque | `guiones/01_modelos_mascara.R` | `tablas/01_<máscara>_logver_*.csv` |
| Tabla comparativa | `guiones/04_tabla_comparativa.py` | `tablas/04_comparacion_mascaras.csv` |
| Medios que nombran a Indepaz | `guiones/02_indepaz_medios.py` | `tablas/02_indepaz_por_medio.csv` |

Rutas relativas a `analisis/ronda_2026-12-12/modelos_dos_mascaras/`.
