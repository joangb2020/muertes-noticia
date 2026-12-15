# Glosario

Este documento responde a «¿qué quiere decir esta palabra en este repositorio?». Cada término lleva, cuando existe, la
columna, el guion o el documento donde se define en la práctica. Los términos van en orden alfabético.

**Adjudicación, adjudicador.** Decisión del código de un par en que los dos lectores automáticos (A y B) dieron códigos
distintos. La toma un segundo modelo de lenguaje que ve los dos códigos con rótulos P y Q barajados, sin saber cuál es de
A y cuál de B. Columnas `codigo_adjudicado` y `adj_*` de `pares_v10.csv`. Ver
[INSTRUMENTO_DE_LECTURA.md](INSTRUMENTO_DE_LECTURA.md).

**Alcance (de un medio regional).** Conjunto de departamentos donde la celda de un medio regional cuenta como dato: la
región de su sede más todo departamento que concentre el 10 % o más de sus notas de violencia con lugar. Fuera del
alcance la celda es `NA_estructural`. Columnas `alcance` y `criterio_alcance` de `medios_v10.csv`.

**Archivo de Internet (Wayback Machine).** Servicio público que guarda copias de páginas en distintos momentos. Aquí es el
segundo instrumento para El Heraldo antes del 6 de septiembre de 2024, cuando el medio no publica mapa diario. Se consulta
su índice de capturas (servicio CDX). Ver [CONSULTAS.md](CONSULTAS.md).

**Arista.** Celda víctima por medio con valor 1: el medio tiene al menos una nota localizada sobre la muerte de esa
víctima. Las celdas en 0 no son aristas y las celdas sin observar no son ni aristas ni ausencias.

**Bitácora.** Archivo CSV con una fila por petición de red que hizo la librería de descarga (hora, tarea, servidor,
dirección, respuesta, bytes, si vino de la caché, motivo). No está en el repositorio porque lleva direcciones de notas;
entra su resumen por sitio, `insumos/resumen_peticiones_por_sitio.csv`.

**Búsqueda ampliada.** Segunda forma de proponer candidatas: notas del medio en la ventana con una palabra de muerte o
violencia de un léxico amplio y un ancla de la víctima, ordenadas en cinco prioridades. Ver
[COMO_SE_HIZO_LA_BASE.md](COMO_SE_HIZO_LA_BASE.md), etapa 5.

**Caché.** Copia local comprimida de cada página bajada, un archivo por dirección. Evita pedir una página dos veces. No se
distribuye (derechos de los medios).

**Candidata.** Nota del catálogo de un medio que el instrumento propone como posible nota de una víctima. Una nota puede
ser candidata de varias víctimas. Tabla `pares_v10.csv`.

**Capa.** `nacional` o `regional` (columna `capa` de `medios_v10.csv` y `celdas_v10.csv`).

**Catálogo.** Lista de direcciones fechadas de las notas de un medio, armada desde sus mapas del sitio, sus canales de
sindicación o su interfaz pública de entradas. Ver [CONSULTAS.md](CONSULTAS.md).

**Celda.** Par víctima por medio. Tiene un estado (`codigo_celda`) y un valor (`z_corte`: 1, 0 o vacío). Tabla
`celdas_v10.csv`.

**Cero leído (`0_leido`).** Celda observada cuyas candidatas se leyeron todas y ninguna dio 1.

**Cero por corte (`0_corte`).** Celda observada sin 1 en la que todas las candidatas de primera pasada y extra están
resueltas (código final 1, 0 o M), pero alguna candidata de la búsqueda ampliada de prioridad 1 a 3 sigue sin resolver
(sin leer, con X o en desacuerdo) o no quedó registrada. Es cero solo bajo el corte declarado
(`insumos/05_adjudicacion_y_cierre/cierre_v10/base_comun.py`, función `celdas_completas`). Las prioridades 4 y 5 no
cuentan para ninguna celda.

**Cero sin candidatas (`0_sin_candidatas`).** Celda observada para la que el instrumento no propuso ninguna nota. Es el
cero más débil: depende de que el slug o el titular den una pista.

**Cifra central.** Número de víctimas del núcleo sin nota localizada en ninguno de los once medios: 64 de 418 (15,3 %).
Cota inferior: 28 (6,7 %), las que además tienen sus once celdas observadas. Guion `analisis/a01_base_y_cifra/cifras_ancla.py`.

**Código de par.** Resultado de leer un par: `1` (nota sustantiva de la víctima), `M` (mención), `0` (no trata de ella),
`X` (identidad dudosa). En el código aparece también `F` (fuera de ventana por la fecha de la propia nota), que cuenta
como negativo.

**Corte de lectura.** Dos decisiones declaradas: (1) las candidatas de la búsqueda ampliada solo cuentan para la celda
hasta la prioridad 3; las de prioridad 4 y 5 se leen solo en una muestra que mide cuánto se pierde; (2) una celda puede
ser cero aunque queden ampliadas de prioridad 1 a 3 sin resolver, siempre que las de primera pasada y extra estén
resueltas (eso es el `0_corte`).

**Cota inferior.** Ver cifra central.

**Densidad.** Aristas sobre celdas observadas: 1 075 sobre 4 343 en el núcleo (0,248).

**DIVIPOLA.** Codificación oficial de municipios y departamentos del DANE. Columnas `divipola_mpio` y `divipola_dpto`.

**Grado.** En la red, número de medios con nota de una víctima (grado de la víctima) o número de víctimas con nota en un
medio (grado del medio).

**Hecho.** Conjunto de víctimas de la lista con la misma fecha y el mismo municipio normalizado (`id_hecho`). Es la unidad
de remuestreo y de validación cruzada, porque las notas de un mismo hecho suelen nombrar a todas sus víctimas.

**Huella (SHA-256, SHA-1).** Resumen numérico de un archivo o de una cadena; cambia si cambia un byte. en la base de trabajo,
`id_nota` es el SHA-1 de la dirección canónica; `datos/base/MANIFIESTO.json` guarda el SHA-256 de cada tabla.

**id_nota.** Identificador estable de una nota. En la base de trabajo, SHA-1 (sobre UTF-8) de su dirección canónica (servidor sin «www.» y
ruta, sin esquema; ruta decodificada, sin parámetros, fragmento, sufijo AMP ni barra final). En `datos/base/`, seudónimo con clave de
ese SHA-1 (HMAC-SHA-256 con sal, 16 hexadecimales; ver `DATOS.md`).

**Indepaz.** Instituto de Estudios para el Desarrollo y la Paz, que publica las listas nominales de líderes sociales y
firmantes de paz asesinados de las que sale la lista de víctimas.

**Lector A.** Lector de reglas de texto (`c03_codificador_A.py`). Lee todos los pares leídos.

**Lector B.** Modelo de lenguaje local `qwen3:8b` servido con Ollama (`c04_codificador_B.py`, `b_modelo.py`). Lee solo los
pares que pasan su filtro (ver [INSTRUMENTO_DE_LECTURA.md](INSTRUMENTO_DE_LECTURA.md)).

**Lectura dirigida.** Pasada de lectura sobre las celdas que decidían si una víctima quedaba o no sin nota; dio la
versión intermedia de la base (columnas `*_dirigida`).

**Mapa del sitio (sitemap).** Archivo XML que un medio publica para los buscadores, con las direcciones de sus páginas y
a menudo su fecha. Puede ser diario, mensual o en hojas numeradas, y suele colgar de un índice de mapas.

**Marco (del núcleo).** Los once medios nacionales cuyo archivo se pudo recorrer: El Espectador, Caracol Radio, Infobae
(sección Colombia), Blu Radio, Cambio, El Heraldo, Vanguardia, La Silla Vacía, Las2orillas, Colombia Informa y Verdad
Abierta. Columna `marco == "once medios"`.

**Marco ampliado.** Lectura exploratoria que suma medios fuera de los once (capa regional de la base, catálogos externos
de GDELT y Media Cloud, dominios locales). Da la escalera 64, 63, 47, 43, 40, 38. Ver [CONSULTAS.md](CONSULTAS.md), sección de
catálogos externos.

**Nodo.** En la red bipartita, una víctima (o, en la variante por hecho, un hecho) o un medio.

**Nota localizada.** Nota que el protocolo halló y que la lectura automática codificó 1. Se dice «sin nota localizada
(bajo el protocolo)», nunca «el medio no publicó».

**Nulo de márgenes fijos.** Distribución de redes que conservan el grado de cada víctima, el grado de cada medio en cada
año y las celdas sin observar, generada con intercambios de tipo curveball. Ver `analisis/a02_red/margenes_fijos/02_nulo_margenes_fijos.R`.

**Núcleo.** Víctimas de 2024 y 2025 en los once medios del marco: 418 víctimas, 398 hechos, 4 598 celdas.

**Odds.** Cociente p/(1 − p). Las razones de odds de los modelos logísticos se informan así, en inglés.

**Panel de ocho (`panel8`).** Los once medios del marco menos Caracol Radio, Infobae y El Heraldo (lista `PANEL8` de
`insumos/05_adjudicacion_y_cierre/cierre_v10/f5_base.py`), usados para comparar años de la base completa (2022 a 2026).

**Par.** Una nota candidata y una víctima. Unidad de lectura. Tabla `pares_v10.csv`.

**Prioridad (de la búsqueda ampliada).** 1 un apellido de la víctima; 2 su municipio; 3 un rol núcleo sin lugar; 4 otro
oficio sin lugar; 5 solo el departamento.

**Reglas N, P, R.** Las tres reglas de la primera pasada del instrumento de candidatas: nombre, lugar (municipio) y rol.

**`robots.txt`.** Archivo que un sitio publica en su raíz para decir qué rutas no deben pedir los programas automáticos.
Es una convención de cortesía, no una licencia.

**Sin archivo (`NA_sin_archivo`).** Celda cuya ventana no cubre el catálogo del medio (día sin mapa, mapa caído, día de
volumen anómalo, El Heraldo antes del 6 de septiembre de 2024). No es cero.

**Sin decidir (`NA_pendiente`).** Celda observada sin 1 que conserva candidatas sin resolver aun con el corte: una X, un
desacuerdo sin adjudicar o una candidata sin leer.

**Sin observar.** Sin archivo más sin decidir: 255 celdas del núcleo (209 y 46). Se tratan como faltantes, nunca como
cero.

**Slug.** Último segmento de la dirección de una nota, que en la prensa digital suele repetir el titular.

**Solo titular.** Par leído solo por su titular y descripción porque la nota se declara de pago (columna `fuente_texto`).

**Ventana.** De tres días antes a veintiún días después de la fecha del hecho, `[t − 3, t + 21]`.

**Víctima.** Persona de la lista de Indepaz (una fila por persona tras quitar duplicados), identificada por `id_victima`.

**z_corte.** Variable de la red: 1 con nota, 0 sin nota localizada, vacío si la celda no se observó.
