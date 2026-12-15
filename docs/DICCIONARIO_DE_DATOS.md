# Diccionario de datos

Este documento responde a «¿qué es cada archivo y cada columna de `datos/`, de qué valores puede tomar, de dónde sale y
cuántos faltantes tiene?». Al final explica los estados de celda y cómo se decide cada uno, con el caso de los medios
sin archivo. Los conteos de valores y de vacíos se obtuvieron leyendo los CSV tal como están en `datos/base/` (huellas en
`datos/base/MANIFIESTO.json`; se comprueban con `python comprobar.py`).

Convenciones:

- **Núcleo**: filas con `anio` 2024 o 2025 y `marco == "once medios"` (en `pares_v10.csv`, filas de esos años cuyo
  `medio` es uno de los once).
- **Vacíos**: celdas de texto vacías en el CSV. Se dan para toda la tabla y para el núcleo.
- **Tipo**: entero, real, texto, fecha (AAAA-MM-DD), lógico (`True`/`False`) o 0/1. Los enteros 0/1 pueden venir escritos
  como `0.0` y `1.0` (por ejemplo `z_corte`): léanse como números.
- Columnas que identifican un lugar o una fecha de un hecho (municipio, fecha, coordenadas) se describen solo por su
  formato: no se listan sus valores.
- Los valores de 1 a 4 casos aparecen como «<5».
- «Sale de»: guion que crea la columna. `f5_base.py` y `base_comun.py` están en
  `insumos/05_adjudicacion_y_cierre/cierre_v10/`; `d9_base_v12.py` en `insumos/05_adjudicacion_y_cierre/dirigida_v12/`;
  `a9_base_ampliada.py` en `insumos/06_base/ampliada_v12/`; `04_unificar.py` y `06_exportar.py` en
  `insumos/01_lista_indepaz/indepaz/`; `verdad.py` y `correr.py` en `insumos/03_candidatas/instrumento_v10/`;
  `c07b_pares.py` en `insumos/04_cuerpos_y_lectura/codificacion_v10/`.

**Esquema de trabajo y esquema de entrega.** Este diccionario describe la copia de `datos/base/`, no la base de
trabajo. Al copiarla, `herramientas/reducir_base.py` quitó las columnas que ningún cálculo lee (la lista está en
`datos/base/MANIFIESTO.json` y en `DATOS.md`): `responsable_lista` de víctimas; `fecha`, `departamento`, `municipio`
y `divipola_mpio` de hechos; y dieciocho salidas del lector B en pares. Esas columnas no se describen aquí.

Tres precisiones que conviene tener a mano:

- **Sexo inferido.** `sexo_inferido` no es un dato de la lista: se deduce del primer nombre con una regla
  (`M`, `F` o `ND`, donde `ND` no significa hombre); la lista no trae sexo.
- **Granularidad geográfica.** El lugar de cada víctima llega al municipio (nombre, código DIVIPOLA y coordenadas de la
  cabecera municipal o, si no la hay, de un punto del municipio; no del sitio del hecho); no hay vereda ni dirección.
- **Enlace por hecho.** `id_hecho` agrupa a las víctimas con la misma fecha y el mismo municipio dentro de un año;
  enlaza `victimas_v10.csv` con `hechos_v10.csv`, y por él cualquier tabla de hechos hereda la fecha y el lugar de sus
  víctimas.

## Llaves y cardinalidades

| Tabla | Una fila por | Llave | Filas | Filas del núcleo |
|---|---|---|---|---|
| `victimas_v10.csv` | víctima | `id_victima` | 1 010 (2022 a 2026) | 418 |
| `hechos_v10.csv` | hecho | `id_hecho` | 969 | 398 |
| `medios_v10.csv` | medio | `medio` | 20 | 11 con `marco == "once medios"` |
| `celdas_v10.csv` | víctima por medio | (`id_victima`, `medio`) | 20 200 = 1 010 × 20 | 4 598 = 418 × 11 |
| `pares_v10.csv` | nota candidata por víctima | (`id_nota`, `id_victima`) | 50 553 | 21 477 (6 539 notas distintas) |

`id_victima` une víctimas, celdas y pares; `id_hecho` une víctimas y hechos; `medio` une celdas, pares y medios. Una nota
(`id_nota`) puede aparecer en varias filas de `pares_v10.csv`, una por víctima de la que es candidata.

## `victimas_v10.csv`

Una fila por víctima de la lista de Indepaz tras quitar duplicados (1 010; 418 en 2024 y 2025). Sin nombres.

| Columna | Tipo | Valores | Vacíos (toda; núcleo) | Qué es y de dónde sale |
|---|---|---|---|---|
| `id_victima` | texto | 1 010 distintos, forma `L<año>_<nnn>` (líder) o `F<año>_<nnn>` (firmante) | 0; 0 | Rol, año y orden en la tabla de Indepaz (`04_unificar.py`) |
| `anio` | entero | 2022 a 2026 | 0; 0 | Año de la tabla de Indepaz |
| `rol` | texto | `Líder` (842), `Firmante` (168); núcleo 348 y 70 | 0; 0 | Tabla de Indepaz en que aparece la persona |
| `sector` | texto | comunal, firmante, otros, indigena, campesino_amb, politico, sindical | 0; 0 | Regla de palabras sobre la etiqueta de Indepaz; no comparable entre años |
| `sector_indepaz` | texto | 40 etiquetas | 0; 0 | Etiqueta de sector tal como la publica Indepaz |
| `departamento`, `municipio` | texto | formato texto | 0; 0 | Lugar del hecho, normalizado contra GeoNames (`04_unificar.py`) |
| `region` | texto | Suroccidente, Centro sur y oriente, Antioquia y Chocó, Caribe, Nororiente | 0; 0 | Del departamento |
| `divipola_mpio`, `divipola_dpto` | entero | códigos DANE | 2; 0 | De la normalización del lugar |
| `lat`, `lon` | real | coordenadas de la cabecera municipal | 2; 0 | Cabecera, o lugar poblado del mismo nombre, o punto de la unidad administrativa |
| `fecha` | fecha | formato AAAA-MM-DD | 0; 0 | Fecha de la tabla; si el año escrito no coincide con el de la tabla, el de la tabla |
| `id_hecho` | entero | 969 distintos | 0; 0 | Misma fecha y mismo municipio normalizado dentro de un año: `anio × 1000 + orden de la clave fecha y municipio` (`04_unificar.py`, sección 5). Un hecho nunca cruza años ni municipios |
| `victimas_hecho` | entero | 1 a 8 | 0; 0 | Víctimas de la lista en el mismo hecho |
| `dist_bogota_km`, `dist_capital_km` | real | 0 a 1 218,8 y 0 a 377,8 | 2; 0 | Distancia entre cabeceras |
| `capital_dep` | 0/1 | 0 (871), 1 (139) | 0; 0 | El municipio es capital de departamento |
| `sexo_inferido` | texto | `M` (633), `F` (83), `ND` (294); núcleo 258, 36 y 124 | 0; 0 | Del **primer** nombre: listas cerradas de nombres femeninos y masculinos; si no está, terminación en «a» (más de tres letras, con excepciones) da F y en «o» da M; si no, `ND` (`reglas_v9.py`, función `sexo`). `ND` no es hombre |
| `sexo_lista` | vacía | | 1 010; 418 | La lista de 2020 en adelante no trae sexo |
| `ventana_electoral` | 0/1 | 0 (785), 1 (225) | 0; 0 | La fecha cae en una de tres ventanas fijas: 2017-11-11 a 2018-06-17, 2021-11-13 a 2022-06-19, 2025-11-08 a 2026-06-21 |
| `figura_publica` | 0/1 | 1 en menos de cinco | 0; 0 | Marca de la lista |
| `tambien_lider` | 0/1 | 1 en 16 | 0; 0 | Firmante que también estaba en la tabla de líderes (duplicado retirado) |
| `fuente_lista` | texto | página y tabla de Indepaz (10 valores) | 0; 0 | De qué tabla sale la fila |
| `fecha_consulta` | fecha | 2026-11-27 | 0; 0 | Día de la descarga |
| `en_v9` | 0/1 | 1 exactamente en las 418 del núcleo | 0; 0 | El identificador de la víctima estaba en la versión 9 de la base (`06_exportar.py`, línea 39). No es un resumen de celdas |
| `unos_nac` | entero | 0 a 10 | 0; 0 | Celdas en 1 en los once medios (`f5_base.py`) |
| `na_nac` | entero | 0 a 6 | 0; 0 | Celdas sin observar en los once medios |
| `sin_nota_nac` | 0/1 | 64 unos en el núcleo | 0; 0 | Ninguna celda en 1 en los once medios: la cifra central |
| `unos_panel8` | entero | 0 a 7 | 0; 0 | Unos en el panel de ocho |
| `celdas_reg_en_alcance`, `unos_reg` | entero | 1 a 3 y 0 a 3 | 0; 0 | Celdas regionales dentro de alcance y sus unos |
| `unos_pulzo` | 0/1 | 1 en 24 | 0; 0 | Nota en Pulzo (fuera del marco) |
| `victima_lectura_dirigida` | 0/1 | 1 en 77 | 0; 0 | Entró a la lectura dirigida (`d9_base_v12.py`) |
| `sin_nota_nac_dirigida`, `sin_nota_nac_cerrada` | 0/1 | | 0; 0 | La cifra central en las dos versiones anteriores |

## `hechos_v10.csv`

Una fila por hecho (969; 398 en el núcleo). Columnas: `id_hecho`, `anio`, `victimas_en_lista` y
`victimas_hecho_indepaz` (1 a 8), `lideres` (0 a 8), `firmantes` (0 a 2), `victimas_con_nota_nac` y
`victimas_con_nota_reg` (0 a 8). Se arma agrupando `victimas_v10.csv` por `id_hecho` (`f5_base.py`). La fecha y el
lugar del hecho no están en esta tabla (se retiraron de la copia); quien los necesite los toma de `victimas_v10.csv`
por `id_hecho`, porque todas las víctimas de un hecho comparten fecha y municipio.

## `medios_v10.csv`

Una fila por medio (20).

| Columna | Tipo | Valores | Qué es |
|---|---|---|---|
| `medio` | texto | clave corta: espectador, caracol, infobae, blu, cambio, heraldo, vanguardia, lasilla, las2orillas, colombiainforma, verdadabierta, pulzo y los ocho medios de la capa regional | Llave |
| `capa` | texto | nacional (12), regional (8) | |
| `tipo` | texto | comercial; independiente o alternativo; regional con sede (marco nacional); fuera del marco; regional | Clasificación del medio |
| `marco` | texto | once medios (11), regional (8), fuera del marco (Pulzo) | |
| `panel8` | 0/1 | 1 en ocho nacionales | Los once menos Caracol, Infobae y El Heraldo |
| `obs_2022` a `obs_2026` | real | 0 a 1 | Proporción de celdas del medio y año (ventanas de víctimas) con `obs_estricta` verdadera, sin contar las `NA_estructural` (`f5_base.py`, líneas 126 a 128). No es la fracción de días |
| `nombre` | texto | nombre legible | |
| `alcance`, `criterio_alcance` | texto | departamentos de alcance de cada regional (vacío en los 12 nacionales) | Sede más departamentos con el 10 % o más de sus notas de violencia con lugar; Radio Nacional, todo el país (`insumos/02_mapas_del_sitio/medios_regionales/r04_alcance.py`) |

## `celdas_v10.csv`

Una fila por víctima y medio (20 200; 4 598 en el núcleo). Es la tabla de la red.

| Columna | Tipo | Valores (toda la tabla) | Vacíos (toda; núcleo) | Qué es y de dónde sale |
|---|---|---|---|---|
| `id_victima`, `medio`, `anio`, `capa` | | | 0; 0 | Llave de la celda |
| `marco` | texto | once medios (11 110), regional (8 080), fuera del marco (1 010) | 0; 0 | |
| `panel8` | 0/1 | | 0; 0 | |
| `codigo_celda` | texto | ocho estados (sección siguiente) | 0; 0 | Estado de la celda (`base_comun.py`, función `celdas_completas`; El Heraldo por el archivo de Internet en `a9_base_ampliada.py`) |
| `z_corte` | 0/1 | 1 (2 636), 0 (8 767); núcleo 1 075 y 3 268 | 8 797; 255 | **Variable de la red**: 1 con nota, 0 sin nota localizada, vacío sin observar |
| `z_estricta` | 0/1 | 1 (2 636), 0 (5 155); núcleo 1 075 y 2 193 | 12 409; 1 330 | Variante que solo cuenta como cero el cero leído; los ceros sin candidatas y por corte quedan vacíos |
| `obs_estricta` | lógico | True (17 159), False (3 041) | 0; 0 | La ventana está cubierta por el catálogo del medio (instrumento, más la regla de festivos) |
| `estado_verdad` | texto | leida_con_nota, leida_sin_nota, sin_candidatas, no_observada, candidatas_pendientes, ambigua | 0; 0 | Estado según `verdad.py` (antes del corte) |
| `estado_instrumento` | texto | ausencia en ventana cubierta, ventana no observada, lectura ambigua, nota localizada, positivo R por leer, nota en ventana incompleta | 459; 0 | Estado que dio el instrumento de candidatas antes de leer (`correr.py`) |
| `fuente_codigo` | texto | 14 valores (p. ej. `doble`, `adjudicado`, `wayback`, «instrumento sin candidatas», «corte declarado», «archivo del medio») | 120; 46 | De dónde sale el valor de la celda |
| `alcance` | texto | dentro, fuera | 12 120; 4 598 | Solo capa regional |
| `n_candidatas`, `n_leidas`, `n_pendientes`, `n_x` | entero | | 0; 0 | Candidatas distintas de la celda, leídas, sin leer y con X (`verdad.py`) |
| `n_no_amp`, `n_amp`, `n_amp_leidas`, `n_amp_no_registradas` | entero | | 0; 0 | Candidatas de primera pasada y extra; ampliadas hasta la prioridad 3; de ellas leídas; ampliadas propuestas que el ciclo de lectura no registró |
| `n_desacuerdo`, `n_sin_leer`, `n_pendiente_B` | entero | | 0; 0 | Desacuerdos sin adjudicar, pares sin leer, pares sin lector B |
| `n_adjudicados_cierre`, `n_leidos_dirigida`, `n_adjudicados_dirigida`, `n_leidos_ampliada`, `n_adjudicados_ampliada` | entero | | 0; 0 | Pares leídos y adjudicados en cada tanda de lectura |
| `celda_agregada` | 0/1 | 1 en 459 | 0; 0 | Celdas de El Heraldo de 2022 y 2023 agregadas a la tabla (`f5_base.py`) |
| `cobertura_segundo` | real | 0,62 | 20 090; 4 488 | Cobertura medida del archivo de Internet en las 110 celdas de El Heraldo de 2024 sin hallazgo |
| `lectura_dirigida`, `lectura_otras` | texto | colateral, bloque_B, bloque_D, nucleo_completo, wayback_heraldo, regla_volumen, mapa_recuperado, titular_laopinion | | Qué tanda de lectura tocó la celda (ver `COMO_SE_HIZO_LA_BASE.md`, etapa 9) |
| `tipo_hueco` | texto | migracion (110), regla_volumen (72) | 20 018; 4 416 | Marca de dos reglas de observación: `migracion` = El Heraldo sin archivo diario (110 celdas, sin observar); `regla_volumen` = celdas que la regla de festivos **volvió observadas** (72, con `obs_estricta` verdadero) |
| `codigo_celda_dirigida`, `z_corte_dirigida`, `codigo_celda_cerrada`, `z_corte_cerrada` | | | | La misma celda en las dos versiones anteriores de la base |

Comprobación: `z_corte` vacío en el núcleo = 255 = 209 `NA_sin_archivo` + 46 `NA_pendiente`; `z_estricta` vacío en el
núcleo = 1 330 = 255 + 975 `0_sin_candidatas` + 100 `0_corte`. De las 1 075 celdas en 1 del núcleo, 86 tienen
`obs_estricta` falso: una nota hallada en una ventana que el catálogo no cubre completa (33 de ellas por el archivo de
Internet en El Heraldo).

## `pares_v10.csv`

Una fila por nota candidata y víctima (50 553; 21 477 en el núcleo). Sin direcciones, titulares ni texto.

| Columna | Tipo | Valores (toda la tabla) | Vacíos (toda; núcleo) | Qué es |
|---|---|---|---|---|
| `id_nota` | texto | 14 577 notas distintas | 0; 0 | Seudónimo: HMAC-SHA-256 con sal del SHA-1 de la dirección canónica, 16 hexadecimales (ver `DATOS.md`) |
| `id_victima`, `medio`, `anio`, `capa` | | | 0; 0 | Par |
| `tipo` | texto | instrumento (8 520), extra (2 768), ampliada (36 373), wayback (2 892) | 0; 0 | Cómo se volvió candidata |
| `regla` | texto | N, P, R | 41 930; 17 347 | Regla de primera pasada (solo tipo instrumento) |
| `cierta` | 0/1 | | 36 373; 13 447 | Coincidencia cierta (1) o ambigua (0) |
| `prioridad` | entero | 1 a 15 | 0; 0 | Orden de lectura dentro de la celda |
| `prioridad_ampliada` | entero | 1 a 5 | 11 532; 5 382 | Prioridad de la búsqueda ampliada |
| `leida` | 0/1 | 1 (46 452), 0 (4 101); núcleo 17 539 leídos | 0; 0 | Se bajó y se leyó |
| `fuente_texto` | texto | html_v10, solo_titular, wayback_html | 4 094; 3 931 | Qué se leyó: cuerpo, solo titular (nota de pago) o copia del archivo de Internet |
| `fecha_publicacion`, `fuente_fecha` | fecha, texto | ld_publicado, og_publicado, fecha_original | 4 610; 3 971 | Fecha de la página y su fuente (JSON-LD, meta, `htmldate`) |
| `dias_desde_hecho` | entero | | 4 610; 3 971 | Fecha de publicación menos fecha del hecho |
| `fuera_ventana` | 0/1 | | 5 132; 4 245 | La fecha de la página cae fuera de `[t − 3, t + 21]` (solo si viene de JSON-LD o meta). Un par puede tener `codigo_final = 1` y `fuera_ventana = 1` (uno en el núcleo): el par conserva su 1 y la celda lo trata como F |
| `confirmacion`, `nombre_en_cuerpo` | texto, 0/1 | no, nombre, identifica_sin_nombre | 5 744; 3 938 | Si el nombre de la víctima está en el cuerpo (decide si el par pasa al lector B en la búsqueda ampliada) |
| `codigo_A` | texto | 0, 1, M, X | 4 101; 3 938 | Código del lector de reglas |
| `codigo_B` | texto | 0, 1, M, X | 39 901; 17 191 | Código del lector B tras la regla «ningún 1 sin nombre» |
| `B_codigo_crudo` | | | | Código crudo de B, antes de la regla «ningún 1 sin nombre» |
| `B_nombra` | | | | Campo de identidad de B: si la nota nombra a la víctima |
| `B_rol_nombrado` | | | | Campo de encuadre de B: el rol con que la nombra; **sin validar** |
| `codigo_adjudicado`, `adj_gana`, `adj_par`, `adj_cierre` | | adj_gana: A, B, otro | | Decisión del adjudicador, qué lector ganó, identificador del par en el lote y si fue en el cierre |
| `fuente_codigo` | texto | cuerpo, doble, adjudicado, wayback, pendiente_adjudicacion, pendiente_wayback, pendiente_B, sin_texto_visible | 1 891; 1 728 | De dónde sale el código final |
| `codigo_final` | texto | 0, 1, M, X | 5 053; 4 313 | Código final del par |
| `lectura_dirigida`, `adj_dirigida`, `lectura_ampliada`, `adj_ampliada` | | | | Tanda de lectura del par |

Lectura de `fuente_codigo`: `doble` = A y B leyeron y coinciden; `adjudicado` = A y B difieren y decidió el adjudicador;
`cuerpo` = el par lo decidió la confirmación por el cuerpo del instrumento, sin lector B (búsqueda ampliada sin el nombre en el cuerpo); `wayback` = par del archivo
de Internet; `pendiente_*` = sin código final. En el núcleo, de los 1 373 pares con código final 1: 1 277 `doble`, 56
`adjudicado` y 40 `wayback`; ninguno sale del lector A solo.

## Tablas de resumen

- `cifras_anio.csv` (20 filas: año por marco): número de víctimas, celdas por estado, ceros totales, sin observar
  totales y víctimas sin ningún 1 por año y marco (once medios, panel de ocho, regional, fuera del marco).
- `cifras_medio_anio.csv` (100 filas: medio por año): celdas por estado.
- `comparacion_cerrada.csv`, `comparacion_dirigida.csv`: celdas que cambian entre la versión cerrada o la dirigida y la
  ampliada, con la tanda que explica el cambio.
- `comparacion_provisional_2024_2025.csv` y `comparacion_provisional_resumen.json`: cambios entre la versión provisional
  y la cerrada.
- `comparacion_resumen.json`: conteos de la ampliación (regla de festivos, El Heraldo por el archivo de Internet, celdas
  que cambian, controles) y, en la clave `nucleo`, la cifra central y sus cotas en las tres versiones (cerrada 77 y 25,
  dirigida 65 y 26, ampliada 64 y 28; con los ceros por corte como no observados, 24).
- `MANIFIESTO.json`: bytes, filas y SHA-256 de cada archivo, la fecha de la base, las reglas aplicadas, el modo de lectura y, en una nota, la huella del archivo de origen de
  `comparacion_resumen.json` (en la copia se renombraron cuatro claves de texto para decir «ampliación»; los valores no cambian).

## `datos/territorio/covariables_municipio.csv`

344 municipios (los de las víctimas de toda la base). `divipola_mpio`; `pdet` (0/1: municipio del Programa de
Desarrollo con Enfoque Territorial, 127 de 344); `ruralidad` (cuatro categorías por tamaño de la cabecera y población
fuera de ella); `ipm` (pobreza multidimensional censal 2018, 4,9 a 92,2). Sale de listas públicas del DANE y de la ART
unidas por código; el guion que la arma no está en este repositorio.

## Los estados de celda y cómo se decide cada uno

La función es `celdas_completas` de `base_comun.py`, que llama a `verdad_celdas` de `verdad.py`. En orden de precedencia
(se aplica la primera condición que se cumple):

| Orden | `codigo_celda` | Condición exacta en el código | `z_corte` | Núcleo |
|---|---|---|---|---|
| 1 | `1` | Alguna candidata de la celda tiene código final 1 dentro de la ventana (un 1 fuera de ventana pasa a F, negativo; un 1 de búsqueda ampliada sin el nombre en el cuerpo pasa a X). **Vale aunque la ventana no esté observada** | 1 | 1 075 |
| 2 | `NA_fuera_marco` | Pulzo sin 1 | vacío | (fuera del núcleo) |
| 3 | `NA_estructural` | Medio regional y víctima fuera de su alcance, sin 1 | vacío | (fuera del núcleo) |
| 4 | `NA_sin_archivo` | `obs_estricta` falso: la ventana no la cubre el catálogo | vacío | 209 |
| 5 | `NA_pendiente` | Alguna candidata de primera pasada o extra sin resolver (sin leer, con X o en desacuerdo sin adjudicar) | vacío | 46 |
| 6 | `0_leido` | Todas las candidatas (primera pasada, extra y ampliadas hasta la prioridad 3) leídas con código 0, M o F, y ninguna ampliada propuesta sin registrar | 0 | 2 193 |
| 7 | `0_sin_candidatas` | La celda no tiene ninguna candidata y ninguna ampliada sin registrar | 0 | 975 |
| 8 | `0_corte` | El resto: primera pasada y extra resueltas sin 1, pero alguna ampliada de prioridad 1 a 3 sin resolver o sin registrar | 0 | 100 |

Las candidatas de prioridad 4 y 5 de la búsqueda ampliada no cuentan para ninguna celda.

**Por qué el cero sin candidatas es cero.** `verdad.py`, por sí sola, deja vacía la celda sin candidatas («falla de la
búsqueda, no un 0»). La base la cuenta como cero en `z_corte` por decisión declarada en la cabecera de `base_comun.py`
(«el corte lo cuenta 0»), y la conserva vacía en `z_estricta`. Quien quiera la lectura estricta usa `z_estricta`.

**Los medios sin archivo.** Una ventana queda sin observar (`obs_estricta` falso) si toca un día sin catálogo del medio:
día sin mapa del sitio, mapa caído tras los reintentos, o día de volumen anómalo (menos del 20 % de la mediana del mismo
día de la semana en nueve semanas centradas, salvo en los medios con listado completo; los festivos con mapa bien bajado
cuentan como observados en La Silla Vacía, Vanguardia y Blu Radio). El Heraldo no publica mapa diario antes del 6 de
septiembre de 2024: esas celdas solo pueden ser 1 (nota hallada en el archivo de Internet) o `NA_sin_archivo` con
`tipo_hueco = "migracion"` y `cobertura_segundo = 0,62`. En el núcleo, El Heraldo tiene 151 de las 209 celdas sin
archivo.
