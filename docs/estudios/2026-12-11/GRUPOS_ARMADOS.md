# Estudio complementario: presencia armada, atribución y cobertura (12 de diciembre de 2026)

Este documento responde: ¿la víctima de un municipio con presencia de varios grupos armados queda más a menudo sin nota
localizada bajo el protocolo? Cuando la prensa nombra a un grupo, ¿le atribuye el hecho o lo menciona como contexto? ¿Hay
medios que cubren de más o de menos a las víctimas ligadas a ciertos grupos? Qué se preguntó, cómo se hizo, qué salió,
sus límites y qué guion produce cada cifra. Es la versión que usa el capítulo de grupos armados del suplemento del
artículo; reemplaza a una exploración anterior con UCDP como medida de presencia y un diccionario de menciones, cuyas
cifras (por ejemplo 14,0 %, 17,6 % y 14,3 % sin nota según el número de grupos de UCDP) ya no valen.

Solo agregados. Guiones (`g01` a `g13`), instrucciones del lector, tablas y figuras: `analisis/a07_texto_y_grupos/grupos_armados/`.
Cada cifra está en `cifras_grupos.csv` con su guion de origen (lo escribe `g12_cifras.py`; las mismas macros que usa el
artículo). Casillas de víctimas de 1 a 4 como «<5»; la comprobación automática de restas (`g13_comprobacion_privacidad.py`)
no halla casillas despejables. Los cinco informes de Indepaz en PDF no se redistribuyen: `FUENTES_INDEPAZ.csv` lleva su título,
dirección de origen y huella SHA-256. Lo que va por víctima o por nota queda fuera del repositorio.

## Qué se preguntó

1. ¿Coinciden las medidas de presencia de Indepaz, de UCDP y de la prensa?
2. De las menciones de un grupo en las notas, ¿cuántas le atribuyen el asesinato?
3. ¿La presencia de dos o más familias armadas en el municipio se asocia con quedar sin nota localizada?
4. En la red, ¿algún medio cubre de más o de menos a las víctimas ligadas a una familia, descontada la geografía?

## Cómo se hizo

- **Presencia según Indepaz** (`g01_bajar_indepaz.py` a `g03_extraer_presencia.py`). Cinco informes en PDF, bajados con la
  librería del proyecto (5 peticiones). Del informe de grupos armados de noviembre de 2022 se extrajeron las dieciocho
  tablas por municipio del anexo (continuidad de la presencia y afectación por actividades en 2021 y en el primer
  semestre de 2022): 3 830 filas, todas unidas a DIVIPOLA. Dos errores de diagramación del PDF (filas cruzadas entre
  departamentos) se corrigieron; los totales coinciden con el resumen del mismo informe en 2021 y en 2022 falta un
  municipio por familia, sin identificar. Un lector automático comparó con la imagen seis de las veintiuna páginas del
  anexo y una tabla de otro informe (detalle por página en `tablas/extraccion_paginas.csv`); no es una revisión
  humana.
- **Tres familias comparables**: Clan del Golfo, disidencias de las FARC y ELN. Los demás narcoparamilitares quedan fuera
  de la comparación y de la red (con ellos las fuentes no coinciden: kappa municipal 0,02).
- **La medida.** Afectación reportada por dos o más familias en el municipio en 2022; por brevedad se la llama
  «disputa», un nombre corto declarado que no afirma que los grupos se enfrenten allí. En el primer semestre de 2022, 491
  de los 1 122 municipios tienen alguna de las tres familias y 144 tienen dos o tres.
- **Mención y atribución** (`g05_unidades_atribucion.py`, `g06_lector_modelo.py`, `g07_acuerdo_y_adjudicacion.py`,
  `g07b_tablas_publicas.py`; libro de códigos en `prompts/`). Cada par formado por una nota del núcleo y un grupo
  específico que nombra (600 pares) recibe «atribuye», «contexto» o «descarta». Lo leyeron dos lectores automáticos, uno
  de reglas (lenguaje de atribución o de descarte a menos de 90 caracteres de la mención) y el modelo local del
  instrumento, ciego al primero y con personas y lugares enmascarados; los desacuerdos los resolvió el adjudicador del
  instrumento, con los dos códigos rotulados al azar.
- **Modelos** (`g08_modelos.py`, `g08b_curva_y_periodos.py`). El contraste «disputa frente al resto» y las especificaciones
  se eligieron después de ver los datos: no se corrige por multiplicidad y se muestra una curva de especificaciones.
- **Red** (`g09c_red_nulo_departamento.py`; `g09_red_tres_modos.py` y `g09b_mascara.py` como contraste). Dos capas enlazadas
  por las víctimas del núcleo: medios por víctimas (la red principal) y víctimas por familias, en tres versiones (familia
  presente según Indepaz, nombrada en las notas, atribuida). Nulo por capas: el intercambio de la red principal en la capa
  medio por víctima y un intercambio solo entre víctimas del mismo departamento en la capa víctima por familia; 10 000
  redes por corrida, 33 casillas medio por familia, Benjamini y Hochberg, tres semillas; solo se informa lo estable en
  las tres.
- **Masacres** (`g10_masacres.py`): presencia y PDET en los municipios de las masacres frente a los de los asesinatos de la
  lista.

## Qué salió

**Acuerdo de las tres medidas** (`tablas/g04_acuerdo_departamental.csv`, `g04_acuerdo_municipal_indepaz_ucdp.csv`,
`g04_acuerdo_victimas_nucleo.csv`):

| | Clan del Golfo | Disidencias | ELN |
|---|---|---|---|
| Kappa municipal, Indepaz y UCDP 2022 (mismo periodo) | 0,13 | 0,38 | 0,24 |
| Igual, UCDP 2022 y 2023 | 0,32 | 0,53 | 0,41 |
| Igual, UCDP 2022 a 2025 | 0,47 | 0,60 | 0,54 |
| Spearman departamental con tasas, Indepaz y UCDP | 0,49 | 0,84 | 0,67 |
| Igual, Indepaz y prensa | 0,68 | 0,74 | 0,44 |
| Igual, UCDP y prensa | 0,62 | 0,79 | 0,42 |
| Víctimas con nota, kappa Indepaz y prensa | 0,37 | 0,33 | 0,32 |
| Víctimas con nota, kappa UCDP y prensa | 0,31 | 0,30 | 0,34 |

Por departamento las tres medidas cuentan la misma geografía gruesa: Spearman con tasas, la medida principal, de 0,42 a
0,84; con conteos, como sensibilidad, de 0,46 a 0,93. En el municipio el acuerdo con UCDP en el mismo periodo es bajo y
sube con la longitud de la ventana de UCDP.

**Mención y atribución** (`tablas/g07_acuerdo.json`, `g07_final.json`, `g07_codigo_final_por_grupo.csv`):

- Los dos lectores coinciden en el 74,2 % de los 600 pares; kappa 0,41 (0,30 a 0,51, remuestreo por hechos), que en la
  práctica es el de atribuye frente al resto. El adjudicador resolvió 155 desacuerdos: eligió el código del modelo local
  en 89, el de las reglas en 64 y un tercer código en menos de cinco. Es acuerdo entre lectores automáticos, no validez.
- **La prensa nombra mucho más de lo que atribuye**: 171 de los 600 pares atribuyen el hecho y casi todos los demás
  nombran al grupo como contexto. De las 354 víctimas con nota con cuerpo, 93 tienen algún grupo al que una nota atribuye
  el hecho y 213 alguno nombrado.
- Quién atribuye, según el modelo local (el único lector que lo codificó): la voz del medio en el 47 %, las autoridades en
  el 38 % y la comunidad u organizaciones sociales en el 14 %.
- Por grupo, el resultado depende del lector: con el código final el Estado Mayor Central se atribuye en el 44,7 % de sus
  menciones y el ELN en el 20,7 % (diferencia de 2,0 a 43,7 puntos); con las reglas, 31,9 % y 27,8 % (de −10,1 a 18,0).
  Que el Estado Mayor Central se atribuya más que el ELN es un resultado tentativo.

**¿Se cubre menos donde hay más presencia?** (`tablas/g08_modelos.csv`, `g08b_curva.csv`, `g08b_periodos.csv`):

| Especificación (núcleo, sin nota localizada) | Estimación (IC 95 %) |
|---|---|
| Descriptivo: disputa frente al resto | 19,5 % (14,5 a 24,9) frente a 11,3 % (7,2 a 15,8) |
| Logística sin controles | 1,91 (1,09 a 3,33) |
| Año, rol y PDET | 1,71 (0,96 a 3,04) |
| Año, rol, PDET, capital y región | 2,68 (1,22 a 5,87); remuestreo por hecho 1,23 a 6,64 |
| Lo anterior, tamaño del hecho y figura pública | 2,59 (1,18 a 5,68) |
| Lineal con año, rol, PDET, capital y región | +10,8 puntos (2,5 a 19,1) |
| Lineal con efectos fijos de departamento | +5,6 puntos (−2,4 a 13,7) |
| Logística condicional por departamento | 1,97 (0,81 a 4,80) |
| Con la cota inferior del sin nota (28 casos) | 3,51 (0,92 a 13,38) |
| Intensidad de la presencia continuada (por desviación estándar) | 1,06 (0,71 a 1,59) |
| Municipios de 2021 o 2022, dos o tres familias frente a ninguna | 1,72 (0,45 a 6,58) |
| UCDP, dos o más grupos | 0,75 (0,28 a 1,95) |
| Medios con nota por celda | 0,81 (0,62 a 1,06) |

Partido por periodo con los paneles de la serie de tiempo: con ocho medios, 2,28 (1,17 a 4,42) en 2024 y 2025 y 0,53
(0,19 a 1,52) fuera de esos años (interacción 2,91; 1,13 a 7,52); con cinco medios, 1,33 (0,80 a 2,23) y 0,57 (0,36 a
0,90) (interacción 1,42; 0,80 a 2,52).

La evidencia de que la víctima de un municipio en disputa quede más a menudo sin nota localizada es débil e inestable, no
nula: hay un exceso en el núcleo que depende de los controles (razón de odds de 1,71 a 2,68), se reduce a la mitad con
efectos fijos de departamento, no aparece con otras medidas de presencia y no se sostiene fuera de 2024 y 2025. Tampoco
se observa una asociación protectora robusta. Dos lecturas que estos datos no separan: la medida de 2022 envejece, o en
2022 contiene las propias muertes de ese año.

**Dos capas enlazadas** (`tablas/g09c_medio_familia.csv`, `g09c_encuadre.csv`, `g09c_resumen.json`): la capa víctima por
familia tiene 371 víctimas con alguna familia según Indepaz y 213 con alguna nombrada; la versión atribuida reúne casi
todas las víctimas con algún grupo atribuido, restringidas a las tres familias.

| Versión | Casillas medio por familia estables con q < 0,10 en las tres semillas |
|---|---|
| Indepaz | Infobae, más víctimas ligadas a las disidencias (1,16 veces lo esperado); Cambio, menos al ELN (0,50); El Heraldo, menos a las disidencias (0,81) |
| Atribuida | Colombia Informa, menos víctimas ligadas al ELN (menos de cinco observadas) |

Con un nulo nacional pasan cinco casillas con Indepaz; Blu Radio y Vanguardia con el Clan del Golfo desaparecen con el
nulo por departamento: eran geografía. Las casillas estables no tienen una lectura evidente y no hay un patrón de medios
que cubran de más o de menos lo atribuido a ciertos grupos. El encuadre sí cambia entre medios: con un nulo que permuta
los medios entre las notas de cada víctima, nueve casillas de menciones tienen q < 0,10 y ninguna de atribuciones. Los
medios difieren en cuánto contexto armado ponen en la nota, no en a quién atribuyen el hecho.

**Masacres** (`tablas/g10_masacres.json`, `g10_masacres_presencia.csv`): de las 337 masacres de 2022 a 2025 que se unen por
el nombre a un código municipal, el 40,9 % ocurre en municipios en disputa, frente al 49,3 % de los asesinatos de la lista
de esos años; remuestreando municipios, −8,4 puntos (−17,0 a 0,5), con el cero dentro. En municipios PDET la diferencia sí
se sostiene: 32,9 % frente a 55,1 % (−22,2 puntos; −29,1 a −14,7). La red de masacres
([MASACRES.md](MASACRES.md)) corrige por guion las erratas de municipio y usa todas las masacres de esos años.

## Límites

- La medida de Indepaz es de 2022 y el núcleo de 2024 y 2025; «afectación por actividades» no es control territorial, y
  Indepaz arma sus tablas en parte con prensa.
- UCDP registra violencia letal con actor identificado, no presencia, y también se construye en parte con prensa.
- La atribución la leyeron solo lectores automáticos, con acuerdo moderado; el código final depende de un tercer lector
  automático, y quién atribuye lo leyó uno solo. No se afirma validez.
- No se puede decir que la disputa aumente la proporción sin nota ni que no tenga efecto.
- La categoría sin ninguna familia es pequeña en el núcleo (43 víctimas).
- La proyección medio por familia es de víctimas cubiertas, no de alcance.

## De dónde sale cada cifra

| Cifra | Guion | Tabla |
|---|---|---|
| Filas extraídas, municipios con familias, revisión de páginas | `g03_extraer_presencia.py` | `tablas/extraccion_paginas.csv` |
| Acuerdo de las tres medidas | `g04_presencia_tres_medidas.py` | `tablas/g04_*.csv`, `g04_resumen.json` |
| Pares, kappa, adjudicación, atribución por grupo | `g05_unidades_atribucion.py` a `g07b_tablas_publicas.py` | `tablas/g05_unidades_resumen.csv`, `g07_*.json`, `g07_*.csv` |
| Modelos de la disputa, curva y paneles | `g08_modelos.py`, `g08b_curva_y_periodos.py` | `tablas/g08_*.csv`, `g08b_*.csv`, `g08*_resumen.json` |
| Red de dos capas y encuadre | `g09c_red_nulo_departamento.py` | `tablas/g09c_*.csv`, `g09c_resumen.json` |
| Masacres y presencia | `g10_masacres.py` | `tablas/g10_masacres.json`, `g10_masacres_presencia.csv` |
| Todas, como macros del artículo | `g12_cifras.py` | `cifras_grupos.csv` |
