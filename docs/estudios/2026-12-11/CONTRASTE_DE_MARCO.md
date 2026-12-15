# Verificación: medios, búsqueda y estabilidad de las conclusiones (12 de diciembre de 2026)

Este documento responde: la cifra de víctimas sin nota localizada baja de 64 a 38 cuando se suman medios y fuentes, pero
¿cuánto de esa baja es por mirar más medios y cuánto por buscar de otra manera? ¿Se pueden sumar la revisión de los ceros
y el marco ampliado? ¿Cuánto se moverían las conclusiones si una clase de códigos de lectura estuviera mal? Responde a
observaciones de dos revisiones externas y corrige la forma de leer la escalera de
[MARCO_AMPLIADO.md](MARCO_AMPLIADO.md).

Solo agregados; casillas de 1 a 4 como «<5». Guiones y tablas: `analisis/a01_base_y_cifra/conciliacion/`,
en este orden: `v3_00_explorar.py`, `v3_01_conciliacion.py`, `v3_02_marco_puro.py`, `v3_03_escalera.py`,
`v3_04a_escenarios.py` y `v3_04b_cercania_nulo.R` (con el argumento 2000). Las tablas por víctima, celda o nota que usan
quedan fuera del repositorio. Toda la lectura que se concilia es automática (lector de reglas, modelo local y adjudicador
automático): ninguna persona la validó. Sin red.

## 1. Conciliación por víctima (en agregados)

`v3_01_conciliacion.py` rehace la escalera del marco ampliado víctima por víctima con sus mismas reglas y la reproduce
exactamente: 64, 63, 47, 43, 40 y 38, con los escenarios de lectura 35 y 24 (`v3_01_agregados.csv`).

- **La revisión de los ceros y el marco ampliado no se suman.** Las víctimas de las 64 que rescata la revisión de los
  ceros (las 22 celdas con nota ya descargada que nombra a la víctima; ver [REVISION_DE_CEROS.md](REVISION_DE_CEROS.md))
  están todas entre las 26 que ganan nota en el marco ampliado. Con las dos correcciones juntas la cifra sigue en 38
  (9,1 %); con las 22 celdas en el marco de once medios, 61. Los escenarios 35 y 24 tampoco cambian.
- **Los dos caminos a 35 no son las mismas víctimas.** Contar las X como nota y leer con cuerpo las páginas que se declaran
  gratuitas rescatan cada uno <5 víctimas y coinciden solo en parte; la cifra con los dos a la vez no se publica porque
  despejaría una casilla pequeña. El 24 junta tres conjuntos: víctimas con X, con ceros leídos solo por titular y con
  candidatas que no se pudieron bajar.
- **La ventana se cumple.** De los 50 pares con código 1 que sostienen a las 26, todos los que tienen fecha de página caen
  entre tres días antes y veintiún días después del hecho; el único sin fecha es de una víctima que tiene otro positivo en
  la ventana. La escalera rehecha solo con positivos fechados en la ventana es la misma.
- **De dónde sale la nota.** De las 26, 11 tienen nota en la capa regional de la base y 15 la ganan solo por catálogos
  externos, mapas de medios locales o el archivo de Internet; 21 tienen algún 1 leído con cuerpo y 5 solo de titular
  (notas de pago). La atribución por tipo de medio de [MARCO_AMPLIADO.md](MARCO_AMPLIADO.md) sigue una prioridad declarada
  (dentro del marco, nacional fuera, regional, local), no el aporte marginal de cada tipo.

## 2. Contraste de marco: once medios frente a once más la capa regional

La capa regional de la base son ocho medios: tres diarios regionales, cuatro periódicos locales y Radio Nacional, una
radio pública de alcance nacional. No se buscó igual que los once (`v3_02_agregados.csv`):

| | Once medios | Capa regional |
|---|---|---|
| Pares candidatos | 21 477 | 629 |
| De búsqueda ampliada | 13 447 | 0 |
| Del archivo de Internet | 2 892 | 0 |
| Decididos por la confirmación por el cuerpo | 12 704 | 0 |
| Tocados por la lectura dirigida, colateral o del núcleo completo | 8 053 | 0 |
| Leídos por el lector B | 4 286 | 629 (todos) |
| Celdas | 4 598 | 3 344, de ellas 788 dentro del alcance de cada medio |
| Ceros por corte | 100 | 0 |

Lo común a las dos capas es la lectura (candidatas de primera pasada y extra con las mismas reglas, lectores A y B,
adjudicación y ventana por fecha de página), no la búsqueda de candidatas. Radio Nacional entra con alcance de todo el
país: 63 de las 64 víctimas tienen alguna celda regional observada, y 28 si se quita.

Para separar el efecto de los medios del de la búsqueda, `v3_02_marco_puro.py` aplica a los once medios el protocolo de
la capa regional, que es el más estrecho (solo candidatas de primera pasada y extra, sin búsqueda ampliada, sin archivo de
Internet y sin confirmación por el cuerpo):

| Marco y protocolo | Sin nota (%) | Cota por lo no observado (%) | Celdas con nota / observadas | Densidad |
|---|---|---|---|---|
| Once, protocolo de la base | 64 (15,3) | 28 (6,7) | 1 075 / 4 343 | 0,248 |
| Once más capa regional, cada capa con el suyo | 53 (12,7) | 17 (4,1) | 1 250 / 5 061 | 0,247 |
| Once, protocolo común | 85 (20,3) | 35 (8,4) | 910 / 4 338 | 0,210 |
| Once más capa regional, protocolo común | 72 (17,2) | 24 (5,7) | 1 085 / 5 056 | 0,215 |

(`v3_02_marco_puro.csv`). Con el mismo protocolo en las dos capas, sumar la capa regional deja 13 víctimas menos sin nota
(de 85 a 72); con el protocolo de cada capa, 11 (de 64 a 53). La búsqueda pesa más: en los once medios solos, el
protocolo de la base frente al común son 21 víctimas (de 85 a 64). Los 35 y 24 de esta tabla son cotas de otro marco y
coinciden por azar con los escenarios 35 y 24 de la escalera.

## 3. La escalera como escenarios acumulados de fuentes y búsqueda

La escalera no es una sucesión de marcos de medios: cada paso cambia a la vez los medios, la búsqueda y el material leído
(`v3_03_escalera.py`, `v3_03_escalera.csv`). Solo los marcos con catálogo propio observable tienen cota inferior.

| Paso | Medios | Búsqueda | Material leído | ¿No hallar es un cero? | Cota inferior propia | Sin nota |
|---|---|---|---|---|---|---|
| 0 | Once medios | Instrumento completo sobre los mapas del sitio (primera pasada, extra, ampliada, archivo de Internet de El Heraldo, lectura dirigida y colateral) | Cuerpo; notas de pago solo titular | Sí, en celdas observadas | Sí: 28 | 64 |
| 1 | Los mismos once: celdas de El Heraldo sin archivo, no un medio nuevo | Titulares de GDELT con las reglas N, P y R, sin regla de cobertura | Cuerpo | No | No | 63 |
| 2 | Más medios nacionales y regionales del catálogo de GDELT | Igual | Cuerpo o solo titular | No (GDELT ve del 3 % al 89 % de cada medio) | No | 47 |
| 3 | Más el corpus temático de Media Cloud y medios locales de GDELT | Titulares del corpus con las mismas reglas | Cuerpo | No | No | 43 |
| 4 | Más la capa regional de la base | Primera pasada y extra sobre sus mapas; sin ampliada, sin archivo, sin confirmación por el cuerpo; solo celdas dentro del alcance | Cuerpo (un medio, titular) | Sí, dentro del alcance | Solo aplicada directamente al paso 0 (17), no apilada | 40 |
| 5 | Más notas del archivo de Internet, mapas de seis medios locales y el corpus de violencia de Media Cloud | Instrumento sobre direcciones de mapas locales y catálogos | Cuerpo; las X que quedan son de solo titular | No | No | 38 |

Todos los positivos fechados de los pasos 1 a 5 caen en la ventana de tres días antes a veintiún días después. **38
(9,1 %) es un escenario acumulado de fuentes y búsqueda, sin cota inferior propia y con otro estimando**: no es 64 medido
mejor. Escenarios de lectura del último paso, no cotas: 35 si las X fueran nota; 35 también, con otras víctimas en parte,
si las páginas que se declaran gratuitas se leyeran con cuerpo; 24 si además contaran los ceros de solo titular y las
candidatas no bajadas.

## 4. Estabilidad de las cuatro conclusiones bajo escenarios de error de lectura

`v3_04a_escenarios.py` aplica reglas explícitas a la matriz del núcleo (rangos, no probabilidades; X y M nunca cuentan como
nota en la base); `v3_04b_cercania_nulo.R` recalcula la cercanía y el nulo con la máscara simétrica de El Heraldo y 2 000
redes por escenario. Las filas publicadas están en `articulo/anteriores/fuente/tablas_externos/tab_estabilidad.tex` (generada por
`verificaciones/integracion/x02_cifras_externos.py`); la cercanía por escenario, en `v3_04b_cercania_nulo.csv`. La
salida completa de `v3_04a_escenarios.py` no se distribuye porque lleva conteos pequeños sin máscara.

| Escenario | Celdas que cambian | Sin nota | Brecha PDET (puntos) | Densidad | Cercanía: % de aristas en su región | Razón de odds de cercanía (Wald) | z del nulo: cercanía / hecho / región |
|---|---|---|---|---|---|---|---|
| Base | 0 | 64 | 9,1 | 0,248 | 28,2 | 9,1 (5,0 a 16,5) | 7,7 / 6,8 / 7,1 |
| Más las 22 celdas de la revisión de los ceros | 22 | 61 | 9,6 | 0,253 | 28,0 | 8,4 (4,7 a 15,2) | 7,6 / 6,8 / 7,0 |
| Ídem sin las que solo se apoyan en adjudicación | 19 | 62 | 10,1 | 0,252 | 28,0 | 8,7 (4,8 a 15,8) | 7,6 / 6,7 / 7,2 |
| Sin los unos adjudicados | 52 | 68 | 9,9 | 0,236 | 29,3 | 10,0 (5,5 a 18,1) | 8,0 / 6,4 / 7,5 |
| X a 1 | 71 | 59 | 7,8 | 0,261 | 25,8 | 7,6 (4,3 a 13,6) | 7,5 / 7,1 / 6,7 |
| M a 1 | 26 | 61 | 8,7 | 0,254 | 28,1 | 8,7 (4,8 a 15,8) | 7,8 / 7,0 / 7,0 |
| Unos de solo titular a 0 | 34 | 64 | 9,1 | 0,240 | 28,2 | 8,4 (4,6 a 15,2) | 7,6 / 6,8 / 6,8 |
| Ceros de solo titular con indicio a 1 | 24 | 59 | 7,8 | 0,253 | 28,2 | 9,0 (5,0 a 16,1) | 7,8 / 6,5 / 6,2 |
| Todo hacia arriba | 83 | 68 | 9,9 | 0,228 | 29,3 | 9,4 (5,2 a 16,9) | 7,9 / 6,2 / 7,3 |
| Todo hacia abajo | 134 | 52 | 7,4 | 0,275 | 25,7 | 7,1 (4,0 a 12,6) | 7,1 / 7,2 / 5,7 |

En todos los escenarios los tres contrastes del nulo dan p = 0,001, el mínimo con 2 000 redes, por debajo del umbral de
Bonferroni de la familia. Con el escenario base, 2 000 redes reproducen el valor de 20 000 (nulo de la cercanía 20,8
frente a 20,9; z 7,7 en los dos). Rango de cada conclusión:

1. **Víctimas sin nota (once medios):** de 52 (12,4 %) a 68 (16,3 %). Con las 22 celdas, la cota inferior baja de 28 a 27.
2. **Brecha PDET:** de 7,4 a 10,1 puntos, siempre con más víctimas sin nota en municipios PDET.
3. **Grados y densidad:** densidad de 0,228 a 0,275; el orden de los medios por grado no cambia (Spearman con la base de
   0,998 o más).
4. **Cercanía regional:** del 25,7 % al 29,3 % de las aristas de los dos diarios en su región; razón de odds de 7,1 a 10,0;
   z del nulo de 7,1 a 8,0. Homofilia por hecho, z de 6,2 a 7,2; por región, de 5,7 a 7,5.

Ninguna de las cuatro conclusiones cambia de signo ni de decisión. Lo que más se mueve es la cifra misma (16 víctimas de
punta a punta).

## Límites

- Todo lo conciliado es lectura automática; los escenarios dicen cuánto se movería todo si una clase de códigos estuviera
  mal, no cuál está mal.
- El protocolo común iguala la búsqueda por abajo (al de la capa regional). Sin red no se puede aplicar la búsqueda
  ampliada a la capa regional, así que el contraste con el protocolo completo en las dos capas no está hecho.
- Las fechas de página salen de la caché local; un par de la capa regional no tiene fecha.
- Cada capa conserva su propia regla de observabilidad (regla de volumen en los once, rachas de tres días sin direcciones
  en la capa regional).
- Las 22 celdas de la revisión de los ceros no se incorporaron a la base de `datos/`.

## De dónde sale cada cifra

| Cifra | Guion | Tabla |
|---|---|---|
| Escalera reproducida, unión con la revisión de los ceros, ventana, 11 y 15, 21 y 5 | `v3_01_conciliacion.py` | `v3_01_agregados.csv` |
| Protocolo de cada capa; 64, 53, 85, 72 y sus cotas | `v3_02_marco_puro.py` | `v3_02_agregados.csv`, `v3_02_marco_puro.csv` |
| Escalera como escenarios acumulados | `v3_03_escalera.py` | `v3_03_escalera.csv` |
| Estabilidad de las conclusiones | `v3_04a_escenarios.py`, `v3_04b_cercania_nulo.R` | `articulo/anteriores/fuente/tablas_externos/tab_estabilidad.tex`, `v3_04b_cercania_nulo.csv` |
