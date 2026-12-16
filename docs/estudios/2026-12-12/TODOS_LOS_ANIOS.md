# Todos los años: la lista de líderes de 2019 a 2026 y las masacres de 2022 a 2026 (12 de diciembre de 2026)

Este documento responde: ¿las conclusiones del núcleo (2024 y 2025, once medios) valen para los otros años de la lista,
cuáles se sostienen todos los años y cuáles son propias del núcleo? Reemplaza, como lectura por año, a
[`../2026-12-11/SERIE_DE_TIEMPO.md`](../2026-12-11/SERIE_DE_TIEMPO.md), que conserva el modelo de tendencia y la
primera nota recuperada. Es la versión que usa el informe de entrega (`articulo/anteriores/informe_15/informe_15.pdf`, sección 9 del
cuerpo y apartado «Todos los años» del suplemento, tablas de años, brechas, medios locales, masacres y panel aparte).

Solo agregados; conteos de 1 a 4 como «<5». La lectura de las notas es la automática del instrumento (lector de reglas,
segundo lector y adjudicador); ninguna persona leyó estas notas. Guiones, tablas y figuras:
`analisis/a06_anios/todos_los_anios/` (`guiones/g01` a `g15`, `tablas/`, `figuras/png` y `figuras/pdf`) y, para las
masacres por año, `analisis/a05_masacres/masacres_parte3/` (`guiones/p12_por_anio.py`, `tablas/p12_por_anio.csv`,
`anio2026/`). Lo que lleva datos por víctima (celdas por año, mapas, lecturas) no está en el repositorio.

## Por qué por paneles

Los once medios no se observan igual en el tiempo: Caracol Radio no tiene mapa del sitio útil antes del tercer trimestre de
2022, Infobae antes de 2023 y El Heraldo antes de septiembre de 2024, y La Silla Vacía reescribió su archivo en septiembre de
2023. Con todos los medios, la proporción sin nota parece caer de 30,7 % en 2022 a 14,8 % en 2024, pero esa caída es la
entrada de medios al marco. Por eso se usan paneles con observación estable, y los niveles no se comparan entre paneles:

| Panel | Medios | Años | Para qué |
|---|---|---|---|
| Cinco medios | Blu Radio, Colombia Informa, Las2orillas, Vanguardia, Verdad Abierta (75 % o más de celdas observadas en cada trimestre) | 2022 a septiembre de 2026, 1 008 víctimas | lo único comparable entre todos los años |
| Ocho medios | los cinco más Caracol Radio, Infobae y La Silla Vacía | 2024 a 2026 (2023 solo tiene su último trimestre y queda fuera de las tablas), 598 víctimas | nivel parecido al del núcleo |
| Once observados | los once, con la regla de catálogo del estudio de serie de tiempo | 2022 a 2026; lo observado cambia con el año | contrastes de red, con el nulo condicionado en lo observado de cada año |

Control: con la observabilidad de la base, el guion reproduce el núcleo (64 sin nota, cota 28, brecha PDET de 9,1
puntos) y la red del núcleo (`guiones/g01_por_anio.py`, `guiones/g02_nulo_por_anio.R`, tabla `tablas/g02_nulo_NUCLEO.csv`).
El panel de cinco capta poco: tres de sus medios tienen nota en menos del 7 % de sus celdas.

## La lista de líderes, de 2022 a 2026

### Sin nota, densidad y concentración por año

Guion `guiones/g01_por_anio.py`, tabla `tablas/g01_por_anio.csv`. «Sin nota» es sin nota localizada (bajo el protocolo) en
los medios observados del panel; entre paréntesis, la cota inferior si todo lo no observado fuera nota. «Un medio»: de las
víctimas con nota, porcentaje que la tiene en un solo medio del panel.

| Año | Víctimas | Cinco medios: sin nota (cota) | Densidad | Un medio | Ocho medios: sin nota (cota) | Densidad | Un medio |
|---|---|---|---|---|---|---|---|
| 2022 | 231 | 52,4 % (52,4 %) | 0,142 | 62,7 % | | | |
| 2023 | 228 | 53,5 % (50,9 %) | 0,120 | 73,6 % | | | |
| 2024 | 196 | 45,9 % (45,4 %) | 0,171 | 57,5 % | 18,4 % (16,8 %) | 0,253 | 31,9 % |
| 2025 | 222 | 44,6 % (39,6 %) | 0,157 | 67,5 % | 20,3 % (16,7 %) | 0,239 | 31,1 % |
| 2026, a septiembre | 131 | 54,2 % (51,1 %) | 0,126 | 66,7 % | 23,7 % (9,9 %) | 0,220 | 35,0 % |
| 2022 a 2026 | 1 008 | 49,9 % (47,7 %) | 0,144 | 65,5 % | 20,4 % (14,9 %), 598 víctimas | 0,242 | 31,3 % |

En el panel de cinco, el intervalo de Wilson del 95 % del sin nota es de unos ±6 a ±8 puntos por año (figura
`figuras/png/G2_1_sin_nota_y_densidad.png`). El modelo de tendencia del estudio de serie de tiempo da una razón de odds
anual de nota de 0,99 (0,91 a 1,08) en el panel de cinco: sin tendencia.

### La red frente al nulo, por año

Guion `guiones/g02_nulo_por_anio.R`: una cadena de ciclos por año con la máscara de ese año (2 000 redes, calentamiento de
5 000 pasos y 100 pasos entre redes; márgenes y máscara comprobados al final de cada cadena); el periodo completo une la
réplica b de cada año. Con 2 000 redes el p más pequeño posible es 0,001. Tablas `tablas/g02_nulo_P5.csv`,
`g02_nulo_P8.csv`, `g02_nulo_M11obs.csv`; figura `figuras/png/G2_2_red_frente_al_nulo.png`. Valores z:

| Contraste | Panel | 2022 | 2023 | 2024 | 2025 | 2026 | 2022 a 2026 |
|---|---|---|---|---|---|---|---|
| Dentro del hecho | cinco | 2,3 | no medible | 0,9 | 1,8 | 1,1 | 2,7 |
| | ocho | | | 1,5 | 3,0 | 2,6 | 3,8 |
| | once observados | 3,1 | 1,8 | 1,7 | 6,8 | 3,0 | 8,3 |
| Homofilia por región | cinco | 1,4 | 1,4 | 3,3 | 4,8 | 0,1 | 4,6 |
| | ocho | | | 3,8 | 3,7 | 4,5 | 6,6 |
| | once observados | 0,5 | 2,3 | 5,0 | 6,5 | 5,0 | 7,5 |
| Cercanía regional | cinco (solo Vanguardia) | 1,4 | 2,6 | 1,5 | 3,7 | 0,6 | 4,6 |
| | ocho (solo Vanguardia) | | | 3,0 | 4,0 | 2,0 | 5,7 |
| | once observados (Vanguardia y, desde septiembre de 2024, El Heraldo) | 1,5 | 3,0 | 4,8 | 6,2 | 4,1 | 9,4 |

«No medible»: sin hechos de varias víctimas suficientes (en 2023 el estadístico vale 0 en todas las redes de los paneles de
cinco y ocho). Víctimas en hechos de varias víctimas, de 2022 a 2026: 19, <5, 7, 25 y 16. La parte de las aristas de los
regionales que va a su región es 22,6 % frente a 16,2 % en el nulo con cinco medios, y 25,2 % frente a 12,6 % con los once
observados. Los p por año no se corrigen por multiplicidad: lo que se lee es lo que se repite entre años y paneles.

### Brechas territoriales por año

Puntos de sin nota, municipios PDET menos el resto y capitales de departamento menos el resto, con intervalo del 95 %
remuestreando municipios (2 000 réplicas). Guion `guiones/g01_por_anio.py`; figura `figuras/png/G2_3_brechas_territorio.png`.

| Año | PDET, cinco medios | PDET, ocho medios | Capitales (cinco medios; en las filas estratificadas, el panel de la fila) |
|---|---|---|---|
| 2022 | 10,3 (−2,7 a 24,6) | | 8,1 (−14,1 a 28,7) |
| 2023 | 4,5 (−9,8 a 17,8) | | −1,9 (−19,2 a 27,2) |
| 2024 | 14,5 (−0,9 a 28,4) | 5,4 (−7,8 a 18,5) | 1,1 (−17,1 a 20,4) |
| 2025 | −3,7 (−17,6 a 10,0) | 5,2 (−6,2 a 16,8) | −23,2 (−38,4 a −4,5) |
| 2026, a septiembre | 4,8 (−13,7 a 22,0) | −2,2 (−19,2 a 14,9) | 13,4 (−12,0 a 38,0) |
| Estratificada por año, cinco medios | 6,0 (−1,7 a 12,9) | | −0,4 (−9,7 a 12,1) |
| Estratificada por año, ocho medios | | 2,3 (−7,1 a 9,8) | −5,7 (−14,5 a 4,9) |
| Estratificada por año, once observados | 5,6 (0,7 a 11,1) | | −3,2 (−10,0 a 4,0) |
| Núcleo (2024 y 2025), estratificada | 9,1 (1,3 a 17,9) | | −7,5 (−16,2 a 0,4) |

## Qué se sostiene en todos los años y qué es del núcleo

**Se sostiene todos los años** (con la potencia de cada año):

1. **Cerca de la mitad de las víctimas no tiene nota localizada en el panel de cinco medios, cada año** (de 44,6 % a
   54,2 %), sin tendencia, y la cota inferior queda a pocos puntos: lo no observado no cambia la lectura.
2. **La concentración.** Entre las víctimas con nota, de 58 % a 74 % la tienen en un solo medio de los cinco; con ocho
   medios, de 31 % a 35 %.
3. **La estructura de la red por encima de los grados al unir los años.** La co-cobertura dentro del hecho, la homofilia
   por región y la cercanía regional superan al nulo de márgenes fijos en los tres paneles (z de 2,7 a 9,4; ninguna de las
   2 000 redes llega). La cercanía está por encima del nulo en los 13 años y paneles medidos.
4. **Las masacres tienen más odds de nota** que el asesinato de un líder o un firmante en cada año, con su propio panel
   (sección de masacres, abajo).
5. **Los medios con sede regional o local** cubren a la mitad o más de las víctimas de su zona y reducen cada año la cifra
   sin nota de los once medios (sección de medios locales, abajo).

**Es del núcleo** (2024 y 2025), o solo tiene potencia en esos años:

1. **La brecha PDET** no se sostiene año por año: con cinco medios va de −3,7 a 14,5 puntos y ningún intervalo anual
   excluye el cero. Estratificada por año es 6,0 puntos con cinco medios (−1,7 a 12,9), 2,3 con ocho (−7,1 a 9,8) y 5,6 con
   los once observados (0,7 a 11,1), la única que excluye el cero, por poco. El signo es positivo casi siempre; el tamaño y
   el intervalo son los del núcleo (9,1 puntos).
2. **La brecha de las capitales** (menos víctimas sin nota en las capitales) es de 2025 (−23,2 puntos con cinco medios, de
   −38,4 a −4,5); en el periodo completo no aparece (−0,4, de −9,7 a 12,1).
3. **Año por año**, la co-cobertura dentro del hecho sale clara solo donde hay muchos hechos de varias víctimas (2022, 2025
   y 2026, según el panel): es un límite de potencia, no un cambio de signo.
4. **La homofilia por región en 2022 y 2023** no se separa del nulo (z de 0,5 a 2,3): esos años tienen un solo regional
   observado de forma pareja.

## Medios con sede regional o local, por año

Guion `guiones/g05_locales.py`; tablas `tablas/g05_locales_anio.csv`, `g05_regionales_medio_anio.csv`,
`g05_escalera_anio.csv`; figura `figuras/png/G2_4_medios_locales.png`. Sin descargas nuevas: la capa regional de la base
(tres diarios regionales, cuatro periódicos locales y Radio Nacional, cada uno con su propio protocolo y dentro de su
alcance) y, en 2022 y 2023, las notas del archivo de Internet ya leídas y un medio nacional fuera del marco observable solo
en esos años. «Sin nota en los once» usa la regla de catálogo del estudio de serie de tiempo; en 2022 y 2023 el marco tiene
menos medios observados, por eso es más alto.

| Año | Víctimas | En el alcance de un medio con sede regional o local | Con nota en ellos (de las de celda observada) | Sin nota en los once | Cuántas ganan nota al sumar la capa regional y el archivo |
|---|---|---|---|---|---|
| 2022 | 231 | 96 | 63,3 % | 71 | 26 |
| 2023 | 228 | 120 | 61,9 % | 43 | 7 |
| 2024 | 196 | 110 | 57,5 % | 29 | <5 |
| 2025 | 222 | 139 | 49,6 % | 35 | 7 |
| 2026, a septiembre | 131 | 79 | 53,6 % | 24 | <5 |

1. **Cubren a la mitad o más de las víctimas de su zona todos los años** (de 49,6 % a 63,3 % de las víctimas de su alcance
   con celda observada), bastante más que la tasa por celda de los nacionales.
2. **Reducen la cifra sin nota de los once medios todos los años**, de menos de cinco a 14 víctimas por año solo con la capa
   regional (del 9 % al 20 % de las que no tienen nota en los once), y más cuando el marco nacional es más pobre (2022).
3. **Por medio**, la tasa es estable en los diarios con sede y baja en Radio Nacional (de 0,31 en 2022 a 0,07 en 2026, con
   2026 poco observado), sin que se pueda distinguir si es cobertura o archivo.

## Las masacres por año

Guion `analisis/a05_masacres/masacres_parte3/guiones/p12_por_anio.py`, tabla `tablas/p12_por_anio.csv`. Cada año usa su
propio panel: los medios con el 75 % o más de sus celdas de masacres observadas ese año (2022, siete medios sin El Heraldo,
Caracol Radio, Infobae ni La Silla Vacía; 2023, siete con Caracol Radio en lugar de Cambio; 2024, los once salvo El
Heraldo; 2025, los once; 2026, los once salvo Caracol Radio). La razón de odds compara la masacre con el asesinato de un
líder o un firmante del mismo año y el mismo panel, con efectos fijos de departamento y medio y errores agrupados por hecho.
Los niveles no se comparan entre años.

| Año | Masacres | Medios | Densidad | Sin nota localizada | Cota inferior | Hechos de la lista sin nota, mismo panel | Razón de odds (IC 95 %) |
|---|---|---|---|---|---|---|---|
| 2022 | 93 | 7 | 0,256 | 18 (19,4 %) | 9 | 37,0 % | 2,45 (1,66 a 3,61) |
| 2023 | 93 | 7 | 0,300 | 12 (12,9 %) | <5 | 31,1 % | 2,63 (1,80 a 3,84) |
| 2024 | 76 | 10 | 0,379 | 6 (7,9 %) | <5 | 15,0 % | 2,72 (1,88 a 3,94) |
| 2025 | 78 | 11 | 0,372 | 8 (10,3 %) | <5 | 17,6 % | 2,77 (1,93 a 3,98) |
| 2026, hasta el 2 de octubre | 96 | 10 | 0,296 | 14 (14,6 %) | 7 | 26,1 % | 1,97 (1,27 a 3,06) |

- En todos los años la masacre tiene más odds de nota y ningún intervalo toca el uno; la proporción de hechos sin nota es
  menor en las masacres que en la lista del mismo panel.
- **2026 llega al 2 de octubre**, el corte de la lista de líderes (96 masacres). El lector de reglas leyó los 3 063
  pares candidatos y el segundo lector 1 011 de ellos, con un kappa binario de 0,66 (0,57 a 0,74); los 170 desacuerdos
  en la decisión binaria pasaron por el adjudicador, como en los otros años.
  La tubería de 2026 está en `analisis/a05_masacres/masacres_parte3/anio2026/` (tablas `m07_*.csv`) y la fila del
  año sale de `p12_por_anio.py`.
- **2020 y 2021 no se leyeron**: la lista de masacres los trae, pero no hay catálogos de los once medios para esos años
  (los mapas del proyecto empiezan en diciembre de 2021).

El detalle de las masacres de 2022 a 2025 (lectura, red, instrumento y cobertura) está en
[`../2026-12-11/MASACRES.md`](../2026-12-11/MASACRES.md).

## Hacia atrás: 2019 a 2021, un panel aparte

Guiones `guiones/g10_sondeo.py` a `g15_lote_adjudicacion.py` y `g14_anteriores.py`; tablas `tablas/g14_anteriores.csv`,
`g14_puente.csv`, `g14_volumen_catalogo_anteriores.csv`, `g02_nulo_ANT_P5.csv`, `g02_nulo_ANT_P4.csv`; figura
`figuras/png/G2_5_anios_anteriores.png`. **No modifica la base ni se suma a sus cifras.**

**Qué se hizo.** Los cinco medios del panel largo tienen archivo recorrible de 2018 a 2021. Se leyeron 2021 y 2020 con los
cinco medios y 2019 con cuatro (sin Vanguardia, cuyo mapa diario no cabía en el tope de peticiones); 2018 y antes no se
hicieron. Se usó el instrumento de la base en su primera pasada: los mismos mapas, plantillas y reglas de candidatas
(instrumento v10 sin cambios), sin la búsqueda ampliada, con el lector de reglas en todos los pares, el segundo lector
(`qwen3:8b`) en los pares con el nombre en la nota y los desacuerdos binarios resueltos por el adjudicador, ciego a qué
código dio cada lector. Lectura toda automática. Peticiones: 2 115 de un tope de 2 500, ninguna vetada por `robots.txt`,
sin buscadores ni muros de pago.

**Corrección de extracción.** Las páginas de Vanguardia de 2019 a 2021 no dan cuerpo con el extractor del proyecto (el texto
está en otra parte de la misma página); si el cuerpo tiene menos de 60 palabras se toman los párrafos de ahí, con el mismo
etiquetado y la misma regla de pago. Sin la corrección, Vanguardia 2021 tenía 14 celdas con nota; con ella, 26. En las
notas de Vanguardia de 2022 y 2024 de la base el problema no aparece.

**El puente.** Como la base de 2022 a 2026 tiene además la búsqueda ampliada, el panel aparte se compara con 2022 a 2026
leído también solo con la primera pasada (una celda es 1 si algún par de primera pasada tiene código final 1 en ventana),
que sube el sin nota de 2 a 10 puntos frente a la base completa.

| Año | Panel | Víctimas | Sin nota, primera pasada (IC 95 %) | Cota | Densidad | Un medio | Brecha PDET (puntos) |
|---|---|---|---|---|---|---|---|
| 2019 | cuatro medios | 276 | 63,8 % (57,9 a 69,2) | 58,7 % | 0,117 | 77,0 % | −0,5 |
| 2020 | cinco medios | 373 | 53,4 % (48,3 a 58,4) | 43,4 % | 0,138 | 65,5 % | −6,8 |
| 2020 | cuatro medios | 373 | 56,0 % (51,0 a 61,0) | 46,4 % | 0,136 | 82,9 % | −2,7 |
| 2021 | cinco medios | 214 | 65,4 % (58,8 a 71,5) | 58,9 % | 0,092 | 74,3 % | 3,8 |
| 2021 | cuatro medios | 214 | 70,1 % (63,6 a 75,8) | 64,5 % | 0,084 | 90,6 % | 1,7 |
| 2022 a 2026, solo primera pasada | cinco medios | 131 a 231 | de 50,5 % a 63,6 % | de 45,5 % a 60,1 % | de 0,090 a 0,140 | de 67,0 % a 78,5 % | de −3,0 a 17,3 |
| 2022 a 2026, solo primera pasada | cuatro medios | 131 a 231 | de 54,6 % a 69,3 % | de 54,1 % a 68,9 % | de 0,079 a 0,128 | de 88,8 % a 97,1 % | de 2,3 a 15,1 |

**Qué se sostiene hacia atrás y qué no.**

1. **Se sostiene la cifra de fondo.** Con el mismo instrumento, más de la mitad de las víctimas de la lista no tiene nota
   localizada en estos medios en 2019, 2020 y 2021 (de 53 % a 65 % con cinco medios; 64 % en 2019 con cuatro), como de
   2022 a 2026, sin tendencia.
2. **Se sostiene la concentración**: de 66 % a 74 % de las víctimas con nota la tienen en un solo medio de cinco.
3. **Se sostiene la co-cobertura dentro del hecho** donde hay hechos de varias víctimas que medir (z de 3,3 en 2019 y 5,8
   en 2020 con cinco medios; en 2021 no se puede medir).
4. **No se sostienen la brecha PDET** (de −6,8 a 3,8 puntos, sin el signo del núcleo) **ni la estructura regional**: la
   homofilia por región queda por debajo del nulo (−2,7 con cinco medios al unir los años) y la cercanía de Vanguardia no se
   separa de él. No se puede separar si es un cambio de la prensa o del instrumento: hay un solo diario regional, su
   extracción en esos años necesitó la corrección, en Blu Radio la fecha del mapa es la de la última modificación y la
   lectura es solo de primera pasada.

## Límites

- Cada panel mide la cobertura en cinco, ocho u once medios, no la del país; los niveles no se comparan entre paneles.
- La lista termina el 2 de octubre de 2026 y puede registrar más tarde los casos de los que la prensa no habla: los
  últimos meses pueden tener de menos a esas víctimas, y 2026 está incompleto.
- Muchos contrastes por año sin corrección por multiplicidad; lo firme es lo que se repite entre años y paneles.
- Lectura toda automática, sin validación humana. El panel aparte es solo de primera pasada.

## De dónde sale cada cifra

| Cifra | Guion | Tabla |
|---|---|---|
| Sin nota, cota, densidad y concentración por año y panel | `todos_los_anios/guiones/g01_por_anio.py` | `todos_los_anios/tablas/g01_por_anio.csv` |
| Brechas PDET y de capitales por año | `todos_los_anios/guiones/g01_por_anio.py` | `todos_los_anios/tablas/g01_por_anio.csv` |
| Red frente al nulo por año y panel | `todos_los_anios/guiones/g02_nulo_por_anio.R` | `todos_los_anios/tablas/g02_nulo_*.csv` |
| Medios con sede regional o local por año | `todos_los_anios/guiones/g05_locales.py` | `todos_los_anios/tablas/g05_*.csv` |
| Panel aparte de 2019 a 2021 y su puente | `todos_los_anios/guiones/g10_sondeo.py` a `g15_lote_adjudicacion.py` | `todos_los_anios/tablas/g14_*.csv`, `g02_nulo_ANT_*.csv` |
| Figuras | `todos_los_anios/guiones/g03_figuras.py` | `todos_los_anios/figuras/` |
| Masacres por año | `masacres_parte3/guiones/p12_por_anio.py` | `masacres_parte3/tablas/p12_por_anio.csv` |

Rutas relativas a la antigua carpeta `analisis/ronda_2026-12-12/`; hoy `todos_los_anios/` está en `analisis/a06_anios/`
y `masacres_parte3/` en `analisis/a05_masacres/`.
