# Revisión de los ceros

Responde: ¿cuántas de las 3 268 celdas en cero del núcleo (2024 y 2025, once medios, 418 víctimas) son ceros falsos, es decir, el medio sí publicó una nota sobre la víctima y el instrumento no la halló? ¿Cuánto movería eso la cifra de víctimas sin nota localizada?

## Guiones

| Guion | Qué hace |
|---|---|
| `f1_anatomia.py` | Clasifica cada cero por la evidencia que lo sostiene (sin candidatas, leído, por corte) y lo cruza con medio, año, rol y grado. |
| `f2_catalogos.py` | Contrasta los ceros con catálogos independientes ya bajados (GDELT y Media Cloud). |
| `f3_muestra.py` | Muestra estratificada de 264 celdas en cero (medio por grado, 33 estratos). |
| `f4_busqueda.py` | Búsqueda más generosa que la del instrumento sobre la muestra, sin red. |
| `f5_bajar.py` | Baja los cuerpos de las candidatas nuevas (única parte con red; tope de 250 peticiones). |
| `f6_leer.py`, `f6b_adjudicar.py` | Lectura con el protocolo del proyecto (lector de reglas y `qwen3:8b`) y adjudicación ciega de los desacuerdos. |
| `f7_estimar.py` | Veredicto por celda y estimación ponderada de la proporción de ceros falsos. |
| `f8_cuerpos_todos.py` | Censo de las 3 268 celdas contra los cuerpos ya bajados del mismo medio. |
| `f9_censo_cuerpos.py` | Une la adjudicación del censo y cuenta cuántas celdas pasan a 1; efecto en la cifra de víctimas sin nota. |

## Entradas

La base `02_datos/base_v12_ampliada` (solo lectura), el corpus de texto y la caché web locales, los catálogos de mapas del sitio y archivos de trabajo con `LOCAL` en el nombre, que no están en el repositorio. Rutas absolutas cambiadas por `<raiz_de_trabajo>`. En `f3_muestra.py` el rótulo interno de cada caso de la muestra empieza ahora por `C_`.

## Tablas

- `anatomia_ceros.csv`: ceros por tipo de evidencia y por dimensión (medio, año, rol, grado).
- `f2_catalogos.csv`: contraste por catálogo y medio, con cota superior de la tasa de ceros falsos.
- `estimacion.csv`: estimación ponderada por dominio, con intervalo al 95 %.
- `f9_censo.csv`: resultado del censo de cuerpos ya bajados.

Las tablas por par o por celda (con identificadores de víctima, de nota o direcciones) se dejaron fuera.

## ¿Se puede repetir desde el repositorio?

No. Se necesitan la base de trabajo, las cachés locales de texto, el modelo local `qwen3:8b` y los archivos `LOCAL`; `f5_bajar.py` además usa la red.
