# e_libro.py: libro de codigos del encuadre (version e_v1) como estructura unica, de la que salen las dos presentaciones:
#   A: campos E1 a E8 en orden, opciones en orden, parrafos numerados y un numero de parrafo por campo.
#   B: la misma definicion con los campos en orden inverso (E8 a E1), las opciones de cada campo en orden inverso y los
#      parrafos sin numero (por eso B no pide parrafo). Es la reformulacion equivalente que se declara como validacion.
# Sin ficha de la lista: ni Indepaz como fuente de la lista, ni rol, ni municipio, ni fecha del hecho, ni medio.
# Este modulo no lee notas. e_congelar.py escribe los archivos congelados y sus huellas.

VERSION = "e_v1"

INTRO_COMUN = (
    "Eres un codificador de notas de prensa para una investigación académica sobre cómo la prensa cuenta los asesinatos "
    "de personas en Colombia. Recibes UNA nota de prensa y, al final, el nombre de UNA persona cuya muerte trata o "
    "menciona la nota. Codificas lo que la nota dice sobre la muerte de ESA persona. Si la nota trata varias muertes, "
    "codifica lo que dice de esta persona y del hecho en que murió. Responde solo con el JSON pedido.\n\n"
    "Reglas generales:\n"
    "- Codifica ATRIBUCIÓN, no mención: importa lo que la nota afirma, o reporta que alguien afirma, sobre este hecho; "
    "no que aparezcan ciertas palabras.\n"
    "- Si la nota presenta dos hipótesis, codifica la que presenta primero.\n"
    "- Usa solo lo que está en la nota. No supongas nada que la nota no diga.\n"
)

INTRO_A = ("La nota trae el titular y la entradilla marcados con [0] y los párrafos del cuerpo numerados desde [1]. "
           "Cada campo lleva un campo hermano terminado en \"_parrafo\": el número del párrafo que más sostiene tu "
           "respuesta (0 si es el titular o la entradilla; -1 si la respuesta es la de \"nada\" o \"no\" y ningún "
           "párrafo la sostiene).\n")

INTRO_B = ("La nota trae el titular, la entradilla y los párrafos del cuerpo separados por una línea en blanco. "
           "No hace falta citar párrafos.\n")

# Cada campo: clave del JSON, nombre, pregunta, opciones [(valor, descripcion)], casos dificiles. E4 es una lista de
# fuentes con si o no para cada una (tipo "booleanos").
CAMPOS = [
    {"clave": "e1_responsable", "nombre": "E1 Responsable",
     "pregunta": "¿A quién atribuye la nota esta muerte, aunque sea como hipótesis (\"presuntamente\", \"habrían sido\", \"según las autoridades\")?",
     "opciones": [
         ("grupo_armado_nombrado", "un grupo armado con nombre propio: ELN, disidencias de las FARC o uno de sus frentes, Clan del Golfo o EGC, Segunda Marquetalia, Autodefensas Conquistadores de la Sierra Nevada, Los Pachenca, una banda con nombre"),
         ("hombres_armados_sin_grupo", "sicarios, hombres armados o desconocidos, sin nombrar un grupo"),
         ("delincuencia_o_hecho_personal", "delincuencia común, robo, riña o un conflicto entre particulares"),
         ("fuerza_publica", "miembros del Ejército, la Policía o la Armada"),
         ("persona_identificada", "una persona señalada o capturada con nombre, sin grupo"),
         ("no_se_atribuye", "la nota no atribuye la muerte a nadie"),
     ],
     "casos": [
         "\"Hombres armados\" o \"sicarios\" sin nombre de grupo: hombres_armados_sin_grupo.",
         "Un grupo que solo \"hace presencia en la zona\" o aparece como contexto, sin que la nota lo señale como autor de este hecho, no es responsable.",
         "La palabra \"Ejército\" dentro del nombre del ELN (Ejército de Liberación Nacional) es grupo_armado_nombrado, no fuerza_publica.",
     ]},
    {"clave": "e2_quien_atribuye", "nombre": "E2 Quién atribuye",
     "pregunta": "¿Quién hace la atribución de E1?",
     "opciones": [
         ("la_nota_sin_fuente", "la nota lo dice sin citar fuente"),
         ("autoridad_armada_judicial", "Ejército, Policía, Armada, Ministerio de Defensa, Fiscalía, Medicina Legal o un juez"),
         ("autoridad_civil", "alcaldía, gobernación, personería, concejo, Presidencia, un ministerio civil o el Gobierno nacional"),
         ("organizacion_social_comunidad_familia", "una organización social o de la víctima, la comunidad o la familia"),
         ("organismo_ddhh", "un organismo de derechos humanos: Indepaz, Defensoría del Pueblo, ONU, Misión de Verificación, una ONG de derechos humanos"),
         ("no_aplica", "E1 es no_se_atribuye"),
     ],
     "casos": [
         "\"Según las autoridades\" sin más: autoridad_civil si el contexto es la alcaldía o la gobernación; autoridad_armada_judicial si es la Policía, el Ejército o la Fiscalía.",
         "Si E1 es no_se_atribuye, E2 es no_aplica.",
     ]},
    {"clave": "e3_movil", "nombre": "E3 Móvil",
     "pregunta": "¿Qué causa o motivo de la muerte da la nota?",
     "opciones": [
         ("labor_cargo_o_firmante", "su labor social, su cargo, su liderazgo o su condición de firmante de paz o excombatiente"),
         ("disputa_territorial_economia_ilegal", "la disputa entre grupos por el territorio o por economías ilegales, sin vincularla con su labor"),
         ("personal_o_rina", "un motivo personal, una riña o un robo"),
         ("se_descarta_labor", "la nota o una fuente descarta que la muerte tenga relación con su labor o su condición"),
         ("ninguno", "la nota no da causa"),
     ],
     "casos": [
         "Que la nota diga que era líder o firmante no es dar un móvil: hace falta que diga o reporte que lo mataron por eso, o que había denunciado amenazas por su labor y se relaciona con la muerte.",
         "\"No se descarta ninguna hipótesis\" es ninguno; se_descarta_labor exige que se descarte expresamente el vínculo con su labor.",
     ]},
    {"clave": "e4_voces", "nombre": "E4 Voces", "tipo": "booleanos",
     "pregunta": "¿A quién cita la nota sobre este hecho, con comillas o con verbo de habla (dijo, denunció, informó, señaló, aseguró, rechazó, \"según\", \"de acuerdo con\")? Marca true o false para cada fuente.",
     "opciones": [
         ("e4_autoridad_armada_judicial", "Ejército, Policía, Armada, Ministerio de Defensa, Fiscalía, Medicina Legal, jueces"),
         ("e4_autoridad_civil", "alcaldía, gobernación, personería, concejo, Presidencia, ministerios civiles, Gobierno nacional"),
         ("e4_organizacion_social_comunidad", "organización de la víctima, junta de acción comunal, cabildo, consejo comunitario, organización social o campesina, vecinos o comunidad"),
         ("e4_familia", "familiares de la víctima"),
         ("e4_organismo_ddhh", "Indepaz, Defensoría del Pueblo, ONU u Oficina de Derechos Humanos, Misión de Verificación, ONG de derechos humanos"),
         ("e4_partido_reincorporacion", "partido Comunes, ARN, JEP, Consejo Nacional de Reincorporación u otra entidad de la reincorporación"),
     ],
     "casos": [
         "Una institución que solo \"investiga\", \"hace presencia\" o \"llegó al lugar\" no es voz: hace falta que la nota reporte lo que dijo.",
         "La palabra \"comunidad\" no es voz de la comunidad; el Ejército dentro del nombre del ELN no es una voz del Ejército.",
     ]},
    {"clave": "e5_contexto", "nombre": "E5 Contexto de conflicto",
     "pregunta": "¿Pone la nota esta muerte en un contexto de violencia?",
     "opciones": [
         ("ninguno", "no da contexto"),
         ("local", "habla de grupos armados, disputas o violencia en la zona, el municipio o el departamento"),
         ("recuento_nacional", "da una cifra de asesinatos de líderes sociales, defensores o firmantes en el país o en el año (por ejemplo \"van tantos líderes asesinados este año\", \"es el líder número tantos\")"),
         ("ambos", "las dos cosas: contexto local y recuento nacional"),
     ],
     "casos": [
         "Nombrar el municipio o la vereda no es contexto.",
         "Una cifra de asesinatos solo del municipio o del departamento es local; recuento_nacional exige una cifra del país o del total del año.",
     ]},
    {"clave": "e6_trayectoria", "nombre": "E6 Trayectoria",
     "pregunta": "¿Cuenta la nota quién era la persona?",
     "opciones": [
         ("no", "solo el nombre, la edad o el oficio"),
         ("mencion_breve", "su cargo, rol o labor en una frase"),
         ("describe_labor", "describe su labor, sus luchas o su historia en dos oraciones o más"),
     ],
     "casos": [
         "El rol solo en el titular o en una aposición (\"el líder comunal X\") es mencion_breve.",
         "Una cita que solo dice \"era un gran líder\" es mencion_breve; describe_labor exige contar qué hacía o por qué luchaba.",
     ]},
    {"clave": "e7_estigma", "nombre": "E7 Estigma",
     "pregunta": "¿La nota o una fuente citada le atribuye a la persona algo que justifica, relativiza o mancha su muerte?",
     "opciones": [
         ("no", "nada de eso"),
         ("si", "vínculos con grupos armados o economías ilegales, antecedentes penales, \"ajuste de cuentas\", \"lío pasional\", \"estaría vinculado\", \"no era líder\""),
     ],
     "casos": [
         "No cuentan \"presuntamente\" ni los alias referidos a los autores, ni que la persona hubiera denunciado amenazas.",
         "Cuenta aunque la nota lo atribuya a una fuente (\"según la Policía, tenía antecedentes\").",
     ]},
    {"clave": "e8_respuesta_estado", "nombre": "E8 Respuesta del Estado",
     "pregunta": "¿Qué hace el Estado frente a esta muerte, según la nota?",
     "opciones": [
         ("nada", "la nota no reporta ninguna acción del Estado"),
         ("anuncio", "anuncia o abre algo: consejo de seguridad, recompensa, investigación, comisión, envío de tropas o de investigadores"),
         ("resultado", "un resultado: captura, imputación, condena o judicialización de responsables"),
     ],
     "casos": [
         "\"La Fiscalía investiga\" o \"se abrió una investigación\" es anuncio; un rechazo o condena verbal sin ninguna medida es nada.",
         "Si hay anuncio y resultado, resultado.",
     ]},
]


def _campo_texto(c, invertir):
    ops = list(reversed(c["opciones"])) if invertir else c["opciones"]
    lin = [f"### {c['nombre']}", c["pregunta"]]
    if c.get("tipo") == "booleanos":
        lin.append("Fuentes (cada una true o false):")
    else:
        lin.append(f"Valores de \"{c['clave']}\":")
    for v, d in ops:
        lin.append(f"- \"{v}\": {d}")
    lin.append("Casos difíciles:")
    for k in c["casos"]:
        lin.append(f"- {k}")
    return "\n".join(lin)


def sistema(pasada):
    inv = pasada == "B"
    campos = list(reversed(CAMPOS)) if inv else CAMPOS
    partes = [INTRO_COMUN, INTRO_B if inv else INTRO_A, "## Campos\n"]
    partes += [_campo_texto(c, inv) + "\n" for c in campos]
    return "\n".join(partes)


def esquema(pasada):
    inv = pasada == "B"
    campos = list(reversed(CAMPOS)) if inv else CAMPOS
    props, req = {}, []
    for c in campos:
        ops = list(reversed(c["opciones"])) if inv else c["opciones"]
        if c.get("tipo") == "booleanos":
            for v, _ in ops:
                props[v] = {"type": "boolean"}; req.append(v)
        else:
            props[c["clave"]] = {"type": "string", "enum": [v for v, _ in ops]}; req.append(c["clave"])
        if not inv:
            k = c["clave"] + "_parrafo"
            props[k] = {"type": "integer"}; req.append(k)
    return {"type": "object", "properties": props, "required": req}


def campos_analisis():
    """[(clave, [valores])] de los campos categoricos y booleanos tal como salen en el JSON (sin _parrafo)."""
    out = []
    for c in CAMPOS:
        if c.get("tipo") == "booleanos":
            out += [(v, [False, True]) for v, _ in c["opciones"]]
        else:
            out.append((c["clave"], [v for v, _ in c["opciones"]]))
    return out
