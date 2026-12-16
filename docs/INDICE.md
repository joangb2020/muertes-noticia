# Índice de la documentación: qué leer según la pregunta

Este documento responde a «¿dónde está la respuesta a mi duda?». Cada fila lleva una pregunta típica y el documento que
la contesta. Todos los documentos están en esta carpeta salvo que se diga otra cosa, y cada uno empieza diciendo qué
responde.

## Por dónde empezar

1. [`../README.md`](../README.md): qué es el estudio, cómo correr los cálculos y el alcance de la reproducción (detalle
   por etapa en [`REPRODUCIR.md`](REPRODUCIR.md)).
2. [`PREGUNTAS_Y_RESPUESTAS.md`](PREGUNTAS_Y_RESPUESTAS.md): más de cien preguntas con respuesta corta, cifra y enlace a
   la comprobación. Las incómodas van primero.
3. [`COMO_SE_HIZO_LA_BASE.md`](COMO_SE_HIZO_LA_BASE.md): el recorrido completo de la lista pública a la matriz víctima por
   medio, con un diagrama de conteos de punta a punta.

4. El documento vigente es el artículo corto, en [`../articulo/corto/`](../articulo/corto/), con su respaldo en
   [`../articulo/extendido/`](../articulo/extendido/).
   [`estudios/2026-12-12/DECISIONES_DE_ENTREGA.md`](estudios/2026-12-12/DECISIONES_DE_ENTREGA.md) explica el documento de
   entrega anterior (`../articulo/anteriores/informe_15/informe_15.pdf`), qué quedó en él y qué en la versión extensa, y
   el orden de las cifras 64, 53 y 38.

## Según la pregunta

| Si la pregunta es... | Leer |
|---|---|
| ¿De dónde sale este número? | [`PREGUNTAS_Y_RESPUESTAS.md`](PREGUNTAS_Y_RESPUESTAS.md) (cada cifra con su guion), [`../resultados/COMPARACION_CIFRAS.md`](../resultados/COMPARACION_CIFRAS.md) (y, histórica, [`../resultados/COMPROBACION.md`](../resultados/COMPROBACION.md)) |
| ¿Cómo se pasó de la lista de Indepaz a la base? | [`COMO_SE_HIZO_LA_BASE.md`](COMO_SE_HIZO_LA_BASE.md) |
| ¿Qué páginas se pidieron, a qué sitios, con qué parámetros y cuántas veces? | [`CONSULTAS.md`](CONSULTAS.md) |
| ¿Cómo se buscó la nota de cada víctima (reglas, ventana, prioridades)? | [`CONSULTAS.md`](CONSULTAS.md), sección de candidatura, y [`COMO_SE_HIZO_LA_BASE.md`](COMO_SE_HIZO_LA_BASE.md), etapa 5 |
| ¿Quién leyó las notas y con qué instrucciones? ¿Qué mide el kappa? | [`INSTRUMENTO_DE_LECTURA.md`](INSTRUMENTO_DE_LECTURA.md) |
| ¿Qué es cada columna de cada tabla? | [`DICCIONARIO_DE_DATOS.md`](DICCIONARIO_DE_DATOS.md) |
| ¿Cuándo una celda es 1, 0 o sin observar? | [`DICCIONARIO_DE_DATOS.md`](DICCIONARIO_DE_DATOS.md), sección de estados de celda |
| ¿Por qué esta ventana, estos medios, esta unidad? ¿Qué pasa si se cambia? | [`DECISIONES.md`](DECISIONES.md) |
| ¿Qué no puede decir la base? ¿Hubo lectura humana? | [`LIMITES_Y_VALIDEZ.md`](LIMITES_Y_VALIDEZ.md) |
| ¿Qué quiere decir esta palabra? | [`GLOSARIO.md`](GLOSARIO.md) |
| ¿Fuentes, permisos, `robots.txt`, conteos por sitio y anexo de rutas? | [`INSUMOS_Y_PROCEDIMIENTO.md`](INSUMOS_Y_PROCEDIMIENTO.md) |
| ¿Cómo se define cada código de lectura y los campos de encuadre? | [`libro_de_codigos_v10.md`](libro_de_codigos_v10.md) (versión anterior del libro; ver las diferencias en [`INSTRUMENTO_DE_LECTURA.md`](INSTRUMENTO_DE_LECTURA.md)) |
| ¿Qué hacen los cálculos de red, nulo y modelos? | [`../METODO.md`](../METODO.md), sección de cálculos, y los guiones de `../analisis/` |
| ¿Qué estudios complementarios se hicieron? | [`estudios/2026-12-11/`](estudios/2026-12-11/): [masacres](estudios/2026-12-11/MASACRES.md), [grupos armados](estudios/2026-12-11/GRUPOS_ARMADOS.md), [revisión de los ceros](estudios/2026-12-11/REVISION_DE_CEROS.md), [serie de tiempo](estudios/2026-12-11/SERIE_DE_TIEMPO.md) (la lectura por año vigente está en [todos los años](estudios/2026-12-12/TODOS_LOS_ANIOS.md)), [reanálisis de la red](estudios/2026-12-11/REANALISIS.md), [bibliografía](estudios/2026-12-11/BIBLIOGRAFIA.md), [marco ampliado](estudios/2026-12-11/MARCO_AMPLIADO.md), [diseño de la lectura humana](estudios/2026-12-11/LECTURA_HUMANA.md); guiones y agregados en las carpetas temáticas de `../analisis/` (correspondencia con la organización anterior en [`../analisis/LEEME.md`](../analisis/LEEME.md)) |
| ¿El nulo de la red muestrea bien? ¿Qué contrastes son firmes, cuáles quedan al borde y qué era familia declarada? | [`estudios/2026-12-11/NULO_DE_LA_RED.md`](estudios/2026-12-11/NULO_DE_LA_RED.md); guiones en [`../analisis/a02_red/nulo_lazos/`](../analisis/a02_red/nulo_lazos/) |
| ¿Cuánto de la baja de 64 a 38 es por los medios y cuánto por la búsqueda? ¿Se sostienen las conclusiones si la lectura se equivoca? | [`estudios/2026-12-11/CONTRASTE_DE_MARCO.md`](estudios/2026-12-11/CONTRASTE_DE_MARCO.md); guiones en [`../analisis/a01_base_y_cifra/conciliacion/`](../analisis/a01_base_y_cifra/conciliacion/) |
| ¿Cuál es el documento de entrega? ¿Por qué 64 primero, luego 53 y luego 38? ¿Qué pasa con las 22 celdas de la revisión de los ceros y la regla de pago? ¿Hubo lectura humana? | [`estudios/2026-12-12/DECISIONES_DE_ENTREGA.md`](estudios/2026-12-12/DECISIONES_DE_ENTREGA.md) |
| ¿Las conclusiones valen para otros años? ¿Qué es propio del núcleo? ¿Y antes de 2022? ¿Masacres por año? | [`estudios/2026-12-12/TODOS_LOS_ANIOS.md`](estudios/2026-12-12/TODOS_LOS_ANIOS.md); guiones en [`../analisis/a06_anios/todos_los_anios/`](../analisis/a06_anios/todos_los_anios/) y [`../analisis/a05_masacres/masacres_parte3/`](../analisis/a05_masacres/masacres_parte3/) |
| ¿Cambian los modelos con la máscara de la red? ¿Qué aporta la cercanía? ¿Mejora la predicción un efecto de hecho? ¿Cuántos medios nombran a Indepaz? | [`estudios/2026-12-12/MODELOS_DOS_MASCARAS.md`](estudios/2026-12-12/MODELOS_DOS_MASCARAS.md); guiones en [`../analisis/a03_modelos/modelos_dos_mascaras/`](../analisis/a03_modelos/modelos_dos_mascaras/) |
| ¿Cómo se muestran en vivo el anidamiento, las comparaciones múltiples, las cotas y el texto de las notas? | [`../laboratorio/LEEME_RED.md`](../laboratorio/LEEME_RED.md) y [`../laboratorio/LEEME_TEXTO.md`](../laboratorio/LEEME_TEXTO.md): dos páginas interactivas, con la guía de cinco minutos y el origen de cada cifra |
| ¿Cómo se construye cada intervalo del artículo? | Sección 2.5 y Tabla 1 del [artículo](../articulo/corto/) |
| ¿Qué se puede investigar a partir de aquí? | [`LINEAS_ABIERTAS.md`](LINEAS_ABIERTAS.md): seis líneas con lo que ya está, lo que falta y el primer paso |
| ¿Qué se puede repetir desde este repositorio y qué no? | [`REPRODUCIR.md`](REPRODUCIR.md) (alcance de cada etapa), [`../README.md`](../README.md), sección de alcance, y [`COMO_SE_HIZO_LA_BASE.md`](COMO_SE_HIZO_LA_BASE.md), sección de reproducción |

## Orden de autoridad

Si dos documentos dicen cosas distintas, vale el código. Las diferencias conocidas entre el código y los documentos
están anotadas en [`COMO_SE_HIZO_LA_BASE.md`](COMO_SE_HIZO_LA_BASE.md), sección «Diferencias entre documentos y código».
