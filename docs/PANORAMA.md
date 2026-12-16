# ¿Qué muertes son noticia? Red bipartita de víctimas por medios de prensa

Repositorio de trabajo de un estudio sobre la cobertura en prensa digital colombiana de los asesinatos de líderes
sociales y firmantes de paz registrados por Indepaz. Cada víctima se une a cada medio que publicó al menos una nota
sobre su muerte; la red bipartita víctima por medio, con las celdas que el archivo del medio no cubre marcadas como
sin observar, es el objeto del análisis. El núcleo son 2024 y 2025 con once medios nacionales: 418 víctimas, 398
hechos, 4 598 celdas. Las cifras centrales van siempre en este orden:

1. **64 víctimas (15,3 %) sin nota localizada bajo el protocolo**: la cifra del protocolo. Resolver las 255 celdas sin
   observar deja entre 28 (6,7 %; las que tienen sus once celdas observadas) y 64, y los escenarios de error de lectura,
   entre 53 y 68.
2. **53 (12,7 %), con cota 17**, al sumar los ocho medios de la capa regional de la base, cada capa con su protocolo: la
   ampliación limpia del marco. Con el mismo protocolo en las dos capas, sumar medios quita 13 víctimas; buscar mejor en
   los once medios quita 21.
3. **38 (9,1 %)**, con catálogos externos de prensa, medios locales y el archivo de Internet: un escenario acumulado de
   fuentes y búsqueda, sin cota inferior propia y con otro estimando.

En la red, frente a un nulo que conserva los grados
de víctimas y medios y las celdas sin observar (cadena de ciclos, 20 000 redes, familia de 25 contrastes con Holm como
corrección de referencia), los grados reproducen el anidamiento, la modularidad y la asortatividad, pero no la
co-cobertura de las víctimas de un mismo hecho ni la de los dos diarios regionales del marco con su región: 44 de sus
156 aristas (28,2 %) van a víctimas de su región frente a 13,4 % en el nulo (máscara simétrica de El Heraldo). Esas dos,
con la homofilia por región, pasan la corrección por comparaciones múltiples; la homofilia por región sin los dos
diarios regionales y la co-cobertura entre pares de medios quedan al borde.

De 2022 a 2026, en un panel estable de cinco medios, cerca de la mitad de las víctimas no tiene nota localizada cada año
(de 44,6 % a 54,2 %), sin tendencia, y el hecho, la región y la cercanía siguen por encima del nulo al unir los años; la
brecha PDET, en cambio, es del núcleo. Los medios con sede regional o local cubren a la mitad o más de las víctimas de su
zona todos los años. En la red de masacres, 14 de las 154 de 2024 y 2025 quedan sin nota localizada, solo el tamaño las
separa, y una masacre tiene más odds de nota que el asesinato de un líder o un firmante en los medios comerciales y
regionales (2,69 en el núcleo), no en los alternativos; una parte de esa diferencia es del instrumento.

**El documento vigente es el artículo corto, en [`articulo/corto/`](../articulo/corto/)**, con su respaldo en
[`articulo/extendido/`](../articulo/extendido/). El documento de entrega anterior,
[`articulo/anteriores/informe_15/informe_15.pdf`](../articulo/anteriores/informe_15/informe_15.pdf) (66 páginas, con su
fuente en `articulo/anteriores/informe_15/fuente/`), y los PDF largos de `articulo/anteriores/` se conservan como
material complementario. Qué quedó en cada uno de ellos y por qué:
[`docs/estudios/2026-12-12/DECISIONES_DE_ENTREGA.md`](estudios/2026-12-12/DECISIONES_DE_ENTREGA.md). Toda la lectura de
las notas es automática; la validación por lectura humana está diseñada y no se ha aplicado.

El repositorio tiene tres partes separadas:

- `insumos/`: el código que construye los insumos, en el orden en que corre (lista de Indepaz, mapas del sitio,
  candidatas, cuerpos y lectura, adjudicación y cierre, base), con un `LEEME.md` por etapa.
- `datos/`: la base ampliada completa (`datos/base/`, con `MANIFIESTO.json` de huellas SHA-256) y las covariables
  de municipio (`datos/territorio/`).
- `analisis/`: el código de los cálculos, por tema (`a01` base y cifra a `a10` sensibilidad, más `comun/`), que
  escribe en `resultados/` y en las carpetas `tablas/` de cada tema. Los estudios complementarios de diciembre de 2026
  (masacres, grupos armados, todos los años, modelos con las dos máscaras, lectura profunda de las masacres) quedaron
  repartidos en esas carpetas temáticas, con un `LEEME.md` por estudio; la mayoría requiere la base de trabajo y no se
  repite desde aquí. Correspondencia con la organización anterior en [`analisis/LEEME.md`](../analisis/LEEME.md).
- `articulo/` y `video/`: el texto del estudio y el video, con sus fuentes; el artículo vigente en `articulo/corto/`,
  su respaldo en `articulo/extendido/` y los documentos anteriores en `articulo/anteriores/`.

`METODO.md` describe el procedimiento y el instrumento de lectura; `DATOS.md`, qué datos van y cuáles no;
`docs/INSUMOS_Y_PROCEDIMIENTO.md`, el detalle de fuentes, permisos y conteos.

## Documentación detallada

Para responder cualquier «¿y esto cómo se hizo?» sin haber visto el proceso, empezar por
[`docs/INDICE.md`](INDICE.md), que dice qué leer según la pregunta:

| Documento | Responde |
|---|---|
| [`docs/PREGUNTAS_Y_RESPUESTAS.md`](PREGUNTAS_Y_RESPUESTAS.md) | Más de cien preguntas con respuesta corta, cifra y enlace a la comprobación |
| [`docs/COMO_SE_HIZO_LA_BASE.md`](COMO_SE_HIZO_LA_BASE.md) | El recorrido etapa por etapa de la lista a la matriz, con diagrama de conteos |
| [`docs/CONSULTAS.md`](CONSULTAS.md) | Cada consulta de red tal como se lanzó: catálogos por medio, reglas de candidatura, catálogos externos, cortesía de red |
| [`docs/INSTRUMENTO_DE_LECTURA.md`](INSTRUMENTO_DE_LECTURA.md) | Los lectores automáticos, sus instrucciones, los códigos, la adjudicación y el kappa |
| [`docs/DICCIONARIO_DE_DATOS.md`](DICCIONARIO_DE_DATOS.md) | Cada archivo y columna de `datos/`, y los estados de celda |
| [`docs/DECISIONES.md`](DECISIONES.md) | Cada decisión de diseño con sus alternativas y su sensibilidad |
| [`docs/LIMITES_Y_VALIDEZ.md`](LIMITES_Y_VALIDEZ.md) | Lo que la base no puede decir y la validación que hubo |
| [`docs/GLOSARIO.md`](GLOSARIO.md) | Los términos del estudio |
| [`docs/LINEAS_ABIERTAS.md`](LINEAS_ABIERTAS.md) | Seis líneas de trabajo a partir de esta base, con su primer paso |
| [`docs/estudios/2026-12-11/`](estudios/2026-12-11/) | Estudios complementarios de diciembre de 2026: masacres, grupos armados, revisión de los ceros, serie de tiempo, reanálisis de la red, marco ampliado, diseño de la lectura humana y bibliografía; y las verificaciones posteriores a dos revisiones externas: el nulo de la red ([`NULO_DE_LA_RED.md`](estudios/2026-12-11/NULO_DE_LA_RED.md)) y el contraste de medios y búsqueda con la estabilidad de las conclusiones ([`CONTRASTE_DE_MARCO.md`](estudios/2026-12-11/CONTRASTE_DE_MARCO.md)) |
| [`docs/estudios/2026-12-12/`](estudios/2026-12-12/) | Lo que entró en el documento de entrega: las decisiones de entrega ([`DECISIONES_DE_ENTREGA.md`](estudios/2026-12-12/DECISIONES_DE_ENTREGA.md)), todos los años de 2019 a 2026 con las masacres por año ([`TODOS_LOS_ANIOS.md`](estudios/2026-12-12/TODOS_LOS_ANIOS.md)) y los modelos con las dos máscaras, el modelo con cercanía y los medios que nombran a Indepaz ([`MODELOS_DOS_MASCARAS.md`](estudios/2026-12-12/MODELOS_DOS_MASCARAS.md)) |

## Cómo correrlo

Requisitos: Python 3.14 y R 4.6 con los paquetes de `entorno/` (`requirements.txt` y `paquetes_R.txt`). La etapa de
cálculos no usa red.

```
python comprobar.py                      # huellas de datos/base, de las tablas complementarias y de los PDF de
                                         # articulo/, y cifras ancla (núcleo, masacres, grupos armados y todos los
                                         # años); falla si algo no coincide
python comprobar.py --actualizar-tablas  # reescribe analisis/MANIFIESTO_TABLAS.json
python reproducir.py rapido               # modo por defecto; alcance de cada etapa en docs/REPRODUCIR.md
python reproducir.py rapido --solo base red  # solo esas etapas
python reproducir.py --listar              # etapas, guiones y modo de cada uno
python auditar.py --nombres <lista>      # revisión del contenido antes de compartir (la lista no está aquí)
```

El modo rápido recalcula los recuentos principales, reutiliza las simulaciones y los resultados guardados y regenera
las tablas, las figuras y los documentos; la recolección, la adjudicación y algunos análisis requieren insumos locales
que no se distribuyen (ver [`REPRODUCIR.md`](REPRODUCIR.md)).

**Antes de repetir.** (1) Trabaje en una copia: `reproducir.py` sobrescribe `resultados/`, que es la única
referencia distribuida de las cifras que no son ancla. (2) Para una réplica real borre antes las cachés: varios guiones
leen el ajuste guardado si existe y no reestiman (`resultados/cache/`, `resultados/modelos/cache/`,
`resultados/bloques/cache/`, `resultados/sensibilidad/*.rds`; en particular `02_sbm.R`, `04_ergm.R`, `05_bayes.R`,
`05b_bayes_hecho.R` y `funciones.R` con `datos.rds`). Las etapas dependen unas de otras: `modelos` lee el nulo que
guarda `red`, y `sensibilidad` lee los ajustes de `modelos`; `reproducir.py` las corre en ese orden (etapas `base`,
`cifra`, `red`, `modelos`, `sensibilidad`; las de modelos y sensibilidad, solo en el modo `completo`). El mando no
tiene opción para limpiar cachés, y la corrida histórica de `resultados/COMPROBACION.md` (del 2026-12-11, con el mando
anterior) partió de cachés previas en algunas etapas. Una réplica independiente desde cachés vacías dio salidas
idénticas en las etapas `ancla` y `red` y en nueve tareas rápidas de modelos, sensibilidad y bloques; las tareas
largas (M0 a M4, ERGM, bayesianos) solo se comprobaron en la corrida de `resultados/COMPROBACION.md`. (3) La etapa de
bloques usa `mclust` y `blockmodels`, que están en `entorno/paquetes_R.txt`. (4) Los fragmentos de
código de `docs/` se corren desde la raíz del repositorio. (5) `datos/territorio/covariables_municipio.csv` no está en
el manifiesto ni la verifica `comprobar.py`.

`reproducir.py` corre los guiones uno tras otro, escribe la salida de cada guion en
`resultados/registros/<etapa>_<guion>.txt` y el tiempo en `resultados/tiempos.csv`. Si `Rscript` no está en la ruta por
defecto, se indica con la variable `MN_RSCRIPT`. `resultados/COMPARACION_CIFRAS.md` compara el registro de cifras con
la referencia congelada; `resultados/COMPROBACION.md` es la comparación histórica del 2026-12-11.

## Estado de cada etapa

| Etapa | Carpeta | Estado |
|---|---|---|
| Lista de Indepaz | `insumos/01_lista_indepaz/` | requiere red y da resultados distintos porque los sitios cambian |
| Mapas del sitio | `insumos/02_mapas_del_sitio/` | requiere red y da resultados distintos porque los sitios cambian |
| Candidatas | `insumos/03_candidatas/` | requiere la caché local de páginas, que no se distribuye |
| Cuerpos y lectura | `insumos/04_cuerpos_y_lectura/` | requiere la caché local de páginas, que no se distribuye; el lector B requiere Ollama con `qwen3:8b` |
| Adjudicación y cierre | `insumos/05_adjudicacion_y_cierre/` | requiere la caché local de páginas; la adjudicación no tiene guion (ver `METODO.md`) |
| Base | `insumos/06_base/` | requiere la caché local de páginas; su salida está en `datos/base/` con huellas |
| Cifras ancla | `analisis/a01_base_y_cifra/cifras_ancla.py`, `comprobar.py` | se repite desde este repositorio |
| Red y nulo de márgenes fijos | `analisis/a02_red/margenes_fijos/` | se repite desde este repositorio |
| Familia de modelos y bondad de ajuste | `analisis/a03_modelos/modelos/` | se repite desde este repositorio |
| Sensibilidad | `analisis/a03_modelos/sensibilidad/` | se repite desde este repositorio |
| Bloques estocásticos: estabilidad, bloques condicionados a los grados, razón de Pearson | `analisis/a03_modelos/bloques/` | se repite desde este repositorio (las réplicas condicionadas a los grados, de unos 90 s cada una, se corren a mano) |
| Texto de las notas | `analisis/a07_texto_y_grupos/texto/` | requiere el corpus local, que no se distribuye |
| Masacres, grupos armados y verificaciones | `analisis/a05_masacres/masacres/`, `grupos_armados/`, `verificaciones/` | requieren la base de trabajo y la caché local; `comprobar.py` verifica las huellas de sus tablas agregadas (`MANIFIESTO_TABLAS.json`) y sus cifras ancla |
| Modelos con dos máscaras, todos los años, masacres por año y lectura profunda | `analisis/a03_modelos/modelos_dos_mascaras/`, `todos_los_anios/`, `masacres_parte3/` | requieren la base de trabajo y la caché local (y red para los años anteriores a 2022); `comprobar.py` verifica las huellas de sus tablas y las cifras ancla de todos los años (panel de cinco medios, 1 008 víctimas y 503 sin nota; panel de ocho, 598 y 122; masacres por año de 2022 a 2025, 340; 2026, hasta el 2 de octubre, 96) |
| Artículo corto y documento extendido | `articulo/corto/`, `articulo/extendido/` | los compila el modo rápido desde las cifras, tablas y figuras regeneradas |
| Documento de entrega anterior | `articulo/anteriores/informe_15/` | se compila desde su fuente; `comprobar.py` verifica las huellas de los cuatro PDF de `articulo/` (`articulo/anteriores/MANIFIESTO_PDF.json`) |

La red por año está en `analisis/a06_anios/todos_los_anios/`; los efectos por medio no están en este repositorio.

## Estructura

```
README.md, METODO.md, DATOS.md, LICENSE
comprobar.py            huellas de datos/base y de las tablas complementarias, y cifras ancla
reproducir.py           mando único: verificar, modo rápido y modo completo
auditar.py              revisión de contenido (nombres, direcciones de notas, correos, claves, palabras)
entorno/                versiones de Python, R y paquetes
herramientas/           prensa_web.py (librería de descarga con sus reglas), manifiesto de la base,
                        resumen de bitácoras
insumos/                01 a 06, el código que construye la base, y robots.txt guardados
datos/base/             base ampliada v12 con MANIFIESTO.json
datos/territorio/       covariables de municipio
analisis/               a01 a a10 por tema (base y cifra, red, modelos, captura, masacres, años, texto y grupos,
                        lectura humana, generadores de cifras, sensibilidad), comun/ e historico/
articulo/, video/       texto del estudio y video, con sus fuentes; articulo/corto/ es el artículo vigente,
                        articulo/extendido/ su respaldo y articulo/anteriores/ los documentos anteriores
resultados/             lo que escriben los cálculos, COMPARACION_CIFRAS.md y COMPROBACION.md (histórica)
docs/                   procedimiento de insumos, libro de códigos y documentación detallada (empezar por INDICE.md)
```

## Licencia

Código: MIT (`LICENSE`). Datos: uso reservado, ver `DATOS.md`.
