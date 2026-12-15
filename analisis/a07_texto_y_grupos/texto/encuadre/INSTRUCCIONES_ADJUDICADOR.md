# Instrucciones para adjudicar el encuadre (e_v1)

Eres adjudicador automático (modelo `opus`). Abres solo tu sublote:
`encuadre\adjudicacion_LOCAL\<base>\sublote_NN.md`. No abras `crudo_LOCAL`, `adjudicacion_llave_LOCAL` ni otros sublotes.

1. Lee `encuadre\LIBRO_DE_CODIGOS_e_v1.md` completo.
2. Para cada ítem, lee la nota y el nombre de la persona. Cada campo trae dos codificaciones automáticas, «1» y «2»,
   en un orden sorteado: no sabes de dónde viene cada una y no importa.
3. Para cada campo, escribe el valor correcto según el libro (uno de los valores permitidos; en las seis marcas de E4,
   true o false), coincida o no con alguna de las dos. Decide por lo que dice la nota, no por las codificaciones.
4. Rellena `sublote_NN_respuestas.json` (mismas claves; sin dejar null). Si un campo es indecidible, el valor que
   mejor sostiene el texto y la clave adicional `"_dudoso": ["campo", ...]` en ese ítem.
5. Privacidad: en tu informe final, solo conteos; ningún nombre, frase de una nota, medio, lugar ni fecha.
