# Las masacres como segunda red

Responde: ¿cómo cubren los once medios del marco las 154 masacres de la lista de Indepaz de 2024 y 2025, y se parece esa red de masacres por medios a la red de líderes y firmantes del núcleo? Es un piloto: la lectura es automática, por reglas.

## Guiones

| Guion | Qué hace |
|---|---|
| `f4_01_inventario.py` | Inventario de la tabla de masacres de Indepaz ya en disco y lista del piloto. |
| `f4_02_candidatas.py` | Candidatas nota por masacre con el instrumento v10 y anclas de masacre (reglas P1, P2, D y S). |
| `f4_lector.py` | Lector de reglas para el par nota por masacre (módulo). |
| `f4_celdas.py` | Estado de cada celda masacre por medio a partir de la lectura (módulo). |
| `f4_03_lectura.py` | Lee las candidatas con el lector de reglas. |
| `f4_04_bajar.py` | Baja los cuerpos que faltan (con red, tope de 250). |
| `f4_05_red.py` | Red bipartita masacres por medios y la misma ficha para la red del núcleo. |
| `f4_06_cruce.py`, `f4_06b_recuperacion.py` | Cruce de las dos listas, contraste masacre frente a hecho y diagnóstico de recuperación. |
| `f4_07_figuras.py` | Dos figuras del piloto. |
| `f4_08_muestra_validacion.py` | Muestras a ciegas para un segundo lector automático (un modelo de lenguaje) y comparación con la clave. |
| `f4_09_resumen.py` | Tablas de agregados para el informe. |

## Entradas

La tabla de masacres de Indepaz guardada en disco (carpeta marcada como `<carpeta_masacres_indepaz>`), la base `02_datos/base_v12_ampliada` (solo lectura), la caché web local y archivos de trabajo con `LOCAL` en el nombre, que no están en el repositorio. Rutas absolutas cambiadas por `<raiz_de_trabajo>` y `<carpeta_de_estudios>`. En `f4_08_muestra_validacion.py` el archivo de respuestas del segundo lector se llama ahora `validacion<n>_segundo_lector_LOCAL.csv`, con la columna `codigo_segundo_lector`, y el argumento de línea de órdenes es el número de muestra (1 o 2).

## Tablas y figuras

- Inventario: `inventario_por_anio.csv`, `inventario_por_departamento.csv`, `inventario_victimas_por_masacre.csv`.
- Celdas y cobertura: `resumen_estados_celdas.csv`, `resumen_sin_nota.csv`, `resumen_unos_por_fuente.csv`, `resumen_muestra_S.csv`.
- Red: `red_ficha_comparada.csv`, `red_medios_comparada.csv`, `red_spearman_medios.csv`.
- Contraste masacre frente a hecho: `contraste_estratos.csv`, `contraste_modelo.csv`, `contraste_por_tipo.csv`, `cruce_resumen.csv`, `recuperacion_diagnostico.csv`.
- Validación con el segundo lector: `validacion_resumen.csv`, `validacion2_resumen.csv`, `validacion_tabla_codigo.csv`, `validacion_tabla_codigo_v2.csv`, `validacion2_tabla_codigo.csv`, `validacion_regla_titular.csv`. En los resúmenes, la columna `muestra` dice de qué muestra sale cada fila.
- Figuras: `figuras/f4_grados_masacres_y_lideres` y `figuras/f4_medios_masacres_y_lideres` (PNG y PDF).

Las tablas con una fila por celda masacre por medio se dejaron fuera. Celdas de 1 a 4 como «<5».

## ¿Se puede repetir desde el repositorio?

No. Se necesitan la tabla de Indepaz en disco, la base de trabajo, la caché local y los archivos `LOCAL`; `f4_04_bajar.py` usa la red.
