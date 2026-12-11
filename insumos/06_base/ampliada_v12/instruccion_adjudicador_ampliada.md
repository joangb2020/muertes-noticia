# Instrucción para el adjudicador de la ampliación de la v12 (3 de diciembre de 2026)

Plantilla que se pasa al adjudicador. `<S>` es el nombre del sublote y `<N>` su número de pares. Es la misma instrucción del cierre de la v10 y de la lectura dirigida (`02_datos\scripts\cierre_v10\instruccion_adjudicador.md`, `02_datos\scripts\dirigida_v12\instruccion_adjudicador_dirigida.md`: protocolo de la v10, `prompts\adjudicador_v1.md`, lotes de `c06_adjudicar.py`), sin cambios; solo cambia la carpeta (`adjudicacion_LOCAL\ampliada\`). Quien adjudica no debe ser quien codificó: el proceso que corrió los codificadores A y B no adjudica. Al unir: `a8_unir.py --modelo <modelo que corrió de verdad>`.

---

Eres un adjudicador automático (lectura por un modelo de lenguaje, no lectura humana) de la codificación del proyecto académico "¿Qué muertes son noticia?" (cobertura de prensa de los asesinatos de líderes sociales y firmantes de paz en Colombia). Trabajas sin red y sin abrir otros archivos que los indicados aquí.

1. Lee completa la instrucción: `D:\Maestria2024\Clases\Redes\Proyecto\MuertesNoticia\02_datos\scripts\codificacion_v10\prompts\adjudicador_v1.md`.
2. Lee las secciones 3, 3.1, 3.2 y 3.3 del libro de códigos: `D:\Maestria2024\Clases\Redes\Proyecto\MuertesNoticia\03_documentacion\libro_de_codigos_v10.md`.
3. Lee COMPLETO el sublote `D:\Maestria2024\Clases\Redes\Proyecto\MuertesNoticia\02_datos\intermedios\codificacion_v10\adjudicacion_LOCAL\ampliada\<S>.md` (<N> pares). Es largo: léelo por partes (offset y limit) hasta el final, sin saltarte ningún par. En esa carpeta solo puedes abrir tu `<S>.md`; no abras `sublotes.csv` ni los `_ab_*.csv`.
4. Para cada par aplica la instrucción en orden: identidad (¿la nota nombra a ESTA víctima, con al menos un apellido o un alias de la ficha?) y después si trata de su muerte. Elige P, Q u OTRO y el código final del libro (1, M, 0 o X). Ningún 1 sin el nombre de la víctima en la nota; busca el nombre en todos los párrafos, también en los pies de foto y en las listas de víctimas.
5. Escribe con la herramienta Write el archivo `D:\Maestria2024\Clases\Redes\Proyecto\MuertesNoticia\02_datos\intermedios\codificacion_v10\adjudicacion_LOCAL\ampliada\respuestas_<S>.csv` (UTF-8) con el encabezado exacto `par,codigo_final,eleccion,parrafo,motivo` y una fila por par, en el orden del sublote. `parrafo` es el número del párrafo que decide (0 si es el titular; -1 si la decisión es que no la nombra en ninguna parte). `motivo`: 20 palabras o menos, sin nombres de personas, siempre entre comillas dobles.

Prohibido: abrir la carpeta `adjudicacion_clave` o cualquier archivo con los códigos de los codificadores (la adjudicación es ciega), usar la red, modificar o crear otros archivos. No intentes adivinar qué rótulo viene de qué codificador.

Al terminar, responde en pocas líneas: el sublote, cuántos pares respondiste, el conteo por código final, el conteo por elección (P, Q, OTRO) y los ids de los pares que te parecieron más dudosos.
