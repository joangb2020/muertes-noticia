# g09b: privacidad de las salidas de g09 (nulo nacional de 2 000 redes, cuatro familias), que quedan como contraste
# despues de la revision (el resultado principal es g09c). Las tablas completas de g09 pasan a LOCAL\ y en
# tablas\ queda solo un resumen enmascarado: casillas de victimas de 1 a 4 como "<5" y la comparacion departamento por
# familia (que no lleva victimas). Correr despues de g09.
import os, json, shutil

AQUI = os.path.dirname(os.path.abspath(__file__))
TAB = os.path.join(AQUI, "tablas"); LOC = os.path.join(AQUI, "LOCAL")
MIN = 5
for f in ["g09_medio_familia_nulo_capas.csv", "g09_encuadre_nota_nulo.csv", "g09_resumen.json"]:
    src = os.path.join(TAB, f)
    base, ext = os.path.splitext(f)
    if os.path.exists(src) and not (f == "g09_resumen.json" and os.path.exists(os.path.join(LOC, "g09_resumen_LOCAL.json"))
                                    and "nota" in open(src, encoding="utf-8").read()):
        shutil.move(src, os.path.join(LOC, base + "_LOCAL" + ext))
r = json.load(open(os.path.join(LOC, "g09_resumen_LOCAL.json"), encoding="utf-8"))


def m(v):
    return "<5" if isinstance(v, int) and 0 < v < MIN else v


pub = {}
for k, v in r.items():
    if k == "departamento_por_familia_prensa_frente_a_indepaz":
        pub[k] = v
    elif isinstance(v, dict) and "victimas_por_familia" in v:
        pub[k] = dict(victimas_con_familia=m(v["victimas_con_familia"]),
                      victimas_por_familia={a: m(b) for a, b in v["victimas_por_familia"].items()},
                      proyeccion_familias={a: m(b) for a, b in v["proyeccion_familias"].items()},
                      nota="nulo nacional de g09 (2 000 redes, cuatro familias); el resultado principal es g09c")
json.dump(pub, open(os.path.join(TAB, "g09_resumen.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("g09: tablas completas en LOCAL; resumen enmascarado en tablas\\g09_resumen.json")
