# Artículo

Esta carpeta responde a «¿dónde está el texto del estudio y cómo se compila?».

## Documento de entrega

`informe_15/informe_15.pdf` (66 páginas) es el documento de entrega: un cuerpo de unas 22 páginas (medición, red
frente a sus grados, modelos y captura, masacres, texto, todos los años, discusión y conclusiones) y un suplemento.
`informe_15/fuente/` es su fuente LaTeX autocontenida: el documento, el preámbulo, las secciones `A/` (cuerpo) y `S/` (suplemento), las
macros de cifras (las mismas de la versión extensa más `cifras_anios.tex`, `cifras_g1.tex` y `cifras_masacres_p3.tex`),
las filas de tablas generadas (`tablas_externos/`), la bibliografía y su estilo. No usa figuras. Las tres macros nuevas
y sus tablas las escriben los guiones de `informe_15/guiones_de_cifras/` desde
`analisis/ronda_2026-12-12/` (`cifras_anios.py`: todos los años; `cifras_g1.py`: modelos con dos máscaras;
`cifras_masacres_p3.py`: masacres por año).

**Compilar**: en `informe_15/fuente/`, `powershell -File compilar_15.ps1`. Desde una carpeta sin archivos auxiliares da
66 páginas, sin errores ni referencias indefinidas, y el texto de cada página coincide con el de `informe_15.pdf`.

## Versión extensa

Los tres PDF de esta carpeta son la versión extensa, que se conserva como material complementario. Incluye lo que el
informe de entrega resume (grupos armados, imágenes, serie de tiempo, el apartado bayesiano). Se compiló antes de la
tercera vuelta de descargas de masacres: sus cifras de masacres de 2022 y 2023 son las anteriores (las del núcleo, 2024
y 2025, no cambiaron); las vigentes están en el informe de entrega.

| Archivo | Qué es |
|---|---|
| `articulo_A.pdf` | El artículo (26 páginas) |
| `suplemento.pdf` | Material suplementario del artículo (55 páginas) |
| `informe_completo.pdf` | Informe completo: artículo y material suplementario en un solo documento (83 páginas) |
| `fuente/` | Fuente LaTeX autocontenida de los tres |

En `fuente/`: `articulo_A.tex`, `suplemento.tex` e `informe_completo.tex`; el preámbulo común (`preambulo.tex`); las
secciones del artículo (`A/`) y del suplemento (`S/`); las figuras (`figuras/`); las filas de cuatro tablas generadas por
guion (`tablas_externos/`); la bibliografía (`referencias_integradas.bib`); el estilo de bibliografía
(`plainnat-es.bst`, de terceros) y las macros de cifras, una por cifra con su fuente al lado:

| Macros | Salen de |
|---|---|
| `cifras_canonicas.tex` | `analisis/ronda_2026-12-11/reanalisis/08_cifras_canonicas.py` (tabla `cifras_canonicas.csv`; la copia de `fuente/` es la que usa el texto, y en la de `analisis/` algunas macros de escenarios llevan otro nombre) |
| `cifras_manuscrito.tex` | Cifras de la base y del instrumento, con la clave de `resultados/` o del documento de insumos al lado |
| `cifras_masacres.tex` | `analisis/ronda_2026-12-11/masacres/guiones/m14_cifras.py` |
| `cifras_grupos.tex` | `analisis/ronda_2026-12-11/grupos_armados/g12_cifras.py` |
| `cifras_externos.tex` | `analisis/ronda_2026-12-11/verificaciones/integracion/x02_cifras_externos.py` |
| `cifras_v2.tex` | `analisis/ronda_2026-12-11/verificaciones/integracion/x07_cifras_v2.py` |

**Compilar**: en `fuente/`, `powershell -File compilar.ps1` corre pdflatex y bibtex en el orden que piden las
referencias cruzadas entre artículo y suplemento, y dice, para cada documento, cuántas páginas, errores, referencias
indefinidas y cajas desbordadas quedaron. Desde una carpeta sin archivos auxiliares da 26, 55 y 83 páginas, sin errores
ni referencias indefinidas, y el texto de cada página coincide con el de los tres PDF de esta carpeta. Requiere una
distribución de LaTeX con `pdflatex` y `bibtex`.

**De dónde salen las cifras**: cada macro lleva su fuente al lado;
`analisis/ronda_2026-12-11/verificaciones/integracion/MANIFIESTO_CANONICO_v2.csv` da, para las cifras del resumen y de
las tablas principales, el guion, la salida, la máscara y la unidad de remuestreo. Cómo se hizo la base: `docs/`
(empezar por `docs/INDICE.md`).
