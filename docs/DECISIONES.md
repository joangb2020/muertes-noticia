# Registro de decisiones de diseño

Este documento responde a «¿por qué se hizo así y no de otra forma, y qué cambia si se elige otra opción?». Cada
decisión lleva las alternativas consideradas, la razón de la elección y, cuando existe, la cifra de la sensibilidad con
el guion o la tabla que la produce. Las sensibilidades de la cifra central marcadas con (S) salen de un recuento simple
sobre `datos/base/` que se puede repetir con el fragmento de la sección final.

## D1. Ventana de tres días antes a veintiún días después del hecho

- **Decisión.** Una nota cuenta para una víctima si su fecha de publicación (los diez primeros caracteres de la marca de la página, sin convertir zona horaria; ver D10) cae en `[t − 3, t + 21]`,
  con `t` la fecha de la lista.
- **Alternativas.** Empezar en el día del hecho (`[t, t + 21]`); ventanas más cortas (7 o 14 días); ventanas abiertas
  (cualquier fecha posterior).
- **Por qué.** Los tres días antes absorben errores de fecha de la lista (fecha del hallazgo frente a la de la muerte) y
  del mapa del sitio; los veintiún días después cubren el sepelio, la reacción institucional y las primeras capturas sin
  mezclar recuentos de fin de mes. Una ventana abierta haría que la cifra dependa de cuánto tiempo pasó desde el hecho
  (2025 tendría menos tiempo que 2024).
- **Qué cambia (S).** (El recuento conserva en todas las ventanas los 18 pares con 1 sin `dias_desde_hecho`, así que
  las ventanas cortas son un poco optimistas.) De los 1 372 pares con 1 dentro de ventana, 32 están fechados antes del hecho (ninguno en el día
  −3). Víctimas sin nota localizada según la ventana:

| Ventana | Celdas con nota | Víctimas sin nota |
|---|---|---|
| `[t − 3, t + 21]` (la usada) | 1 075 | 64 |
| `[t − 1, t + 21]` | 1 072 | 64 |
| `[t, t + 21]` | 1 058 | 67 |
| `[t − 3, t + 14]` | 1 066 | 64 |
| `[t − 3, t + 10]` | 1 061 | 64 |
| `[t − 3, t + 7]` | 1 054 | 65 |
| `[t, t + 7]` | 1 037 | 68 |

  Recortar la ventana solo puede quitar unos (las candidatas fuera de la ventana usada nunca se propusieron), así que
  estas cifras no dicen qué pasaría con una ventana más larga. La cobertura previa (`[t − 30, t − 4]`), por ejemplo de una
  desaparición antes del hallazgo, no entra.

## D2. El marco de once medios

- **Decisión.** El núcleo usa once medios nacionales con archivo recorrible en 2024 y 2025 (columna `marco`).
- **Alternativas.** Incluir Pulzo (mapa truncado); sumar la capa regional de ocho medios de la base; sumar medios de los
  catálogos externos (GDELT, Media Cloud) o dominios locales; muestrear medios por audiencia.
- **Por qué.** Solo en medios cuyo catálogo cubre todo el periodo se puede distinguir un cero de una celda no observada.
  Los grandes medios sin archivo recorrible (El Tiempo, Semana, El Colombiano, El País, RCN) no permiten esa distinción.
  No hubo criterio de audiencia ni de representatividad.
- **Qué cambia.** La cifra central baja al sumar medios y fuentes: 64 con los once medios; 63, 47, 43, 40 y 38 (9,1 %) en
  los escalones del marco ampliado (`articulo_2026-12/fuentes_externas/cruce/RESULTADOS_CRUCE.md`, fuera del
  repositorio; ver [CONSULTAS.md](CONSULTAS.md)). Los escalones exploratorios no son proporciones de un marco definido:
  cada catálogo externo ve una fracción distinta de cada medio, y cada escalón cambia a la vez los medios y la búsqueda
  (escenarios acumulados de fuentes y búsqueda; 38 no tiene cota inferior propia). El orden de los escalones es el orden
  en que se hicieron los cruces. Con el mismo protocolo en las dos capas, sumar la capa regional deja 13 víctimas menos
  sin nota (85 a 72); con el de cada capa, de 64 a 53 (cota 17). La búsqueda pesa más que los medios: en los once solos,
  el protocolo de la base frente al común son 21 víctimas
  ([estudios/2026-12-11/CONTRASTE_DE_MARCO.md](estudios/2026-12-11/CONTRASTE_DE_MARCO.md)).

## D3. Una nota basta

- **Decisión.** La celda vale 1 si al menos una candidata del medio es 1. La red es binaria.
- **Alternativas.** Contar notas (red ponderada); exigir dos notas; arista ordinal (ninguna, mención, cobertura colectiva
  sin nombre, nota sustantiva).
- **Por qué.** La pregunta es si la muerte llegó o no al medio; el número de notas depende del formato del medio (los que
  publican boletines o «en vivo» multiplican piezas) y de cuántas candidatas se leyeron, que no es igual en todas las
  celdas (el ciclo de lectura deja de leer una celda cuando halla un 1).
- **Qué cambia (S).** El número de notas por celda no se puede usar como intensidad: está truncado por el ciclo de
  lectura. Si las menciones (M) contaran como nota, la cifra central pasaría de 64 a 61; si las X contaran, a 59.
  De las 354 víctimas con nota, 86 dependen de una sola nota y 91 de un solo medio.

## D4. La víctima como nodo

- **Decisión.** El nodo es la víctima (una fila de la lista tras quitar duplicados).
- **Alternativa.** El hecho como nodo (varias víctimas de un mismo hecho comparten notas).
- **Por qué.** La lista registra personas y la pregunta es qué muertes son noticia. Pero las notas de un hecho con varias
  víctimas suelen nombrarlas a todas, así que la víctima no es independiente de las otras de su hecho.
- **Cuidado: dos matrices de hecho.** En el nulo (`analisis/a02_red/margenes_fijos/02_nulo_margenes_fijos.R`) la celda del hecho es sin
  observar si ninguna víctima tiene 1 y **alguna** está sin observar (218 celdas); en los modelos por hecho
  (`01b_hecho.R`, `05b_bayes_hecho.R`), solo si **todas** están sin observar (217). Las cifras «con el hecho como nodo» de
  los dos grupos de guiones no usan exactamente la misma matriz. El reanálisis de la red usa la regla de los modelos: la
  celda del hecho queda sin observar solo si todas sus víctimas lo están
  (`analisis/comun/red_comun.R`).
- **Qué cambia.** Con el hecho como nodo: 398 hechos, 64 sin nota (16,1 %) y NODF 56,38 frente a 56,74 con la víctima;
  el nulo con el hecho como nodo da p de 0,040 a 0,058 según la corrida (`analisis/a02_red/margenes_fijos/02_nulo_margenes_fijos.R`,
  `resultados/red_nulo_hecho.txt`, [`../resultados/COMPROBACION.md`](../resultados/COMPROBACION.md)).

## D5. El hecho como unidad de remuestreo y de validación cruzada

- **Decisión.** Los remuestreos (intervalos de las métricas de predicción, estabilidad de los bloques, posiciones del espacio latente) y los pliegues de la validación cruzada toman hechos completos. La cifra central no tiene intervalo de remuestreo: es un conteo sobre la lista completa (ver [LIMITES_Y_VALIDEZ.md](LIMITES_Y_VALIDEZ.md), sección 4).
- **Alternativa.** Remuestrear víctimas o celdas.
- **Por qué.** Las celdas de víctimas de un mismo hecho están correlacionadas (una sola nota puede ser 1 para varias); al
  remuestrear víctimas sueltas se subestima la varianza, y una validación cruzada por celdas deja ver en el entrenamiento
  a la víctima hermana del mismo hecho.
- **Qué cambia.** El AUC por hechos completos de M1 y M2 es 0,796 y el de M4h 0,807 (`resultados/modelos/tabla_prediccion.csv`);
  con 5 y 10 pliegues y tres semillas va de 0,796 a 0,801 (`resultados/sensibilidad/cv_pliegues.csv`). Estas cifras son
  el AUC agrupado (las predicciones de los diez pliegues juntas); el artículo da el promedio por pliegue, M1 y M2 0,807 y
  M4h 0,812. Las diferencias pareadas (M2 − M1 0,0002; M4h − M2 0,010, con 1 000 remuestreos de hechos) se calculan
  sobre el agrupado ([estudios/2026-12-11/REANALISIS.md](estudios/2026-12-11/REANALISIS.md)). El remuestreo por
  hecho no resuelve la dependencia entre hechos del mismo municipio o semana.

## D6. Qué cuenta como sin observar

- **Decisión.** Una celda no se observa si la ventana de la víctima toca días sin catálogo del medio (día sin mapa, mapa
  caído tras reintentos, día de volumen anómalo, El Heraldo antes del 6 de septiembre de 2024) o si quedan candidatas sin
  resolver aun con el corte (X, desacuerdo sin adjudicar, sin leer). Las celdas sin observar se tratan como faltantes,
  nunca como cero en la verosimilitud de los modelos. En el nulo de márgenes fijos y en los estadísticos de la
  bondad de ajuste entran como 0 **fijo**: el nulo las conserva, así que la comparación es condicional a la máscara,
  pero NODF, asortatividad y co-cobertura las cuentan como ceros.
- **Alternativas.** Contar la celda como observada si el catálogo cubre la mayor parte de la ventana; imputar las no
  observadas; tratar los ceros por corte también como no observados.
- **Por qué.** Un día sin catálogo puede ser justo el día de la nota. Una ausencia sin catálogo no informa.
- **Qué cambia.** Cota alta 64 (todas las no observadas sin nota); cota inferior 28 (solo víctimas con las once celdas
  observadas); si además los ceros por corte se trataran como no observados, la cota inferior sería 24
  (`datos/base/comparacion_resumen.json`, clave `nucleo.ampliada.de_esas_sin_ningun_cero_por_corte`).
- **Asimetría declarada.** Un 1 cuenta aunque la ventana no esté observada (la nota existe). En El Heraldo de 2024, por
  eso, la máscara depende en parte del resultado (ver [LIMITES_Y_VALIDEZ.md](LIMITES_Y_VALIDEZ.md), sección 6). La
  alternativa, una máscara simétrica (las 143 celdas de esas víctimas sin observar), es la principal del reanálisis de la
  red: deja 1 042 unos y 288 sin observar, la cifra central sigue en 64, y la homofilia por hecho y por región y la
  cercanía regional (44 de 156 aristas, frente a 57 de 189 con la máscara actual) pasan las correcciones con las dos
  máscaras ([estudios/2026-12-11/REANALISIS.md](estudios/2026-12-11/REANALISIS.md)).

## D7. Cortes de lectura

- **Decisión.** (a) Las candidatas de la búsqueda ampliada solo cuentan para la celda hasta la prioridad 3; las de
  prioridad 4 y 5 se leen en una muestra. (b) Una celda es cero «por corte» si las candidatas de primera pasada y extra
  están resueltas aunque queden ampliadas de prioridad 1 a 3 sin resolver. (c) El ciclo de lectura deja de leer una celda
  cuando halla un 1.
- **Alternativas.** Leer todas las candidatas de todas las prioridades; exigir que todas las ampliadas estén leídas para
  declarar un cero.
- **Por qué.** Costo de lectura: la búsqueda ampliada produce muchas más candidatas que la primera pasada y casi todas
  son de otras muertes. La muestra de prioridades 4 y 5 existe para medir lo que se pierde.
- **Qué cambia.** La cifra central en las tres versiones de la base, que difieren en cuánto se leyó: 77 (versión cerrada),
  65 (lectura dirigida) y 64 (ampliada: todas las candidatas pendientes del núcleo hasta el corte); cotas inferiores 25,
  26 y 28 (`datos/base/comparacion_resumen.json`, claves `nucleo.cerrada`, `nucleo.dirigida`, `nucleo.ampliada`). Leer
  más dentro de las candidatas ya propuestas casi no mueve la cifra; eso no dice nada de las notas que el instrumento
  nunca propuso (975 ceros sin candidatas).

## D8. Ningún 1 sin el nombre de la víctima en la nota

- **Decisión.** Un par solo es 1 si la nota nombra a la víctima (con al menos un apellido o un alias que calce). La nota
  de un hecho colectivo que no la nombra es X.
- **Alternativa.** Aceptar la identificación por lugar, fecha y rol.
- **Por qué.** En la validación empírica de la versión anterior, 50 de 796 aristas sin nombre resultaron de otra persona
  (`docs/libro_de_codigos_v10.md`, sección 3, regla 3).
- **Qué cambia.** Si las X contaran como nota, 59 en lugar de 64 (S). Este criterio hace que el instrumento sea
  conservador con los positivos y deja como punto ciego la cobertura colectiva sin nombres.

## D9. Duplicados líder y firmante, y definición de hecho

- **Decisión.** Una persona en las dos tablas de Indepaz queda como firmante con `tambien_lider` = 1 (11 filas por regla y
  una por decisión documentada; 430 filas, 418 víctimas). Un hecho es misma fecha y mismo municipio normalizado.
- **Alternativas.** Conservar las dos filas; definir el hecho con una tolerancia de fecha.
- **Por qué.** Contar dos veces a una persona duplica sus celdas. La tolerancia de fecha uniría hechos distintos del mismo
  municipio en días seguidos; la regla estricta separa, en cambio, víctimas de un mismo ataque con fechas distintas.
- **Qué cambia.** No se ha medido el efecto de una tolerancia de un día en la definición de hecho.

## D10. Fecha de la nota y zona horaria

- **Lo que hace el código.** En el instrumento de candidatas, la fecha del mapa con hora se pasa a la hora de Bogotá. En
  la lectura, la fecha de publicación de la página (JSON-LD, luego meta, luego `htmldate`) se toma con sus diez primeros
  caracteres **sin convertir la zona**: una marca en UTC de una nota de la noche en Bogotá queda un día después. La
  intención declarada era convertir; no se midió cuántos pares cambian de día (la base guarda solo el día). Sin página, vale la fecha del mapa con
  márgenes de «fecha por confirmar».
- **Por qué.** Una nota de las 9 de la noche en Bogotá es del día siguiente en UTC; Caracol da la hora en UTC.

## D11. Notas de pago leídas por titular

- **Decisión.** Una nota que se declara de pago no se usa por su cuerpo aunque el HTML llegue completo; se leen titular y
  descripción.
- **Por qué.** No saltar muros de pago. **Qué cambia.** 2 148 pares del núcleo se leyeron así; 50 de los 1 373 pares con
  1 vienen de solo titular (S).

## D12. Lectores automáticos y adjudicación ciega

- **Decisión.** Lector de reglas en todos los pares; modelo local en los pares con el nombre en el cuerpo y en los de
  primera pasada y extra; adjudicación ciega por un segundo modelo con rótulos P y Q barajados.
- **Alternativa.** Lectura humana de todos los pares o de una muestra para corregir.
- **Por qué.** Volumen (17 539 pares leídos en el núcleo) y repetibilidad (modelo local con semilla y temperatura 0). La
  lectura humana de una muestra está diseñada y no se ha hecho (ver [LIMITES_Y_VALIDEZ.md](LIMITES_Y_VALIDEZ.md)).
- **Qué cambia.** Ver [INSTRUMENTO_DE_LECTURA.md](INSTRUMENTO_DE_LECTURA.md).

## Fragmento que repite las sensibilidades marcadas (S)

```python
import pandas as pd
C = pd.read_csv("datos/base/celdas_v10.csv", dtype=str)
P = pd.read_csv("datos/base/pares_v10.csv", dtype=str, low_memory=False)
C = C[(C.marco == "once medios") & C.anio.isin(["2024", "2025"])]
nuc = set(zip(C.id_victima, C.medio)); vict = C.id_victima.unique()
P = P[[(i, m) in nuc for i, m in zip(P.id_victima, P.medio)]]
k = set(zip(*C[C.z_corte.astype(float).eq(1)][["id_victima", "medio"]].T.values))
def sin_nota(celdas): return sum(v not in {i for i, _ in celdas} for v in vict)
u = P[(P.codigo_final == "1") & (P.fuera_ventana.fillna("0") == "0")].copy()
u["d"] = pd.to_numeric(u.dias_desde_hecho, errors="coerce")
for lo, hi in [(0, 21), (-3, 7)]:
    d = u[((u.d >= lo) & (u.d <= hi)) | u.d.isna()]
    print(lo, hi, sin_nota(set(zip(d.id_victima, d.medio)) & k))
for cod in ("M", "X"):
    x = P[P.codigo_final == cod]
    print(cod, sin_nota(k | set(zip(x.id_victima, x.medio))))
```
