# Base de masacres por medios: libro de códigos y diccionario

Segunda base del proyecto, 2022 a 2025, once medios. Lo publicable está en `tablas\` y solo lleva identificadores al azar y
agregados con «<5» (comprobado por `guiones\m15_privacidad.py`, salida `tablas\m15_privacidad.txt`). Todo lo que identifica
un hecho (municipio, fecha, direcciones, texto, identificadores internos ordenados por fecha, víctimas de la lista) está en
`datos_LOCAL\` y no sale de la carpeta; también los registros de los guiones (`datos_LOCAL\logs_LOCAL\`), que imprimen conteos
sin máscara.

## Libro de códigos

- Lector A (reglas): `guiones\m_lector.py` (cabecera) y regla de nombre en `guiones\m03_lectura_A.py`. Un 1 exige municipio,
  marca de hecho colectivo, fecha en la ventana y que la nota trate del hecho.
- Lector B (qwen3:8b con Ollama, mismos pesos y parámetros que en la base): `prompts\b_masacre_v1_sistema.md` y
  `prompts\b_masacre_v1_esquema.json`. Identifica el hecho por municipio, fecha a tres días o menos y varias muertes; no exige
  la marca colectiva.
- Adjudicador (un modelo de lenguaje de uso general, sin contexto previo; nombre y versión en las declaraciones del artículo): `prompts\adjudicador_masacre_v1.md`,
  con el criterio de B.
- Códigos del par nota y masacre: 1 (trata de esta masacre o de sus consecuencias), M (la menciona sin tratarla), 0 (otro
  hecho, otra masacre, otro lugar u otra fecha), X (identidad dudosa); «pendiente» (solo A, sin cuerpo).
- Código final (`m07_union.py`): acuerdo de A y B; adjudicado si discrepan en la decisión binaria; sin código final si
  discrepan entre 0, M y X; solo A si B no lo leyó (titular sin cuerpo o cero no muestreado); heredado de la base por nombre.

## `tablas\base_celdas_masacres.csv` (una fila por masacre y medio)

| Columna | Qué es |
|---|---|
| id_publico | Identificador al azar `MS<nnn>` (permutación con semilla fija; sin año ni orden de fecha) |
| medio | Uno de los once medios |
| estado_sim, y_sim | Estado y valor (1, 0, vacío) con la máscara simétrica, la principal: toda celda sin archivo queda sin observar |
| estado_act, y_act | Lo mismo con la máscara de la base (un 1 hallado vuelve nota una celda sin archivo); sensibilidad |

Estados: con nota (1); cero leído, cero sin candidatas, cero por corte (0); sin archivo, sin decidir (vacío). Cero por corte:
la celda solo tiene candidatas con la palabra «masacre» sin lugar que no se leyeron. Sin archivo incluye la regla de catálogo
de la serie de tiempo en 2022 y 2023 y El Heraldo antes del 6 de septiembre de 2024.

## `tablas\base_masacres.csv` (una fila por masacre)

| Columna | Qué es |
|---|---|
| id_publico | El mismo identificador al azar |
| anio | Año del hecho |
| region | Región de Indepaz del departamento; «otras regiones» o «sin publicar» si la combinación con el año y el tamaño tiene menos de cinco masacres |
| tamano | «3» o «4 o más o sin dato»; «sin publicar» por la misma regla |
| grado_sim, obs_sim | Medios con nota y celdas observadas (máscara simétrica) |
| sin_nota_sim | 1 si ninguna celda tiene nota localizada (máscara simétrica) |

No lleva municipio, fecha, departamento, víctimas de la lista ni atributos leídos de las notas (ámbito, fosa, responsable):
esos están en `datos_LOCAL\masacres_atributos_LOCAL.csv`.

## Tablas agregadas

`m01_por_anio.csv`, `m01_por_region.csv`, `m07_*.csv`, `m08_estados.csv`, `m08_sin_nota.csv`, `m09_familia_*.csv`,
`m09b_resolucion.csv`, `m10_*.csv`, `m11_*.csv`, `m12_fuera_de_lista.csv`, `m16_*.csv`, `m05b_titulares.csv`, `m14_cifras.csv`
(macros publicadas). En todas, conteos de 1 a 4 como «<5» y supresión secundaria donde el total se conoce.
