# Presencia armada, atribución y cobertura

Responde tres preguntas sobre el núcleo (2024 y 2025): si la víctima de un municipio donde Indepaz reporta afectación de
dos o más familias de grupos armados («disputa») queda más a menudo sin nota localizada bajo el protocolo; si la prensa,
cuando nombra a un grupo, le atribuye el hecho o solo lo menciona; y si hay medios que nombran más o menos a ciertas
familias de grupos de lo que esperaría un nulo que conserva el departamento. Es el análisis de la sección de grupos
armados del suplemento (`articulo/anteriores/fuente/S/s9c_grupos.tex`); reemplaza a la lectura de prueba anterior (sigue en la
historia del repositorio). Resultados y cifras: `docs/estudios/2026-12-11/GRUPOS_ARMADOS.md`.

## Guiones

| Guion | Qué hace | Escribe (lo que está aquí) |
|---|---|---|
| `g01_bajar_indepaz.py` | Baja los cinco PDF de Indepaz con la librería del proyecto (con red) y anota tamaño y SHA-256 | la lista de `FUENTES_INDEPAZ.csv` |
| `g02a_inventario_pdf.py`, `g02b_render.py`, `g02c_probar_tablas.py` | Inventario de páginas, imágenes de páginas para revisar a ojo y prueba del extractor de tablas | nada que se distribuya |
| `g03_extraer_presencia.py` | Extrae las tablas de presencia por municipio de los PDF (PyMuPDF) y las une a DIVIPOLA | `tablas/extraccion_paginas.csv` (filas extraídas por página y tabla) |
| `g04_presencia_tres_medidas.py` | Presencia en tres medidas (Indepaz, eventos de UCDP, grupos nombrados en la prensa) y su acuerdo | `tablas/g04_*` |
| `g05_unidades_atribucion.py` | Unidades nota y grupo nombrado, y lector A (reglas) de la atribución | `tablas/g05_unidades_resumen.csv` |
| `g06_lector_modelo.py` | Lector B de la atribución: modelo local `qwen3:8b` por Ollama, ciego al lector A | solo archivos locales |
| `g07_acuerdo_y_adjudicacion.py` | Acuerdo entre lectores, lote ciego de desacuerdos y código final | `tablas/g07_acuerdo.json`, `g07_final.json` |
| `g07b_tablas_publicas.py` | Rehace las tablas públicas de la atribución con un enmascarado coherente | `tablas/g07_codigo_final_por_grupo.csv`, `g07_codigo_final_por_medio.csv` |
| `g08_modelos.py` | Modelos de la víctima sin nota localizada según la presencia, con controles | `tablas/g08_descriptivo.csv`, `g08_modelos.csv`, `g08_resumen.json` |
| `g08b_curva_y_periodos.py` | Curva de especificaciones y estabilidad por periodos (declarada posterior a ver los datos) | `tablas/g08b_*` |
| `g09_red_tres_modos.py`, `g09b_mascara.py` | Red medio, víctima y familia con nulo nacional (contraste) y su resumen enmascarado | `tablas/g09_resumen.json` |
| `g09c_red_nulo_departamento.py` | La misma red con el nulo estratificado por departamento (resultado principal) | `tablas/g09c_*` |
| `g10_masacres.py` | Presencia en los municipios de las masacres frente a la de las víctimas de la lista | `tablas/g10_*` |
| `g11_figuras.py` | Las tres figuras de la sección | `figuras/F15_*` |
| `g12_cifras.py` | Las cifras de la sección como macros, leídas de las salidas públicas | `cifras_grupos.tex`, `cifras_grupos.csv` |
| `g13_comprobacion_privacidad.py` | Comprobación automática de privacidad de todo lo que no es local | `COMPROBACION_PRIVACIDAD.txt` |

Instrucciones y esquema del lector B: `prompts/`. La copia de `cifras_grupos.tex` que usa el artículo está en
`articulo/anteriores/fuente/`.

## Fuentes de Indepaz

Los cinco PDF no se redistribuyen. `FUENTES_INDEPAZ.csv` da, para cada uno, la clave que usan los guiones (I1 a I5), el
nombre del archivo, el título, la dirección de origen, el tamaño, la huella SHA-256 y la fecha en que se bajó; con eso se
pueden volver a bajar y comprobar que son los mismos bytes. Tampoco van el texto extraído de los PDF, las imágenes de
páginas ni las tablas de presencia por municipio extraídas (`presencia_indepaz_*.csv`), que reproducen contenido de esos
informes; `extraccion_paginas.csv` dice cuántas filas salieron de cada página y tabla.

## Privacidad

`COMPROBACION_PRIVACIDAD.txt` es la salida de `g13_comprobacion_privacidad.py` sobre las tablas, JSON y macros de esta
carpeta: 0 hallazgos (conteos de víctimas de 1 a 4 sin máscara y casillas que se despejan por resta). Las casillas de
conteo de víctimas de 1 a 4 van como «<5»; las de municipios o eventos (Indepaz, UCDP) son de fuentes públicas
agregadas por departamento y no se enmascaran.

## ¿Se puede repetir desde el repositorio?

No. Las rutas absolutas se cambiaron por `<raiz_de_trabajo>` (la carpeta de trabajo del proyecto, con `02_datos`) y
`<carpeta_de_estudios>` (la de estos estudios, con subcarpetas que llevan los mismos nombres que las de
`analisis/ronda_2026-12-11/`). Hacen falta los cinco PDF, los eventos de UCDP, la base de trabajo, el corpus local de
notas, los archivos de la carpeta `LOCAL` (que no se distribuyen) y Ollama con `qwen3:8b` para el lector B.
