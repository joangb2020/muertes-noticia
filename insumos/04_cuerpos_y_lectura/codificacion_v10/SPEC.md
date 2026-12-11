# Especificación: corpus y codificación v10

Contrato de trabajo del frente "corpus y codificación v10" (27-nov-2026). Se escribió antes del código, según la skill
spec-driven-development; la aprobación humana no es posible a mitad de la tarea , así que este archivo
hace de contrato y se actualiza si una decisión cambia.

## Objetivo

Pasar de la codificación de la v9 (reglas como verdad, modelo de lenguaje sobre fragmentos de 900 caracteres, adjudicador
que veía los dos códigos) a una codificación v10 por par nota y víctima, con:
1. corpus con HTML guardado, texto limpio, fechas con su fuente e id de nota estable;
2. libro de códigos con código de cobertura (1, M, 0, X) y campos de encuadre definidos como atribución;
3. codificador A (reglas) solo como triage, que devuelve campos;
4. codificador B local (qwen3:8b por Ollama, determinista, salida JSON con esquema) ciego a A, al instrumento y a la regla;
5. adjudicación ciega de los desacuerdos;
6. pares de 2024 y 2025 (y años nuevos con cuerpos) con códigos y encuadre;
7. muestra estratificada para lectura humana;
8. red de reutilización de texto (MinHash).

Todo es codificación automática y se declara así.

## Entradas (solo lectura)

- Cachés de la v9: `propuestas\pruebas_v9\A\cache_notas\`, `...\ext2024\cache_notas\` (JSON con `url`).
- Códigos de la v9: `resultados\relectura_adjudicada.csv`, `ext2024\resultados\relectura_2024.csv`, `laultima_relectura.csv`,
  `negativas_*` (LLM y adjudicado).
- Etiquetas del revisor: `00_revision\construccion\lectura_codificacion\salidas\lc04c_*`, `lc04d_*`, `lc08_*` y el mapa
  `lc01c_mapa_alineado.csv`.
- Víctimas: `02_datos\intermedios\victimas_2016_2026.csv` y `victimas_nombres_LOCAL.csv` (nombres solo en memoria).
- Instrumento v10 (otro proceso): `02_datos\intermedios\instrumento_v10\candidatas_a_leer_<anio>.csv`, `evidencia_<anio>.csv`,
  `verdad.py`.
- Cuerpos de años nuevos (otro proceso): `02_datos\intermedios\medios_nacionales\cuerpos_<anio>.csv` y la caché de la librería.

## Salidas

| Ruta | Contenido |
|---|---|
| `intermedios\corpus_v10\notas.csv` | una fila por URL canónica; sin texto |
| `intermedios\corpus_v10\texto_LOCAL\` | texto limpio por nota (no se redistribuye) |
| `intermedios\corpus_v10\plantillas_por_medio.csv` | párrafos de plantilla detectados (huella, no texto) |
| `intermedios\corpus_v10\reutilizacion_pares.csv` | pares de notas con similitud MinHash |
| `intermedios\codificacion_v10\pares_<anio>.csv` | códigos A, B, adjudicado y encuadre por par |
| `intermedios\codificacion_v10\muestra_lectura_humana.csv` | muestra propuesta, sin texto |
| `intermedios\codificacion_v10\b_crudo_LOCAL\` | salida cruda de B (puede traer citas: local) |
| `03_documentacion\libro_de_codigos_v10.md` | libro de códigos |
| `02_datos\informes\codificacion_v10.md` | informe |

## Comandos

Python canon con `-I`: `python -I <script>`.
Orden: `c01_corpus_bajar.py`, `c02_corpus_extraer.py`, `c03_codificador_A.py`, `c04_codificador_B.py`,
`c05_calibrar_B.py`, `c06_adjudicar.py`, `c07_pares.py`, `c08_muestra_lectura.py`, `c09_reutilizacion.py`.

## Estilo

Funciones puras en `cv_comun.py` (canonización de URL, id de nota, normalización, carga de víctimas). Nombres en español.
Ninguna salida con nombres completos de víctimas ni texto de notas, salvo carpetas `_LOCAL`.

## Pruebas

`prueba_cv.py`: canonización e id estable; el codificador A reproduce los casos de COD-01 y COD-02 (sin vía municipio
como 1; léxico ampliado; tokens repetidos por posición); validador del esquema de B; división desarrollo y evaluación
sin fuga (ningún par ni nota de evaluación en desarrollo).

## Límites

- Siempre: red solo por `herramientas\prensa_web.py`, tareas `corpus_*`, tope total 3 000; Ollama local; semilla fija.
- Nunca: escribir fuera de las carpetas asignadas; nombres o texto en tablas compartidas; matar procesos ajenos.
- Si el tope no alcanza: parar y reportar.

## Criterios de éxito

- `notas.csv` cubre las 1 902 URL de la v9 (o explica cada falta) y las candidatas de 2024 y 2025 disponibles.
- B evaluado fuera de la partición de desarrollo con acuerdo, kappa, sensibilidad y especificidad con IC.
- Cada par de `pares_<anio>.csv` tiene código A, código B y código adjudicado (o la razón de que falte).
- Tiempos por par y peticiones de red reportados con su bitácora.
