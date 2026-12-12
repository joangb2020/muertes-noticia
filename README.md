# ¿Qué muertes son noticia? Red bipartita de víctimas por medios de prensa

Repositorio de trabajo de un estudio sobre la cobertura en prensa digital colombiana de los asesinatos de líderes
sociales y firmantes de paz registrados por Indepaz. Cada víctima se une a cada medio que publicó al menos una nota
sobre su muerte; la red bipartita víctima por medio, con las celdas que el archivo del medio no cubre marcadas como
sin observar, es el objeto del análisis. El núcleo son 2024 y 2025 con once medios nacionales: 418 víctimas, 398
hechos, 4 598 celdas; 64 víctimas (15,3 %) sin nota localizada, 28 (6,7 % de las 418) si solo se cuentan
las que, además, tienen sus once celdas observadas (cota inferior; hay 217 víctimas con las once observadas). La cifra
cambia con los medios y con la estrategia de búsqueda, que no son lo mismo: sumar los ocho medios de la capa regional de
la base, leídos con su propio protocolo, la baja a 53 (13 víctimas menos si las dos capas se buscan con el mismo
protocolo), y las búsquedas en catálogos externos de prensa y en medios locales, a 38 (9,1 %), un escenario acumulado
de fuentes y búsqueda sin cota inferior propia y con otro estimando. En la red, frente a un nulo que conserva los grados
de víctimas y medios y las celdas sin observar (cadena de lazos, 20 000 redes, familia de 25 contrastes con Holm como
corrección de referencia), los grados reproducen el anidamiento, la modularidad y la asortatividad, pero no la
co-cobertura de las víctimas de un mismo hecho ni la de los dos diarios regionales del marco con su región: 44 de sus
156 aristas (28,2 %) van a víctimas de su región frente a 13,4 % en el nulo (máscara simétrica de El Heraldo). Esas dos,
con la homofilia por región, pasan la corrección por comparaciones múltiples; la homofilia por región sin los dos
diarios regionales y la co-cobertura entre pares de medios quedan al borde.

El repositorio tiene tres partes separadas:

- `insumos/`: el código que construye los insumos, en el orden en que corre (lista de Indepaz, mapas del sitio,
  candidatas, cuerpos y lectura, adjudicación y cierre, base), con un `LEEME.md` por etapa.
- `datos/`: la base ampliada completa (`datos/base/`, con `MANIFIESTO.json` de huellas SHA-256) y las covariables
  de municipio (`datos/territorio/`).
- `analisis/`: el código de los cálculos, que lee solo `datos/` y escribe en `resultados/`; en
  `analisis/ronda_2026-12-11/`, los guiones, tablas de agregados y figuras de los estudios complementarios y de las
  verificaciones de diciembre de 2026 (con un `LEEME.md` por estudio; la mayoría requiere la base de trabajo y no se
  repite desde aquí).
- `articulo/` y `video/`: el texto del estudio y el video, con sus fuentes.

`METODO.md` describe el procedimiento y el instrumento de lectura; `DATOS.md`, qué datos van y cuáles no;
`docs/INSUMOS_Y_PROCEDIMIENTO.md`, el detalle de fuentes, permisos y conteos.

## Documentación detallada

Para responder cualquier «¿y esto cómo se hizo?» sin haber visto el proceso, empezar por
[`docs/INDICE.md`](docs/INDICE.md), que dice qué leer según la pregunta:

| Documento | Responde |
|---|---|
| [`docs/PREGUNTAS_Y_RESPUESTAS.md`](docs/PREGUNTAS_Y_RESPUESTAS.md) | Más de cien preguntas con respuesta corta, cifra y enlace a la comprobación |
| [`docs/COMO_SE_HIZO_LA_BASE.md`](docs/COMO_SE_HIZO_LA_BASE.md) | El recorrido etapa por etapa de la lista a la matriz, con diagrama de conteos |
| [`docs/CONSULTAS.md`](docs/CONSULTAS.md) | Cada consulta de red tal como se lanzó: catálogos por medio, reglas de candidatura, catálogos externos, cortesía de red |
| [`docs/INSTRUMENTO_DE_LECTURA.md`](docs/INSTRUMENTO_DE_LECTURA.md) | Los lectores automáticos, sus instrucciones, los códigos, la adjudicación y el kappa |
| [`docs/DICCIONARIO_DE_DATOS.md`](docs/DICCIONARIO_DE_DATOS.md) | Cada archivo y columna de `datos/`, y los estados de celda |
| [`docs/DECISIONES.md`](docs/DECISIONES.md) | Cada decisión de diseño con sus alternativas y su sensibilidad |
| [`docs/LIMITES_Y_VALIDEZ.md`](docs/LIMITES_Y_VALIDEZ.md) | Lo que la base no puede decir y la validación que hubo |
| [`docs/GLOSARIO.md`](docs/GLOSARIO.md) | Los términos del estudio |
| [`docs/ronda_2026-12-11/`](docs/ronda_2026-12-11/) | Estudios complementarios de diciembre de 2026: masacres, grupos armados, revisión de los ceros, serie de tiempo, reanálisis de la red, marco ampliado, diseño de la lectura humana y bibliografía; y las verificaciones posteriores a dos revisiones externas: el nulo de la red ([`NULO_DE_LA_RED.md`](docs/ronda_2026-12-11/NULO_DE_LA_RED.md)) y el contraste de medios y búsqueda con la estabilidad de las conclusiones ([`CONTRASTE_DE_MARCO.md`](docs/ronda_2026-12-11/CONTRASTE_DE_MARCO.md)) |

## Cómo correrlo

Requisitos: Python 3.14 y R 4.6 con los paquetes de `entorno/` (`requirements.txt` y `paquetes_R.txt`). La etapa de
cálculos no usa red.

```
python comprobar.py                      # huellas de datos/base y de las tablas complementarias, y cifras ancla
                                         # (núcleo, masacres y grupos armados); falla si algo no coincide
python comprobar.py --actualizar-tablas  # reescribe analisis/ronda_2026-12-11/MANIFIESTO_TABLAS.json
python correr_calculos.py                # todas las etapas de cálculo, en orden
python correr_calculos.py ancla red      # solo esas etapas
python correr_calculos.py --listar       # etapas y guiones
python auditar.py --nombres <lista>      # revisión del contenido antes de compartir (la lista no está aquí)
```

**Antes de repetir.** (1) Trabaje en una copia: `correr_calculos.py` sobrescribe `resultados/`, que es la única
referencia distribuida de las cifras que no son ancla. (2) Para una réplica real borre antes las cachés: varios guiones
leen el ajuste guardado si existe y no reestiman (`resultados/cache/`, `resultados/modelos/cache/`,
`resultados/bloques/cache/`, `resultados/sensibilidad/*.rds`; en particular `02_sbm.R`, `04_ergm.R`, `05_bayes.R`,
`05b_bayes_hecho.R` y `funciones.R` con `datos.rds`). Las etapas dependen unas de otras: `modelos` lee el nulo que
guarda `red`, y `bloques` y `sensibilidad` leen los ajustes de `modelos`; córralas en el orden `ancla red modelos
sensibilidad bloques`. El mando no tiene opción para limpiar cachés, y la corrida de `resultados/COMPROBACION.md` partió
de cachés previas en algunas etapas. Una réplica independiente desde cachés vacías dio salidas
idénticas en las etapas `ancla` y `red` y en nueve tareas rápidas de modelos, sensibilidad y bloques; las tareas
largas (M0 a M4, ERGM, bayesianos) solo se comprobaron en la corrida de `resultados/COMPROBACION.md`. (3) Además de
los paquetes de `entorno/paquetes_R.txt`, la etapa de bloques usa `mclust` y `blockmodels`. (4) Los fragmentos de
código de `docs/` se corren desde la raíz del repositorio. (5) `datos/territorio/covariables_municipio.csv` no está en
el manifiesto ni la verifica `comprobar.py`.

`correr_calculos.py` corre a lo sumo seis procesos a la vez, escribe la salida de cada guion en
`resultados/<etapa>_<guion>.txt` y el tiempo en `resultados/tiempos.csv`. Si `Rscript` no está en la ruta por
defecto, se indica con la variable `MN_RSCRIPT`. La tabla `resultados/COMPROBACION.md` compara cada cifra con su valor
de referencia.

## Estado de cada etapa

| Etapa | Carpeta | Estado |
|---|---|---|
| Lista de Indepaz | `insumos/01_lista_indepaz/` | requiere red y da resultados distintos porque los sitios cambian |
| Mapas del sitio | `insumos/02_mapas_del_sitio/` | requiere red y da resultados distintos porque los sitios cambian |
| Candidatas | `insumos/03_candidatas/` | requiere la caché local de páginas, que no se distribuye |
| Cuerpos y lectura | `insumos/04_cuerpos_y_lectura/` | requiere la caché local de páginas, que no se distribuye; el lector B requiere Ollama con `qwen3:8b` |
| Adjudicación y cierre | `insumos/05_adjudicacion_y_cierre/` | requiere la caché local de páginas; la adjudicación no tiene guion (ver `METODO.md`) |
| Base | `insumos/06_base/` | requiere la caché local de páginas; su salida está en `datos/base/` con huellas |
| Cifras ancla | `analisis/cifras_ancla.py`, `comprobar.py` | se repite desde este repositorio |
| Red y nulo de márgenes fijos | `analisis/red/` | se repite desde este repositorio |
| Familia de modelos y bondad de ajuste | `analisis/modelos/` | se repite desde este repositorio |
| Sensibilidad | `analisis/sensibilidad/` | se repite desde este repositorio |
| Bloques estocásticos: estabilidad, bloques condicionados a los grados, razón de Pearson | `analisis/bloques/` | se repite desde este repositorio (las réplicas condicionadas a los grados, de unos 90 s cada una, se corren a mano) |
| Texto de las notas | `analisis/texto/` | requiere el corpus local, que no se distribuye |
| Masacres, grupos armados y verificaciones | `analisis/ronda_2026-12-11/masacres/`, `grupos_armados/`, `verificaciones/` | requieren la base de trabajo y la caché local; `comprobar.py` verifica las huellas de sus tablas agregadas (`MANIFIESTO_TABLAS.json`) y sus cifras ancla |

La red por año y los efectos por medio no están en este repositorio.

## Estructura

```
README.md, METODO.md, DATOS.md, LICENSE
comprobar.py            huellas de datos/base y de las tablas complementarias, y cifras ancla
correr_calculos.py      mando único de la etapa de cálculos
auditar.py              revisión de contenido (nombres, direcciones de notas, correos, claves, palabras)
entorno/                versiones de Python, R y paquetes
herramientas/           prensa_web.py (librería de descarga con sus reglas), manifiesto de la base,
                        resumen de bitácoras
insumos/                01 a 06, el código que construye la base, y robots.txt guardados
datos/base/             base ampliada v12 con MANIFIESTO.json
datos/territorio/       covariables de municipio
analisis/               rutas.py y rutas.R, cifras_ancla.py, red/, modelos/, sensibilidad/, bloques/, texto/,
                        ronda_2026-12-11/ (estudios complementarios)
articulo/, video/       texto del estudio y video, con sus fuentes
resultados/             lo que escriben los cálculos y COMPROBACION.md
docs/                   procedimiento de insumos, libro de códigos y documentación detallada (empezar por INDICE.md)
```

## Licencia

Código: MIT (`LICENSE`). Datos: uso reservado, ver `DATOS.md`.
