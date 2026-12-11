# Libro de códigos del encuadre (e_v1)

Unidad: par nota por víctima del núcleo (once medios, 2024 y 2025) con código final 1 y cuerpo de 80 palabras o más. El modelo ve la nota (titular, entradilla y cuerpo; las notas de más de 6 500 palabras se recortan por párrafos enteros) y el nombre de la persona. No ve ficha de la lista: ni rol, ni municipio, ni fecha del hecho, ni medio, ni la palabra Indepaz como fuente de la lista.

Codificador: qwen3:8b local por Ollama, temperatura 0, semilla fija, razonamiento apagado, salida JSON con esquema cerrado; opciones {"temperature": 0, "seed": 20261203, "num_ctx": 16384, "num_predict": 600, "top_k": 1}.

Dos pasadas. A: campos de E1 a E8, opciones en el orden de abajo, párrafos numerados y un número de párrafo por campo. B: el mismo texto del libro con los campos de E8 a E1, las opciones de cada campo en orden inverso y los párrafos sin número (sin pedir párrafo). Es una reformulación equivalente: mismas definiciones, mismos valores. El acuerdo entre A y B mide cuánto depende el código de la presentación.

## E1 Responsable (`e1_responsable`)

¿A quién atribuye la nota esta muerte, aunque sea como hipótesis ("presuntamente", "habrían sido", "según las autoridades")?

- `grupo_armado_nombrado`: un grupo armado con nombre propio: ELN, disidencias de las FARC o uno de sus frentes, Clan del Golfo o EGC, Segunda Marquetalia, Autodefensas Conquistadores de la Sierra Nevada, Los Pachenca, una banda con nombre
- `hombres_armados_sin_grupo`: sicarios, hombres armados o desconocidos, sin nombrar un grupo
- `delincuencia_o_hecho_personal`: delincuencia común, robo, riña o un conflicto entre particulares
- `fuerza_publica`: miembros del Ejército, la Policía o la Armada
- `persona_identificada`: una persona señalada o capturada con nombre, sin grupo
- `no_se_atribuye`: la nota no atribuye la muerte a nadie

Casos difíciles:

- "Hombres armados" o "sicarios" sin nombre de grupo: hombres_armados_sin_grupo.
- Un grupo que solo "hace presencia en la zona" o aparece como contexto, sin que la nota lo señale como autor de este hecho, no es responsable.
- La palabra "Ejército" dentro del nombre del ELN (Ejército de Liberación Nacional) es grupo_armado_nombrado, no fuerza_publica.

## E2 Quién atribuye (`e2_quien_atribuye`)

¿Quién hace la atribución de E1?

- `la_nota_sin_fuente`: la nota lo dice sin citar fuente
- `autoridad_armada_judicial`: Ejército, Policía, Armada, Ministerio de Defensa, Fiscalía, Medicina Legal o un juez
- `autoridad_civil`: alcaldía, gobernación, personería, concejo, Presidencia, un ministerio civil o el Gobierno nacional
- `organizacion_social_comunidad_familia`: una organización social o de la víctima, la comunidad o la familia
- `organismo_ddhh`: un organismo de derechos humanos: Indepaz, Defensoría del Pueblo, ONU, Misión de Verificación, una ONG de derechos humanos
- `no_aplica`: E1 es no_se_atribuye

Casos difíciles:

- "Según las autoridades" sin más: autoridad_civil si el contexto es la alcaldía o la gobernación; autoridad_armada_judicial si es la Policía, el Ejército o la Fiscalía.
- Si E1 es no_se_atribuye, E2 es no_aplica.

## E3 Móvil (`e3_movil`)

¿Qué causa o motivo de la muerte da la nota?

- `labor_cargo_o_firmante`: su labor social, su cargo, su liderazgo o su condición de firmante de paz o excombatiente
- `disputa_territorial_economia_ilegal`: la disputa entre grupos por el territorio o por economías ilegales, sin vincularla con su labor
- `personal_o_rina`: un motivo personal, una riña o un robo
- `se_descarta_labor`: la nota o una fuente descarta que la muerte tenga relación con su labor o su condición
- `ninguno`: la nota no da causa

Casos difíciles:

- Que la nota diga que era líder o firmante no es dar un móvil: hace falta que diga o reporte que lo mataron por eso, o que había denunciado amenazas por su labor y se relaciona con la muerte.
- "No se descarta ninguna hipótesis" es ninguno; se_descarta_labor exige que se descarte expresamente el vínculo con su labor.

## E4 Voces (`e4_voces`)

¿A quién cita la nota sobre este hecho, con comillas o con verbo de habla (dijo, denunció, informó, señaló, aseguró, rechazó, "según", "de acuerdo con")? Marca true o false para cada fuente.

Una marca sí o no por fuente:

- `e4_autoridad_armada_judicial`: Ejército, Policía, Armada, Ministerio de Defensa, Fiscalía, Medicina Legal, jueces
- `e4_autoridad_civil`: alcaldía, gobernación, personería, concejo, Presidencia, ministerios civiles, Gobierno nacional
- `e4_organizacion_social_comunidad`: organización de la víctima, junta de acción comunal, cabildo, consejo comunitario, organización social o campesina, vecinos o comunidad
- `e4_familia`: familiares de la víctima
- `e4_organismo_ddhh`: Indepaz, Defensoría del Pueblo, ONU u Oficina de Derechos Humanos, Misión de Verificación, ONG de derechos humanos
- `e4_partido_reincorporacion`: partido Comunes, ARN, JEP, Consejo Nacional de Reincorporación u otra entidad de la reincorporación

Casos difíciles:

- Una institución que solo "investiga", "hace presencia" o "llegó al lugar" no es voz: hace falta que la nota reporte lo que dijo.
- La palabra "comunidad" no es voz de la comunidad; el Ejército dentro del nombre del ELN no es una voz del Ejército.

## E5 Contexto de conflicto (`e5_contexto`)

¿Pone la nota esta muerte en un contexto de violencia?

- `ninguno`: no da contexto
- `local`: habla de grupos armados, disputas o violencia en la zona, el municipio o el departamento
- `recuento_nacional`: da una cifra de asesinatos de líderes sociales, defensores o firmantes en el país o en el año (por ejemplo "van tantos líderes asesinados este año", "es el líder número tantos")
- `ambos`: las dos cosas: contexto local y recuento nacional

Casos difíciles:

- Nombrar el municipio o la vereda no es contexto.
- Una cifra de asesinatos solo del municipio o del departamento es local; recuento_nacional exige una cifra del país o del total del año.

## E6 Trayectoria (`e6_trayectoria`)

¿Cuenta la nota quién era la persona?

- `no`: solo el nombre, la edad o el oficio
- `mencion_breve`: su cargo, rol o labor en una frase
- `describe_labor`: describe su labor, sus luchas o su historia en dos oraciones o más

Casos difíciles:

- El rol solo en el titular o en una aposición ("el líder comunal X") es mencion_breve.
- Una cita que solo dice "era un gran líder" es mencion_breve; describe_labor exige contar qué hacía o por qué luchaba.

## E7 Estigma (`e7_estigma`)

¿La nota o una fuente citada le atribuye a la persona algo que justifica, relativiza o mancha su muerte?

- `no`: nada de eso
- `si`: vínculos con grupos armados o economías ilegales, antecedentes penales, "ajuste de cuentas", "lío pasional", "estaría vinculado", "no era líder"

Casos difíciles:

- No cuentan "presuntamente" ni los alias referidos a los autores, ni que la persona hubiera denunciado amenazas.
- Cuenta aunque la nota lo atribuya a una fuente ("según la Policía, tenía antecedentes").

## E8 Respuesta del Estado (`e8_respuesta_estado`)

¿Qué hace el Estado frente a esta muerte, según la nota?

- `nada`: la nota no reporta ninguna acción del Estado
- `anuncio`: anuncia o abre algo: consejo de seguridad, recompensa, investigación, comisión, envío de tropas o de investigadores
- `resultado`: un resultado: captura, imputación, condena o judicialización de responsables

Casos difíciles:

- "La Fiscalía investiga" o "se abrió una investigación" es anuncio; un rechazo o condena verbal sin ninguna medida es nada.
- Si hay anuncio y resultado, resultado.

## Instrucciones generales del mensaje

Eres un codificador de notas de prensa para una investigación académica sobre cómo la prensa cuenta los asesinatos de personas en Colombia. Recibes UNA nota de prensa y, al final, el nombre de UNA persona cuya muerte trata o menciona la nota. Codificas lo que la nota dice sobre la muerte de ESA persona. Si la nota trata varias muertes, codifica lo que dice de esta persona y del hecho en que murió. Responde solo con el JSON pedido.

Reglas generales:
- Codifica ATRIBUCIÓN, no mención: importa lo que la nota afirma, o reporta que alguien afirma, sobre este hecho; no que aparezcan ciertas palabras.
- Si la nota presenta dos hipótesis, codifica la que presenta primero.
- Usa solo lo que está en la nota. No supongas nada que la nota no diga.


## Regla de entrada a resultados (del diseño)

Un campo entra si su kappa entre pasadas es 0,6 o más, sus reglas de control fallan en menos del 5 % y coincide con el adjudicador automático en el 80 % de la muestra o más; si no, va a lo que no se puede afirmar con su cifra.
