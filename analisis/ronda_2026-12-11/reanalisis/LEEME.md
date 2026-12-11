# Reanálisis

Responde a las objeciones de la revisión metodológica: ¿se sostienen los contrastes de red con más réplicas del nulo y una corrección por pruebas múltiples, depende la cercanía regional de la máscara de El Heraldo, cuánto se puede mover la cifra central (64 de 418 víctimas sin nota localizada) por errores de lectura, y cuáles son las cifras canónicas del artículo?

## Guiones

| Guion | Qué hace |
|---|---|
| `comun.R` | Funciones y datos comunes (copia literal de las funciones del nulo y de los estadísticos del proyecto). |
| `00_control_datos.R` | Comprueba que la matriz armada desde la base reproduce el núcleo. |
| `01_nulo_familia.R` | Nulo de márgenes fijos (curveball restringido, 20 000 redes) con todos los estadísticos sobre las mismas réplicas. |
| `02_familia_tabla.R` | Familia de contrastes, p de Monte Carlo y correcciones de Bonferroni, Holm y Westfall y Young. |
| `03_cercania.R` | Cercanía regional: unidad de análisis y logit condicional por víctima. |
| `04_mezcla_nulo.R` | ¿Muestrea el curveball restringido de forma uniforme? Contraejemplo enumerable y comparación con un muestreo alternativo. |
| `05_modelos_validacion.R` | Validación fuera de muestra de los modelos M0 a M4 por hechos completos (AUC y log verosimilitud). |
| `06a_explora_pares.py`, `06_flujo_lectura.py`, `06b_kappa.py` | Flujo de lectura del núcleo y kappa de Cohen entre el lector de reglas y el modelo local. |
| `07_direccion_error.py` | Dirección del error de la cifra central en escenarios explícitos (escenario 0 a escenario 10). |
| `08_cifras_canonicas.py` | Tabla de cifras canónicas (CSV y macros de LaTeX). |
| `09_brechas_error_diferencial.py` | Brecha PDET y comparación por rol bajo error de medición diferencial. |
| `10_replica_lasilla.R` | Réplica de cuatro años con ocho medios, con La Silla Vacía sin observar antes de octubre de 2023. |
| `11_figura_nulos.R` | Figura de la distribución nula y el observado en seis contrastes. |

## Entradas

La base `02_datos/base_v12_ampliada` (solo lectura), las predicciones guardadas de los modelos del artículo (carpeta marcada como `<carpeta_modelos_previos>`), la réplica de ocho medios del artículo y la caché de réplicas del nulo (`cache/`, archivos .rds que no están en el repositorio). Rutas absolutas cambiadas por `<raiz_de_trabajo>` y `<carpeta_de_estudios>`.

## Tablas y figuras

- `cifras_canonicas.csv` y `cifras_canonicas.tex`: una fila (o una macro) por cifra, con unidad, denominador, guion, semilla y rango. Dos macros se renombraron: `\cifEscenarioCensoCerosFalsos` y `\cifEscenarioCensoSinNota`.
- `tablas/familia_actual_*.csv` y `tablas/familia_simetrica_*.csv`: contrastes, correcciones, resumen global e información de pares, con las dos máscaras. Las familias se llaman `Fam24`, `Fam25` y `Fam25G`; la columna `id` es el nombre del contraste.
- `tablas/03_cercania_*.csv`, `tablas/04_mezcla_*.csv`, `tablas/05_*.csv`, `tablas/10_replica_lasilla_comparacion.csv` (la columna `id` es el estimador).
- `tablas/06_flujo_lectura.json`, `tablas/06b_kappa.json`, `tablas/07_direccion_error.json`, `tablas/09_brechas_error_diferencial.json`: resúmenes agregados.
- Figura: `figuras/nulos_familia` (PNG y PDF).

## ¿Se puede repetir desde el repositorio?

No. Se necesitan la base de trabajo, las salidas guardadas de los modelos del artículo y, para `02` y `11`, la caché de 20 000 réplicas que produce `01_nulo_familia.R` (varias horas). Ningún guion usa la red.
