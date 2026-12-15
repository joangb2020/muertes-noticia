# Masacres: los cuatro años completos, 2026 y lectura más profunda

Continúa `analisis/a05_masacres/masacres/`. Responde: ¿qué distingue a las masacres sin nota localizada (bajo el
protocolo)?, ¿qué añade la capa regional de la base?, ¿cuánto de la diferencia con la lista de líderes es instrumento y
cuánto cobertura?, y ¿cómo se ve cada año de 2022 a 2026 con el panel de medios de cada año (2026, hasta el 2 de octubre)? La base
de masacres de 2022 a 2025 se completó con una tercera vuelta de descargas y está en
`analisis/a05_masacres/masacres/tablas/`. Resultados: `docs/estudios/2026-12-11/MASACRES.md`.

## Guiones

| Guion | Qué hace | Escribe |
|---|---|---|
| `guiones/p01_sin_nota.py` | Proporción sin nota por región, municipio PDET, capital, tamaño y año; logit; masacres con un solo medio | `tablas/p01_*.csv` |
| `guiones/p02_regional.py` | La capa regional de la base aplicada a las masacres, cada medio dentro de su alcance | `tablas/p02_*.csv` |
| `guiones/p03_instrumento_cobertura.py` | Separa instrumento y cobertura con las víctimas de la lista que murieron en una masacre | `tablas/p03_instrumento_cobertura.csv` |
| `guiones/p04_figuras.py` | Dos figuras agregadas | `figuras/g3_*.pdf`, `figuras/g3_*.png` |
| `guiones/p05_bajar.py` | Tercera vuelta de descargas con la librería del proyecto (con red, con tope) | archivos locales |
| `guiones/p10_seleccion_2026.py` | Qué direcciones de 2026 bajar | archivos locales |
| `guiones/p12_por_anio.py` | Tabla por año, 2022 a 2026, con el panel de medios de cada año | `tablas/p12_por_anio.csv` |
| `anio2026/guiones/m01` a `m07` | La misma tubería de `masacres/guiones/` aplicada a 2026 (inventario, candidatas, lectores A y B, adjudicación, unión) | `anio2026/tablas/m01_*.csv`, `m07_*.csv` |

Instrucciones del lector B y del adjudicador para 2026: `anio2026/prompts/` (las mismas de la base de masacres). Las
macros del informe salen de `tablas/` con `articulo/anteriores/informe_15/guiones_de_cifras/cifras_masacres_p3.py`.

## Privacidad

Solo agregados; las casillas de conteo de masacres de 1 a 4 van como «<5» (también los porcentajes e intervalos que las
revelarían). Nada lleva municipio ni fecha de una masacre. Las tablas por masacre de 2026 y las listas de direcciones
son archivos `LOCAL` y no se distribuyen.

## ¿Se puede repetir desde el repositorio?

No. Las rutas absolutas se cambiaron por `<raiz_de_trabajo>`, `<carpeta_de_estudios>`, `<carpeta_de_estudios_2>` y
`<carpeta_masacres_indepaz>` (la tabla de masacres de Indepaz guardada en disco). Hacen falta esa tabla, la base de
trabajo, la caché local de páginas, los archivos `LOCAL` de la base de masacres, la red para `p05` y Ollama con
`qwen3:8b` para el lector B de 2026.
