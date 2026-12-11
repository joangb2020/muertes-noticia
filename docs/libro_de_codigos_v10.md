# Libro de códigos v10: cobertura y encuadre por par nota y víctima

> **Nota de versión.** Versión del 27 de noviembre de 2026. Las diferencias con lo que el código hizo después (qué pares
> lee B, adjudicación solo automática, lista de nombres de A, ciclo de lectura) están en
> [INSTRUMENTO_DE_LECTURA.md](INSTRUMENTO_DE_LECTURA.md), sección 12.

Proyecto "¿Qué muertes son noticia?", fase 1. Versión v10, 27 de noviembre de 2026. Lo aplican tres codificadores automáticos (A por reglas, B modelo de lenguaje local, adjudicador) y, sobre una muestra, la lectura humana de Joan. Hasta que exista esa lectura, **todo código es automático** y se nombra así ("confirmada por la codificación automática", nunca "leída").

Archivos que lo implementan: `02_datos\scripts\codificacion_v10\prompts\b_v*_sistema.md` (instrucción de B, que copia las secciones 3 a 5 de este libro), `prompts\b_v*_esquema.json` (escalas), `c03_codificador_A.py` (sección 6) y `c06_adjudicar.py` (sección 7).

## 1. Unidad

- **Nota**: una URL de un medio, identificada por `id_nota`, el sha1 de su URL canónica (https, host sin "www.", ruta decodificada sin barra final ni sufijo AMP, sin fragmento ni parámetros de seguimiento; función `url_canonica` de `cv_comun.py`). El id no depende del contenido de la caché (corrige REP-01).
- **Víctima**: una persona de las listas de Indepaz, identificada por su `id` de `02_datos\intermedios\victimas_2016_2026.csv`.
- **Par**: una nota y una víctima. Se codifica todo par que el instrumento v10 propone (todas las candidatas de cada celda víctima por medio, sin tope) y todo par de la lectura de ausencias. La celda víctima por medio se arma después, con la regla de verdad del instrumento (`instrumento_v10\verdad.py`).
- **Texto que se lee**: titular, entradilla y los párrafos del cuerpo y los pies de foto de la extracción limpia (`corpus_v10\texto_LOCAL\`). Quedan fuera los párrafos marcados como plantilla del sitio, "lea también" y titulares de otras notas, avisos de redes, inserciones de redes sociales, ficha del autor, avisos legales y avisos de muro de pago (`limpieza.py`).

## 2. Qué no codifica este libro

- **La ventana temporal.** Que la nota caiga dentro o fuera de la ventana del hecho (antes F) lo calcula el código con la fecha de publicación de la nota (`corpus_v10\notas.csv`, columna `fecha_publicacion`), no el codificador. Una nota sustantiva de otro año sigue siendo 1.
- **La intención del medio.** Ningún código dice por qué una nota existe o falta; se registra si es localizable y qué dice.

## 3. Código de cobertura

| Código | Nombre | Definición | Cuenta como nota de la víctima |
|---|---|---|---|
| 1 | Sustantiva | La nota identifica a esta víctima y trata de su muerte o de sus consecuencias inmediatas: el ataque, el hallazgo del cuerpo, la reacción de autoridades u organizaciones, el sepelio, la búsqueda, captura o judicialización de responsables, el seguimiento del caso. Una nota sobre un hecho con varias víctimas (masacre, ataque, crisis) es 1 si nombra o describe a esta persona como una de ellas, aunque sea en una lista de los muertos de ese hecho. | Sí |
| M | Mención | La nota nombra a esta víctima pero no trata de su muerte: recuento de casos de otros días, párrafo de contexto o antecedentes, nota sobre otro tema, amenazas previas a la muerte. | No en la cifra principal; sí en la sensibilidad y en la arista ordinal (mención) |
| 0 | No trata de la víctima | La nota no nombra ni describe a esta víctima. Trata de otra persona, de otro hecho o de otro lugar, aunque sea del mismo municipio, del mismo departamento o del mismo tipo de víctima. | No |
| X | Identidad dudosa | La nota trata de una muerte que podría ser la de esta víctima, pero los datos no alcanzan o no calzan: el nombre se parece pero cambia el municipio, la edad, el oficio o la fecha; o la nota no da nombre y describe a alguien cuyo rol, lugar y fecha coinciden sin que se pueda descartar a otra persona. | No; la celda queda sin verdad hasta que la adjudique una persona |

### 3.1 Reglas de decisión, en orden

1. **Identidad.** Se busca el nombre en el titular y los párrafos. Se aceptan variantes: sin tildes; una letra distinta (Yeison o Jeison, Jhon o John); nombre de pila omitido; un nombre de pila con un apellido; apodo, alias o nombre indígena si el lugar o el hecho calzan. Un solo apellido común sin otro dato no identifica a nadie. **Coincidir solo en el nombre de pila no es identidad**: si ningún apellido coincide, la nota no nombra a la víctima.
2. Si la nota la nombra y trata de su muerte, 1. Si la nombra y no trata de su muerte, M. Tratar de su muerte incluye la desaparición o el secuestro que terminó en su muerte y una nota centrada en otra víctima del mismo hecho.
3. **Cobertura colectiva sin nombre.** Si no la nombra, pero la lista de Indepaz la pone en un mismo hecho con otras víctimas (mismo identificador de hecho: misma fecha y municipio) y la nota trata de ese hecho (masacre, fosa, ataque con varios muertos, en el mismo municipio, con tres días o menos de diferencia y publicada después del hecho): **X**, con la marca de cobertura colectiva (`B_regla_sin_nombre` = 1, `B_hecho_colectivo` verdadero, `B_nombra` = no). Regla adoptada tras la validación empírica (VAL-01: 50 de 796 aristas sin nombre eran de otra persona): **ningún 1 sin el nombre de la víctima en la nota**; los casos sin nombre van a lectura humana. El codificador B da 1 en estos casos (su instrucción lo pide para poder contarlos) y `c04_codificador_B.py` lo pasa a X de forma automática y declarada (`codigo_final_B`); el 1 crudo queda en `B_codigo_crudo`. Así se conserva la información para la arista ordinal de la propuesta I4 (ninguna, mención o cobertura colectiva, sustantiva individual).
4. Si no la nombra y la nota da el nombre de otra persona, o la persona es otra víctima de la lista: 0, aunque la nota trate de un hecho colectivo, salvo el caso de la regla 3. Para no confundirlas, el codificador recibe las otras víctimas de la lista del mismo departamento con 30 días o menos de diferencia, con las del mismo hecho marcadas.
5. Si no la nombra, la nota no da ningún nombre y rol, municipio y fecha coinciden con la ficha: X. Si no coinciden: 0.
6. Un mismo municipio, departamento o rol no basta. Un municipio que se llama como un departamento (Caldas, Bolívar, Nariño, Arauca) o como un municipio de otro departamento (Argelia de Antioquia y del Cauca) no es coincidencia.

### 3.2 Ejemplos (nombres inventados; los lugares ilustran errores que la revisión halló)

| Nota | Ficha | Código | Por qué |
|---|---|---|---|
| "Asesinan a Pedro Pérez Gómez, presidente de la JAC de la vereda El Hoyo, en Toribío" | Pedro Pérez Gómez, Toribío, misma fecha | 1 | Nombre completo y trata de su muerte |
| "Fiscalía captura a alias el Mono por el homicidio del líder Pedro Pérez" (cinco meses después) | ídem | 1 | Consecuencia inmediata (judicialización); la ventana se calcula aparte |
| "Van 120 líderes asesinados este año; el último, en Tumaco. En enero fue asesinado Pedro Pérez en Toribío" | ídem | M | Recuento: lo nombra, no trata de su muerte |
| "Masacre en un municipio del Guaviare: estos son los nombres de las ocho víctimas" con la lista | una de las ocho | 1 | Hecho con varias víctimas; está en la lista de muertos de ese hecho |
| "Asesinan a Jaime Torres Ruiz, líder indígena, en Ricaurte" | Jhon Prado Mena, Tumaco, cuatro días después | 0 | Otro nombre y otro municipio; parecido solo en el nombre de pila |
| "Asesinan a líder comunal en zona rural de Toribío" sin nombre, misma fecha | Pedro Pérez Gómez, presidente de JAC, Toribío | X | Rol, lugar y fecha coinciden; no se puede descartar a otra persona |
| "Hallan fosa con ocho cuerpos en zona rural de un municipio del Guaviare" sin nombres | víctima que la lista pone en ese hecho con otras siete | X, cobertura colectiva | Regla 3: sin nombre no hay 1; va a lectura humana |
| "Capturan a alias el Mono, señalado de asesinar a tres líderes", nombra a otros dos | víctima del mismo departamento, otro hecho | 0 | Regla 4: la lista no la pone en ese hecho y la nota nombra a otras personas |
| "Exalcalde asesinado en Marulanda, Caldas" | víctima de Caldas, Antioquia | 0 | Municipio homónimo de un departamento |
| "Crisis del Catatumbo: más de 80 muertos" sin nombres | víctima de Tibú en esa semana | 0, con hecho colectivo | No nombra ni describe a esta persona |

### 3.3 Casos difíciles

- **Boletines y "en vivo".** Si una de sus entradas trata de la muerte de la víctima, 1; si solo la nombra en una línea de recuento, M. Formato "boletín" o "en vivo".
- **Muro de pago.** Se codifica el texto visible. Si lo visible no permite decidir y el titular nombra a la víctima y su muerte, 1; si no, el código que dé lo visible y la bandera `muro_pago` de `notas.csv`.
- **Notas sobre amenazas o atentados previos** a la fecha del hecho: si tratan del ataque que la mató, 1; si tratan de una amenaza anterior, M (cobertura previa al deceso, variable aparte del instrumento).
- **Homónimos y figuras públicas.** Un futbolista, artista o político homónimo: 0.
- **Víctima nombrada solo en un pie de foto**: cuenta como nombrada; el código depende de si la nota trata de su muerte.
- **Dos víctimas en la misma nota**: cada par se codifica por separado; la nota puede ser 1 para las dos.

## 4. Campos de encuadre por par

Se codifican solo si el código es 1 o M; si es 0 o X valen "no aplica" (o falso, cero, lista vacía). Todos se definen como **atribución, no mención**: importa lo que la nota afirma o reporta que alguien afirma sobre este hecho, no que aparezcan ciertas palabras. Esto corrige RAS-01 a RAS-03 de la revisión (los rasgos de la v9 eran menciones por expresiones regulares). Son atributos de la arista víctima por medio (revisión metodológica, 2.e, punto 4), no de la víctima.

| Campo (columna en `pares_<anio>.csv`) | Pregunta | Escala | Casos difíciles |
|---|---|---|---|
| Rol con que se nombra (`B_rol_nombrado`) | ¿Cómo presenta la nota a la víctima? | `lider_social`, `lider_comunal`, `autoridad_etnica`, `defensor_ddhh`, `firmante_paz`, `lider_campesino`, `ambientalista`, `sindicalista`, `politico`, `docente`, `periodista_comunicador`, `otro_rol`, `sin_rol` | Si la nota da varios roles, el del titular; si el titular no da ninguno, el primero del cuerpo. "Comunero" o "docente indígena" sin cargo de liderazgo: `otro_rol` o `docente` |
| Responsable atribuido (`B_responsable`) | ¿A quién atribuye la nota este asesinato, aunque sea como hipótesis? | `eln`, `disidencias_farc`, `clan_del_golfo`, `otro_grupo_armado`, `fuerza_publica`, `delincuencia_comun`, `persona_identificada`, `desconocidos`, `ninguno` | Un grupo que solo "hace presencia en la zona" no es responsable atribuido. Las ACSN y Los Pachenca son `otro_grupo_armado`, no Clan del Golfo. "Hombres armados" o "sicarios" sin grupo: `desconocidos`. Si hay dos hipótesis, la que la nota presenta primero |
| Quién lo atribuye (`B_atribuye`) | ¿Quién hace esa atribución? | `la_nota` (el periodista sin fuente), `fuerza_publica`, `fiscalia`, `autoridad_local`, `indepaz`, `defensoria`, `onu_mision`, `comunes_jep`, `organizacion_social`, `familia_comunidad`, `otra_fuente`, `no_aplica` | "Según las autoridades" sin más: `autoridad_local` si el contexto es la alcaldía o la gobernación, `fuerza_publica` si es la Policía o el Ejército |
| Voces citadas (`B_voces`) | ¿De qué fuentes reporta la nota lo que dicen sobre este hecho, y cómo? | Lista de `fuente:tipo`; fuente en `indepaz`, `defensoria`, `fiscalia`, `fuerza_publica`, `autoridad_local`, `onu_mision`, `comunes_jep`, `organizacion_social`, `familia_comunidad`, `otra`; tipo `directa` (entre comillas) o `indirecta` (verbo de habla: dijo, denunció, informó, señaló; o "según") | Una institución que "investiga" o "hace presencia" no es voz. El Ejército en el nombre del ELN no es fuerza pública. "Comunidad" como palabra no es voz de la comunidad. La ONU es `onu_mision`, no organización social |
| Justificación o estigma (`B_estigma`, `B_quien_estigma`; cita en la salida cruda local) | ¿La nota o una fuente citada atribuye a la víctima algo que justifica, relativiza o mancha su muerte? | verdadero o falso; quién; el texto que lo sostiene (25 palabras o menos, solo en `b_crudo_LOCAL`) | No cuenta "presuntamente" ni alias referidos a los autores, ni que la víctima hubiera denunciado amenazas. Sí cuenta "estaría vinculado a", "ajuste de cuentas", "tenía antecedentes", "no era líder" |
| Agencia del verbo principal (`B_agencia`) | ¿Cómo cuenta la nota la muerte en el titular (o en la primera oración que la cuenta)? | `activa_con_agente` (el autor es sujeto o complemento explícito: "sicarios asesinaron a", "fue asesinado por disidencias"), `pasiva_sin_agente` ("fue asesinado", "fue hallado muerto"), `impersonal` ("asesinan a", "se registró el asesinato", "el asesinato de", "murió"), `no_aplica` | La pasiva con agente explícito cuenta como con agente. La tercera persona del plural sin sujeto ("matan a") es impersonal |
| Organización social nombrada (`B_organizacion_social`) | ¿La nota vincula a la víctima con una organización social o comunitaria con nombre? | 1 o 0 (el nombre queda en la salida cruda) | "Junta de acción comunal de la vereda X" cuenta; "la comunidad" no |
| Hecho colectivo (`B_hecho_colectivo`) | ¿La nota trata un hecho con varias víctimas o un recuento de varios asesinatos? | verdadero o falso | Una masacre, un ataque con varios muertos, una crisis regional, un recuento anual |
| Réplica de agencia (`B_replica_agencia`) | ¿La nota se atribuye a una agencia o reproduce un comunicado casi completo? | verdadero o falso | Colprensa, EFE, AFP, Europa Press, AP, Reuters; comunicado de Indepaz o de la Defensoría reproducido. La red de reutilización (`corpus_v10\reutilizacion_pares.csv`) lo mide aparte, por similitud de texto |
| Formato (`B_formato`) | ¿Qué tipo de pieza es? | `noticia`, `breve`, `en_vivo`, `opinion`, `boletin`, `entrevista`, `otro` | |

## 5. Campos de identidad (siempre)

| Campo | Escala |
|---|---|
| Persona de la nota | nombre de la persona cuya muerte trata la nota, "sin nombre" o "ninguna" (solo en la salida cruda local) |
| Es otra víctima de la lista (`B_es_otra_victima`) | verdadero o falso |
| Coincide un apellido (`B_apellido_coincide`) | verdadero o falso; coincidir solo en el nombre de pila no cuenta |
| La ficha la pone en un mismo hecho | verdadero o falso (habilita la regla 3) |
| Cómo nombra (`B_nombra`) | `completo`, `parcial`, `variante`, `no` |
| Forma del nombre | literal (solo en la salida cruda local) |
| Párrafo que sostiene el código (`B_parrafo`) | número; 0 es el titular; −1 si no hay |
| Trata de la muerte (`B_trata_muerte`) | verdadero o falso |
| Otras víctimas nombradas (`B_otras_victimas`) | número de otras personas asesinadas que nombra la nota |

## 6. Codificador A: triage por reglas

A ya no es verdad en ningún caso. Devuelve campos y un código de triage que solo sirve para compararlo con B y mandar los desacuerdos al adjudicador.

| Campo | Qué es |
|---|---|
| `codigo_A` | 1 si en un mismo bloque (o con el término de muerte en el titular) aparecen dos o más posiciones del nombre con al menos un token que no es nombre de pila común y un término de muerte; M si aparecen sin término de muerte; X si aparece un solo token fuerte y el municipio está en la nota; 0 en lo demás |
| `A_forma_nombre` | `completo` (todas las posiciones), `parcial` (dos o más), `un_token`, `no` |
| `A_posiciones`, `A_posiciones_total`, `A_tokens_fuertes` | posiciones del nombre halladas (un apellido doble cuenta dos veces), total y tokens fuertes |
| `A_parrafo` | bloque donde se halló (misma numeración que B) |
| `A_termino_muerte` | término del léxico de muerte hallado (léxico ampliado: murió, falleció, le quitaron la vida, impactos de bala, cadáver, fosa y otros) |
| `A_otras_victimas`, `A_otras_ids` | otras víctimas de la lista (año ± 1) con dos claves fuertes en un mismo bloque |
| `A_sin_nombre_rol_lugar` | bandera: municipio, rol y muerte en el titular o los dos primeros párrafos sin nombre. Antes producía un 1 (vía municipio, COD-01); ahora solo marca el par |

Reglas: nombre con clave fonética o razón de Levenshtein de 85 o más por token (tokens de cinco o más letras); lista de nombres de pila del instrumento más los que faltaban; sin la regla de las cuatro comas.

## 7. Adjudicación

- Se adjudica todo par en que `codigo_A` y `codigo_B` difieren.
- El adjudicador ve el texto limpio completo con los párrafos numerados, la ficha de la víctima, las otras víctimas cercanas y **dos códigos rotulados "P" y "Q" en orden aleatorio**, sin saber cuál es de A y cuál de B. Puede elegir P, Q u otro código.
- Debe citar el número del párrafo que decide y dar un motivo de 20 palabras o menos. Instrucción en `prompts\adjudicador_v1.md`; rótulos y semilla en `codificacion_v10\adjudicacion\`.
- Código final del par: el común si A y B coinciden; el del adjudicador si no. El adjudicador es automático (un modelo de lenguaje) y se declara así.

### 7.1 Reglas adoptadas tras la validación empírica (27-nov-2026)

1. Ningún 1 sin que el nombre de la víctima aparezca en la nota (VAL-01). Se aplica en B (regla 3, `codigo_final_B`) y en la instrucción del adjudicador.
2. Toda M del codificador A pasa por B y, si discrepan, por el adjudicador (VAL-03). Se cumple por diseño: B codifica todos los pares leídos y todo desacuerdo se adjudica.
3. Un positivo descartado no es 0 mientras queden candidatas sin leer. Lo garantiza `verdad.py` (estado "candidatas pendientes"); el ciclo de lectura (`c07_ciclo.py`) solo deja de leer una celda cuando tiene un 1.

## 8. Lectura humana

La muestra de `codificacion_v10\muestra_lectura_humana.csv` se lee con este mismo libro, sin ver A, B ni el adjudicado. Se registran el código de cobertura y, en los 1 y M, los campos de la sección 4. Con esa lectura se estiman la sensibilidad y la especificidad de A, B y el adjudicado por estrato, y esas tasas reemplazan la tabla de error de la v9 en el modelo (COD-03).

## 9. Versiones

Cada fila de `pares_<anio>.csv` registra la versión de la instrucción de B (`B_version`), su huella (sha1 de instrucción, esquema, opciones y forma del mensaje), el modelo y la huella del modelo en Ollama. Cambiar una coma de la instrucción cambia la huella y obliga a recodificar.
