# Las masacres como segunda red

Responde: ¿cómo cubren los once medios del marco las masacres que registra Indepaz de 2022 a 2025, con el mismo
instrumento de lectura que la red de líderes y firmantes, y se parece esa red de masacres por medios a la de víctimas
por medios? Es el análisis que usa la sección de masacres del suplemento (`articulo/anteriores/fuente/S/s9_masacres.tex`); reemplaza
a la lectura de prueba anterior, que leía solo con reglas y solo 2024 y 2025 (sigue en la historia del repositorio).
Resultados y cifras: `docs/estudios/2026-12-11/MASACRES.md`.

Las tablas de esta carpeta son las de la base completa de 2022 a 2025, después de una tercera vuelta de descargas que
leyó lo pendiente de 2022 y 2023. La lectura más profunda (qué distingue a las masacres sin nota, capa regional,
instrumento frente a cobertura), la tabla por año de 2022 a 2026 y la tubería de 2026 están en
`analisis/a05_masacres/masacres_parte3/`. La versión extensa del artículo (`articulo/*.pdf`) se compiló antes de esa
tercera vuelta y trae las cifras anteriores de 2022 y 2023; las del núcleo (2024 y 2025) no cambiaron. El informe de
entrega (`articulo/anteriores/informe_15/`) usa las de aquí.

## Guiones (`guiones/`)

| Guion | Qué hace | Escribe (lo que está aquí) |
|---|---|---|
| `m01_inventario.py` | Lista de masacres de Indepaz 2022 a 2025 con identificadores internos | `tablas/m01_por_anio.csv`, `tablas/m01_por_region.csv` |
| `m02_candidatas.py` | Candidatas nota por masacre con el instrumento de la base (reglas P1, P2, D y S) y tres añadidos | solo archivos locales |
| `m03_lectura_A.py` | Lector A (reglas) sobre todas las candidatas; usa los módulos `m_lector.py`, `m_texto.py`, `m_celdas.py` | solo archivos locales |
| `m04_bajar.py`, `m04b_bajar_titulares.py` | Bajan con la librería del proyecto los cuerpos que faltan (con red, con tope) | solo archivos locales |
| `m05_lector_B.py` | Lector B (modelo local `qwen3:8b` por Ollama, mismos parámetros que en la base) | solo archivos locales |
| `m05b_B_titulares.py` | Control de los unos que el lector A dio solo por el titular | `tablas/m05b_titulares.csv` |
| `m06_lotes_adjudicacion.py` | Lotes a ciegas de los desacuerdos para el adjudicador y unión de sus respuestas | solo archivos locales |
| `m07_union.py` | Código final de cada par y acuerdo entre lectores | `tablas/m07_flujo.csv`, `m07_kappa.csv`, `m07_kappa_extra.csv` |
| `m08_base.py` | La base de masacres por medios con identificadores al azar | `tablas/base_masacres.csv`, `base_celdas_masacres.csv`, `m08_estados.csv`, `m08_sin_nota.csv` |
| `m09_red_nulo.R` | Red frente al nulo de márgenes fijos (cuatro corridas: núcleo o 2022 a 2025, máscara simétrica o la de la base) | `tablas/m09_familia_*.csv` |
| `m09b_resolucion.R` | Cuántas redes nulas hacen falta para que la decisión no cambie | `tablas/m09b_resolucion.csv` |
| `m10_cercania.R` | Cercanía regional de los dos diarios regionales con sede | `tablas/m10_*.csv` |
| `m11_contraste.py` | La masacre frente al asesinato de un líder o firmante; víctimas que están en las dos listas | `tablas/m11_*.csv` |
| `m12_fuera_de_lista.py` | Masacres que la prensa cuenta y la lista no trae (solo titulares) | `tablas/m12_fuera_de_lista.csv` |
| `m12b_otra_fuente.py` | Busca una serie pública de masacres en HTML de otra fuente (con red, una página) | nada |
| `m13_figuras.py` | Las dos figuras de la sección | `figuras/f14_*.pdf`, `figuras/f14_*.png` |
| `m14_cifras.py` | Las cifras de la sección como macros de LaTeX, con la regla de «<5» al escribir | `tablas/m14_cifras.csv`, `cifras_masacres.tex` |
| `m15_privacidad.py` | Comprobación automática de privacidad de todo lo que no es local (usa `m_privacidad.py`) | `tablas/m15_privacidad.txt` |
| `m16_escenarios.py` | Cuánto dependen las cifras de los unos de solo titular y de los adjudicados sin marca colectiva | `tablas/m16_calibracion.csv`, `m16_escenarios.csv` |
| `m_celdas_f4.py` | Módulo de estados de celda de la lectura de prueba, que `m_celdas.py` extiende | nada |
| `correr_analisis.sh` | Rehace todo desde la lectura, en orden (m06 a m16), sin red y sin el modelo local | |

Instrucciones del lector B y del adjudicador: `prompts/`. Libro de códigos y diccionario de las dos tablas de la base:
`DICCIONARIO.md`. La copia de `cifras_masacres.tex` que usa el artículo está en `articulo/anteriores/fuente/`.

## Privacidad

`tablas/m15_privacidad.txt` es la salida de `m15_privacidad.py` sobre todas las tablas de esta carpeta: 0 casillas de 1 a
4 en columnas de conteo, 0 filas o columnas que se despejen por resta, identificadores públicos sin relación con la fecha
(Spearman entre el número del identificador y la fecha de -0,054 a 0,155 según el año) y ninguna combinación de año, región y tamaño con menos de cinco masacres.
`base_masacres.csv` y `base_celdas_masacres.csv` llevan una fila por masacre (identificador al azar `MS<nnn>`, año,
región de Indepaz, tamaño y estados de celda) y ningún municipio, fecha, departamento, víctima ni dirección de nota.

## ¿Se puede repetir desde el repositorio?

No. Las rutas absolutas se cambiaron por `<raiz_de_trabajo>` (la carpeta de trabajo del proyecto, con `02_datos`),
`<carpeta_de_estudios>` (la de estos estudios, con subcarpetas que llevan los mismos nombres que las de
`analisis/ronda_2026-12-11/`) y `<carpeta_masacres_indepaz>` (la tabla de masacres de Indepaz guardada en disco). Hacen
falta esa tabla, la base de trabajo, la caché local de páginas, los archivos con `LOCAL` en el nombre (que identifican
hechos y no se distribuyen), Ollama con `qwen3:8b` para el lector B y la red para `m04` y `m12b`. Los guiones de R leen
`reanalisis/comun.R` de esa misma carpeta de estudios.
