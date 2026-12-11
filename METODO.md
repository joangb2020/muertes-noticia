# Método

Este documento resume el procedimiento etapa por etapa. El detalle (fuentes, permisos, conteos por sitio, reglas de
emparejamiento, extracción y lectura) está en [`docs/INSUMOS_Y_PROCEDIMIENTO.md`](docs/INSUMOS_Y_PROCEDIMIENTO.md).

## Pregunta y unidad

Para cada persona asesinada que la lista de Indepaz registra como líder social o firmante de paz, y para cada medio de
prensa digital, la celda víctima por medio vale 1 si el medio publicó al menos una nota sobre su muerte, 0 si no se
halló ninguna en las páginas que el medio indexa, y queda sin observar si el archivo del medio no cubre la ventana de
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
   consulta el archivo de Internet como segundo instrumento. Toda petición pasa por `herramientas/prensa_web.py`:
   `robots.txt` verificado para cada dirección con el agente de usuario `*`, pausa mínima de 3,5 s por sitio
   compartida entre procesos, tope de peticiones por tarea, caché en disco y bitácora. No se saltan muros de pago ni
   se inicia sesión en ningún sitio.
3. **Candidatas** (`insumos/03_candidatas/instrumento_v10/`). Una nota del índice es candidata para una víctima si cae
   en su ventana temporal y su dirección o titular cumple una regla de emparejamiento (apellido, municipio, rol u
   oficio y departamento), con prioridades. `verdad.py` fija cómo se decide el estado de cada celda.
4. **Cuerpos y lectura** (`insumos/04_cuerpos_y_lectura/`). Se bajan los cuerpos de las candidatas, se extrae el texto
   con `trafilatura`, se clasifican los párrafos (cuerpo, pie, relacionados, redes, plantilla del sitio) y se lee cada
   par nota y víctima con los dos lectores descritos abajo.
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

**Acuerdo.** Entre los lectores A y B, sobre 4 286 pares leídos por los dos, kappa de 0,85 (nota frente a no nota).
Es acuerdo entre lectores automáticos, no validez frente a una lectura humana.

## Etapa de cálculos

Todo se calcula desde `datos/base/` con `correr_calculos.py`; ver el estado de cada cálculo en el `README.md` y la
comparación con las cifras de referencia en `resultados/COMPROBACION.md`.

- **Cifras ancla** (`analisis/cifras_ancla.py`): víctimas, hechos, celdas por estado, víctimas sin nota localizada
  (cota alta: ninguna celda en 1; cota inferior: además, las once celdas observadas) y distribución de grados.
- **Red y nulo de márgenes fijos** (`analisis/red/`): grados, componente, puntos de articulación, suma de medios;
  anidamiento NODF (total, entre medios y entre víctimas), asortatividad, víctimas cubiertas solo por medios
  alternativos y coocurrencia de cada par de medios frente a un nulo que conserva el grado de cada víctima, el grado
  de cada medio en cada año y las celdas sin observar (intercambios de tipo curveball entre filas de medios, solo en
  columnas observadas en las dos filas; 2 000 redes). Lo mismo con el hecho como nodo. Modularidad de Barber sobre la
  partición de Louvain frente a 300 redes nulas. Modelos sencillos (una probabilidad, una por medio) y captura y
  recaptura.
- **Familia de modelos** (`analisis/modelos/`): M0 a M4 (logísticos con efecto de medio, sociabilidad de víctima,
  covariables y efecto de hecho, `lme4`), M4h (cobertura decidida por hecho), M5 (bloques estocásticos bipartitos,
  `sbm`, ICL), M6 (espacio latente con estimador propio de máximo a posteriori), M7 (ERGM bipartito, `ergm`) y el
  modelo bayesiano por hecho con detección imperfecta (muestreador de Gibbs propio). Cada modelo se juzga por
  bondad de ajuste con 500 redes simuladas con la máscara de celdas sin observar, y por predicción fuera de muestra.
- **Sensibilidad** (`analisis/sensibilidad/`): número de bloques del SBM, dimensión del espacio latente, decaimiento
  del término de grado del ERGM y partición de la validación cruzada.
- **Bloques** (`analisis/bloques/`): estabilidad de la partición de M5 al remuestrear hechos completos (200
  réplicas), bloques condicionados a los grados de víctima y medio, y razón de Pearson sobre grados de libertad.
- **Texto** (`analisis/texto/`): los cálculos sobre el texto de las notas requieren el corpus local, que no se
  distribuye.

Covariables de municipio (PDET, ruralidad): `datos/territorio/covariables_municipio.csv`, unidas por código DIVIPOLA.
