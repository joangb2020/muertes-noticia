# Verificaciones tras las dos revisiones externas

Después de la primera versión del artículo hubo dos revisiones externas. Esta carpeta guarda los guiones y las tablas
agregadas con que se comprobó cada observación y se rehicieron las cifras afectadas. Lo que dicen los resultados está
en `docs/estudios/2026-12-11/CONTRASTE_DE_MARCO.md` (conciliación y marco), `docs/estudios/2026-12-11/NULO_DE_LA_RED.md`
(nulo de la red) y en los documentos que esas comprobaciones corrigieron (ver `docs/INDICE.md`).

En los comentarios de los guiones las comprobaciones se nombran por su rótulo de trabajo: V1 es `contradicciones/`, V2
es `nulo/`, V3 es `conciliacion/` y V4 es `texto_tiempo/`; F8 es la serie de tiempo, F9 el reanálisis, F14 las masacres y
F15 los grupos armados (carpetas homónimas de `analisis/ronda_2026-12-11/`).

## `contradicciones/`: cifras que no cuadraban entre documentos

| Guion | Qué hace | Escribe |
|---|---|---|
| `v1_01_flujo.py` | Desglose de los pares leídos solo por el lector de reglas, de los sin leer y de los sin código final, contra el estado de la celda | `v1_01_flujo.json` |
| `v1_02_particion.py` | Tamaño de la partición reservada de calibración del lector B (474) | en pantalla |
| `v1_03_masacres.py` | Cotas de las masacres sin nota de la lectura de prueba bajo cada regla de completación | en pantalla (salida local) |
| `v1_04_manifiesto.py` | Primer manifiesto de cifras canónicas (cifra, guion, salida, máscara, unidad de remuestreo, réplicas) | reemplazado por `integracion/MANIFIESTO_CANONICO_v2.csv` |

## `nulo/`: el nulo de márgenes fijos de la red

| Guion | Qué hace | Escribe |
|---|---|---|
| `v2_comun.R`, `v2_nucleos.cpp` | Funciones comunes; los dos muestreadores (bola curva restringida y cadena de lazos) en C++ | |
| `v2_01_verifica.R` | Verifica en casos pequeños con máscara que la cadena de lazos recorre todas las matrices y la uniformidad | `tablas/v2_01_casos.csv`, `tablas/v2_01_simulaciones.csv` |
| `v2_01b_nucleo_exacto.R` | El núcleo de transición exacto de cada cadena en esos casos, sin simulación | `tablas/v2_01b_nucleo_exacto.csv` |
| `v2_02_cadena.R` | El nulo de la red con los dos muestreadores, 4 cadenas de 5 000 redes cada uno | cachés de réplicas (no se distribuyen) |
| `v2_03_tablas.R` | Contrastes, colas, correcciones por multiplicidad y prueba global con cada muestreador | `tablas/v2_03_*.csv` |

## `conciliacion/`: conciliación por víctima, contraste de marco y estabilidad

| Guion | Qué hace | Escribe |
|---|---|---|
| `v3_00_explorar.py` | Conteos de partida de los insumos | en pantalla |
| `v3_01_conciliacion.py` | Conciliación por víctima y celda de las lecturas del marco ampliado y de la revisión de ceros; reproduce la escalera 64, 63, 47, 43, 40, 38 | `v3_01_agregados.csv` (la tabla por víctima es local) |
| `v3_02_marco_puro.py` | Contraste de once medios frente a once más la capa regional, con el protocolo de cada capa | `v3_02_agregados.csv`, `v3_02_marco_puro.csv` |
| `v3_03_escalera.py` | Conteos por paso de los escenarios acumulados de fuentes y búsqueda | `v3_03_escalera.csv` |
| `v3_04a_escenarios.py` | Escenarios explícitos de error sobre la matriz del núcleo y su efecto en las conclusiones | `v3_04a_conclusiones.csv` (no se distribuye, ver abajo) |
| `v3_04b_cercania_nulo.R` | Cercanía regional y contrastes del nulo en cada escenario | `v3_04b_cercania_nulo.csv` |

## `texto_tiempo/`: texto de las notas y primera nota

| Guion | Qué hace | Escribe |
|---|---|---|
| `guiones/v4_00_explora.R` | Ubica la corrida publicada de Bradley y Terry en las cachés de trabajo | en pantalla |
| `guiones/v4_01_bradley_terry.R` | Reestima las fuerzas de precedencia de Bradley y Terry con intervalos por remuestreo de hechos | `tablas/bt_*` |
| `guiones/v4_02_red_palabras.py` | Vocabulario del conflicto (definición publicada) y red de palabras frente a dos nulos | `tablas/red_palabras_*`, `tablas/vocabulario_A_v4.json` |
| `guiones/v4_03_vocabulario_B.py` | Vocabulario del conflicto con la definición de un recálculo independiente | `tablas/vocabulario_B_v4.json` |
| `guiones/v4_04_primera_nota.R` | Concilia las cifras de primera nota con la definición de la red | `tablas/primera_nota_v4.csv` |

## `integracion/`: cifras y figuras del artículo

| Guion | Qué hace | Escribe |
|---|---|---|
| `x01_flujo_desglose.py` | Desglose del embudo de lectura (Tabla 1 del artículo) | `x01_flujo.json` |
| `x02_cifras_externos.py` | Macros de cifras de las comprobaciones y dos tablas del artículo | `articulo/anteriores/fuente/cifras_externos.tex`, `articulo/anteriores/fuente/tablas_externos/tab_marco_puro.tex`, `tab_estabilidad.tex`, `bt_fuerzas.csv` |
| `x03_figura_misma_foto.py` | Rehace la figura de la misma fotografía con el panel corregido | `articulo/anteriores/fuente/figuras/F15_misma_foto.pdf` |
| `x04_figura_bradley_terry.py` | Figura de Bradley y Terry reestimada | `articulo/anteriores/fuente/figuras/bradley_terry_v4.pdf` |
| `x07_cifras_v2.py` | Macros y tablas de la red frente al nulo con la cadena de lazos como referencia | `articulo/anteriores/fuente/cifras_v2.tex`, `tablas_externos/tab_familia.tex`, `tab_red_a5.tex` |
| `x09_manifiesto_v2.py` | Manifiesto de cifras canónicas con la red pasada a la cadena de lazos | `MANIFIESTO_CANONICO_v2.csv` |

`MANIFIESTO_CANONICO_v2.csv` da, para cada cifra del resumen, de las tablas principales del artículo y de la tabla de
intervalos del suplemento, su valor, el guion y la salida que la producen, la máscara, la unidad de remuestreo, las
réplicas y la fecha de la salida.

## Qué quedó fuera

- Archivos con `LOCAL` en el nombre (tablas por víctima, por celda o por nota, y salidas que imprimen conteos sin
  máscara).
- Las cachés de réplicas del nulo (`nulo/cache/`: ocho archivos de unos 3,3 MB y la biblioteca compilada de C++) y los
  registros de pantalla de `nulo/salidas/` y de `conciliacion/` (estos últimos imprimen conteos de 1 a 4 sin máscara).
- `conciliacion/v3_04a_conclusiones.csv`: dos escenarios de tope (E7 y EB7) llevan conteos de víctimas de 1 a 4 sin
  máscara. Las filas que usa el artículo están en `articulo/anteriores/fuente/tablas_externos/tab_estabilidad.tex`.
- `contradicciones/MANIFIESTO_CANONICO.csv`, reemplazado por la versión 2.
- Imágenes de páginas de los PDF usadas para revisar la compilación, y los textos de seguimiento y respuesta a las
  revisiones.

## ¿Se puede repetir desde el repositorio?

No. Las rutas absolutas se cambiaron por `<raiz_de_trabajo>` (la carpeta de trabajo del proyecto, con `02_datos`,
`entrega_v13`, `entrega_v14` y `exposicion_2026-12`), `<carpeta_de_estudios>` (la de estos estudios, con subcarpetas
que llevan los mismos nombres que las de `analisis/ronda_2026-12-11/`; `articulo` es la fuente del artículo),
`<guiones_de_texto>` (los guiones de un recálculo independiente del texto) y `<entorno_de_texto>` (un entorno de Python
con las bibliotecas de texto). Los guiones de `nulo/` leen además `reanalisis/comun.R` y el muestreador de la entrega
anterior (`entrega_v13/calculo/c04/nulo_dos_cadenas.R`) y necesitan Rcpp; los demás necesitan la base de trabajo, los
archivos locales o las cachés de las entregas anteriores.
