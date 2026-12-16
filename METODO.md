# Método

Este documento resume el procedimiento etapa por etapa. El detalle (fuentes, permisos, conteos por sitio, reglas de
emparejamiento, extracción y lectura) está en [`docs/INSUMOS_Y_PROCEDIMIENTO.md`](docs/INSUMOS_Y_PROCEDIMIENTO.md).

## Pregunta y unidad

Para cada persona asesinada que la lista de Indepaz registra como líder social o firmante de paz, y para cada medio de
prensa digital, la celda víctima por medio vale 1 si el protocolo localizó al menos una nota del medio sobre su muerte (no se
afirma nada sobre lo que el medio publicó y no se halló), 0 si no se halló ninguna en las páginas que el medio indexa, y queda sin observar si el archivo del medio no cubre la ventana de
la víctima. El núcleo del análisis son 2024 y 2025 con once medios nacionales: 418 víctimas, 398 hechos y 4 598
celdas (1 075 con nota, 3 268 en cero, 255 sin observar). La red bipartita víctima por medio se forma con las celdas
en 1; las celdas sin observar se tratan como faltantes y nunca como cero.

## Etapas de insumos

1. **Lista de Indepaz** (`insumos/01_lista_indepaz/`). Se bajan las páginas y PDF públicos de Indepaz por año, se
   extraen las tablas nominales, se unifican en una fila por víctima, se marcan duplicados y se agrupan las víctimas
   de un mismo hecho. Las copias crudas y la tabla con nombres no salen de la máquina; entra su manifiesto de
   direcciones públicas y huellas.
2. **Mapas del sitio** (`insumos/02_mapas_del_sitio/`). Para cada medio se recorren los índices de páginas que el
   propio medio publica (mapas del sitio diarios o mensuales) en el periodo de estudio. Cuando el índice falta, se
   consulta el archivo de Internet como segundo instrumento. Toda petición de páginas posterior al 27 de noviembre de
   2026 pasa por `herramientas/prensa_web.py` (las excepciones, con su cortesía, están en
   [`docs/CONSULTAS.md`](docs/CONSULTAS.md), sección 1.8: los mapas del núcleo de 2024 y 2025, bajados antes con `curl`,
   los de 2025 con 1,2 s de pausa; y los catálogos externos GDELT y Media Cloud, consultados por sus servicios). La librería:
   `robots.txt` verificado para cada dirección con el agente de usuario `*`, pausa mínima de 3,5 s por sitio
   compartida entre procesos, tope de peticiones por tarea, caché en disco y bitácora. No se saltan muros de pago ni
   se inicia sesión en ningún sitio.
3. **Candidatas** (`insumos/03_candidatas/instrumento_v10/`). Una nota del índice es candidata para una víctima si cae
   en su ventana temporal y su dirección o titular cumple una regla de emparejamiento (apellido, municipio, rol u
   oficio y departamento), con prioridades. `verdad.py` fija cómo se decide el estado de cada celda.
4. **Cuerpos y lectura** (`insumos/04_cuerpos_y_lectura/`). Se bajan los cuerpos de las candidatas, se extrae el texto
   con `trafilatura`, se clasifican los párrafos (cuerpo, pie, relacionados, redes, plantilla del sitio) y se lee cada
   par nota y víctima con el lector A; el lector B lee los pares de primera pasada y extra y los de la búsqueda ampliada
   que tienen el nombre de la víctima en el cuerpo (4 286 de 17 539 en el núcleo).
5. **Adjudicación y cierre** (`insumos/05_adjudicacion_y_cierre/`). Los desacuerdos entre los dos lectores van a un
   adjudicador; luego se cierran las celdas y se arma la base. La lectura dirigida es una segunda pasada sobre celdas
   que decidían la cifra central.
6. **Base** (`insumos/06_base/ampliada_v12/`). La ampliación lee todas las candidatas pendientes del núcleo, recupera
   un mapa diario caído, aplica la regla de festivos y suma las notas de El Heraldo de 2024 halladas en el archivo de
   Internet. Su salida es `datos/base/`.

## Instrumento de lectura

Toda la lectura de notas es automática. Ninguna persona leyó las notas, salvo cinco ejemplos ilustrativos.

- **Lector A, de reglas** (`codificacion_v10/c03_codificador_A.py`): nombre de la víctima por posición con clave
  fonética o razón de Levenshtein de 85 o más, lista de nombres de pila, léxico de muerte, rol y lugar. Devuelve un
  código y los campos en que se apoya.
- **Lector B, modelo de lenguaje local** (`codificacion_v10/c04_codificador_B.py`, `b_modelo.py`): `qwen3:8b` servido
  con Ollama 0.40.18 (huella del modelo 500a1f067a9f), razonamiento apagado, temperatura 0, semilla fija 20261127,
  `top_k` 1, contexto de 16 384, salida con esquema JSON fijo (`prompts/b_v3_esquema.json`) y versión de instrucción
  `b_v3` (`prompts/b_v3_sistema.md`, huella 297fab8f1f). Es ciego: recibe el texto limpio de la nota y la ficha de la
  víctima (con las otras víctimas del mismo departamento a 30 días o menos), y no ve el código de A, la regla ni la
  celda.
- **Adjudicador de desacuerdos, un segundo modelo de lenguaje**: `claude-opus-5-5`; los 51 pares de la lectura
  dirigida se adjudicaron con `claude-fable-5-2` (de ellos solo cambiaron a 1 cuatro celdas regionales y ninguna del
  núcleo). Recibe cada desacuerdo en un lote con el texto limpio numerado, la ficha de la víctima y los dos códigos
  rotulados P y Q al azar (semilla fija), sin saber de qué lector viene cada uno; la clave está en otra carpeta que no
  ve. Debe citar el número del párrafo que decide y dar un motivo sin nombres. Instrucciones:
  `codificacion_v10/prompts/adjudicador_v1.md` y las plantillas de lote `instruccion_adjudicador*.md` de las etapas 5
  y 6.

La adjudicación no tiene guion que la repita: corrió como lectura de un modelo de lenguaje sobre los lotes. Se
conservan sus entradas (los lotes, fuera del repositorio porque llevan texto de las notas), su instrucción (en este
repositorio) y sus salidas; la huella SHA-256 de cada lote, respuesta y clave está en
`insumos/05_adjudicacion_y_cierre/MANIFIESTO_adjudicacion.csv` (376 archivos). Lo que se repite con guion es la unión de las respuestas con la base
(`cierre_v10/f4_unir.py`, `ampliada_v12/a8_unir.py`, con el argumento `--modelo`).

**Acuerdo.** Entre los lectores A y B, sobre los 4 286 pares del núcleo con los dos códigos (incluye 133 del archivo
de Internet), kappa de 0,85 (nota frente a no nota) y 0,67 con los cuatro códigos. Es acuerdo entre lectores
automáticos, no validez frente a una lectura humana. El lector B no lee las candidatas de la búsqueda ampliada sin el
nombre de la víctima en el cuerpo: esas reciben 0 o X por la confirmación del cuerpo del instrumento
(`confirmar_por_cuerpo`), no por el lector A. Lo calcula `analisis/a01_base_y_cifra/06b_kappa.py` (intervalos por remuestreo de hechos: 0,801 a 0,894 y
0,584 a 0,763); un fragmento corto que lo repite
está en [`docs/INSTRUMENTO_DE_LECTURA.md`](docs/INSTRUMENTO_DE_LECTURA.md), sección 9.

## Etapa de cálculos

El repositorio, público, reúne el código, la base de análisis seudonimizada, resultados agregados y documentación. Con
el entorno indicado, `python reproducir.py rapido` recalcula los recuentos principales desde `datos/base/`, reutiliza
las simulaciones y los resultados guardados y regenera las tablas, las figuras y los documentos. La recolección, la
adjudicación y algunos análisis requieren insumos locales que no se distribuyen. El alcance de cada etapa se detalla
en [`docs/REPRODUCIR.md`](docs/REPRODUCIR.md); la comparación con las cifras de referencia está en
`resultados/COMPARACION_CIFRAS.md` (la tabla anterior, `resultados/COMPROBACION.md`, es histórica).

- **Cifras ancla** (`analisis/a01_base_y_cifra/cifras_ancla.py`): víctimas, hechos, celdas por estado, víctimas sin nota localizada
  (cota alta: ninguna celda en 1; cota inferior: además, las once celdas observadas) y distribución de grados.
- **Red y nulo de márgenes fijos** (`analisis/a02_red/margenes_fijos/`): grados, componente, puntos de articulación, suma de medios;
  anidamiento NODF (total, entre medios y entre víctimas), asortatividad, víctimas cubiertas solo por medios
  alternativos y coocurrencia de cada par de medios frente a un nulo que conserva el grado de cada víctima, el grado
  de cada medio en cada año y las celdas sin observar (intercambios de tipo curveball entre filas de medios, solo en
  columnas observadas en las dos filas y del mismo año; 2 000 redes). El muestreador no es una cadena con
  calentamiento: cada red nula parte de la matriz observada y recibe 400 pasos por año, y las redes son reinicios
  independientes. Lo mismo con el hecho como nodo. Esta etapa es exploratoria: el nulo de referencia del artículo es
  la cadena de ciclos del reanálisis, con la bola curva como comprobación (`docs/estudios/2026-12-11/NULO_DE_LA_RED.md`). Modularidad: la partición sale de Louvain (`igraph`) sobre la red
  bipartita tratada como red de un modo, que optimiza la modularidad de Newman; sobre esa partición se evalúa la
  modularidad bipartita de Barber (observado con 20 semillas, se informa la semilla 1; nulo de 300 redes con una
  semilla). Modelos sencillos (una probabilidad, una por medio) y captura y recaptura.
- **Familia de modelos** (`analisis/a03_modelos/modelos/`): M0 a M4 (logísticos con efecto de medio, sociabilidad de víctima,
  covariables y efecto de hecho, `lme4`), M4h (cobertura decidida por hecho), M5 (bloques estocásticos bipartitos,
  `sbm`, ICL), M6 (espacio latente con estimador propio de máximo a posteriori), M7 (ERGM bipartito, `ergm`) y el
  modelo bayesiano por hecho con detección imperfecta (muestreador de Gibbs propio). Cada modelo se juzga por
  bondad de ajuste con 500 redes simuladas con la máscara de celdas sin observar, y por predicción fuera de muestra.
- **Sensibilidad** (`analisis/a03_modelos/sensibilidad/`): número de bloques del SBM, dimensión del espacio latente, decaimiento
  del término de grado del ERGM y partición de la validación cruzada.
- **Bloques** (`analisis/a03_modelos/bloques/`): estabilidad de la partición de M5 al remuestrear hechos completos (200
  réplicas), bloques condicionados a los grados de víctima y medio, y razón de Pearson sobre grados de libertad.
- **Texto** (`analisis/a07_texto_y_grupos/texto/`): los cálculos sobre el texto de las notas requieren el corpus local, que no se
  distribuye.

Covariables de municipio (PDET, ruralidad): `datos/territorio/covariables_municipio.csv`, unidas por código DIVIPOLA.
