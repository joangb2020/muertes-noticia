# Cómo se hizo la base: de la lista pública a la matriz víctima por medio

Este documento responde a «¿cómo se pasó de la lista de Indepaz a la matriz víctima por medio, etapa por etapa, con qué
reglas, cuántos casos entran y salen de cada etapa, y cómo se comprueba?». Describe lo que hace el código de
`insumos/` (abierto y leído línea por línea); donde un documento anterior dice otra cosa, la diferencia está en la última
sección. Las cifras son del núcleo (2024 y 2025, once medios) salvo que se diga otra cosa. Para las consultas de red
exactas ver [CONSULTAS.md](CONSULTAS.md); para la lectura, [INSTRUMENTO_DE_LECTURA.md](INSTRUMENTO_DE_LECTURA.md); para
las columnas, [DICCIONARIO_DE_DATOS.md](DICCIONARIO_DE_DATOS.md).

**Advertencia de repetición.** Las copias de los guiones de `insumos/` apuntan a la raíz de trabajo original
(`RAIZ = <raiz_de_trabajo>`) y necesitan la caché local de páginas, que no se distribuye: no corren tal cual
desde este repositorio. Su lógica de cálculo es la de los guiones que produjeron la base (se compararon byte a byte;
solo cambian la raíz, comentarios y rótulos, y el nombre de una función interna del ciclo de lectura). Lo que sí corre
desde aquí es la etapa de cálculos, que lee `datos/`.

## Diagrama de flujo con conteos

```mermaid
flowchart TD
  L["Lista de Indepaz 2024 y 2025<br/>430 filas (líderes 360, firmantes 70)"] -->|"12 duplicados líder y firmante retirados"| V["418 víctimas<br/>348 líderes, 70 firmantes"]
  V -->|"misma fecha y municipio"| H["398 hechos<br/>386 de una víctima, 12 colectivos"]
  M["11 medios del marco"] --> C["Catálogos: mapas del sitio, canales y entradas WordPress<br/>unas 840 000 filas en 2024 y 2025<br/>+ 17 483 direcciones de El Heraldo 2024 del archivo de Internet"]
  V --> K["Celdas víctima por medio<br/>418 x 11 = 4 598"]
  C --> P["Candidatas: 21 477 pares sobre 6 539 notas<br/>primera pasada 4 027, extra 1 111,<br/>ampliada prioridad 1 a 3: 13 447, archivo de Internet 2 892"]
  P -->|"bajadas y extraídas"| R["17 539 pares leídos<br/>(lector A o confirmación del cuerpo en todos)"]
  R -->|"primera pasada, extra, ampliadas con nombre en el cuerpo, archivo"| B["4 286 pares con lector B"]
  R -->|"ampliadas sin nombre en el cuerpo"| CU["12 704 pares decididos por la confirmación del cuerpo (0 o X)"]
  R -->|"copia del archivo de Internet sin B"| WA["549 pares con solo el código de A"]
  B --> AC["3 517 acuerdos A = B"]
  B --> DS["769 desacuerdos"]
  DS --> AD["390 adjudicados<br/>(+4 del archivo de Internet)"]
  DS --> PE["356 sin adjudicar + 19 del archivo sin código"]
  K --> E["Estado de cada celda"]
  AC --> E
  AD --> E
  CU --> E
  WA --> E
  E --> U1["1 075 con nota (1)"]
  E --> Z1["2 193 cero leído"]
  E --> Z2["975 cero sin candidatas"]
  E --> Z3["100 cero por corte"]
  E --> N1["209 sin archivo"]
  E --> N2["46 sin decidir"]
  U1 --> RED["Red bipartita: 1 075 aristas sobre 4 343 celdas observadas (densidad 0,248)<br/>64 víctimas sin nota localizada; cota inferior 28"]
```

La misma información en tabla, con su comprobación:

| Paso | Entra | Sale | Cómo se comprueba |
|---|---|---|---|
| Lista | 430 filas de 2024 y 2025 | 418 víctimas (12 filas retiradas) | `datos/base/victimas_v10.csv`, filtro `anio` 2024 o 2025 |
| Hechos | 418 víctimas | 398 hechos (12 con dos o más víctimas, 32 víctimas en ellos) | `id_hecho` distintos; `resultados/red_base_red.txt` |
| Medios | | 11 del marco | `datos/base/medios_v10.csv`, `marco == "once medios"` |
| Celdas | 418 × 11 | 4 598 | `celdas_v10.csv` del núcleo |
| Candidatas | catálogos de 2024 y 2025 | 21 477 pares, 6 539 notas | `pares_v10.csv` del núcleo |
| Lectura | 21 477 pares | 17 539 leídos; 3 938 sin leer (2 210 del archivo de Internet no bajados; de los otros 1 728: 1 372 en celdas que ya tenían un 1, 255 en celdas sin archivo, 96 en ceros por corte y 5 en celdas sin decidir; los 7 pares con texto descargado sin leer están dentro de estos 1 728) | columna `leida` |
| Lector B | 17 539 | 4 286; los otros 13 253 sin segundo lector (12 704 por la confirmación del cuerpo y 549 del archivo de Internet con solo A; código final 13 222 en 0 y 31 en X) | `codigo_B` no vacío |
| Desacuerdos | 4 286 | 769 (A ≠ B) | `codigo_A != codigo_B` |
| Adjudicación | 769 | 390 vigentes (+4 del archivo) | `fuente_codigo == "adjudicado"` |
| Celdas | 4 598 | 1 075 / 2 193 / 975 / 100 / 209 / 46 | `codigo_celda`; `python comprobar.py` |
| Cifra central | 418 víctimas | 64 sin ningún 1; 28 de ellas con sus once celdas observadas | `analisis/a01_base_y_cifra/cifras_ancla.py` |

## Etapa 1. La lista de Indepaz (`insumos/01_lista_indepaz/indepaz/`)

- **Entrada.** Página pública de Indepaz con seis tablas (líderes y firmantes de 2024, 2025 y 2026), bajada el 27 de
  noviembre de 2026; para otros años, páginas anuales y PDF (tabla de fuentes en
  [INSUMOS_Y_PROCEDIMIENTO.md](INSUMOS_Y_PROCEDIMIENTO.md), sección 2.2). Manifiesto de direcciones, bytes y SHA-256:
  `insumos/01_lista_indepaz/MANIFIESTO_crudos_indepaz.csv`.
- **Guiones.** `correr_todo.py` corre en orden `00_descubrir.py` (recorre los mapas del sitio de Indepaz), `01_bajar_listas.py`,
  `02_parsear_html.py`, `03_parsear_pdf.py`, `04_unificar.py` (reglas en `reglas_v9.py`), `05_reproducir_v9.py`,
  `06_exportar.py` y `07_validar_fechas_2016.py`.
- **Reglas exactas** (`04_unificar.py`):
  - Por año se elige la lista publicada más reciente que cubre el año completo.
  - **Rol** = la tabla en que aparece la persona. **Identificador** = `L` o `F` + año + `_` + consecutivo de tres
    cifras dentro de año y rol.
  - **Fecha**: día y mes según qué posición pasa de 12; año de dos dígitos + 2000; en listas anuales el año se fuerza al
    de la tabla. Con formato mezclado y ambos números ≤ 12, se elige la lectura que respeta el orden cronológico entre
    filas vecinas.
  - **Lugar**: departamento contra GeoNames (coincidencia aproximada con corte 0,6); municipio contra las unidades de
    segundo nivel del departamento (igualdad o aproximada 0,85), luego lugares poblados, y un segundo paso con alias y
    corte 0,8. DIVIPOLA del código de GeoNames. Coordenadas de la cabecera municipal; distancias haversine entre
    cabeceras; región por departamento.
  - **Sexo**: del primer nombre (listas cerradas y terminación), o `ND`.
  - **Duplicados**: (a) firmante y líder del mismo año y municipio, fechas a tres días o menos y dos o más palabras del
    nombre en común: queda el firmante con `tambien_lider = 1`; (a2) mismo nombre completo normalizado en las dos tablas
    del mismo año y municipio, a cualquier distancia de fechas: igual; (b) mismo rol, municipio, fechas a siete días o
    menos, mismo primer nombre y dos palabras en común: queda la primera. En el núcleo: 11 filas por la regla (a) y una
    por la (a2).
  - **Hecho**: dentro de cada año, clave = fecha y municipio normalizado; `id_hecho = año × 1000 + orden`.
- **Salida.** `02_datos/intermedios/victimas_2016_2026.csv` (fuera del repositorio; los nombres van en un archivo
  `LOCAL`) y, en la base, `victimas_v10.csv` y `hechos_v10.csv`.
- **Conteos.** 430 filas en 2024 y 2025 (2024: 173 líderes y 31 firmantes; 2025: 187 y 39); 418 víctimas; 398 hechos.
- **Casos límite.** Una fila de 2024 con el año mal tecleado (se usa el de la tabla); el duplicado (a2) con fechas
  separadas por meses (se trató como la misma persona porque la prensa local describe una sola muerte); dos víctimas fuera
  del núcleo sin coordenadas (una fuera de Colombia).
- **Cómo comprobarlo.** `ver_lista_indepaz.R` muestra la lista; la comparación de las tablas del 11 y del 27 de noviembre
  dio las mismas filas y campos.

## Etapa 2. Los medios y el marco

- **Decisión.** Once medios nacionales con archivo recorrible (lista en [GLOSARIO.md](GLOSARIO.md), entrada «Marco»);
  Pulzo queda fuera por mapa truncado; ocho medios (tres diarios regionales, cuatro periódicos locales y Radio Nacional,
  de alcance nacional) forman una capa regional aparte, con alcance y protocolo de búsqueda propios. Ver
  [DECISIONES.md](DECISIONES.md), D2.
- **Salida.** `medios_v10.csv`.

## Etapa 3. Catálogos de cada medio (`insumos/02_mapas_del_sitio/`, `insumos/06_base/ampliada_v12/a3*.py`)

- **Entrada.** Mapas del sitio diarios, mensuales o en hojas; canales mensuales e interfaz pública de entradas de
  WordPress; para El Heraldo antes del 6 de septiembre de 2024, el índice del archivo de Internet. Plantillas exactas de
  dirección, periodos y huecos en [CONSULTAS.md](CONSULTAS.md).
- **Periodo.** Para las víctimas de un año, del 29 de diciembre del anterior al 21 de enero del siguiente (2024: 390
  días; 2025: 389), para que la ventana de toda víctima quede dentro.
- **Salida.** Un CSV por medio con dirección, fecha, fuente de la fecha, titular si lo trae y pieza del mapa; en los
  diarios, un registro por día pedido (respuesta y número de direcciones). Fuera del repositorio (la dirección lleva el
  titular).
- **Conteos.** Del orden de 12 000 a 78 000 filas por medio y año en los medios grandes, unas 840 000 en total entre 2024
  y 2025 (tabla por medio en [INSUMOS_Y_PROCEDIMIENTO.md](INSUMOS_Y_PROCEDIMIENTO.md), sección 4.3).

## Etapa 4. Qué días están observados

- **Regla** (`insumos/03_candidatas/instrumento_v10/instrumento.py`, `cobertura` y `ventana_cubierta`): en los medios con
  mapa diario, un día está cubierto si su mapa respondió 200 con filas. Fuera de los tres medios con listado completo
  (Las2orillas, Colombia Informa, Verdad Abierta), un día es **hueco por volumen** si tiene menos del 20 % de la mediana
  móvil centrada de nueve semanas del mismo día de la semana (mínimo cuatro semanas), siempre que esa mediana sea 10 o
  más y la mediana general del medio sea 10 o más. Una celda está observada (`obs_estricta`) solo si **todos** los días de
  `[t − 3, t + 21]` están cubiertos.
- **Regla de festivos** (`insumos/06_base/ampliada_v12/festivos.py`): en La Silla Vacía, Vanguardia y Blu Radio, una celda
  de 2024 o 2025 sin archivo pasa a observada si todos sus días sin cubrir son huecos por volumen con el mapa bien bajado
  y además festivos (lista fija de 38 fechas) o de la temporada del 24 de diciembre al 12 de enero. Cambio queda fuera
  porque no hubo con qué contrastar. Por qué: en esos días el archivo de Internet no tenía ninguna nota que el mapa no
  tuviera (0 de 303). Efecto: 72 celdas del núcleo (`tipo_hueco = "regla_volumen"`).
- **El Heraldo antes del 6 de septiembre de 2024**: sin mapa diario; ver etapa 8.
- **Conteos.** 209 celdas del núcleo sin archivo: El Heraldo 151, Caracol 23, Cambio 21, Blu 11 y menos de cinco en cada
  uno de tres alternativos.

## Etapa 5. Candidatas (`insumos/03_candidatas/instrumento_v10/`)

- **Entrada.** Víctimas con nombre (archivo local) y catálogos. El instrumento solo usa el **slug** (último segmento de la
  dirección) y el **titular** del catálogo, normalizados (sin tildes, minúsculas, solo letras y dígitos), nunca las
  carpetas de la ruta.
- **Ventana.** Fecha de la nota en `[t − 3, t + 21]`. Orden de la fecha: la de la página ya leída; la de publicación del
  mapa con su zona pasada a Bogotá; la de la ruta (`/AAAA/MM/DD/`, en Caracol, Infobae, El Heraldo y Vanguardia); el día
  pedido del mapa diario; la fecha del mapa. Donde la fecha sin página no es fiable (menos del 95 % de coincidencia exacta
  con 20 o más notas leídas), entran como «fecha por confirmar» las notas justo fuera: un día a cada lado si falla por un
  día, hasta 30 días más si la fuente es la última modificación.
- **Primera pasada**: exige una palabra de muerte o violencia del léxico `VIOL10` y una de tres reglas: **N** (dos o más
  tokens del nombre, uno que no sea nombre de pila, contiguos en el slug o el titular, o con un segundo ancla de rol núcleo
  o municipio); **P** (el municipio de la víctima, con control de departamento y de homónimos); **R** (un rol núcleo o
  genérico y el departamento o la subregión de la víctima). Una coincidencia es cierta o ambigua (rol solo genérico, otro
  departamento nombrado, municipio homónimo sin departamento, nombra a otra víctima, más víctimas posibles que las que dice
  la nota). Las ambiguas se leen.
- **Extra**: violencia y municipio sin rol (si una celda junta más de cinco, se considera ciudad grande y no se leen);
  apellido raro (en menos del 0,05 % de las direcciones del año) con rol y violencia; fecha por confirmar.
- **Búsqueda ampliada**: notas con el léxico amplio de violencia y un ancla, en cinco prioridades (1 apellido; 2
  municipio o lugar detallado; y, solo si la nota no nombra ningún municipio, 3 rol núcleo, 4 otro oficio, 5 departamento
  o subregión). Solo cuentan para la celda las prioridades 1 a 3; las 4 y 5 se leen en una muestra de 300 direcciones por
  año (semilla `20261127 + año`, estratos por medio, asignación proporcional) para estimar lo que se pierde con el
  estimador de Horvitz-Thompson (`verdad.py`, `tasa_omitida`).
- **Reglas, léxicos y ejemplos inventados**: [CONSULTAS.md](CONSULTAS.md), sección de candidatura.
- **Conteos.** 21 477 pares sobre 6 539 notas: primera pasada 4 027 (N 972, todas ciertas; P 632, 345 ciertas; R 2 423,
  289 ciertas), extra 1 111, ampliada 13 447 (prioridad 1: 1 783; 2: 1 162; 3: 10 502), archivo de Internet 2 892.
- **Comprobación.** `pytest` recoge 93 pruebas en `tests/`: 75 pasan, 12 se omiten porque faltan los datos de la
  versión 9 y **6 fallan** (en una réplica del 11 de diciembre de 2026: los nombres ficticios de algunas pruebas dejaron
  de coincidir entre la ficha y el texto de prueba). Pruebas (regresión con la versión anterior, correcciones, fechas reales, ampliada y
  verdad).

## Etapa 6. Cuerpos (`insumos/04_cuerpos_y_lectura/codificacion_v10/c01*`, `c02*`)

- Cada candidata se baja con la librería de descarga (caché por dirección; [CONSULTAS.md](CONSULTAS.md)), se extrae el
  texto con `trafilatura`, se asigna un papel a cada párrafo, se marcan las notas de pago y se toma la fecha de
  publicación. Detalle en [INSTRUMENTO_DE_LECTURA.md](INSTRUMENTO_DE_LECTURA.md), sección 2.
- **Conteos.** De los 17 539 pares leídos: 14 729 con cuerpo, 2 148 solo con titular (notas de pago) y 662 con el cuerpo
  de la copia del archivo de Internet.

## Etapa 7. Lectura (`c03`, `c07d`, `c04`, `c07_ciclo.py`, `c07b_pares.py`)

- Lector A en todos los pares leídos; confirmación por el cuerpo en las ampliadas; lector B en primera pasada, extra y
  ampliadas con el nombre en el cuerpo. El ciclo de lectura deja de leer una celda al hallar un 1 provisional. Detalle en
  [INSTRUMENTO_DE_LECTURA.md](INSTRUMENTO_DE_LECTURA.md).
- **Conteos.** 17 539 leídos; 4 286 con B; 3 517 acuerdos; 769 desacuerdos; 13 253 sin B: 12 704 pares decididos por la
  confirmación del cuerpo y 549 de la copia del archivo de Internet con solo el código de A (1 764 de los 13 253 leídos
  solo con el titular).

## Etapa 8. El Heraldo de 2024 por el archivo de Internet (`insumos/04_cuerpos_y_lectura/wayback_heraldo_v12/`, `a10*`)

- Índice de capturas (CDX) por prefijo de sección → 17 483 direcciones del periodo → mismo instrumento de candidatas →
  copias archivadas sin la barra del archivo (sufijo `id_`) → misma lectura (A, B en 133 pares, adjudicación de 4).
- **Regla asimétrica** (`a9_base_ampliada.py`, gancho `_HERALDO`): un par con código final 1 dentro de la ventana vuelve 1
  la celda; no hallar la nota nunca da cero: la celda sigue `NA_sin_archivo` con `cobertura_segundo = 0,62` y
  `tipo_hueco = "migracion"`. Por qué: el archivo guarda del 62 % al 67 % de lo que el medio publicaba.
- **Conteos.** 2 892 pares, 682 leídos, 40 con código 1, 33 celdas a 1, 110 celdas sin archivo con cobertura anotada,
  2 229 pares sin código final.
- **Consecuencia.** Entre las celdas de El Heraldo de 2024 anteriores al 6 de septiembre, las observadas son todas 1: la
  máscara depende del resultado en ese segmento ([LIMITES_Y_VALIDEZ.md](LIMITES_Y_VALIDEZ.md), sección 6).

## Etapa 9. Adjudicación y tres versiones de la base

- **Adjudicación** ciega de desacuerdos por un segundo modelo de lenguaje
  ([INSTRUMENTO_DE_LECTURA.md](INSTRUMENTO_DE_LECTURA.md), sección 7).
- **Versión cerrada** (`cierre_v10/f5_base.py`, 1 de diciembre de 2026): primera base completa. Núcleo: 77 sin nota, 966
  unos, 1 319 ceros por corte.
- **Lectura dirigida** (`dirigida_v12/`): sobre las 77 víctimas sin nota, se bajaron y leyeron todas las ampliadas sin leer
  de sus celdas en cero por corte (bloque B: 380 celdas, 1 978 pares) y los pendientes de sus celdas sin decidir (bloque
  D: 10 celdas, 45 pares). Resultado: 65 sin nota.
- **Versión ampliada** (`ampliada_v12/a1_conjuntos.py`, `a9_base_ampliada.py`, 3 de diciembre de 2026): (1) pares sin
  leer cuya nota ya tenía texto (colaterales: 3 663 pares); (2) la regla de festivos; (3) todas las candidatas pendientes
  de las celdas en cero por corte y sin decidir del núcleo (1 136 celdas, 5 725 pares); un mapa diario recuperado; y El
  Heraldo de 2024 por el archivo. Resultado: 64 sin nota, 1 075 unos, 100 ceros por corte.
- Las columnas `lectura_dirigida` y `lectura_otras` de celdas y pares dicen qué tanda tocó cada una; `comparacion_*.csv`
  lista las celdas que cambian entre versiones, con controles de que ninguna cambia sin marca.

## Etapa 10. Estado de cada celda (`cierre_v10/base_comun.py`, `celdas_completas`; `instrumento_v10/verdad.py`)

La regla exacta, en orden de precedencia, está en [DICCIONARIO_DE_DATOS.md](DICCIONARIO_DE_DATOS.md), sección «Los
estados de celda». En breve: 1 si alguna candidata es 1 en ventana (aunque la ventana no esté observada); sin archivo si
la ventana no está observada; sin decidir si queda una candidata de primera pasada o extra sin resolver; cero leído si
todas las candidatas hasta la prioridad 3 se leyeron sin 1; cero sin candidatas si no hubo ninguna; cero por corte en el
resto. `z_corte` es la variable de la red.

**Conteos del núcleo**: 1 075 / 2 193 / 975 / 100 / 209 / 46.

## Etapa 11. La red y la cifra central (`analisis/`)

- `analisis/a02_red/margenes_fijos/01_base_red.R` arma la matriz 11 × 418 con `z_corte` y la guarda; las celdas sin observar son NA.
- Cifra central (`analisis/a01_base_y_cifra/cifras_ancla.py`): víctimas sin ninguna celda en 1 = 64 (15,3 %); de ellas, sin ninguna celda
  sin observar = 28 (6,7 %). 91 víctimas tienen nota en un solo medio y 43 en seis o más.
- Comprobación: `python comprobar.py` verifica las huellas de `datos/base/` y las cifras ancla.

## Qué se repite y qué no

| Etapa | Se repite desde el repositorio | Requiere |
|---|---|---|
| Lista | no | red (y los sitios cambian) o las copias locales |
| Catálogos | no | red (y los sitios cambian) |
| Candidatas, cuerpos, lector A, verdad por celda, base | no | la caché local de páginas y los catálogos guardados; con ellos, sí, sin red |
| Lector B | no | Ollama con `qwen3:8b` (misma huella) y corrida en serie |
| Adjudicación | no | no es determinista; sus respuestas quedaron guardadas con huella |
| Cifras ancla, red, modelos, sensibilidad, bloques | **sí** | Python 3.14, R 4.6.2 y paquetes de `entorno/` |
| Texto | no | el corpus local |

## Diferencias entre documentos y código

Vale el código. Diferencias halladas al documentar. Las filas que citan `docs/INSUMOS_Y_PROCEDIMIENTO.md` quedaron
corregidas en ese documento el 11 de diciembre de 2026; se conservan aquí como registro de qué decía antes.

| Documento | Dice | El código hace |
|---|---|---|
| `docs/INSUMOS_Y_PROCEDIMIENTO.md` 7.1 y libro de códigos | `id_nota` es el SHA-1 de la dirección con esquema https | La dirección canónica no lleva esquema: `host + ruta` (`cv_comun.py`, `url_canonica`) |
| `docs/INSUMOS_Y_PROCEDIMIENTO.md` 7.3 | Las fechas con hora se pasan a la hora de Bogotá antes de cortar al día | En el corpus nacional se toman los diez primeros caracteres sin convertir zona (`prensa_web.fecha_publicacion`); solo el instrumento de candidatas y la capa regional convierten |
| `docs/INSUMOS_Y_PROCEDIMIENTO.md` 7.4 | Pago: `isAccessibleForFree` falso o meta «locked» o «metered» | En la capa nacional: `isAccessibleForFree` falso o clase exacta `paywall`; «locked» y «metered» solo en la capa regional |
| `docs/INSUMOS_Y_PROCEDIMIENTO.md` 7.4 | 14 736 pares leídos con cuerpo | 14 736 pares tienen cuerpo; entre los leídos son 14 729 (7 pares con texto no están marcados como leídos) |
| `docs/INSUMOS_Y_PROCEDIMIENTO.md` 8.2 | Una ampliada sin el nombre en el cuerpo queda con el código de A | Queda con el código de la confirmación del cuerpo del instrumento (`fuente_codigo = "cuerpo"`) |
| `docs/INSUMOS_Y_PROCEDIMIENTO.md` 8.3 | El adjudicador eligió A en 235, B en 116 y otro en 45 | Esos 396 incluyen 6 adjudicaciones que ya no definen el código final; sobre los 390 vigentes: 232, 113 y 45 |
| `docs/INSUMOS_Y_PROCEDIMIENTO.md` 8.3 | Partición reservada de 476 pares | 474 pares de evaluación |
| `docs/INSUMOS_Y_PROCEDIMIENTO.md` 8.4 | Lectura humana diseñada de 60 pares, 8 hechos, dos lectores | El diseño en el código (`c08_muestra_lectura.py`) es de 280 pares, 15 de reserva y 80 ausencias; ninguno se ha leído |
| `docs/INSUMOS_Y_PROCEDIMIENTO.md` 6.3 y 9.2 | El cero por corte son ampliadas sin leer | También ampliadas leídas con X o en desacuerdo y ampliadas no registradas por el ciclo de lectura |
| `insumos/03_candidatas/instrumento_v10/verdad.py`, cabecera | Sin candidatas: «falla de la búsqueda, no un 0» | La base lo cuenta como 0 en `z_corte` por decisión declarada en `base_comun.py`; `z_estricta` lo deja vacío |
| `libro_de_codigos_v10.md` | B codifica todos los pares leídos; X va a lectura humana; se codifica todo par propuesto | Ver [INSTRUMENTO_DE_LECTURA.md](INSTRUMENTO_DE_LECTURA.md), sección 12 |
| `insumos/03_candidatas/instrumento_v10/correr.py`, comentario de `candidatas_ampliadas` | Prioridades 1 apellido, 2 municipio, 3 oficio, 4 departamento | `instrumento.py`: 3 rol núcleo, 4 oficio, 5 departamento o subregión |
| `insumos/06_base/ampliada_v12/a9_base_ampliada.py` | Escribe `comparacion_resumen.json` | Tres de las cuatro claves renombradas en la copia distribuida siguen con su nombre original en el guion |
| `insumos/05_adjudicacion_y_cierre/cierre_v10/f4_unir.py` | Texto fijo con que registra al adjudicador | Los registros guardados llevan otro texto: el guion se limpió al copiarlo |
| `insumos/04_cuerpos_y_lectura/codificacion_v10/c12_prioridad.py` | Solo las ampliadas con el nombre en el cuerpo van a B | 15 ampliadas del núcleo sin el nombre en el cuerpo tienen código B |
| `resultados/COMPROBACION.md` | Tiempo del nulo por víctima 70 s; «semilla por defecto del guion» | `tiempos.csv` registra 78,9 s; el mando pasa la semilla 20261210 de forma explícita |
| `analisis/a02_red/margenes_fijos/02_nulo_margenes_fijos.R`, cabecera | Comprueba los grados de cada medio por año | Lo garantiza la construcción, pero el control solo verifica los grados de 2024 |
| `analisis/a03_modelos/bloques/04_bloques_grados.R` y `resultados/COMPROBACION.md` | Celdas sin observar fuera | En los bloques con covariable entran como ceros (rellenarlas con 0 da la misma partición y el mismo β) |
| `analisis/a03_modelos/modelos/02_sbm.R` frente a `analisis/a03_modelos/sensibilidad/02_sbm_K.R` | M5 elegido por ICL: 2 × 4 | Con el ICL del ajuste propio, 2 × 5 (−1 810,0) supera a 2 × 4 (−1 831,0); el paquete solo exploró dos bloques de víctimas |
| `analisis/a02_red/margenes_fijos/03_modularidad.R` y `04_modelos_simples.R` | Razón de odds mediana entre medios 3,5 | Dos definiciones: 3,5 sin corrección y sin pares de odds infinita (4,07 con ellos); 3,87 con +0,5 |
| `resultados/COMPROBACION.md` | «Una probabilidad por medio: 15,7 (9 a 23)», coincide | Es la de `03_modularidad.R` (probabilidad sobre celdas observadas); `04_modelos_simples.R` calcula otra (p = notas / 418) y da 15,1 (8 a 23) |
| `analisis/a02_red/margenes_fijos/02_nulo_margenes_fijos.R` frente a `01b_hecho.R` y `05b_bayes_hecho.R` | El hecho como nodo | La celda del hecho es sin observar si alguna víctima lo está (218) en el nulo, y solo si todas lo están (217) en los modelos |
| `analisis/a02_red/margenes_fijos/02_nulo_margenes_fijos.R` frente a `analisis/a03_modelos/modelos/funciones.R` | NODF | El del nulo quita las víctimas de grado cero; `nodf` de `funciones.R` las conserva y `nodf_proy` las quita |
| `analisis/a03_modelos/modelos/06_cuadro.R` | «(c)» = lo que el modelo reproduce por construcción | En M4h y los bayesianos por hecho la coincidencia dentro del hecho simulada es 1,000 frente a 0,977 observada: la sobrepasa; en todos los modelos esa estadística da p ≤ 0,004 |
| `analisis/a03_modelos/modelos/01b_hecho.R` | Covariables del hecho | `mujer` y `firmante` son el máximo del hecho; `sexo_nd`, `pdet` y `rural` se toman de la primera víctima |
| `insumos/*/LEEME.md` | Los guiones usan la raíz del proyecto | La raíz es una ruta fija (`<raiz_de_trabajo>` y `<carpeta_de_propuestas>`), sin variable de entorno |
| `datos/base/victimas_v10.csv`, columna `departamento` | | Un departamento y el distrito capital aparecen con dos grafías cada uno; `region` sale bien, pero una tabla por departamento se parte |
