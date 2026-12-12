# g05: unidades de la codificacion de atribucion y lector A (reglas).
# Unidad = (nota, grupo especifico nombrado). Notas: las 1 142 del nucleo con cuerpo (cargar_notas). Grupos: el
# diccionario de la lectura de prueba, sin los dos genericos, sobre el texto normalizado sin palabras del rol.
# Lector A (reglas), por cada mencion del grupo, ventana de 90 caracteres a cada lado:
#   descarta  = senal de descarte o negacion (descart, nego, desmintio, no seria responsable, se desmarco...) y ninguna
#               senal de atribucion en ninguna mencion;
#   atribuye  = alguna mencion con senal de atribucion (lexico de la lectura de prueba: presuntos, a manos de, integrantes de,
#               atribuyen, responsabilizan, senalan a...) ;
#   contexto  = el resto.
# Salida LOCAL (por nota): LOCAL\unidades_atribucion_LOCAL.csv. Salida agregada: tablas\g05_unidades_resumen.csv.
import os, sys, re, json
import numpy as np
import pandas as pd

MN = r"<raiz_de_trabajo>"
AQUI = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(AQUI, "LOCAL"), exist_ok=True)
os.makedirs(os.path.join(AQUI, "tablas"), exist_ok=True)
sys.path.insert(0, os.path.join(MN, "exposicion_2026-12", "texto_nuevo"))
from comun_texto import cargar_notas  # noqa: E402

GRUPOS = [
    ("Clan del Golfo", r"clan del golfo|\bagc\b|\begc\b|gaitanistas?\b|ejercito gaitanista|\burabenos\b"),
    ("ELN", r"\beln\b|ejercito de liberacion nacional"),
    ("EMC", r"estado mayor central|\bemc\b|\bmordisco\b|carlos patino|dagoberto ramos|jaime martinez"),
    ("EMBF", r"estado mayor de bloques|\bembf\b|\bcalarca\b"),
    ("Segunda Marquetalia y CNEB", r"segunda marquetalia|coordinadora nacional ejercito bolivariano|\bcneb\b|comandos de (la )?frontera"),
    ("ACSN", r"conquistador[ea]s de la sierra|\bacsn\b|autodefensas conquistadoras|pachenca"),
    ("Pepes y Costeños", r"\blos pepes\b|\b(banda|grupo|estructura|clan|bandas) (de )?los costenos\b|los costenos y los pepes"),
    ("Shottas y Espartanos", r"\bshottas\b|\bespartanos\b"),
    ("Tren de Aragua", r"tren de aragua"),
    ("EPL o Pelusos", r"\bepl\b|\bpelusos\b"),
    ("Los Caparros", r"\bcaparros\b"),
]
RX = [(g, re.compile(p)) for g, p in GRUPOS]
ATRIB = re.compile(r"atribu|responsabiliz|responsables? (seria|serian|del|de este|de la muerte|del crimen|del asesinato|del hecho)|"
                   r"autor(es|ia)|presunt|al parecer|habria(n)? sido|a manos de|senal(a|an|o|aron|ado|ados) (a|como)|sindica|"
                   r"detras de(l)?|integrantes de(l)?|miembros de(l)?|hombres de(l)?|pertenecientes a|"
                   r"cometido por|perpetrado por|ordenad[oa]|hipotesis")
DESC = re.compile(r"descart|\bnego\b|\bniega\b|negaron|desmint|se desmarc|rechaz\w* (cualquier |toda )?(responsabilidad|participacion|autoria)|"
                  r"no (seria|serian|fue|fueron|tendria|tendrian|tuvo|tuvieron) (los )?(responsab|autor|relacion|nada que ver)|"
                  r"no (estaria|estarian|esta|estan) (detras|involucrad|vinculad)|ajen[oa]s? a")
VENT = 90


if __name__ == "__main__":
    U = cargar_notas()
    filas = []
    for r in U.itertuples():
        s = r.tok_mr
        for g, rx in RX:
            ms = list(rx.finditer(s))
            if not ms:
                continue
            ven = [s[max(0, m.start() - VENT): m.end() + VENT] for m in ms]
            a = any(ATRIB.search(v) for v in ven)
            d = any(DESC.search(v) for v in ven)
            cod = "atribuye" if a else ("descarta" if d else "contexto")
            filas.append(dict(id_nota=r.id_nota, medio=r.medio, grupo_armado=g, menciones=len(ms), codigo_A=cod,
                              senal_descarte=int(d), victimas_pos=r.victimas_pos, hechos_pos=r.hechos_pos, rol_nota=r.rol,
                              anio=r.anio, palabras=r.palabras_texto))
    UN = pd.DataFrame(filas)
    UN["id_unidad"] = ["u%04d" % i for i in range(len(UN))]
    UN.to_csv(os.path.join(AQUI, "LOCAL", "unidades_atribucion_LOCAL.csv"), index=False)
    print("unidades (nota, grupo):", len(UN), "| notas:", UN.id_nota.nunique())
    res = UN.groupby("grupo_armado").agg(unidades=("id_unidad", "size"), notas=("id_nota", "nunique"),
                                         atribuye_A=("codigo_A", lambda x: (x == "atribuye").sum()),
                                         contexto_A=("codigo_A", lambda x: (x == "contexto").sum()),
                                         descarta_A=("codigo_A", lambda x: (x == "descarta").sum())).sort_values("unidades", ascending=False)
    print(res.to_string())
    print(UN.codigo_A.value_counts().to_dict())
    res.to_csv(os.path.join(AQUI, "tablas", "g05_unidades_resumen.csv"))
