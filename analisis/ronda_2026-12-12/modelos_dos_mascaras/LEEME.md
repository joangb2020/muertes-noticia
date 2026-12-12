# Modelos con las dos máscaras

Responde: ¿cambian la familia de modelos (M0 a M4 y M4h) y su validación fuera de muestra si las celdas sin archivo se
tratan con la máscara simétrica (toda celda sin archivo queda sin observar) en lugar de la máscara de la base? Y añade
un modelo nuevo: M2 con la cercanía regional, con y sin efecto de hecho. También cuenta cuántos medios nombran a
Indepaz en sus notas. Resultados: `docs/ronda_2026-12-12/MODELOS_DOS_MASCARAS.md`.

## Guiones (`guiones/`)

| Guion | Qué hace | Escribe |
|---|---|---|
| `01_modelos_mascara.R` | Ajuste en todos los datos (AIC, BIC, log-verosimilitud, convergencia con un segundo optimizador), validación por hechos completos en 10 pliegues (AUC por pliegue y agrupado, log-verosimilitud por fila) y bondad de ajuste por simulación, con la máscara que se le indique | `tablas/01_actual_*.csv`, `tablas/01_simetrica_*.csv` |
| `02_indepaz_medios.py` | Cuántas notas sustantivas de cada medio nombran a Indepaz, desde el corpus local de texto | `tablas/02_indepaz_por_medio.csv` |
| `04_tabla_comparativa.py` | Une las tablas de las dos máscaras en una comparación | `tablas/04_comparacion_mascaras.csv` |

`01_modelos_mascara.R` reúne lo que hacían la etapa de modelos de la versión anterior y
`analisis/ronda_2026-12-11/reanalisis/05_modelos_validacion.R`, sin modificarlos. Las macros que usa el informe salen de
`04_comparacion_mascaras.csv` con `articulo/informe_15/guiones_de_cifras/cifras_g1.py`.

## ¿Se puede repetir desde el repositorio?

No directamente. Las rutas absolutas se cambiaron por `<raiz_de_trabajo>` (carpeta de trabajo del proyecto),
`<carpeta_de_estudios>` (estudios del 11 de diciembre, con la estructura de `analisis/ronda_2026-12-11/`),
`<carpeta_de_estudios_2>` (los del 12, con la estructura de `analisis/ronda_2026-12-12/`) y `<carpeta_modelos_previos>`
(las funciones y predicciones guardadas de la etapa de modelos anterior). `02_indepaz_medios.py` necesita el corpus local
de texto, que no se distribuye. Las cachés de ajuste (archivos `LOCAL`) y los registros de pantalla se dejaron fuera.
