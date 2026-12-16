# Figuras

`python figuras/hacer_figuras.py` dibuja todas en `figuras/salida/` (`--corto` solo las siete del documento corto;
`--solo fig03` una). Cada figura deja `figNN.pdf` (vectorial, fuentes incrustadas, 16 cm de ancho exactos),
`figNN.png` (300 ppp) y `figNN_datos.csv` (`clave,valor_dibujado,nota`: un número dibujado por fila, con la clave de
`cifras/cifras.csv` o, para series, la tabla de origen y la fila).

- `estilo.py`: paleta, tipografía (ningún texto menor de 8 pt a 16 cm), coma decimal y los siete glifos.
- `entradas.py`: única tabla de rutas. Lee `resultados/para_figuras/` y `cifras/cifras.csv`; nada fuera del repositorio.
- `corto/`: un guion por figura del documento corto. `extendido/`: las del documento extendido.

## Gramática de los glifos (la misma de la Tabla 1 del documento)

| Glifo | Qué dibuja |
|---|---|
| punto lleno | conteo u observado |
| barra ancha clara | intervalo de identificación |
| barra hueca rayada | escenario de medición |
| línea fina con remates | intervalo del 95 % (remuestreo del proceso; en la Figura 6b, el intervalo propio de cada estimador) |
| bigote corto | error de Monte Carlo |
| banda gris | 95 % central del nulo o de las redes simuladas (no es un intervalo de confianza) |
| rombo | otro estimando |

Colores: verde, nota u observado; gris claro, cero; ámbar, sin observar; azul y naranja, contrastes; gris, lo nulo.
Todo se distingue también en gris por luminosidad y trazo.

## Las siete figuras del documento corto

| Figura | Qué muestra | Entradas | Guion | CSV | Lectura en una frase |
|---|---|---|---|---|---|
| 1 (`fig01`) | Matriz 11 medios por 418 víctimas en tres estados, víctimas por grado y sin identificadores; (b) una red del nulo | `celdas_base.csv`, `medios_base.csv`; `red_barajada_estados.csv` | `corto/fig01_matriz.py` | `fig01_datos.csv` | La red barajada conserva la forma triangular de la observada. |
| 3 (`fig02`) | Del archivo a la celda: embudo de pares y estados de las 4 598 celdas | `flujo_lectura.json`, `cifras.csv` | `corto/fig02_embudo.py` | `fig02_datos.csv` | Cada celda llega a su estado por un camino contado. |
| 2 (`fig03`) | NODF en un juguete enumerado y en la red real frente al nulo | `juguete_*.csv`, `nulo_lazos_estadisticos.csv`, `nulo_lazos_observado.csv` | `corto/fig03_juguete.py` | `fig03_datos.csv` | Un NODF alto se juzga contra lo que dan los grados. |
| 4 (`fig04`) | La cifra y sus distancias en un eje de víctimas | `cifras.csv` | `corto/fig04_cifra.py` | `fig04_datos.csv` | 64 es un conteo; lo no observado y la lectura dicen cuánto podría moverse. |
| 5 (`fig05`) | (a) Escalera de nulos; (b) los 25 valores p con Holm | `escalera_peldanos.csv`, `nulo_contrastes.csv`, `nulo_correcciones.csv`, `nulo_lazos_estadisticos.csv` | `corto/fig05_escalera_holm.py` | `fig05a_datos.csv`, `fig05b_datos.csv` | El anidamiento queda cerca de lo que dan ambos grados, y la región y la cercanía no. |
| 6 (`fig06`) | (a) Bondad de ajuste de cuatro variantes ($L_0$, $L_\sigma$, $L_{\sigma c}$, $L_h$) en cinco estadísticos, con el NODF total; (b) captura y recaptura frente al conteo | `modelos_bondad_ajuste.csv`, `captura_estimadores.csv`, `cifras.csv` | `corto/fig06_modelos_captura.py` | `fig06a_datos.csv`, `fig06b_datos.csv` | Las bandas son diagnósticos descriptivos, y la prensa sola da de 6 a 96 según la forma de la heterogeneidad. |
| 7 (`fig07`) | (a) Por medio, porcentaje de hechos observados con nota localizada en la red de hechos de la lista y en la de masacres, en tres capas; (b) razón de odds de nota de la masacre, todos los medios y por capa | `m11_por_medio.csv`, `base_masacres.csv`, `base_celdas_masacres.csv` (en `analisis/a05_masacres/masacres/tablas/`), `m11_por_tipo_de_medio.csv`, `m11_contraste.csv`, `medios_base.csv`, `cifras.csv` | `corto/fig07_masacres.py` | `fig07_datos.csv` | Los medios que más cubren a los líderes cubren más aún las masacres; los independientes no. |

## Pies vigentes (los pule el documento)

En el artículo, `fig03.pdf` es la Figura 2 y `fig02.pdf` la Figura 3. Todas están dibujadas a 16 cm: se incluyen a
`\textwidth` para que ningún rótulo baje de 8 pt. Alturas: Figura 1, 11,0 cm; Figura 2, 11,6; Figura 3, 10,0; Figura 4,
7,4; Figura 5, 14,9; Figura 6, 12,2; Figura 7, 6,6.

**Figura 1 (`fig01`).** Matriz de incidencia del núcleo 2024 y 2025: 11 medios (filas, con su número exacto de
víctimas con nota) por 418 víctimas (columnas sin identificadores). Celda: nota (verde), cero (gris) o sin observar
(ámbar). Los dos paneles usan la máscara de la red (288 celdas sin observar, 1 042 aristas; con el régimen de la base
son 255 y 1 075, y El Heraldo tiene 88 víctimas con nota en lugar de 55) y comparten una sola permutación de columnas:
grado y, para desempatar, la posición interna. (a) La red observada; la llave marca las 64 víctimas sin nota
localizada. (b) Una red del nulo de márgenes fijos (cadena de ciclos, 60 000 pasos desde la observada, semilla fija) con
los mismos grados y las mismas celdas sin observar, celda a celda. Cómo leerla: la red barajada conserva la forma
triangular de la observada.

**Figura 2 (`fig03`).** El NODF total en un ejemplo y en la red. (a) Matriz inventada de 4 medios por 8 víctimas; el
recuadro marca el par de víctimas 1 y 2, que aporta 100 × 2/2 = 100 %; la víctima 8, sin nota, queda fuera de los
pares. (b) NODF total de las 188 matrices con esos grados, enumeradas: la de (a), 60,19, es una de las 24 que alcanzan
el máximo (proporción con NODF igual o mayor: 24/188 = 0,128); la raya marca la media, 55,38. (c) NODF total de las
20 000 redes del nulo de márgenes fijos (cuatro cadenas de ciclos de 5 000 redes; banda gris, 95 % central), su media
(56,97) y el observado (56,21). Cómo leerla: un NODF alto se juzga contra lo que dan los grados.

**Figura 3 (`fig02`).** Del archivo a la celda. (a) Pares nota y víctima en bandas de ancho proporcional: 21 477
candidatos, 17 539 leídos por el lector de reglas, 4 286 leídos también por el segundo lector, 769 desacuerdos en
cuatro categorías y 390 con adjudicación registrada; al pie, el kappa binario (0,85; remuestreo de 2 000 réplicas por
hechos, de 0,80 a 0,89), el acuerdo (93,3 %) y los 287 desacuerdos binarios, con la glosa de los cuatro códigos.
(b) Las 4 598 celdas: 1 075 con nota, 3 268 en cero (2 193 por lectura, 975 sin candidatas y 100 por corte: tienen
candidatas que quedaron fuera del corte de lectura) y 255 sin observar (209 sin archivo, 46 sin decidir). Cómo
leerla: cada celda llega a su estado por un camino contado.

**Figura 4 (`fig04`).** La cifra en víctimas de la lista (418; arriba, en porcentaje). Punto lleno verde: el conteo
bajo el protocolo, 64 (15,3 %); barra clara: si todo el archivo hubiera sido observable, entre 28 y 64; marca vertical:
24 si las 100 celdas con candidatas sin resolver cuentan como sin observar. Barras rayadas: escenarios de lectura
(todos los pares de una clase de duda leídos al revés, de 53 a 68) y envolvente de los escenarios que combinan lectura
y celdas sin observar (de 23 a 68, mínimo sobre todas las combinaciones). Punto gris: la búsqueda del nombre en el
cuerpo de las notas descargadas reclasificó 22 celdas de tres víctimas y deja la cifra en 61 (flecha punteada desde
64). Bajo la raya, otros estimandos (rombo): marco ampliado, 53 con cota 17; escenario acumulado, 38, sin cota propia.
Cómo leerla: 64 es un conteo; lo no observado y la lectura dicen cuánto podría moverse.

**Figura 5 (`fig05`).** (a) Escalera de nulos con la máscara de la red; las filas indican la restricción (0, solo la
densidad; 1, efecto del medio por año; 2, heterogeneidad entre víctimas; 3, ambos grados; 4, ambos grados con el hecho
como nodo) y las columnas, el estadístico. Banda gris: 95 % central del nulo (2 000 redes por permutación exacta en
0 a 2; 20 000 de la cadena de ciclos en 3 y 4); raya: su media; línea verde: observado (en la fila 4, el de la red de
hechos); banda con borde: el observado cae dentro. Con el hecho como nodo, la homofilia por hecho no se define, y la región
y la cercanía no se calcularon. (b) Los 25 contrastes de la familia, ordenados por su valor p de dos colas
(B = 20 000), en escala logarítmica. Bigote corto: error estándar por lotes de la cadena. En los tres contrastes que
ninguna de las 20 000 redes alcanza, el punto está en el valor p mínimo, 2/(B + 1), y la línea punteada llega a su
cota superior del 95 % (es una cota, no un error). Escalera naranja: umbrales de Holm; raya: Bonferroni (0,05/25). En
azul, los tres que pasan las dos correcciones; cuadrado naranja, el que queda al borde del umbral de Holm (0,0023
frente a 0,05/22). Cómo leerla: el anidamiento queda cerca de lo que dan ambos grados, y la región y la cercanía no.

**Figura 6 (`fig06`).** (a) Bondad de ajuste de cuatro variantes de la logística mixta, con la máscara de la red: 95 %
central de 500 redes simuladas por variante con los parámetros estimados y efectos aleatorios nuevos, sin reajuste
(banda; gris si contiene lo observado, naranja si no), su media (raya) y la red observada (línea verde). $L_0$, sin
heterogeneidad; $L_\sigma$, con heterogeneidad entre víctimas; $L_{\sigma c}$, más la cercanía regional; $L_h$, con el
hecho como unidad: se simula sobre la red de hechos y cada víctima hereda la fila de su hecho antes de calcular los
estadísticos, de modo que se compara con los observados por víctima. El asterisco marca una coincidencia impuesta por
construcción. NODF total: el de las víctimas con al menos una nota, recalculado en cada red simulada. (b) Estimadores de
captura y recaptura con las 354 víctimas con alguna nota y los once medios como listas (celda sin observar como cero):
estimación e intervalo del 95 % de cada método (log-lineales y Huggins: perfil o delta log-normal; Chao: log-normal;
cobertura: remuestreo de seudopoblación; clases latentes: credibilidad; Rasch normal: verosimilitud truncada), frente al
conteo de 64 y su intervalo de identificación de 28 a 64. Cómo leerla: las bandas son diagnósticos descriptivos, y la
prensa sola da de 6 a 96 según la forma de la heterogeneidad.

**Figura 7 (`fig07`).** Masacres y hechos de la lista leídos con el mismo instrumento, núcleo 2024 y 2025. (a) Para
cada medio, porcentaje de hechos observados con nota localizada: verde, los 386 hechos de la lista que no coinciden con
una masacre; azul, las 154 masacres (máscara simétrica). En Las2orillas, la casilla de hechos de la lista es «<5»
(de 1 a 4) y el círculo hueco va en el máximo posible, 4 de 385. (b) Razón de odds de nota de una masacre frente a un
hecho de la lista a igual año, departamento y medio (logit con efectos fijos; intervalo de Wald del 95 % con errores
agrupados por hecho), escala logarítmica; raya en 1. Cómo leerla: los medios que más cubren los hechos de la lista
cubren más aún las masacres (Spearman de 0,95 entre las dos columnas de a), salvo los independientes.

## Figuras del documento extendido

| Figura | Qué muestra | Entradas | Guion | Lectura en una frase |
|---|---|---|---|---|
| ext01 | Grados: víctimas según su número de medios con nota; cada medio con sus celdas en nota, cero y sin observar | `celdas_base.csv`, `medios_base.csv` | `extendido/ext01_grados.py` | La mayoría de las víctimas tiene nota en pocos medios, y casi toda la falta de observación es de un solo diario. |
| ext02 | La escalera completa como tabla de z (cinco estadísticos por cinco peldaños) | `escalera_peldanos.csv` | `extendido/ext02_escalera_completa.py` | El anidamiento deja de sorprender solo con ambos grados; la región y la cercanía nunca. |
| ext03 | Curva de especificaciones de captura y recaptura: las 52 filas de la tabla (tratamientos i, ii, iii y los dos de 19 listas), error frente al conteo | `captura_estimadores.csv` | `extendido/ext03_curva_captura.py` | El error va de unas 60 víctimas de menos a unas 60 de más según el estimador, en todos los tratamientos. |
| ext04 | (a) Panel de cinco medios, 2022 a 2026; (b) razón de odds de nota de las masacres, 2022 a 2025 | `g01_por_anio.csv` (marco P5), `p12_por_anio.csv` | `extendido/ext04_panel_masacres.py` | Entre 44,6 % y 54,2 % sin nota localizada, sin tendencia; las masacres tienen más odds de nota todos los años (2,45 a 2,77). |
| ext06 | Todos los contrastes del nulo con tres corridas (bola curva de F9, bola curva con la caché nueva, cadena de ciclos), en z | `nulo_contrastes.csv`, `nulo_correcciones.csv` | `extendido/ext06_familia_contrastes.py` | Las tres corridas coinciden contraste por contraste; nada depende del muestreador. |

No hay ext05 (cercanía por semestre): `g03_series_semestre.csv` no trae la cercanía regional por semestre; la
cercanía solo existe por año en las tablas `g02_nulo_*`.

**Ext. 1.** (a) Víctimas del núcleo según el número de medios con nota localizada (máscara de la base); en ámbar, las
64 sin nota; barras rayadas: casillas de 1 a 4, rotuladas «<5». (b) Para cada medio, sus 418 celdas: con nota
(verde, con el número a la izquierda), en cero y sin observar (ámbar, con su número a la derecha). Cómo leerla: la
cola de víctimas muy cubiertas es corta y la falta de observación se concentra en El Heraldo.

**Ext. 2.** z del observado frente a cada peldaño de la escalera de nulos con la máscara de la red (media y desviación
del nulo de cada peldaño; 2 000 redes por permutación exacta en 0 a 2, 20 000 de la cadena de ciclos en 3 y 4). En gris,
|z| menor que 2. Cómo leerla: fijar ambos grados lleva el NODF a valores comunes; la homofilia por región y la
cercanía siguen altas en todos los peldaños; la homofilia por hecho baja a 0,8 cuando solo se fijan los grados de las
víctimas y vuelve a 6,8 con ambos grados.

**Ext. 3.** Las 52 especificaciones de captura y recaptura de la tabla de estimadores (estimador por tratamiento de
la celda sin observar), ordenadas por su error: estimación menos el conteo de referencia (64; 53 con las 19 listas),
con el intervalo del 95 % de cada método (perfil de verosimilitud, log-normal, remuestreo de seudopoblación o
credibilidad). Cómo leerla: la prensa sola no fija la cifra; el error depende sobre todo de la forma que el estimador
da a la heterogeneidad entre víctimas.

**Ext. 4.** (a) Panel fijo de cinco medios: porcentaje de víctimas de la lista sin nota localizada por año (punto),
intervalo de identificación desde la cota inferior (barra clara) e intervalo de Wilson del 95 % (línea con remates);
2026 llega hasta octubre. (b) Masacres frente a los hechos de la lista del mismo año y el mismo panel: razón de odds
de tener nota (logit con efectos fijos de departamento y medio; intervalo de Wald del 95 % con errores agrupados por
hecho), escala logarítmica. Cómo leerla: el porcentaje sin nota se mueve sin tendencia; las masacres reciben nota con
más odds que los hechos de la lista en cada año.

**Ext. 6.** Todos los contrastes calculados sobre el nulo de márgenes fijos con tres corridas: bola curva de F9
(cuadrado), bola curva con la caché nueva (triángulo) y cadena de ciclos (círculo, la del documento). z del observado;
banda gris, |z| menor que 2; en negrita, los 25 de la familia declarada. Cómo leerla: los tres muestreadores dan el
mismo z en cada contraste; las conclusiones no dependen de cuál se use.
