# Lectura humana

Responde: ¿cómo validar con lectura humana el instrumento automático (sensibilidad, especificidad y valor predictivo de su código 1) y buscar a mano nota para una muestra de las víctimas sin nota? Aquí está la preparación: el diseño de tres tandas, la aplicación de lectura y el cálculo de la validación. Las únicas respuestas que hay son sintéticas o de prueba.

## Guiones

| Guion | Qué hace |
|---|---|
| `f10_comun.py` | Rutas y cargadores comunes; solo lectura de la base y de las cachés. |
| `g00_explorar.py` | Marcos de las tres tandas, texto disponible y largo de los textos (solo conteos). |
| `g01_generar_casos.py` | Arma las tres tandas, la hoja de búsqueda manual (tanda D) y la aplicación con los datos dentro (`lectura_LOCAL.html`, que no sale de la carpeta de trabajo). |
| `g02_tamanos.py` | Ancho esperado de los intervalos de la tanda C con 100, 150 o 200 pares, por simulación. |
| `calcular_validacion.py` | Lee el CSV exportado por la aplicación y produce la validación (cifras y tablas). |
| `pruebas/p01_sintetico.py` | Genera respuestas inventadas con verdad conocida y comprueba que el cálculo la recupera. |
| `pruebas/p02_cobertura.py` | Comprueba con datos sintéticos que los intervalos cubren el valor verdadero. |

`app_plantilla.html` es la aplicación vacía: no trae textos de notas ni nombres; `g01_generar_casos.py` inserta los datos. El lector por omisión se llama `lector_1` (igual en `calcular_validacion.py`, opción `--principal`), y el rótulo del lote empieza por `LH-`.

## Versión 2: diseño corregido de la búsqueda independiente

La versión 2 hace primero la búsqueda independiente (antes de mostrar cualquier candidata de esas víctimas) desde t−3,
separando lo hallado hasta t+21 de lo posterior, y después las tandas. Usa el mismo lote de casos.

| Archivo | Qué hace |
|---|---|
| `app_plantilla_v2.html` | La aplicación v2 vacía: sin textos de notas ni nombres (los inserta `g03_generar_v2.py`). |
| `g03_generar_v2.py` | Arma la aplicación v2 con los datos dentro (`lectura_LOCAL_v2.html`, que no sale de la carpeta de trabajo), sin cambiar el lote. |
| `calcular_validacion_v2.py` | Cálculo de la validación con el diseño corregido (unión por víctima en la extrapolación). |
| `pruebas/p04_navegador_v2.js` | Prueba de la aplicación v2 en Chrome sin ventana, con respuestas de prueba. |
| `pruebas/p05_sintetico_v2.py` | Respuestas inventadas con verdad conocida para comprobar el cálculo v2. |

Ninguna de las dos versiones se ha aplicado: no hay lecturas humanas, solo pruebas. El plan de lectura y su tiempo
estimado están en `docs/estudios/2026-12-11/LECTURA_HUMANA.md`.

## Entradas

La base `02_datos/base_v12_ampliada` (solo lectura), las cachés locales de texto y una copia congelada de las salidas de la revisión de ceros (carpeta marcada como `<insumos_congelados_LOCAL>`). Rutas absolutas cambiadas por `<raiz_de_trabajo>` y `<carpeta_de_estudios>`.

## Tablas

- `tamanos.csv`: anchos esperados de los intervalos según el reparto de pares.

Las respuestas sintéticas por caso, los JSON de trabajo y la prueba en el navegador se dejaron fuera.

## ¿Se puede repetir desde el repositorio?

No. Se necesitan la base de trabajo, las cachés de texto y la copia congelada de la revisión de ceros. Las pruebas de `pruebas/` también leen la clave de casos, que es un archivo `LOCAL`.
