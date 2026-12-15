# Estudio complementario: las masacres como segunda red (12 de diciembre de 2026)

Este documento responde: si en lugar de víctimas con nombre se toman las masacres de Indepaz y se arma con el mismo
instrumento una red masacre por medio, ¿cuántas quedan sin nota localizada, qué las distingue, quién las cubre, qué
estructura tiene la red y se cubre una masacre más o menos que el asesinato de un líder o un firmante? Qué se preguntó,
cómo se hizo, qué salió, sus límites y qué guion produce cada cifra. Es la versión que usa el informe de entrega
(`articulo/anteriores/informe_15/informe_15.pdf`: sección 7 del cuerpo y capítulo de masacres del suplemento). Los cuatro años de 2022 a
2025 están completos; 2026 se leyó aparte, hasta el 2 de octubre (ver «Por año»). Reemplaza a una lectura de prueba anterior con
un solo lector y a una versión intermedia con 2022 y 2023 a medias (41 sin nota en cuatro años, kappa 0,64), cuyas cifras ya
no valen.

Solo agregados. Guiones, tablas y figuras: `analisis/a05_masacres/masacres/` (`guiones/`, `tablas/`, `figuras/`,
`DICCIONARIO.md`, `guiones/correr_analisis.sh`, que rehace el análisis sin red) y, para la lectura profunda y los años,
`analisis/a05_masacres/masacres_parte3/` (`guiones/p01` a `p12`, `tablas/`, `figuras/`, `anio2026/`). Las cifras de la
red de cuatro años están en `analisis/a05_masacres/masacres/tablas/m14_cifras.csv`, que escribe `guiones/m14_cifras.py`
(las mismas macros que usa el informe, `articulo/anteriores/informe_15/fuente/cifras_masacres.tex`); las de la lectura profunda, en
`articulo/anteriores/informe_15/fuente/cifras_masacres_p3.tex`, generadas desde `masacres_parte3/tablas/`. Todo lo que identifica un
hecho (municipio, fecha, direcciones, texto, víctimas de la lista) queda fuera del repositorio; las tablas publicadas llevan
identificadores al azar y conteos de 1 a 4 como «<5», con el control `tablas/m15_privacidad.txt`
(`guiones/m15_privacidad.py`: cero problemas).

## Qué se preguntó

1. ¿Cuántas masacres quedan sin nota localizada (bajo el protocolo) en los mismos once medios, y qué las distingue?
2. ¿Quién las cubre: qué tipo de medio, cuántas dependen de uno solo y qué aporta la prensa local?
3. ¿La red masacre por medio tiene la estructura de la red de líderes y firmantes frente al nulo de márgenes fijos?
4. A igual año, departamento y medio, ¿una masacre tiene más o menos odds de nota que un asesinato de la lista, y cuánto de
   esa diferencia es del instrumento?

## Cómo se hizo

- **Lista** (`guiones/m01_inventario.py`; `tablas/m01_por_anio.csv`, `m01_por_region.csv`). Indepaz entiende por masacre
  el homicidio de tres o más personas en estado de indefensión en un mismo hecho; su tabla da fecha, departamento,
  municipio y número de víctimas, sin nombres. 340 masacres de 2022 a 2025 (93, 93, 76 y 78); el núcleo comparable con la
  red de líderes son las 154 de 2024 y 2025, con 523 víctimas. El 73,5 % tiene exactamente tres víctimas. Las filas de
  2022 y 2023 con departamento y municipio intercambiados o con erratas se corrigen por guion. De las víctimas de la lista
  de líderes y firmantes, 40 murieron en una de 26 masacres de esos cuatro años, 22 de ellas en 12 masacres del núcleo.
- **Candidatas** (`guiones/m02_candidatas.py`). Las piezas del instrumento de la base sin cambios (normalización, control
  de departamento, léxico de muerte, fecha en hora de Bogotá con márgenes, cobertura del catálogo por medio y día), con
  cuatro anclas sobre la dirección y el titular: municipio con marca de hecho colectivo, municipio con palabra de muerte,
  marca colectiva con departamento o subregión, y «masacre» sin lugar. Ventana de tres días antes a veintiún días
  después. Además, por el nombre, las notas que la base leyó como nota de una víctima de la lista muerta en esa masacre,
  y el listado del archivo de Internet de El Heraldo de 2024. 11 036 pares candidatos (sin las celdas saturadas).
- **Lectura** (`guiones/m03_lectura_A.py`, `m05_lector_B.py`, `m06_lotes_adjudicacion.py`, `m07_union.py`; instrucciones
  en `prompts/`). Tres lectores automáticos, como en la base: el lector de reglas (A), que da un 1 solo con municipio,
  marca colectiva, fecha en la ventana y la muerte en el titular o la entrada; el lector B del instrumento (el mismo modelo
  local, con los mismos pesos y parámetros), con un libro de códigos propio que identifica el hecho por municipio, fecha
  a tres días o menos y varias muertes; y el adjudicador del instrumento para los desacuerdos binarios, a ciegas sobre
  qué código es de cada lector. Los cuerpos de las notas que solo tenían titular, incluidos todos los de 2022 y 2023, se
  bajaron con la librería del proyecto (`guiones/m04_bajar.py`, `m04b_bajar_titulares.py` y
  `masacres_parte3/guiones/p05_bajar.py`; solo HTML). Ninguna persona leyó estas notas.
- **Red** (`guiones/m08_base.py`, `m09_red_nulo.R`, `m09b_resolucion.R`, `m10_cercania.R`). Estados de celda como en la
  base; máscara simétrica de El Heraldo como principal (la de la base, como sensibilidad). Nulo de márgenes fijos por
  año con intercambios entre filas de medios restringidos a celdas observadas: cuatro cadenas de 5 000 redes (20 000),
  familia de diecisiete contrastes fijada antes de calcularla, correcciones de Holm y de Westfall y Young.
- **Contraste con la red de líderes** (`guiones/m11_contraste.py`). Logit por celda observada con efectos fijos de año,
  departamento y medio, errores agrupados por hecho, frente a los 386 hechos de la lista del núcleo que no coinciden con
  una masacre. La parte del instrumento se estima con las víctimas que están en las dos listas.
- **Lectura profunda** (`masacres_parte3/guiones/p01_sin_nota.py`, `p02_regional.py`, `p03_instrumento_cobertura.py`,
  `p04_figuras.py`). Qué distingue a las masacres sin nota, cuántas dependen de un solo medio y de qué tipo, qué aporta la
  capa regional de la base y cuánto de la diferencia con la red de líderes es del instrumento.
- **Escenarios del titular** (`guiones/m16_escenarios.py`; `tablas/m16_escenarios.csv`, `m16_calibracion.csv`).

## Qué salió

**Lectura** (`tablas/m07_flujo.csv`, `m07_kappa.csv`, `m07_kappa_extra.csv`):

| | Pares |
|---|---|
| Candidatos | 11 036 |
| Con cuerpo (o titular y entradilla de pago) | 8 318 |
| Solo titular o dirección | 2 718 |
| Leídos también por el lector B | 3 073 |
| Desacuerdos binarios, adjudicados | 539 (el adjudicador eligió B en 350, A en 126 y otro código en 63) |
| Desacuerdos entre 0, M y X, sin código final | 385 |
| Con código final 1 | 1 710 (1 135 por acuerdo de A y B, 316 adjudicados, 120 por el nombre, 139 solo de A por titular) |

- Kappa binario entre A y B: 0,65 (0,59 a 0,70, remuestreo de masacres; los 3 073 pares no son una muestra de las
  candidatas: todos los que tienen cuerpo y que A codificó 1, M o X, los que A codificó 0 con un ancla de lugar y una
  muestra del 10 % de los ceros con la sola palabra «masacre»); 0,57 sin esa muestra de ceros; cuatro códigos, 0,51. Por
  año: 0,53, 0,64, 0,70 y 0,67 (2022 a 2025). Sin los pares en que A dio X: 0,71 (0,72 en el núcleo). Es más bajo que el de
  la base (0,85), sobre todo por la X del lector A, que significa «no decido».
- De los unos de titular que se pudieron leer con cuerpo, el 90,6 % siguió en 1 (792 de 874). **Ninguna celda con nota de
  los cuatro años queda apoyada solo en un titular**: los 139 pares con 1 solo por el titular están en celdas que ya tienen
  otra nota.
- Como B y el adjudicador no exigen la marca colectiva, menos de cinco celdas con nota del núcleo (9 en los cuatro años) se
  sostienen solo en unos adjudicados en notas sin esa marca; sin ellos, la razón de odds del núcleo frente a los hechos de
  la lista es 2,65 y el número de masacres del núcleo sin nota no cambia.

**La base** (`tablas/m08_estados.csv`, `m08_sin_nota.csv`; máscara simétrica):

| Estado | 2024 y 2025 | 2022 a 2025 |
|---|---|---|
| Celdas | 1 694 | 3 740 |
| Con nota | 571 | 977 |
| Cero leído | 416 | 838 |
| Cero sin candidatas | 490 | 988 |
| Cero por corte | 37 | 85 |
| Sin archivo | 118 | 739 |
| Sin decidir | 62 | 113 |
| Densidad sobre observadas | 0,377 | 0,338 |

- Medios con nota por masacre en el núcleo: 3,71 (desviación 2,09); 30 (19,5 %) con seis o más.
- **Masacres sin nota localizada (bajo el protocolo), núcleo: 14 de 154 (9,1 %)**; 6 si las celdas sin decidir fueran
  nota; cota inferior (sin nota con las once celdas observadas y resueltas): menos de cinco. En la red de líderes, con los
  mismos medios, 64 de 418 (15,3 %), con un instrumento que exige el nombre: las dos cifras no se comparan sin esa
  condición.
- **Cuatro años: 39 de 340 (11,5 %)**; 32 con la máscara de la base. En 2022 y 2023 faltan El Heraldo y partes del catálogo
  de Caracol Radio, Infobae y La Silla Vacía: esos años sirven para la dirección de los contrastes dentro de cada año, no
  para comparar niveles con el núcleo.

**Escenarios del titular** (`tablas/m16_escenarios.csv`). Con los cuerpos leídos, los tres escenarios ya no se mueven:

| | Como está | Ponderado (90,6 % confirmado con cuerpo) | Unos de titular en cero |
|---|---|---|---|
| Densidad, núcleo | 0,377 | 0,377 | 0,377 |
| Densidad, cuatro años | 0,338 | 0,338 | 0,338 |
| Sin nota localizada, núcleo | 14 | 14,0 | 14 |
| Sin nota localizada, cuatro años | 39 | 39,0 | 39 |
| Razón de odds frente a los hechos de la lista, núcleo | 2,69 (2,10 a 3,45) | 2,69 | 2,69 (2,10 a 3,45) |

### Qué distingue a las masacres sin nota (`masacres_parte3/guiones/p01_sin_nota.py`)

De 2022 a 2025 (máscara simétrica; Wilson al 95 %; `tablas/p01_sin_nota_por_atributo.csv`, `p01_logit_sin_nota.csv`):

| Atributo | Sin nota localizada |
|---|---|
| Tres víctimas | 34 de 250 (13,6 %; 9,9 a 18,4) |
| Cuatro víctimas o más | 5 de 90 (5,6 %; 2,4 a 12,4) |
| Municipio PDET | 13 de 106 (12,3 %) |
| Municipio no PDET | 26 de 234 (11,1 %) |
| Capital de departamento | 9 de 69 (13,0 %) |
| Resto | 30 de 271 (11,1 %) |

En un logit por masacre con región y año, las masacres de cuatro víctimas o más tienen odds de quedar sin nota 0,34 veces las
de una masacre de tres (0,12 a 0,93); PDET, 1,35 (0,64 a 2,86); capital, 0,86 (0,36 a 2,06). Con el número de celdas
observadas en el modelo, el tamaño queda en 0,41 (0,15 a 1,14). Solo el tamaño las separa, y con 39 masacres sin nota solo
se descartan efectos grandes. **A diferencia de la red de líderes, en las masacres no aparece la brecha PDET.** En el núcleo
las casillas por atributo son pequeñas y no se publican.

### Quién las cubre (`p01_sin_nota.py`, `p02_regional.py`)

- **La sostiene la prensa comercial.** Casi todas las 140 masacres con nota del núcleo la tienen en al menos un medio
  comercial (todas salvo menos de cinco); 85 la tienen en uno de los dos regionales con sede, 22 en un alternativo y 51
  solo en comerciales (`tablas/p01_un_solo_medio.csv`).
- **Dependen poco de un solo medio**: 11 de las 140 (7,9 %) en el núcleo y 48 de 301 (15,9 %) en los cuatro años, casi todas
  en un medio comercial.
- **La capa regional de la base** (ocho medios, cada uno dentro de su alcance; Radio Nacional en todo el país), leída solo con
  el lector de reglas sobre 801 de 1 657 pares con cuerpo (`tablas/p02_regional.csv`, `p02_regional_por_medio.csv`):

| | 2024 y 2025 | 2022 a 2025 |
|---|---|---|
| Celdas regionales observadas | 277 | 596 |
| con nota | 76 | 201 |
| Masacres con nota en algún regional | 67 | 162 |
| Masacres sin nota en los once medios nacionales | 14 | 39 |
| de ellas, con nota en un regional | 0 | 6 |

La prensa local y regional tiene nota de cerca de dos de cada cinco masacres del núcleo (67 de 154), pero de ninguna de las
14 que no la tienen en los once medios: las masacres sin nota nacional tampoco la tienen, bajo el protocolo, en la prensa de
su región. En 2022 y 2023, con un panel nacional más pobre, la capa regional suma seis. Es una cota baja: sin segundo lector
ni adjudicación.

**Frente al nulo** (`tablas/m09_familia_n24_simetrica.csv`, `m09_familia_n4_simetrica.csv`, `m09b_resolucion.csv`):

- Núcleo: pasan Holm y Westfall y Young con margen la cercanía regional (29 aristas de El Heraldo y Vanguardia hacia
  masacres de su región frente a 18,4 en el nulo; z 5,27) y la homofilia de la co-cobertura por departamento (0,1012
  frente a 0,0977; z 3,66). La homofilia por región (z 3,22) queda al borde: pasa Holm con las 20 000 redes (p ajustado
  0,045), pero solo en una de las cuatro cadenas de 5 000 y en el 50 % de las submuestras de 5 000. Sin los dos diarios
  regionales la región no se aparta (z 0,86): es un solo hallazgo, el de los dos regionales.
- Anidamiento (NODF 70,61 frente a 70,68), asortatividad, ciclos de cuatro, modularidad, co-cobertura entre pares de medios
  y homofilia por tamaño o por capital quedan dentro del nulo.
- Resolución: con 500 redes no pasa ninguno (el p mínimo alcanzable no basta); con 1 000, la homofilia por departamento
  pasa en el 85 % de las submuestras y la cercanía en el 100 %; con 2 000, en el 100 % las dos.
- Cuatro años: pasan Holm dos contrastes, de nuevo la cercanía (z 4,88) y la homofilia por departamento (z 4,51).

**Cercanía regional** (`tablas/m10_cercania_descriptivo.csv`, `m10_cercania_modelos.csv`, `m10_cercania_perfil.csv`): los
dos diarios regionales tienen nota en el 85 % de las celdas observadas de masacres de su región (34 celdas) y en el 44 %
de las de fuera; los demás medios, 34 % y 36 %. Logit condicional por masacre con efectos fijos de medio: 30,2 (perfil
7,6 a 205; Firth 24,1); cuatro años, 12,2 (4,7 a 35). Con pocas celdas, solo la dirección se sostiene (en la red de
líderes la razón es 9,1).

**Masacre frente a asesinato de la lista** (`tablas/m11_contraste.csv`, `m11_por_tipo_de_medio.csv`,
`m11_dos_listas.csv`, `m11_tipo_masacre.csv`, `m11_spearman.csv`):

| Marco | Masacres | Hechos de la lista | Razón de odds (IC 95 %) |
|---|---|---|---|
| Núcleo, once medios | 154 | 386 | 2,69 (2,10 a 3,45); con errores agrupados también por medio, 1,81 a 4,00 |
| Núcleo, medios comerciales | | | 3,50 (2,60 a 4,70) |
| Núcleo, los dos regionales con sede | | | 3,46 (2,33 a 5,14) |
| Núcleo, alternativos | | | 0,76 (0,44 a 1,31) |
| 2022 y 2023, once medios | 186 | 433 | 2,39 (1,85 a 3,09) |
| Cuatro años, panel de cinco medios observados todo el periodo | 340 | 819 | 2,20 (1,76 a 2,75) |

- La interacción entre masacre y tipo de medio tiene una razón de verosimilitudes de 34,7 con dos grados de libertad
  (p < 0,0001): los alternativos no cubren más las masacres. Spearman del orden de los medios entre las dos redes: 0,95 en
  el núcleo. Dentro de la red de masacres, las de cuatro víctimas o más y las de capitales tienen más odds de nota.
- **Parte del instrumento** (`masacres_parte3/guiones/p03_instrumento_cobertura.py`, `tablas/p03_instrumento_cobertura.csv`).
  En las 300 celdas víctima por medio de las 40 víctimas que están en las dos listas, el mismo hecho tiene nota en el
  38,7 % de las celdas de la víctima y en el 48,3 % de las de su masacre: razón de 1,48 (1,27 a 1,77, remuestreo de
  víctimas; 1,23 sin la regla de nombre). Como el hecho es el mismo, esa diferencia es del instrumento: buscar por lugar y
  no por nombre. Dividiendo la razón total por esa parte, suponiendo que vale para todas las masacres y que los dos efectos
  se multiplican, queda una prima de cobertura:

| Medios | Razón total, núcleo | Parte del instrumento | Cobertura, aproximada |
|---|---|---|---|
| Todos | 2,69 | 1,48 (1,27 a 1,77) | 1,81 |
| Comerciales | 3,50 | 1,57 (1,16 a 2,18) | 2,22 |
| Regionales con sede | 3,46 | 1,67 (1,13 a 3,05) | 2,08 |
| Alternativos | 0,76 | 2,32 (1,49 a 5,02) | 0,33 |

  Es una descomposición gruesa, apoyada en 40 víctimas, no una estimación causal: cerca de dos en la prensa comercial y
  regional, y ninguna en la alternativa, que cubre a los líderes mucho más que a las masacres.
- En el 83,2 % de las celdas en que una víctima de las dos listas tiene nota, el mismo medio tiene nota de su masacre; sin
  la regla de nombre, el instrumento de lugar reconoce 119 de las 207 notas de esas víctimas.

## Por año

Cada año con su propio panel de medios, de 2022 a 2026 (2026 hasta el 2 de octubre: 96 masacres, 14 sin nota localizada, 14,6 %); la tabla completa y los
paneles están en [`../ronda_2026-12-12/TODOS_LOS_ANIOS.md`](../ronda_2026-12-12/TODOS_LOS_ANIOS.md)
(`masacres_parte3/guiones/p12_por_anio.py`). En todos los años la masacre tiene más odds de nota que el asesinato de un
líder o un firmante del mismo panel (2,45; 2,63; 2,72 y 2,77 de 2022 a 2025, y 1,97 en 2026; ningún intervalo toca el uno),
y la proporción de hechos sin nota es menor en las masacres que en la lista. Los niveles no se comparan entre años. Las
masacres de 2020 y 2021 no se leyeron: para esos años no hay catálogos de los once medios.

## Conclusiones, con su alcance y su límite

1. Bajo el protocolo, 14 de las 154 masacres de 2024 y 2025 (9,1 %) no tienen nota localizada en los once medios, y
   tampoco la tienen en la prensa local de su región; las de tres víctimas quedan sin nota más a menudo que las más grandes
   (odds 0,34 para las de cuatro o más, de 2022 a 2025), y no hay diferencia distinguible por PDET ni por capital.
   *Límite:* lectura automática y pocas masacres sin nota.
2. La cobertura de las masacres la sostiene la prensa comercial. Frente al asesinato de un líder o un firmante, las odds de
   nota de una masacre son unas tres veces y media mayores en los medios comerciales (3,50) y en los dos regionales con sede
   (3,46), y menores en los alternativos (0,76). *Alcance:* a igual año, departamento y medio; la dirección se repite cada
   año de 2022 a 2026 con su propio panel.
3. Una parte de esa diferencia es del instrumento (razón de cerca de 1,48 por buscar por lugar y no por nombre); lo que
   queda es una prima de cobertura de cerca de dos en la prensa comercial y regional, y ninguna en la alternativa.
   *Límite:* descomposición gruesa apoyada en 40 víctimas.
4. La firma territorial de la red de líderes reaparece en las masacres y la cargan los dos diarios regionales con sede (85 %
   de las masacres observadas de su región frente a 44 % de las de fuera). *Límite:* unas treinta celdas; solo la dirección.

## Límites

- Toda la lectura es automática; el acuerdo entre lectores (0,65) es más bajo que el de la base y es acuerdo, no validez.
  No hay validación humana. La capa regional la leyó solo el lector de reglas.
- El nivel de la razón frente a la red de líderes mezcla cobertura e instrumento: las víctimas de las dos listas atribuyen
  al instrumento una razón de cerca de 1,5. Se sostienen la dirección en los medios comerciales y regionales, la ausencia
  de brecha en los alternativos y el orden de los medios.
- La cercanía regional se apoya en pocas celdas: solo su dirección.
- 2022 y 2023: faltan medios y parte del catálogo; solo dirección dentro de cada año. 2026 llega al 2 de octubre, el corte de
  la lista de líderes (kappa binario de 0,66 entre lectores ese año).
- La lista de masacres tiene su propio criterio de entrada (tres o más muertos en indefensión) y se arma en parte con
  prensa; no se contrastó con otra serie (informes de la Oficina de la ONU para los Derechos Humanos, alertas de la
  Defensoría), que se publican como documentos.

## De dónde sale cada cifra

| Cifra | Guion | Tabla |
|---|---|---|
| 340 y 154 masacres; 73,5 % con tres víctimas | `guiones/m01_inventario.py` | `tablas/m01_por_anio.csv` |
| Flujo de lectura, kappa, confirmación con cuerpo | `guiones/m07_union.py` | `tablas/m07_flujo.csv`, `m07_kappa.csv`, `m07_kappa_extra.csv` |
| Estados, densidad, 14 sin nota, 6, menos de cinco, 39 | `guiones/m08_base.py` | `tablas/m08_estados.csv`, `m08_sin_nota.csv` |
| Familia de contrastes y resolución | `guiones/m09_red_nulo.R`, `m09b_resolucion.R` | `tablas/m09_familia_*.csv`, `m09b_resolucion.csv` |
| Cercanía regional | `guiones/m10_cercania.R` | `tablas/m10_*.csv` |
| Razones de odds, Spearman, dos listas | `guiones/m11_contraste.py` | `tablas/m11_*.csv` |
| Escenarios del titular, 90,6 % | `guiones/m16_escenarios.py` | `tablas/m16_escenarios.csv`, `m16_calibracion.csv` |
| Todas las de cuatro años, como macros del informe | `guiones/m14_cifras.py` | `tablas/m14_cifras.csv` |
| Sin nota por atributo, un solo medio, tipo de medio | `masacres_parte3/guiones/p01_sin_nota.py` | `masacres_parte3/tablas/p01_*.csv` |
| Capa regional | `masacres_parte3/guiones/p02_regional.py` | `masacres_parte3/tablas/p02_*.csv` |
| Instrumento frente a cobertura | `masacres_parte3/guiones/p03_instrumento_cobertura.py` | `masacres_parte3/tablas/p03_instrumento_cobertura.csv` |
| Por año, 2026 hasta el 2 de octubre | `masacres_parte3/guiones/p12_por_anio.py` | `masacres_parte3/tablas/p12_por_anio.csv` |
| Figuras de la lectura profunda | `masacres_parte3/guiones/p04_figuras.py` | `masacres_parte3/figuras/` |

Rutas sin prefijo: `analisis/a05_masacres/masacres/`; con `masacres_parte3/`: `analisis/a05_masacres/masacres_parte3/`.
