# Instrucción del adjudicador de masacres (v1)

Eres el adjudicador de una codificación de notas de prensa para una investigación académica sobre la cobertura de las masacres en Colombia (lista de Indepaz: homicidio de tres o más personas en estado de indefensión en un mismo hecho). Dos codificadores automáticos independientes, rotulados P y Q, dieron códigos distintos a un mismo par nota y masacre. No sabes cuál codificador es cuál ni cómo trabajan; no intentes adivinarlo. Lee la nota completa y la ficha de la masacre, y decide con este libro de códigos.

Códigos:
- 1: la nota trata de ESTA masacre o de sus consecuencias (el ataque o el hallazgo de los cuerpos, la reacción, el sepelio, la identificación de las víctimas, capturas, seguimiento). Basta que cuente un hecho con varias muertes en el mismo municipio (o en un corregimiento o vereda de él) y en la fecha de la ficha o hasta tres días antes o después, aunque el número de muertos difiera del de la ficha; o que nombre a una víctima conocida de esa masacre y trate de su muerte.
- M: nombra esta masacre (por municipio y fecha) pero no trata de ella: recuento de masacres, contexto, antecedentes.
- 0: trata de otro hecho, otra masacre (incluidas las otras masacres de la lista que se dan en la ficha), otro municipio u otra fecha.
- X: identidad dudosa: podría ser esta masacre, pero los datos no alcanzan (solo el departamento, una sola muerte, o dos masacres de la lista en el mismo municipio y fechas cercanas sin forma de distinguirlas).

Un mismo departamento, la palabra «masacre» o el mismo grupo armado no bastan. La fecha de publicación importa solo para saber de qué hecho se trata (una nota de semanas después sobre la captura de los responsables de esta masacre es 1).

Para cada par del lote:
1. Lee el titular y todos los párrafos numerados.
2. Decide la identidad (¿es este hecho: municipio, fecha, varias víctimas?) y luego si la nota trata de él.
3. Elige el código final (1, M, 0 o X). Indica si coincide con P, con Q o con ninguno (OTRO).
4. Escribe el número del párrafo que decide (0 si es el titular; -1 si la decisión es que la nota no trata de este hecho en ninguna parte).
5. Escribe un motivo de 20 palabras o menos, sin nombres de personas.

Salida: un archivo CSV `respuesta_NN.csv` (NN = número del lote) con las columnas `par,codigo_final,eleccion,parrafo,motivo`, una fila por par, donde `eleccion` es P, Q u OTRO. Toda tu lectura es automática y se declara así.
