# Artículo

Esta carpeta responde a «¿dónde está el texto del estudio y cómo se compila?».

| Archivo | Qué es |
|---|---|
| `articulo_A.pdf` | El artículo |
| `suplemento.pdf` | Suplemento del artículo |
| `informe_completo.pdf` | Informe completo, con todos los análisis |
| `fuente/` | Fuente LaTeX autocontenida de los tres: `articulo_A.tex`, `suplemento.tex`, `informe_completo.tex`, el preámbulo común (`preambulo.tex`), las secciones del artículo (`A/`), las figuras (`figuras/`), la bibliografía verificada (`referencias_verificadas.bib`), el estilo de bibliografía (`plainnat-es.bst`, de terceros) y las macros de cifras (`cifras_canonicas.tex`, `cifras_manuscrito.tex`) |

**Compilar**: en `fuente/`, `powershell -File compilar.ps1` corre pdflatex, bibtex y dos pasadas más por documento y
dice, para cada uno, cuántas páginas, errores y referencias indefinidas quedaron. Requiere una distribución de LaTeX con
`pdflatex` y `bibtex`.

**De dónde salen las cifras**: las macros de `fuente/cifras_canonicas.tex` salen de la tabla
`analisis/ronda_2026-12-11/reanalisis/cifras_canonicas.csv`, que da el guion de cada cifra (la copia de `fuente/` es la
que usa el texto; en la de `analisis/` algunas macros de escenarios llevan otro nombre); las demás cifras salen de
`analisis/` y `resultados/`. Cómo se hizo la base: `docs/` (empezar por `docs/INDICE.md`).
