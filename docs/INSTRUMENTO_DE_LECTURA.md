# El instrumento de lectura: quién lee cada par, con qué reglas y qué se validó

Este documento responde: ¿quién decide si una nota candidata es nota de la víctima?, ¿con qué reglas e instrucciones
exactas?, ¿qué significa cada código?, ¿qué pares lee cada lector y por qué?, ¿cómo se resuelven los desacuerdos?, ¿qué
mide el kappa y sobre qué pares?, y ¿qué validación hubo y cuál no? Todo lo que sigue describe el código de
`insumos/04_cuerpos_y_lectura/codificacion_v10/` (`CV` abajo) y de `insumos/05_adjudicacion_y_cierre/` e
`insumos/06_base/ampliada_v12/`. Las cifras son del núcleo (2024 y 2025, once medios) y se repiten desde
`datos/base/pares_v10.csv` con el fragmento de la sección 9.

**Toda la lectura es automática.** Ninguna persona leyó los pares para decidir un código. A mano se revisaron cinco pares
como ilustración. Ver [LIMITES_Y_VALIDEZ.md](LIMITES_Y_VALIDEZ.md).

## 1. Unidad, códigos y definición operativa

La unidad es el **par**: una nota candidata y una víctima. Cada par recibe un código:

| Código | Nombre | Definición operativa (de la instrucción del lector B, `CV/prompts/b_v3_sistema.md`) | Cuenta como nota |
|---|---|---|---|
| `1` | Sustantiva | «La nota identifica a la víctima a codificar y trata de su muerte o de sus consecuencias: el ataque, la desaparición o el secuestro que terminó en su muerte, el hallazgo del cuerpo, la reacción de autoridades u organizaciones, el sepelio, la captura o judicialización de responsables, el seguimiento del caso.» Una nota de un hecho con varias víctimas es 1 si la nombra como una de ellas | sí |
| `M` | Mención | «La nota nombra a la víctima a codificar, pero no trata de su muerte» (recuento de otros días, contexto, otro tema) | no |
| `0` | No trata de ella | «La nota no nombra ni describe a la víctima a codificar», aunque sea del mismo municipio, departamento, fecha o tipo de víctima | no |
| `X` | Identidad dudosa | La muerte podría ser la de la víctima, pero los datos no alcanzan o no calzan; incluye la cobertura colectiva sin nombre | no; la celda queda sin decidir mientras el par no se resuelva |
| `F` | Fuera de ventana | No lo pone un lector: el código convierte en F un 1 cuya fecha de publicación (de JSON-LD o meta) cae fuera de `[t − 3, t + 21]` (`insumos/03_candidatas/instrumento_v10/verdad.py`) | no |

**Regla transversal: ningún 1 sin el nombre de la víctima en la nota.** Coincidir solo en el nombre de pila, el
municipio, el departamento o el rol no es identidad. Se adoptó porque, en la validación de la versión anterior, 50 de 796
aristas sin nombre resultaron de otra persona. Se aplica en tres sitios: en el lector B (un 1 con `nombra = "no"` pasa a X
en `c04_codificador_B.py`; ocurrió en 258 pares del núcleo), en la instrucción del adjudicador y en `verdad.py` (un 1 en
una candidata de la búsqueda ampliada sin el nombre en el cuerpo pasa a X).

## 2. El texto que se lee

- **Extracción** (`CV/c02_corpus_extraer.py`): `trafilatura.extract(html, include_comments=False, include_tables=False,
  favor_precision=True)`. Párrafos = líneas no vacías del texto extraído.
- **Papel de cada párrafo** (`CV/limpieza.py`): cuerpo, pie de foto, relacionado («lea también» y titulares de otras
  notas), aviso de redes, inserción de redes, autor, aviso legal, aviso de muro de pago, aviso de contenido generado,
  plantilla y vacío. **Plantilla**: un párrafo de tres o más palabras cuya huella aparece en cinco o más notas del medio y
  en al menos el 1 % de ellas; se calcularon una vez y se congelaron (35 plantillas en 8 medios). Los lectores ven solo
  titular, entradilla, cuerpo y pies de foto.
- **Notas de pago**: si el HTML declara `"isAccessibleForFree": false` o tiene un elemento con la clase exacta `paywall`,
  se borran los párrafos y se conservan titular, descripción, fecha y sección (`fuente_texto = "solo_titular"`; 2 148
  pares leídos del núcleo). Las notas de pago sin titular ni entradilla visibles no cuentan como leídas
  (`base_comun.py`, `notas_sin_texto_visible`).
- **Identificador**: `id_nota = sha1(host sin «www.» + ruta decodificada)`, sin esquema, parámetros, fragmento, sufijo
  `/amp` ni barra final (`CV/cv_comun.py`, `url_canonica`).
- **Fecha de publicación** (`herramientas/prensa_web.py`, `fecha_publicacion`): la primera disponible entre JSON-LD
  `datePublished`, la meta `article:published_time`, `htmldate` en modo de fecha original y la de `trafilatura`; se toman
  los diez primeros caracteres (`AAAA-MM-DD`) **tal como vienen**, sin convertir la zona horaria. En el núcleo, de 17 506
  pares con fecha, 17 231 la toman del JSON-LD, 274 de `htmldate` y 1 de la meta. `fuera_ventana` solo se calcula cuando
  la fecha viene del JSON-LD o de la meta.

## 3. Lector A: reglas de texto (`CV/c03_codificador_A.py`)

Es un triaje, no la verdad. Lee **todos** los pares leídos (17 539 en el núcleo).

- **Bloques**: 0 = titular y entradilla; `i + 1` = párrafo `i` del texto limpio si es cuerpo o pie (la misma numeración
  que ve el lector B).
- **Tokens del nombre** por posición (un apellido doble cuenta dos veces), sin las partículas de, del, la, los, las, y,
  san, da, de dos o más letras.
- **Coincidencia de un token** en un bloque: misma clave fonética (`ll`→`y`; `h` muda salvo tras `c`; `v`→`b`; `z`→`s`;
  `y`→`i`; `c` ante e o i →`s`; letras repetidas colapsadas; `s` final quitada en tokens de más de cuatro letras), o, si el
  token tiene cinco o más letras, alguna palabra del bloque de cuatro o más letras, con diferencia de largo de dos o menos,
  con razón de Levenshtein (`rapidfuzz.fuzz.ratio`) de 85 o más.
- **Token fuerte**: el que no está en la lista de nombres de pila de A (211 nombres). El seudónimo de la ficha en el
  bloque cuenta como dos posiciones fuertes.
- **Término de muerte**: un léxico ampliado (asesin, homicid, mataron, murió, falleció, sin vida, atentado, sicari,
  disparo, baleado, crimen, masacre, cadáver, hallado muerto, fosa, sepelio, velorio, exequias, impactos de bala, arma de
  fuego, feminicidio, entre otros), en el mismo bloque o en el titular.
- **Código**: se elige el mejor bloque; `1` si tiene dos o más posiciones del nombre, al menos una fuerte, y término de
  muerte; `M` si tiene lo mismo sin término de muerte; `X` si hay un solo token fuerte y el municipio aparece en el texto;
  `0` en lo demás. La bandera `A_sin_nombre_rol_lugar` (municipio, rol y muerte sin nombre) ya no produce un 1.

## 4. Confirmación por el cuerpo (para la búsqueda ampliada)

Para las candidatas de la búsqueda ampliada, antes de pasar al lector B se aplica
`insumos/03_candidatas/instrumento_v10/instrumento.py`, función `confirmar_por_cuerpo` (`CV/c07d_confirmar.py`):

- `nombre`: dos tokens distintos del nombre (de tres o más letras, al menos uno que no sea nombre de pila) aparecen en el
  texto a cuatro palabras o menos uno del otro, con la misma clave fonética o razón de Levenshtein de 85 o más entre
  claves. Da `nombre_en_cuerpo = 1`.
- `identifica_sin_nombre`: sin nombre, pero con el municipio, una palabra de rol y la fecha de la nota entre un día antes y
  tres días después del hecho.
- `no`: lo demás.

Una candidata ampliada leída **sin** el nombre en el cuerpo no pasa al lector B: su código final es `0` (si la
confirmación es `no`) o `X` (si es `identifica_sin_nombre`), con `fuente_codigo = "cuerpo"` (`CV/c07b_pares.py`). En el
núcleo: 12 681 `no`, 166 `nombre` y 38 `identifica_sin_nombre` entre las ampliadas leídas. Ningún 1 sale de esta vía.

## 5. Lector B: modelo de lenguaje local (`CV/b_modelo.py`, `CV/c04_codificador_B.py`)

- **Modelo y parámetros**: `qwen3:8b` servido con Ollama en el mismo equipo (huella del modelo `500a1f067a9f`), llamada
  `POST /api/chat` con `stream = false`, razonamiento apagado (`think = false`), salida obligada al esquema JSON de la
  versión, opciones `temperature 0`, `seed 20261127`, `top_k 1`, `num_ctx 16384`, `num_predict 900`; dos reintentos con
  5 s de pausa y 900 s de tiempo máximo.
- **Versión**: `b_v3` (instrucción `CV/prompts/b_v3_sistema.md`, esquema `CV/prompts/b_v3_esquema.json`, plantilla
  `usuario_v2` declarada en `CV/prompts/b_v3_config.json`). Huella `297fab8f1f` = SHA-1 de instrucción, esquema, opciones
  y nombre de plantilla. Cada fila de `pares_v10.csv` lleva `B_version`, `B_huella`, `B_modelo` y `B_digest`.
- **Mensaje que recibe** (plantilla `usuario_v2`, ejemplo de forma; los campos entre ángulos se llenan por par):

```
NOTA DE PRENSA
Medio: <nombre del medio>
Fecha de publicación: <fecha o "desconocida">
[0] Titular: <titular>
    Entradilla: <descripción>
[1] <párrafo de cuerpo>
[2] (pie de foto) <texto>
...
(Se omitieron N párrafos largos sin relación aparente.)        si la nota pasa de 6 500 palabras
(Nota de pago: por regla del proyecto solo se usan el titular y la entradilla; el cuerpo no se lee.)

OTRAS VÍCTIMAS DE LA LISTA EN EL MISMO DEPARTAMENTO, 30 DÍAS ANTES O DESPUÉS (NO son la víctima a codificar):
- <nombre>, <municipio>, <fecha>, <rol> [murió en el mismo hecho que la víctima a codificar]

VÍCTIMA A CODIFICAR (ficha de la lista de Indepaz)
Nombre: <nombre>
También conocido como: <seudónimo>
Rol en la lista: <líder social o defensor de derechos humanos | firmante del Acuerdo de Paz (excombatiente)>
Sector: <sector>
Municipio: <municipio> (departamento de <departamento>)
Fecha del hecho: <fecha>
Murió en un mismo hecho con N víctima(s) más de la lista (marcadas arriba).

Codifica la relación entre esta nota y la víctima a codificar: <nombre>.
```

- **Ciego a**: el código del lector A, la regla del instrumento que hizo candidata a la nota, su prioridad y el estado de
  la celda. **Ve**: el medio y la fecha de publicación de la nota, la ficha de la víctima y las otras víctimas cercanas.
  Las notas se le presentan barajadas con semilla 20261127, con los pares de una misma nota seguidos.
- **Reglas de decisión** (citas de `b_v3_sistema.md`, sección 2): primero anota la persona cuya muerte trata la nota, si
  es otra víctima de la lista, si coincide un apellido («Coincidir solo en el nombre de pila […] NO es coincidencia de
  apellido»), si la ficha la pone en un mismo hecho y cómo la nombra (completo, parcial, variante, no). Luego: «nombra
  distinto de "no" y la nota trata de su muerte: "1". nombra distinto de "no" y no trata de su muerte: "M".»; sin nombre y
  con otra persona nombrada, «"0"»; sin nombre, sin ningún nombre en la nota y con rol, municipio y fecha que coinciden,
  «"X"». «Un mismo municipio, departamento, rol o fecha no basta.» «La fecha de publicación de la nota no cambia el
  código.» La instrucción pide «1» para la cobertura colectiva sin nombre de un hecho de la ficha; el código lo convierte
  en X (sección 1) y guarda el crudo en `B_codigo_crudo`.
- **Campos de encuadre** (rol con que se nombra, responsable atribuido, quién atribuye, voces, estigma, agencia del verbo,
  organización social, hecho colectivo, réplica de agencia, formato): se piden solo con 1 o M y **no están validados**.
- **Qué pares lee** (`CV/c12_prioridad.py`, `insumos/05_adjudicacion_y_cierre/cierre_v10/f3_codificador_B.py`): los
  pares leídos de primera pasada y extra, y las candidatas ampliadas con el nombre en el cuerpo. Por qué: B es costoso
  (mediana de 6,3 s por par) y, por la regla «ningún 1 sin nombre», una ampliada sin el nombre en el cuerpo no puede ser
  1. En el núcleo, B leyó 4 286 pares: 3 269 de primera pasada, 703 extra, 181 ampliadas (166 con el nombre en el cuerpo
  y 15 sin él, que entraron aunque la regla no lo pide) y 133 del archivo de Internet (El Heraldo de 2024).
- **Advertencia de repetibilidad**: con el mismo modelo, versión de Ollama y orden, la salida es la misma; con varias
  colas concurrentes la decodificación puede variar en casos raros.

## 6. Código final de un par (`CV/c07b_pares.py`)

| `fuente_codigo` | Cuándo | `codigo_final` | Pares del núcleo |
|---|---|---|---|
| `doble` | leído, A y B presentes e iguales | el común | 3 407 |
| `adjudicado` | leído, A y B distintos, con adjudicación válida | el del adjudicador | 390 |
| `cuerpo` | ampliada leída sin B (sin el nombre en el cuerpo) | 0 o X por la confirmación | 12 704 |
| `wayback` | par del archivo de Internet con código | el común de A y B, el adjudicado o, en 549 pares sin B, el de A | 663 |
| `pendiente_adjudicacion` | A y B distintos sin adjudicar | vacío | 356 |
| `pendiente_wayback` | par del archivo de Internet sin código | vacío | 2 229 |
| vacío | no leído | vacío | 1 728 |

Los 3 938 pares sin leer son 2 210 del archivo de Internet no bajados (dentro de `pendiente_wayback`, con 19 leídos sin
código) y los 1 728 de `fuente_codigo` vacío: 1 372 en celdas que ya tienen nota, 260 en celdas sin observar y 96 en
ceros por corte; los 7 pares con texto descargado sin leer están dentro de estos 1 728, no aparte. De los 17 539 leídos,
4 286 tienen B y 13 253 no (12 704 `cuerpo` y 549 `wayback` con el código de A).

Códigos finales en el núcleo: 1 373 en 1, 31 en M, 15 646 en 0, 114 en X y 4 313 sin código (375 leídos y 3 938 sin leer). De los 1 373 unos, 1 277
son `doble`, 56 `adjudicado` y 40 `wayback`: **ningún 1 lo decidió un solo lector**.

## 7. Adjudicación de los desacuerdos

- **Qué se adjudica**: todo par con códigos A y B presentes y distintos.
- **Lotes** (`CV/c06_adjudicar.py`): orden barajado con semilla 20261127; para cada par, un sorteo con la misma semilla
  decide si el rótulo P es A o B (probabilidad 0,5). Lotes de 30 pares. Cada par lleva el mismo mensaje que vio B (nota
  numerada, otras víctimas, ficha) y la línea «Código P: x · Código Q: y», sin campos ni motivos de A o B. La clave (qué
  rótulo es cada lector) va en otra carpeta que el adjudicador no abre. En las tandas posteriores
  (`f2_lotes.py`, `d7_lotes.py`, `a7_lotes.py`) los desacuerdos se clasifican por lo que su adjudicación puede cambiar en
  la celda y se arman sublotes de 30.
- **Instrucción**: `CV/prompts/adjudicador_v1.md` y las plantillas de lote `instruccion_adjudicador.md` (cierre),
  `instruccion_adjudicador_dirigida.md` y `instruccion_adjudicador_ampliada.md`, todas en este repositorio. Pide leer el
  titular y todos los párrafos, aplicar primero la identidad («¿la nota nombra a ESTA víctima, con al menos un apellido o
  un alias que calce?») y después si trata de su muerte; elegir P, Q u otro código; citar el número del párrafo que decide
  (0 el titular, −1 si no la nombra) y dar un motivo de 20 palabras o menos sin nombres. Prohíbe abrir la clave y usar la
  red. Salida: CSV `par,codigo_final,eleccion,parrafo,motivo`.
- **Quién adjudica**: un segundo modelo de lenguaje, distinto del lector B y ejecutado en un proceso distinto del que
  corrió A y B. Según los registros de cada tanda:

| Tanda | Pares registrados | Identificador (`modelo_adjudicador`) | Ganó A | Ganó B | Otro código |
|---|---|---|---|---|---|
| Cierre de la versión 10 (todos los años y capas) | 847 | `modelo_adjudicador` = claude-opus-5-5 | 509 | 240 | 98 |
| Lectura dirigida | 51 | `modelo_adjudicador` = claude-fable-5-2 | 19 | 15 | 17 |
| Ampliación de la versión 12 | 39 | `modelo_adjudicador` = claude-opus-5-5 | 21 | 15 | 3 |

  Las tandas anteriores al cierre no registran el modelo. De los 51 pares de la lectura dirigida, 8 son del núcleo, y
  ninguna celda del núcleo pasó a 1 por ellos. El adjudicador ve los dos códigos y elige entre ellos en la mayoría de los
  casos: es un desempate ciego al origen, no una tercera lectura independiente.
- **Unión** (repetible con guion): `insumos/05_adjudicacion_y_cierre/cierre_v10/f4_unir.py --modelo <id>`,
  `dirigida_v12/d8_unir.py` y `insumos/06_base/ampliada_v12/a8_unir.py --modelo <id>`; cruzan cada respuesta con la
  clave y anotan qué lector ganó (`adj_gana`). La adjudicación misma no tiene guion: sus entradas y respuestas están fuera
  del repositorio (llevan texto de notas) y su huella SHA-256 está en
  `insumos/05_adjudicacion_y_cierre/MANIFIESTO_adjudicacion.csv` (376 archivos).

**Cuántos adjudicados: 390, 394, 396 o 400.** Las cuatro cifras aparecen en documentos del proyecto y salen de
definiciones distintas sobre `pares_v10.csv` del núcleo:

| Cifra | Definición | Gana A, B, otro |
|---|---|---|
| **390** (la que se usa) | `fuente_codigo == "adjudicado"`: desacuerdos vigentes con adjudicación válida | 232, 113, 45 |
| 394 | los 390 más 4 del archivo de Internet | |
| 396 | pares con `codigo_adjudicado` y `adj_gana` no vacíos: incluye 6 adjudicaciones de una pareja de códigos anterior que ya no definen el código final | 235, 116, 45 |
| 400 | pares con `codigo_adjudicado` no vacío (los 396 más los 4 del archivo de Internet) | |

De los 769 desacuerdos del núcleo: 390 adjudicados, 4 adjudicados del archivo de Internet, 356 sin adjudicar
(`pendiente_adjudicacion`) y 19 del archivo de Internet sin código. Un desacuerdo sin adjudicar deja la celda sin decidir
si es de primera pasada o extra, o en cero por corte si es de una ampliada.

## 8. Ciclo de lectura (`CV/c07_ciclo.py`)

No se leen todas las candidatas en todas las celdas. En cada vuelta: se registran las direcciones, se extrae lo que hay
en caché, el lector A codifica los pares legibles y se deciden las celdas abiertas (sin ningún par leído con A o B en 1
y con al menos un par sin leer). Se baja una dirección por celda abierta y por vuelta, en este orden: celdas con una sola
candidata pendiente, direcciones con fecha por confirmar, prioridad del instrumento. **Una celda deja de leerse cuando
tiene un 1 provisional** (de A o de B). Las ampliadas solo se registran en celdas sin 1 provisional; si la adjudicación
quita después ese 1, las ampliadas no registradas impiden el cero leído y la celda queda en cero por corte. Por eso el
número de notas por celda no mide intensidad de cobertura.

## 9. El kappa: qué mide y sobre qué pares

- **Subconjunto**: los 4 286 pares del núcleo con código A y código B presentes (incluye 133 del archivo de Internet; sin
  ellos, 4 153 pares, kappa binario 0,850 y de cuatro códigos 0,670).
- **Binario** (1 frente a M, 0 y X): acuerdo 93,30 %, kappa de Cohen 0,851.
- **Cuatro códigos**: acuerdo 82,06 %, kappa 0,670. 769 desacuerdos.
- Tabla cruzada (A en filas, B en columnas):

| A \ B | 0 | 1 | M | X |
|---|---|---|---|---|
| 0 | 2 190 | 117 | 165 | 259 |
| 1 | 42 | 1 316 | 87 | 6 |
| M | 4 | 13 | 4 | 0 |
| X | 42 | 22 | 12 | 7 |

- **Qué no mide**: es acuerdo entre dos lectores automáticos que dependen los dos de que el nombre esté en el texto, en un
  subconjunto seleccionado donde los unos son cerca de un tercio (prevalencia alta frente al conjunto de 17 539 pares). No
  dice nada de los 13 253 pares leídos sin B (12 704 decididos por la confirmación por el cuerpo y 549 del archivo de
  Internet con solo el código de A), ni es exactitud frente a una lectura
  humana.
- **Guion**: el guion `analisis/ronda_2026-12-11/reanalisis/06b_kappa.py` lo calcula sobre los mismos 4 286 pares (binario
0,851, intervalo de 95 % por remuestreo de hechos de 0,801 a 0,894; cuatro códigos 0,670, de 0,584 a 0,763). El mismo valor se repite con este fragmento:

```python
import pandas as pd, numpy as np
P = pd.read_csv("datos/base/pares_v10.csv", dtype=str, keep_default_na=False)
M = pd.read_csv("datos/base/medios_v10.csv", dtype=str)
once = set(M[M.marco == "once medios"].medio)
N = P[P.anio.isin(["2024", "2025"]) & P.medio.isin(once) & (P.capa == "nacional")]
D = N[(N.codigo_A != "") & (N.codigo_B != "")]
def kappa(a, b):
    a, b = np.asarray(a), np.asarray(b); cats = sorted(set(a) | set(b))
    po = (a == b).mean(); pe = sum((a == c).mean() * (b == c).mean() for c in cats)
    return len(a), po, (po - pe) / (1 - pe)
print(kappa(D.codigo_A, D.codigo_B))                        # 4 286; 0,8206; 0,670
print(kappa(D.codigo_A == "1", D.codigo_B == "1"))          # 4 286; 0,9330; 0,851
```

## 10. La calibración del lector B (antes de usarlo)

`CV/c05_conjunto_eval.py` y `CV/c05b_evaluar.py`. Conjunto de 685 pares (554 notas) con referencias **automáticas**: el
código final de la versión 9 de la base y las etiquetas de un revisor que es otro modelo de lenguaje. Partición por nota
(30 % a desarrollo, semilla 20261127): 211 pares de desarrollo y 474 de evaluación (una versión anterior del documento de insumos y del suplemento decía 476).
Resultados en evaluación:

| Codificador | Referencia | n | Kappa binario | Sensibilidad | Especificidad |
|---|---|---|---|---|---|
| B v3 | versión 9 | 413 | 0,929 (0,890 a 0,963) | 0,946 | 0,980 |
| B v3 | revisor automático | 65 | 0,873 (0,734 a 0,971) | 0,923 | 0,962 |
| A v10 | versión 9 | 413 | 0,935 | 0,970 | 0,967 |
| Código final adjudicado | versión 9 | 413 | 0,955 | 0,982 | 0,976 |
| Código final adjudicado | revisor automático | 65 | 0,936 | 0,974 | 0,962 |

La referencia de la versión 9 se hizo con un lector parecido: estas cifras miden coherencia con versiones anteriores, no
exactitud. Los campos de encuadre dieron precisiones y exhaustividades muy dispares (por ejemplo, responsable «otro grupo
armado» con precisión 0,20) y por eso no se usan.

## 11. Validación humana

- **Hubo**: cinco pares revisados a mano como ilustración (cuatro hechos; los cinco eran 1).
- **Diseñada y no hecha**: `CV/c08_muestra_lectura.py` arma una muestra de 280 pares por regla del instrumento y
  dificultad (N, P y R; fácil o difícil según A y B coincidan), con 15 de reserva y un bloque opcional de 80 ausencias,
  con probabilidad proporcional a un peso (3 si algún lector dio X, 2 si es firmante) y pesos 1/π para estimar
  sensibilidad y especificidad de A, B y el código adjudicado. Ninguna de esas lecturas se ha hecho. (Documentos
  anteriores mencionan un diseño de 60 pares que no está en el código del repositorio.) Un diseño posterior, preparado
  fuera del repositorio, se describe en [LIMITES_Y_VALIDEZ.md](LIMITES_Y_VALIDEZ.md), sección 2; tampoco se ha aplicado.
- **No hay**, por tanto, estimación del error de la lectura automática frente a una persona.

## 12. Diferencias con el libro de códigos v10

[`libro_de_codigos_v10.md`](libro_de_codigos_v10.md) es la versión del 27 de noviembre de 2026. Lo que el código hace
distinto:

- El libro dice que B codifica todos los pares leídos; B lee 4 286 de 17 539 (sección 5).
- El libro dice que una X «va a adjudicación humana»; toda la adjudicación fue automática y no hay ninguna fila humana.
- El libro y `c03` dicen que A usa la lista de nombres de pila del instrumento; A tiene su propia lista de 211 nombres (la
  del instrumento tiene 367).
- El libro dice que se codifica todo par propuesto, sin tope; el ciclo de lectura deja de leer una celda con un 1
  provisional (sección 8).
- El libro dice que `id_nota` usa la dirección con esquema https; la dirección canónica del código no lleva esquema.
- El libro ubica rótulos y semilla en `codificacion_v10/adjudicacion/`; el código usa `adjudicacion_LOCAL/` (lotes) y
  `adjudicacion_clave/` (claves).
