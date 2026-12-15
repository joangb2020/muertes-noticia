# Estudio complementario: revisión de los ceros de la red (11 de diciembre de 2026)

Este documento responde: ¿cuántas de las 3 268 celdas en cero del núcleo son notas que el instrumento no halló? Qué se
preguntó, cómo se hizo, qué salió, límites y guiones. Solo agregados. Los guiones viven fuera de este repositorio, en la
carpeta de trabajo `ronda_2026-12-11_tarde/F3_revision_ceros/` (lo que va por celda lleva `LOCAL`). La base de este
repositorio **no** se cambió: los resultados son una revisión, no una nueva versión.

## Cómo se hizo

Toda la lectura fue automática con el mismo protocolo de la base (lector de reglas, `qwen3:8b` con la instrucción `b_v3`
y adjudicación ciega por otro modelo de lenguaje). Ninguna persona leyó estos pares.

1. **Anatomía de los ceros** (`f1_anatomia.py`): qué evidencia sostiene cada cero.
2. **Catálogos independientes** (`f2_catalogos.py`): ceros cuya ventana observa GDELT o Media Cloud, con el nombre o una
   regla cierta en un titular, leídos.
3. **Muestra estratificada** (`f3_muestra.py` a `f7_estimar.py`): 33 estratos (11 medios por grado de la víctima: 0, 1 o 2,
   3 o más), 8 celdas por estrato, 264 celdas, semilla 20261213, peso N_h/n_h. Búsqueda generosa en los mismos catálogos
   (fecha del mapa de 8 días antes a 75 después; sin exigir violencia): G1 dos palabras del nombre; G2 apellido raro; G3
   apellido con violencia; G4 el municipio; G0 el nombre en el cuerpo de cualquier nota del medio ya bajada (12 991
   textos). 250 peticiones de red con la librería del proyecto (tarea `revision_ceros_2026-12-11`).
4. **Censo del punto ciego** (`f8_cuerpos_todos.py`, `f9_censo_cuerpos.py`): la regla G0 sobre las 3 268 celdas.

## Qué salió

| Qué sostiene el cero | Celdas | % |
|---|---|---|
| Sin candidatas | 975 | 29,8 |
| Leídas, todas 0 | 2 166 | 66,3 |
| Leídas con M, X o un 1 fuera de ventana | 27 | 0,8 |
| Por corte | 100 | 3,1 |
| Total | 3 268 | 100 |

- Los ceros sin candidatas se concentran en los catálogos pequeños: Verdad Abierta 97 %, Las2orillas 61 %, Colombia
  Informa 44 %, Cambio 23 %, La Silla Vacía 18 %; en los medios grandes, 0 % a 3 %.
- En 250 ceros todo lo leído fue de solo titular (notas de pago).
- Catálogos independientes: 0 contradicciones confirmadas (límite superior bruto del IC 95 % 0,2 % en GDELT y 0,8 % en
  Media Cloud; 1,9 % en GDELT si se corrige por su baja sensibilidad). Como emparejan por titular, comparten el punto
  ciego del instrumento.
- Muestra (universo: las 3 268 celdas en cero; 33 estratos con pesos de diseño): las reglas que miran el catálogo (G1 a G4)
  hallaron 0 ceros falsos de 264 (límite superior del 95 % de 1,7 %, Clopper y Pearson con el tamaño efectivo de Kish de
  212); con la búsqueda en cuerpos ya descargados (G0), 3 de 264 (0,95 % ponderado; 0,16 % a 3,0 %, Korn y Graubard). Los
  tres ceros falsos de la muestra vinieron de G0. La cota de 1,7 % vale para lo que el catálogo deja ver: no cubre notas
  fuera del catálogo, las 31 direcciones que quedaron sin bajar por el tope de 250 peticiones, cuerpos nunca descargados
  ni errores comunes de los lectores (`f9_censo_cuerpos.py`, `f9_salida.txt`; `f5_salida.txt` para las 31).
- **Censo G0**: 22 de 3 268 celdas (0,67 %) tienen una nota ya descargada, para otra víctima o como contexto, que nombra a
  esta víctima en el cuerpo y trata de su muerte. Son de 19 víctimas; 3 de ellas están entre las 64.

| Fuente | Ceros falsos | Celdas con nota | Densidad | Sin nota localizada |
|---|---|---|---|---|
| Base de este repositorio | | 1 075 | 0,248 | 64 |
| Más el censo de cuerpos ya descargados | 22 (0,7 %) | 1 097 | 0,253 | 61 |
| Más la cota del resto de la búsqueda generosa (reglas sobre el catálogo, sin G0) | 0 de 264 (0 a 1,7 %) | 1 097 a 1 153 | 0,253 a 0,265 | 61 o menos (no se recalculó con las celdas de la cota) |

## Límites

- Lectura automática; el adjudicador es otro modelo, no una persona.
- No ve las notas que el catálogo no tiene ni las que nunca se descargaron y no nombran a la víctima en el titular: 22 es
  lo hallado, no el total.
- La cota inferior (28) no se recalculó en la base con las 22 celdas; un recuento posterior la da en 27, y las víctimas
  que estas celdas rescatan están todas entre las 26 que ganan nota en el marco ampliado
  ([CONTRASTE_DE_MARCO.md](CONTRASTE_DE_MARCO.md)).
- Versión de Ollama 0.40.19 (la base usó 0.40.18), mismo modelo y huella de instrucción.
- Las 22 celdas no se incorporaron a la base.
