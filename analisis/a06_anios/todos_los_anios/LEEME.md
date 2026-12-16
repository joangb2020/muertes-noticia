# Todos los años

Responde: ¿se sostienen las conclusiones centrales del núcleo (2024 y 2025) en cada año de 2022 a 2026, con el panel de
medios que cada año permite? Y, en un panel aparte de cinco medios, ¿qué dan los años 2019 a 2021 en una primera pasada,
y cómo se empalman con 2022 a 2026? También los medios locales y regionales por año. Resultados:
`docs/estudios/2026-12-12/TODOS_LOS_ANIOS.md`.

## Guiones (`guiones/`)

| Guion | Qué hace | Escribe |
|---|---|---|
| `g01_por_anio.py` | Víctimas sin nota localizada (bajo el protocolo), cotas, densidad, grados y brechas por año y panel | `tablas/g01_por_anio.csv` (casillas de 1 a 4 como «<5») |
| `g02_nulo_por_anio.R` | Co-cobertura dentro del hecho, homofilia por región y cercanía regional frente al nulo de la cadena de ciclos, año por año | `tablas/g02_nulo_*.csv` (las cachés `.rds` no se distribuyen) |
| `g03_figuras.py` | Figuras agregadas | `figuras/pdf/G2_*.pdf`, `figuras/png/G2_*.png` |
| `g05_locales.py` | Medios locales y regionales por año, sin descargas nuevas | `tablas/g05_locales_anio.csv`, `g05_regionales_medio_anio.csv`, `g05_escalera_anio.csv` |
| `g10_sondeo.py` | Sondeo de cuánto archivo guardan cinco medios antes de 2022 (con red, tope 40) | en pantalla |
| `g11_mapas.py` | Mapas del sitio de un año anterior a 2022 (con red, con tope por medio) | archivos locales |
| `g12_candidatas.py` | Candidatas de primera pasada con el instrumento de la base sin cambios | archivos locales |
| `g13_bajar_leer.py` | Cuerpos (con red), lector B y código final de la primera pasada | archivos locales |
| `g14_anteriores.py` | Panel aparte de 2019 a 2021 y puente con 2022 a 2026 | `tablas/g14_anteriores.csv`, `g14_puente.csv`, `g14_volumen_catalogo_anteriores.csv` |
| `g15_lote_adjudicacion.py` | Lote ciego de desacuerdos de un año para el adjudicador | archivos locales |

Las macros y tablas del informe que salen de aquí las escribe `articulo/anteriores/informe_15/guiones_de_cifras/cifras_anios.py`.

## Lo que hay que saber al leer las tablas

Los niveles no se comparan entre paneles: cada año usa los medios con archivo suficiente ese año. Los años anteriores a
2022 son una primera pasada en cinco medios, no la base. Las casillas de conteo de víctimas de 1 a 4 van como «<5».

## ¿Se puede repetir desde el repositorio?

No. Las rutas absolutas se cambiaron por `<raiz_de_trabajo>`, `<carpeta_de_estudios>` y `<carpeta_de_estudios_2>` (ver
el LEEME de `modelos_dos_mascaras/`). Hacen falta la base de trabajo, la tabla de celdas de la serie de tiempo (archivo
`LOCAL`), los mapas y celdas de los años anteriores (carpetas `LOCAL`), la red para `g10`, `g11` y `g13`, y Ollama con
`qwen3:8b` para el lector B. Los registros de pantalla y las cachés quedaron fuera.
