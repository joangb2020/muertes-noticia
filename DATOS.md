# Datos

## Qué hay en este repositorio

| Carpeta | Contenido | Origen |
|---|---|---|
| `datos/base/` | La base ampliada v12 completa (2022 a 2026), con su `MANIFIESTO.json` de bytes, filas y huellas SHA-256 | Construida el 2026-12-03 por `insumos/06_base/ampliada_v12/a9_base_ampliada.py` |
| `datos/territorio/covariables_municipio.csv` | Por código DIVIPOLA de municipio: PDET (0 o 1), categoría de ruralidad y pobreza multidimensional censal | Listas públicas del DANE (DIVIPOLA, proyecciones por área, pobreza municipal 2018) y de la ART (municipios PDET), unidas por código |
| `insumos/02_mapas_del_sitio/robots/` | Los `robots.txt` de cada sitio tal como se guardaron al consultarlo | Los sitios |
| `insumos/resumen_peticiones_por_sitio.csv` | Por sitio: peticiones a la red, rechazos por veto o `robots.txt` (columna `desde_cache`: la caché no deja fila en la bitácora), tareas y respuestas HTTP | Calculado con `herramientas/resumen_bitacoras.py` sobre las bitácoras de la librería de descarga |
| `insumos/04_cuerpos_y_lectura/codificacion_v10/prompts/` | Instrucciones, esquemas de salida y configuración de los lectores automáticos | Versionadas durante la calibración |
| `docs/libro_de_codigos_v10.md` | Libro de códigos de la lectura de notas | |

La base ya viene sin nombres, sin direcciones de notas y sin texto: las notas se identifican por un identificador
interno (`id_nota`, huella de su dirección) y las víctimas por un identificador interno (`id_victima`).

Un archivo de la base cambió al copiarlo: en `comparacion_resumen.json` se renombraron cuatro claves de texto; los
valores son los mismos. El manifiesto guarda la huella del archivo de origen. Por eso la copia de
`insumos/06_base/ampliada_v12/a9_base_ampliada.py`, si se corriera, escribiría tres de esas cuatro claves con el nombre
original. `datos/base/MANIFIESTO.json` se escribió para este repositorio (con `herramientas/manifiesto_base.py`) y no
tiene la misma estructura que el manifiesto que escribe `a9_base_ampliada.py`.

## Qué no está y por qué

| No está | Por qué |
|---|---|
| Nombres de las víctimas, la lista de Indepaz con nombres (`victimas_todas_filas.csv`) y las páginas y PDF crudos de Indepaz | Son datos personales de terceros. Entra el guion que los baja y los procesa (`insumos/01_lista_indepaz/`) |
| Texto de las notas, cachés de HTML y cuerpos extraídos | Derechos de los medios. Entra el código que los baja y los limpia |
| Direcciones y titulares de las notas, incluidos los mapas del sitio guardados (la dirección de una nota lleva su titular) | Permitirían reconstruir el corpus nota por nota |
| Bitácoras de peticiones | Llevan la dirección de cada página pedida. Entra el resumen por sitio |
| Salidas crudas de los lectores automáticos y lotes de adjudicación | Llevan citas de las notas y nombres |
| Archivos de trabajo marcados como locales | Llevan nombres, coordenadas u otros datos que no salen de la máquina |
| Fotos, claves, credenciales y correos | No aplica |

Por eso las etapas de insumos no se pueden repetir desde aquí: requieren la red (y los sitios cambian) o la caché
local de páginas. La etapa de cálculos sí se repite completa desde `datos/`.

## Licencia de los datos

El código está bajo licencia MIT (`LICENSE`). Los datos de `datos/` **no** están bajo esa licencia: son
identificadores y atributos derivados de la lista pública de Indepaz y de la lectura de notas de prensa, y su uso
queda reservado a la auditoría y la reproducción de este trabajo. No se redistribuyen.

## Diccionario corto de las cinco tablas

Llaves: `id_victima` (víctima), `id_hecho` (hecho; varias víctimas pueden compartirlo), `medio`, `anio`, `id_nota`.

### `victimas_v10.csv` (una fila por víctima, 1 010)

| Columna | Qué es |
|---|---|
| `id_victima`, `anio`, `id_hecho`, `victimas_hecho` | Identificador, año del hecho, hecho y número de víctimas del hecho |
| `rol`, `sector`, `sector_indepaz` | Líder social o firmante de paz; sector según la lista |
| `departamento`, `municipio`, `region`, `divipola_mpio`, `divipola_dpto`, `lat`, `lon` | Lugar del hecho (coordenadas de la cabecera municipal de GeoNames, no del centroide) |
| `fecha`, `ventana_electoral` | Fecha del hecho y si cae en ventana electoral |
| `dist_bogota_km`, `dist_capital_km`, `capital_dep` | Distancias y si el municipio es capital |
| `sexo_inferido`, `sexo_lista` | Sexo inferido del nombre de pila (M, F o ND) y el que trae la lista; `sexo_lista` está vacía en toda la base (las listas de 2022 a 2026 no lo traen) |
| `figura_publica`, `tambien_lider`, `responsable_lista`, `fuente_lista`, `fecha_consulta` | Atributos de la lista; `responsable_lista` está vacía en toda la base |
| `unos_nac`, `na_nac`, `sin_nota_nac`, `unos_panel8`, `celdas_reg_en_alcance`, `unos_reg`, `unos_pulzo` | Resúmenes de sus celdas |
| `sin_nota_nac_dirigida`, `sin_nota_nac_cerrada`, `victima_lectura_dirigida` | La cifra central de la víctima en las dos versiones anteriores de la base y si entró a la lectura dirigida |
| `en_v9` | El identificador de la víctima estaba en la versión 9 de la base (1 en las 418 del núcleo) |

### `celdas_v10.csv` (una fila por víctima y medio, 20 200)

| Columna | Qué es |
|---|---|
| `id_victima`, `medio`, `anio`, `capa`, `marco`, `panel8` | Celda; `marco == "once medios"` es el núcleo nacional |
| `codigo_celda` | Estado: `1`, `0_leido`, `0_sin_candidatas`, `0_corte`, `NA_sin_archivo`, `NA_estructural`, `NA_pendiente`, `NA_fuera_marco` |
| `z_corte` | 1 con nota, 0 sin nota hallada, vacío si la celda no se observó. Es la variable de la red |
| `z_estricta` | Variante que solo cuenta como cero el cero leído: vacía también en los ceros sin candidatas y por corte |
| `obs_estricta` | La ventana de la víctima está cubierta por el catálogo del medio (marca del instrumento, más la regla de festivos) |
| `n_candidatas`, `n_leidas`, `n_x`, `n_amp*`, `n_desacuerdo`, `n_adjudicados_*` | Conteos de notas candidatas, leídas y adjudicadas |
| `lectura_dirigida`, `lectura_otras`, `tipo_hueco`, `cobertura_segundo` | Procedencia de la celda en cada ampliación |
| `codigo_celda_dirigida`, `z_corte_dirigida`, `codigo_celda_cerrada`, `z_corte_cerrada` | La celda en las versiones anteriores |

### `pares_v10.csv` (una fila por nota candidata y víctima, 50 553)

| Columna | Qué es |
|---|---|
| `id_nota`, `id_victima`, `medio`, `anio`, `capa` | Par |
| `regla`, `prioridad`, `prioridad_ampliada`, `cierta` | Regla del emparejamiento que la volvió candidata |
| `leida`, `fuente_texto`, `fecha_publicacion`, `fuente_fecha`, `dias_desde_hecho`, `fuera_ventana` | Lectura y fecha |
| `codigo_A` | Código del lector de reglas |
| `codigo_B`, `B_*` | Código y campos del modelo de lenguaje local (rol nombrado, responsable, voces, estigma, agencia, formato, versión de instrucción, huella, modelo) |
| `codigo_adjudicado`, `adj_*` | Decisión del adjudicador en los desacuerdos |
| `codigo_final`, `fuente_codigo` | Código final del par y de dónde sale |

### `hechos_v10.csv` (una fila por hecho, 969)

`id_hecho`, `anio`, `fecha`, `departamento`, `municipio`, `divipola_mpio`, víctimas en la lista y en Indepaz, líderes,
firmantes y víctimas con nota nacional y regional.

### `medios_v10.csv` (una fila por medio, 20)

`medio`, `capa` (nacional o regional), `tipo`, `marco`, `panel8`, proporción de celdas del medio con la ventana
observada por año (`obs_2022` a `obs_2026`; sin contar las celdas fuera del alcance de un regional; no es fracción de
días), `nombre`, `alcance` y `criterio_alcance`.

El diccionario completo, columna por columna, con tipos, valores y faltantes, está en
[`docs/DICCIONARIO_DE_DATOS.md`](docs/DICCIONARIO_DE_DATOS.md).

Las tablas `cifras_anio.csv` y `cifras_medio_anio.csv` resumen los estados de celda por año y por medio, y los archivos
`comparacion_*` comparan la base con sus dos versiones anteriores.
