# Cómo reproducir

Todo se corre desde la raíz con `python reproducir.py [verificar | rapido | completo] [--solo ETAPA ...] [--listar]`.
Requisitos: Python 3.14 con `entorno/requirements.txt` (`pip install -r entorno/requirements.txt`; la construcción
de la base suma `entorno/requirements_construccion.txt`) y R 4.6 con los paquetes de `entorno/paquetes_R.txt`
(`Rscript entorno/instalar_R.R`; Rcpp e igraph para la red, lme4 y los demás para los modelos). En Windows, Rtools 4.5
para compilar el núcleo en C++ del nulo. Rscript se toma de `MN_RSCRIPT`, del PATH o de la instalación de R de Windows;
Rcapture y LCMCR pueden ir en una biblioteca aparte indicada en `MN_RLIB_CAPTURA`.

## Modos

| Modo | Qué hace | Tiempo |
|---|---|---|
| `verificar` | Huellas de `datos/base` y de las cachés del nulo, cifras ancla, identidad de cifras (`comprobar.py`). | segundos |
| `rapido` (por defecto) | Lo anterior; flujo de lectura, kappa, dirección del error y cota con la máscara de la red; tablas del nulo recalculadas desde la caché con huella; juguete, escalera, tabla por año, red barajada y exportación del nulo; los generadores de cifras y el registro; figuras; artículo corto y extendido; `comprobar.py` y `pytest`. | unos 5 min con la caché del nulo, más la compilación de LaTeX |
| `completo` | Lo anterior más lo que regenera cachés: el nulo de la familia, las cuatro cadenas de lazos y las de la bola curva (en ese orden, antes de las tablas que las leen), la cercanía con 1 000 réplicas por hechos, la verificación exacta de las cadenas, los modelos y la sensibilidad. | horas |

Cada guion deja su salida en `resultados/registros/` y su tiempo en `resultados/tiempos.csv` (fuera de git). Los
guiones corren uno tras otro. Un guion ausente cuenta como falla; la única pieza que puede faltar en el modo rápido es
el documento extendido (`articulo/extendido/compilar.py`), que se anuncia como aviso y en el modo completo es falla.

## Cachés

Las 20 000 redes del nulo de lazos y las de la bola curva viven en `resultados/cache/nulo/` (44 MB, versionadas en
el repositorio y en el comprimido de la entrega). Sus huellas SHA-256 están en `cifras/HUELLAS_CACHE.json`; `comprobar.py` las verifica
y avisa si faltan. Sin la caché, los modos `verificar` y `rapido` recalculan todo salvo siete tablas del nulo
(`nulo_lazos_tablas`, `familia_simetrica`, `familia_actual`, `c2_escalera`, `c3_tabla_por_anio`, `c4_red_barajada`,
`c5_exportar_nulo`), que se saltan con aviso y se leen de sus salidas versionadas (`resultados/para_figuras/` y las
carpetas `tablas/` de `analisis/`). El modo completo la regenera con `analisis/a02_red/01_nulo_familia.R` y
`analisis/a02_red/nulo_lazos/v2_02_cadena.R` (semillas en su cabecera). `v2_02_cadena.R` reutiliza las cadenas que ya
están en la caché: para regenerarlas desde cero, borre `resultados/cache/nulo/` antes de correr `completo`.

## Cifras

Cada cifra del documento es una macro de `cifras/cifras.tex`, que escribe `cifras/escribir_cifras.py` desde las salidas
de los generadores (lista en su cabecera). `cifras/comparar_cifras.py` compara el registro con
`cifras/referencia_punto_cero.csv` (las 1 362 macros y las 462 cifras canónicas del documento anterior); la prueba
`pruebas/test_identidad_cifras.py` falla si alguna cambia. Las macros nuevas y las que no tienen tabla en el
repositorio están en `cifras/NUEVAS.md`.

## Etapas con archivos de trabajo

Algunos guiones leen archivos que no se publican: listas con nombres, lugares o fechas de los hechos, territorio por
municipio, o la caché de páginas de los medios. No entran al mando; sus salidas agregadas están versionadas y las
etapas siguientes las leen. `python reproducir.py --listar` los muestra con el modo «local»:

- `analisis/a01_base_y_cifra/09_brechas_error_diferencial.py` (territorio por municipio).
- `analisis/a02_red/10_replica_lasilla.R` (marco de ocho medios con identificadores).
- `analisis/a03_modelos/05_modelos_validacion.R` y `analisis/a03_modelos/modelos_dos_mascaras/guiones/` (carpeta de
  trabajo de los modelos con validación cruzada).
- `analisis/a04_captura/guiones/` (matrices de captura por víctima).
- `analisis/a05_masacres/`, `analisis/a06_anios/`, `analisis/a07_texto_y_grupos/` (bases con lugares y fechas, texto
  de las notas). Los generadores `g12_cifras.py` y `m14_cifras.py` se leen por su salida (`cifras_grupos.tex`,
  `cifras_masacres.tex`).

En esos guiones la carpeta de trabajo aparece como `<raiz_de_trabajo>`.
