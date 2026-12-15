# e_analizar.py: despues de las dos pasadas del encuadre (e_v1). NO se corre hasta que exista TERMINADO.json.
#  1. Acuerdo entre pasadas por campo (proporcion de acuerdo, kappa de Cohen, alfa de Krippendorff nominal) y por fuente
#     de E4.
#  2. Reglas de control sobre el texto (tasa de violaciones por pasada; el texto no sale de memoria).
#  3. Sublotes ciegos para adjudicadores: hasta 150 pares con algun desacuerdo, estratificados por rol y medio, 30 por
#     sublote. Cada item muestra la nota (presentacion A) y, por campo, «codificacion 1» y «codificacion 2» con el orden
#     A/B sorteado por item. La llave (item -> par y orden) queda aparte, en adjudicacion_llave_LOCAL\.
#  4. Tablas agregadas por rol, medio y anio con su n, de la pasada A y de los pares con acuerdo; casillas con menos de
#     cinco casos se omiten (conteo y proporcion vacios) y los medios con menos de cinco pares se agrupan. Intervalos del
#     95 % por remuestreo de hechos para la tabla por rol (pasada A) y la diferencia firmantes menos lideres.
# Uso: python -I e_analizar.py --base <carpeta de la base> [--max-adjudicar 150] [--por-sublote 30] [--remuestreos 2000]
import argparse, collections, csv, json, os, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from e_comun import AQUI, BASE_POR_OMISION, SEMILLA, cargar_congelado, universo, leer_crudo, sha256_texto, t_comun
import e_libro, e_mensaje

MIN = 5
CAMPOS = e_libro.campos_analisis()                     # [(clave, valores)]
CATEG = [c for c in CAMPOS if not isinstance(c[1][0], bool)]
VOCES = [c for c in CAMPOS if isinstance(c[1][0], bool)]
GRUPO_ADJ = [c["clave"] for c in e_libro.CAMPOS]       # E4 se adjudica como un bloque de seis marcas

# Reglas de control (sobre el texto normalizado sin tildes). Se declaran aqui; solo se informan tasas.
RX_GRUPO = re.compile(r"\b(eln|ejercito de liberacion|disidencia|farc|frente \w+|clan del golfo|egc|agc|gaitanista|autodefensas|"
                      r"segunda marquetalia|pachenca|conquistadores|rastrojos|comandos de la frontera|tren de aragua|shottas|"
                      r"espartanos|estado mayor|emc|columna movil|bloque \w+|cneb|coordinadora nacional|los \w+ armad)")
RX_DDHH = re.compile(r"\b(indepaz|defensoria|onu|naciones unidas|mision de verificacion|alto comisionado|oacnudh|amnistia|"
                     r"human rights|somos defensores|cinep|codhes|comision colombiana de juristas|cajar|ong|derechos humanos)")
RX_REINC = re.compile(r"\b(comunes|arn|jep|reincorporacion|consejo nacional de reincorporacion|agencia para la reincorporacion)")
RX_RECUENTO = re.compile(r"(\b(van|suman|ya son|sumaria|ascienden?|ascendio|asciende a|en lo que va|en lo corrido|cifra|"
                         r"numero|registro|registra)\b.{0,80}\b(lideres|lideresas|defensores|firmantes|excombatientes)\b)|"
                         r"(\b\d{2,4}\s+(lideres|lideresas|defensores|firmantes|excombatientes)\b)|"
                         r"(\b(lider|lideresa|defensor|firmante|excombatiente)\w*\s+(numero|no)\s+\d+)")


def kappa_alfa(x, y):
    n = len(x)
    if n == 0:
        return None, None, None
    po = sum(a == b for a, b in zip(x, y)) / n
    ca, cb = collections.Counter(x), collections.Counter(y)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    kappa = (po - pe) / (1 - pe) if pe < 1 else None
    tot = ca + cb; m = 2 * n
    do = sum(1 for a, b in zip(x, y) if a != b) * 2 / m
    de = sum(tot[c] * tot[k] for c in tot for k in tot if c != k) / (m * (m - 1))
    alfa = 1 - do / de if de > 0 else None
    return po, kappa, alfa


def r4(v):
    return None if v is None else round(v, 4)


def escribir_csv(ruta, filas, columnas):
    t_comun.escribir_csv(ruta, filas, columnas)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--base", default=BASE_POR_OMISION)
    a.add_argument("--salida", default=None)
    a.add_argument("--max-adjudicar", type=int, default=150)
    a.add_argument("--por-sublote", type=int, default=30)
    a.add_argument("--remuestreos", type=int, default=2000)
    a.add_argument("--carpeta-adjudicacion", default=AQUI, help="donde se escriben los sublotes y la llave (por omision encuadre)")
    args = a.parse_args()
    nombre_base = os.path.basename(os.path.normpath(args.base))
    out = args.salida or os.path.join(AQUI, "resultados", nombre_base)
    os.makedirs(out, exist_ok=True)
    ver, H = cargar_congelado()
    pares, D = universo(args.base)
    nombres = t_comun.nombres_lista()

    # 1. lectura de las respuestas (solo las que corresponden al mensaje actual de la nota)
    filas, faltan = [], collections.Counter()
    textos = {}
    for p in pares:
        d = e_mensaje.leer_nota(t_comun.TEXTO, p["id_nota"])
        if d is None:
            faltan["sin_texto"] += 1
            continue
        n = nombres.get(p["id_victima"], ("", ""))
        cod = {}
        for pas in ("A", "B"):
            msg, _ = e_mensaje.mensaje(d, n[0], n[1], pas)
            r = leer_crudo(ver[pas], p)
            if r is None:
                faltan[f"sin_respuesta_{pas}"] += 1
            elif r.get("sha_mensaje") != sha256_texto(msg):
                faltan[f"mensaje_distinto_{pas}"] += 1
            elif "error" in r["resultado"]:
                faltan[f"error_{pas}"] += 1
            else:
                cod[pas] = r["resultado"]["codigos"]
        if p["id_nota"] not in textos:
            textos[p["id_nota"]] = e_mensaje.norm(" ".join([d.get("titulo") or "", d.get("descripcion") or ""] +
                                                         [x.get("t") or "" for x in d.get("parrafos") or []]))
        filas.append(dict(p, A=cod.get("A"), B=cod.get("B")))
    ambos = [f for f in filas if f["A"] and f["B"]]

    # acuerdo por campo
    acuerdo = []
    for clave, valores in CAMPOS:
        x = [f["A"][clave] for f in ambos]; y = [f["B"][clave] for f in ambos]
        po, ka, al = kappa_alfa(x, y)
        ca, cb = collections.Counter(x), collections.Counter(y)
        fila = {"campo": clave, "n": len(x), "acuerdo": r4(po), "kappa": r4(ka), "alfa": r4(al),
                "entra_por_kappa": None if ka is None else int(ka >= 0.6)}
        fila["marginales_A"] = json.dumps({str(v): t_comun.casilla(ca[v]) if ca[v] else 0 for v in valores}, ensure_ascii=False)
        fila["marginales_B"] = json.dumps({str(v): t_comun.casilla(cb[v]) if cb[v] else 0 for v in valores}, ensure_ascii=False)
        acuerdo.append(fila)
    escribir_csv(os.path.join(out, "acuerdo_por_campo.csv"), acuerdo,
                 ["campo", "n", "acuerdo", "kappa", "alfa", "entra_por_kappa", "marginales_A", "marginales_B"])

    # 2. reglas de control
    controles = {}
    for pas in ("A", "B"):
        c = collections.Counter()
        for f in filas:
            cod = f[pas]
            if not cod:
                continue
            t = textos[f["id_nota"]]
            if cod["e1_responsable"] == "grupo_armado_nombrado":
                c["e1_grupo_n"] += 1; c["e1_grupo_falla"] += not RX_GRUPO.search(t)
            if cod["e2_quien_atribuye"] == "organismo_ddhh":
                c["e2_ddhh_n"] += 1; c["e2_ddhh_falla"] += not RX_DDHH.search(t)
            if cod["e4_organismo_ddhh"]:
                c["e4_ddhh_n"] += 1; c["e4_ddhh_falla"] += not RX_DDHH.search(t)
            if cod["e4_partido_reincorporacion"]:
                c["e4_reinc_n"] += 1; c["e4_reinc_falla"] += not RX_REINC.search(t)
            if cod["e5_contexto"] in ("recuento_nacional", "ambos"):
                c["e5_recuento_n"] += 1; c["e5_recuento_falla"] += not RX_RECUENTO.search(t)
            if cod["e2_quien_atribuye"] != "no_aplica" and cod["e1_responsable"] == "no_se_atribuye":
                c["e2_incoherente"] += 1
        reglas = {}
        for k in ("e1_grupo", "e2_ddhh", "e4_ddhh", "e4_reinc", "e5_recuento"):
            n, fa = c[k + "_n"], c[k + "_falla"]
            reglas[k] = {"n": n, "fallas": t_comun.casilla(fa) if fa else 0, "tasa": r4(fa / n) if n else None,
                         "pasa_5_por_ciento": None if not n else int(fa / n < 0.05)}
        reglas["e2_no_aplica_incoherente"] = {"n": c["e2_incoherente"]}
        controles[pas] = reglas
    t_comun.escribir_json(os.path.join(out, "controles.json"), controles)

    # 3. sublotes ciegos de desacuerdos
    rng = random.Random(SEMILLA)
    def desacuerdos(f):
        return [g for g in GRUPO_ADJ if
                (any(f["A"][v] != f["B"][v] for v, _ in VOCES) if g == "e4_voces" else f["A"][g] != f["B"][g])]
    con_des = [f for f in ambos if desacuerdos(f)]
    estratos = collections.defaultdict(list)
    for f in con_des:
        estratos[(f["rol"], f["medio"])].append(f)
    for k in estratos:
        rng.shuffle(estratos[k])
    elegidos, claves = [], sorted(estratos)
    while len(elegidos) < min(args.max_adjudicar, len(con_des)):
        for k in claves:
            if estratos[k] and len(elegidos) < args.max_adjudicar:
                elegidos.append(estratos[k].pop())
    rng.shuffle(elegidos)
    d_sub = os.path.join(args.carpeta_adjudicacion, "adjudicacion_LOCAL", nombre_base)
    d_llave = os.path.join(args.carpeta_adjudicacion, "adjudicacion_llave_LOCAL", nombre_base)
    os.makedirs(d_sub, exist_ok=True); os.makedirs(d_llave, exist_ok=True)
    llave, nsub = {}, 0
    for s in range(0, len(elegidos), args.por_sublote):
        nsub += 1
        lin = [f"# Sublote {nsub:02d} de adjudicación del encuadre", "",
               "Lee `INSTRUCCIONES_ADJUDICADOR.md` y `LIBRO_DE_CODIGOS_e_v1.md` (carpeta `encuadre`). Para cada ítem y cada "
               "campo, escribe el valor correcto según el libro en `sublote_%02d_respuestas.json`." % nsub, ""]
        plantilla = {}
        for j, f in enumerate(elegidos[s:s + args.por_sublote], 1):
            item = f"S{nsub:02d}-{j:02d}"
            orden = rng.choice(["AB", "BA"])
            c1, c2 = (f["A"], f["B"]) if orden == "AB" else (f["B"], f["A"])
            llave[item] = {"id_nota": f["id_nota"], "id_victima": f["id_victima"], "codificacion_1": orden[0],
                           "rol": f["rol"], "medio": f["medio"], "anio": f["anio"], "desacuerdos": desacuerdos(f)}
            d = e_mensaje.leer_nota(t_comun.TEXTO, f["id_nota"])
            n = nombres.get(f["id_victima"], ("", ""))
            msg, _ = e_mensaje.mensaje(d, n[0], n[1], "A")
            lin += [f"## Ítem {item}", "", "```", msg, "```", "", "| Campo | Codificación 1 | Codificación 2 |", "|---|---|---|"]
            for clave, _ in CAMPOS:
                lin.append(f"| {clave} | {c1[clave]} | {c2[clave]} |")
            lin.append("")
            plantilla[item] = {clave: None for clave, _ in CAMPOS}
        open(os.path.join(d_sub, f"sublote_{nsub:02d}.md"), "w", encoding="utf-8").write("\n".join(lin))
        json.dump(plantilla, open(os.path.join(d_sub, f"sublote_{nsub:02d}_respuestas.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
    json.dump(llave, open(os.path.join(d_llave, "llave.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # 4. tablas agregadas
    def tabla(version, dim):
        res = []
        if version == "A":
            base = [(f, f["A"]) for f in filas if f["A"]]
        else:
            base = None
        for clave, valores in CAMPOS:
            if version == "acuerdo":
                base = [(f, f["A"]) for f in ambos if f["A"][clave] == f["B"][clave]]
            grupos = collections.defaultdict(list)
            for f, cod in base:
                grupos["total" if dim == "total" else str(f[dim])].append(cod[clave])
            if dim == "medio":
                chicos = [g for g, v in grupos.items() if len(v) < MIN]
                if chicos:
                    grupos["otros medios (agrupados)"] = sum((grupos.pop(g) for g in chicos), [])
            for g, vals in sorted(grupos.items()):
                cnt = collections.Counter(vals); n = len(vals)
                for v in valores:
                    k = cnt[v]; ok = k >= MIN and n >= MIN
                    res.append({"version": version, "dimension": dim, "grupo": g, "campo": clave, "valor": str(v),
                                "n_grupo": n if n >= MIN else None, "conteo": k if ok else (0 if k == 0 and n >= MIN else None),
                                "proporcion": r4(k / n) if ok else (0.0 if k == 0 and n >= MIN else None)})
        return res
    todas = []
    for version in ("A", "acuerdo"):
        for dim in ("total", "rol", "medio", "anio"):
            todas += tabla(version, dim)
    escribir_csv(os.path.join(out, "tablas_agregadas.csv"), todas,
                 ["version", "dimension", "grupo", "campo", "valor", "n_grupo", "conteo", "proporcion"])

    # intervalos por remuestreo de hechos, por rol, pasada A
    conA = [f for f in filas if f["A"]]
    hechos = sorted({f["id_hecho"] for f in conA}); ih = {h: i for i, h in enumerate(hechos)}
    cols = [(clave, v) for clave, valores in CAMPOS for v in valores]
    M = {r: np.zeros((len(hechos), len(cols) + 1)) for r in ("Firmante", "Lider")}
    for f in conA:
        row = M[f["rol"]][ih[f["id_hecho"]]]
        row[-1] += 1
        for j, (clave, v) in enumerate(cols):
            row[j] += f["A"][clave] == v
    nr = np.random.default_rng(SEMILLA)
    W = nr.multinomial(len(hechos), [1 / len(hechos)] * len(hechos), size=args.remuestreos)
    ic = []
    sums = {r: W @ M[r] for r in M}
    obs = {r: M[r].sum(axis=0) for r in M}
    for j, (clave, v) in enumerate(cols):
        fila = {"campo": clave, "valor": str(v)}
        props = {}
        for r in ("Lider", "Firmante"):
            n = obs[r][-1]; k = obs[r][j]
            with np.errstate(divide="ignore", invalid="ignore"):
                props[r] = sums[r][:, j] / sums[r][:, -1]
            fila[f"n_{r}"] = int(n) if n >= MIN else None
            pub = k >= MIN or k == 0
            fila[f"prop_{r}"] = r4(k / n) if (n >= MIN and pub) else None
            fila[f"ic_{r}"] = (f"{np.nanpercentile(props[r], 2.5):.4f};{np.nanpercentile(props[r], 97.5):.4f}"
                               if (n >= MIN and pub) else None)
        dif = props["Firmante"] - props["Lider"]
        okd = fila["prop_Firmante"] is not None and fila["prop_Lider"] is not None
        fila["dif_firmante_menos_lider"] = r4(fila["prop_Firmante"] - fila["prop_Lider"]) if okd else None
        fila["ic_dif"] = f"{np.nanpercentile(dif, 2.5):.4f};{np.nanpercentile(dif, 97.5):.4f}" if okd else None
        ic.append(fila)
    escribir_csv(os.path.join(out, "ic_por_rol_pasadaA.csv"), ic,
                 ["campo", "valor", "n_Lider", "prop_Lider", "ic_Lider", "n_Firmante", "prop_Firmante", "ic_Firmante",
                  "dif_firmante_menos_lider", "ic_dif"])

    resumen = {"base": nombre_base, "huellas": H["huellas"], "pares_universo": len(pares), "pares_leidos": len(filas),
               "pares_con_A": len(conA), "pares_con_A_y_B": len(ambos), "faltan": dict(faltan),
               "pares_con_algun_desacuerdo": len(con_des), "adjudicar": len(elegidos), "sublotes": nsub,
               "hechos_pasada_A": len(hechos), "remuestreos": args.remuestreos,
               "acuerdo": {f["campo"]: {k: f[k] for k in ("n", "acuerdo", "kappa", "alfa")} for f in acuerdo},
               "controles": controles}
    t_comun.escribir_json(os.path.join(out, "resumen.json"), resumen)
    print(json.dumps({k: resumen[k] for k in ("pares_universo", "pares_con_A_y_B", "faltan", "pares_con_algun_desacuerdo",
                                              "adjudicar", "sublotes")}, ensure_ascii=False))
    for f in acuerdo:
        print(f"{f['campo']:38s} n={f['n']} acuerdo={f['acuerdo']} kappa={f['kappa']} alfa={f['alfa']}")


if __name__ == "__main__":
    main()
