# Artículo

Esta carpeta responde a «¿dónde está el texto del estudio y cómo se compila?».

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
