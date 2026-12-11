# ¿Qué muertes son noticia? Red bipartita de víctimas por medios de prensa

Repositorio de trabajo de un estudio sobre la cobertura en prensa digital colombiana de los asesinatos de líderes
sociales y firmantes de paz registrados por Indepaz. Cada víctima se une a cada medio que publicó al menos una nota
sobre su muerte; la red bipartita víctima por medio, con las celdas que el archivo del medio no cubre marcadas como
sin observar, es el objeto del análisis. El núcleo son 2024 y 2025 con once medios nacionales: 418 víctimas, 398
hechos, 4 598 celdas; 64 víctimas (15,3 %) sin nota localizada, 28 (6,7 %) si solo se cuentan las que tienen los
once medios observados.

El repositorio tiene tres partes separadas:

- `insumos/`: el código que construye los insumos, en el orden en que corre (lista de Indepaz, mapas del sitio,
  candidatas, cuerpos y lectura, adjudicación y cierre, base), con un `LEEME.md` por etapa.
- `datos/`: la base ampliada completa (`datos/base/`, con `MANIFIESTO.json` de huellas SHA-256) y las covariables
  de municipio (`datos/territorio/`).
- `analisis/`: el código de los cálculos, que lee solo `datos/` y escribe en `resultados/`.

`METODO.md` describe el procedimiento y el instrumento de lectura; `DATOS.md`, qué datos van y cuáles no;
`docs/INSUMOS_Y_PROCEDIMIENTO.md`, el detalle de fuentes, permisos y conteos.

## Cómo correrlo

Requisitos: Python 3.14 y R 4.6 con los paquetes de `entorno/` (`requirements.txt` y `paquetes_R.txt`). La etapa de
cálculos no usa red.

```
python comprobar.py                      # huellas de datos/base y cifras ancla; falla si algo no coincide
python correr_calculos.py                # todas las etapas de cálculo, en orden
python correr_calculos.py ancla red      # solo esas etapas
python correr_calculos.py --listar       # etapas y guiones
python auditar.py --nombres <lista>      # revisión del contenido antes de compartir (la lista no está aquí)
```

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

La red por año y los efectos por medio no están en este repositorio.

## Estructura

```
README.md, METODO.md, DATOS.md, LICENSE
comprobar.py            huellas de datos/base y cifras ancla
correr_calculos.py      mando único de la etapa de cálculos
auditar.py              revisión de contenido (nombres, direcciones de notas, correos, claves, palabras)
entorno/                versiones de Python, R y paquetes
herramientas/           prensa_web.py (librería de descarga con sus reglas), manifiesto de la base,
                        resumen de bitácoras
insumos/                01 a 06, el código que construye la base, y robots.txt guardados
datos/base/             base ampliada v12 con MANIFIESTO.json
datos/territorio/       covariables de municipio
analisis/               rutas.py y rutas.R, cifras_ancla.py, red/, modelos/, sensibilidad/, bloques/, texto/
resultados/             lo que escriben los cálculos y COMPROBACION.md
docs/                   procedimiento de insumos y libro de códigos
```

## Licencia

Código: MIT (`LICENSE`). Datos: uso reservado, ver `DATOS.md`.
