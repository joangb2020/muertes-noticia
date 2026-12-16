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
| `completo` | Lo anterior más lo que regenera cachés: el nulo de la familia, las cuatro cadenas de ciclos y las de la bola curva (en ese orden, antes de las tablas que las leen), la cercanía con 1 000 réplicas por hechos, la verificación exacta de las cadenas, los modelos y la sensibilidad. | horas |

Alcance: el repositorio, público, reúne el código, la base de análisis seudonimizada, resultados agregados y
documentación. Con el entorno indicado, `python reproducir.py rapido` recalcula los recuentos principales, reutiliza
las simulaciones y los resultados guardados y regenera las tablas, las figuras y los documentos. El modo `completo`
vuelve a correr además las simulaciones, la cercanía, los modelos y parte de la sensibilidad, pero tampoco recalcula
todas las cifras: la recolección, la adjudicación y algunos análisis requieren insumos locales que no se distribuyen
(ver «Etapas con archivos de trabajo» y «Sensibilidad» más abajo).

Cada guion deja su salida en `resultados/registros/` y su tiempo en `resultados/tiempos.csv` (fuera de git). Los
guiones corren uno tras otro. Un modo mal escrito, una opción desconocida o una etapa inexistente terminan con código
2 sin correr nada; si `--solo` solo selecciona etapas sin guiones en el modo pedido (por ejemplo `rapido --solo
modelos`, o `captura`, cuyos guiones son de la etapa local), el mando lo avisa y termina con código 3. Un guion ausente cuenta como falla; la única pieza que puede faltar en el modo rápido es
el documento extendido (`articulo/extendido/compilar.py`), que se anuncia como aviso y en el modo completo es falla.

## Cachés

Las 20 000 redes del nulo de ciclos y las de la bola curva viven en `resultados/cache/nulo/` (44 MB, versionadas en
el repositorio y en el comprimido de la entrega). Sus huellas SHA-256 están en `cifras/HUELLAS_CACHE.json`; `comprobar.py` las verifica
y avisa si faltan. Sin la caché, los modos `verificar` y `rapido` corren sus etapas salvo siete tablas del nulo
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

## Sensibilidad: una instantánea versionada

Las macros `sen*` del artículo salen de `resultados/cifras_generadas/cifras_sensibilidad.tex` (y su `.csv`), que
escribe `analisis/a10_sensibilidad/07_cifras_sensibilidad.py`. Ese archivo es una instantánea versionada: el modo
rápido lo lee (`cifras/escribir_cifras.py`) y no lo recalcula, y `07_cifras_sensibilidad.py` no entra al mando en
ningún modo. El motivo: 07 junta tablas de orígenes distintos (`resultados/sensibilidad/k1` a `k8`, la tabla de
estimadores de captura y los contrastes del nulo), y una de ellas, `k6_conteos_frases.csv`, incluye recuentos de la
lista con nombres que solo `06_conteos_frases.py` calcula en la etapa local. Por eso, aunque el modo completo vuelva a
correr la validación penalizada (`01_validacion_hechos_penalizada.R`), una cifra como la ganancia de K1 no cambia en el
documento hasta que se corre 07 a mano.

Se comprobó el 2026-12-15 que 07 sí corre desde los agregados versionados: con `MN_REPO` apuntando a una copia que
solo tenía esas tablas, escribió un `cifras_sensibilidad.tex` y un `.csv` idénticos (128 macros) a los versionados.
Para repetir la comprobación sin pisar la instantánea, copie a una carpeta aparte `resultados/sensibilidad/`,
`analisis/a04_captura/resultados/p3_tabla_estimadores.csv` y `analisis/a02_red/nulo_lazos/tablas/v2_03_contrastes.csv`
con la misma estructura, fije `MN_REPO` a esa carpeta, corra 07 y compare los dos archivos de
`resultados/cifras_generadas/`.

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
