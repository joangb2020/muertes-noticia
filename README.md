# ¿Qué muertes son noticia? Red bipartita de víctimas por medios de prensa

**Pregunta.** De los líderes sociales y firmantes de paz asesinados que registra Indepaz en 2024 y 2025 (418 víctimas,
398 hechos), ¿cuáles tienen al menos una nota en once medios de prensa digital, y qué explica la forma de esa red
bipartita víctima por medio, con las celdas que el archivo del medio no cubre marcadas como sin observar?

**Tres cifras.**

1. **64 de 418 víctimas (15,3 %) sin nota localizada bajo el protocolo**; resolver las celdas sin observar deja entre
   28 y 64.
2. Frente a un nulo que conserva los grados y las celdas sin observar (cadena de lazos, 20 000 redes), el anidamiento
   es el que dictan los grados (NODF 56,21 frente a 56,97); el hecho, la región y la cercanía regional quedan por
   encima del nulo.
3. En un panel de cinco medios, de 2022 a 2026, entre 44,6 % y 54,2 % de las víctimas no tiene nota localizada cada
   año, sin tendencia.

**La orden.**

```
python reproducir.py            # modo rápido: verifica, recalcula, escribe cifras, figuras y documentos, y prueba
python reproducir.py verificar  # segundos: huellas de la base y de las cachés, cifras ancla, identidad de cifras
python reproducir.py --listar   # etapas y guiones
```

El modo rápido usa la caché del nulo (`resultados/cache/nulo/`, 44 MB, versionada con sus huellas): desde un clon
recalcula cada cifra, tabla y figura y compila los dos documentos en unos minutos. Si la caché falta, salta con aviso
siete tablas del nulo y usa sus salidas versionadas. Requisitos (Python, R y LaTeX) en `entorno/`; detalle de modos,
tiempos, cachés y etapas que necesitan archivos de trabajo: [`docs/REPRODUCIR.md`](docs/REPRODUCIR.md).

**Documentos.** El artículo está en [`articulo/corto/`](articulo/corto/) (PDF `redes - proyecto - joan bofill.pdf`) y
su respaldo, con los cálculos completos, en [`articulo/extendido/documento_extendido.pdf`](articulo/extendido/documento_extendido.pdf).
Qué contiene la base: [`DATOS.md`](DATOS.md). Cómo se construyó y se analizó: [`METODO.md`](METODO.md).

**Mapa.**

| Carpeta | Qué hay |
|---|---|
| `datos/` | La base congelada (`datos/base/`, con huellas en `MANIFIESTO.json`), covariables de municipio y el juguete. |
| `insumos/` | El código que construyó la base, en orden (lista, mapas del sitio, candidatas, lectura, adjudicación, base). |
| `analisis/` | Los cálculos, por tema: `a01` base y cifra, `a02` red, `a03` modelos, `a04` captura y recaptura, `a05` masacres, `a06` años, `a07` texto y grupos, `a08` lectura humana, `a09` generadores de cifras, `a10` sensibilidad; `comun/` funciones compartidas. Correspondencia con la organización anterior: [`analisis/LEEME.md`](analisis/LEEME.md). |
| `cifras/` | Registro único de cifras (`cifras.csv`, `cifras.tex`), referencia congelada y prueba de identidad. |
| `resultados/` | Salidas; `para_figuras/` es la entrada única de las figuras. |
| `figuras/` | Guiones de las figuras y sus salidas. |
| `articulo/` | Artículo corto y documento extendido (los documentos anteriores siguen en el repositorio y no van en el comprimido de la entrega). |
| `pruebas/` | Pruebas (`python -m pytest pruebas`). |
| `docs/` | Documentación: [`docs/INDICE.md`](docs/INDICE.md) dice qué leer según la pregunta; panorama del estudio en [`docs/PANORAMA.md`](docs/PANORAMA.md). |

**Figuras del artículo corto.**

| | |
|---|---|
| ![Figura 1](figuras/salida/fig01.png) | ![Figura 2](figuras/salida/fig02.png) |
| ![Figura 3](figuras/salida/fig03.png) | ![Figura 4](figuras/salida/fig04.png) |
| ![Figura 5](figuras/salida/fig05.png) | ![Figura 6](figuras/salida/fig06.png) |

Privacidad: el repositorio no lleva nombres, direcciones ni texto de notas. La tabla de víctimas conserva fecha,
municipio, región, coordenadas y sexo inferido porque los cálculos los usan; cruzada con la lista pública de origen,
identifica a las personas. Por eso el repositorio es privado y la base no se redistribuye (ver `DATOS.md` y
`auditar.py`).
