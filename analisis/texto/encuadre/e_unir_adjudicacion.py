# e_unir_adjudicacion.py: segunda parte del encuadre (e_v1). Une las respuestas de los cinco adjudicadores con la llave,
# mide la coincidencia del adjudicador con cada pasada, aplica la regla de entrada completa del diseño y saca las tablas
# agregadas de los campos que entran (codigo final: pares donde A y B coinciden en ese campo).
#
# Comprobaciones que no dependen de la suerte:
#  1. Las respuestas A y B se leen de la cache con el mismo mensaje (sha) y el kappa por campo reproduce resumen.json.
#  2. La seleccion de los 150 se rehace con la misma semilla y la misma logica de e_analizar.py y debe dar la llave
#     exacta (item, par y orden).
#  3. Las tablas «Codificacion 1 | Codificacion 2» de cada sublote_NN.md deben ser, en los 150 x 13 casos, las de la
#     pasada que la llave dice; en particular, donde A y B coinciden las dos columnas son iguales.
#  4. Los cinco JSON: 150 items, ids de la llave, 13 campos, valores del libro, sin null; _dudoso solo con campos validos.
#
# Diseño de la muestra (e_analizar.py, paso 3): solo pares con algun desacuerdo A/B (en E4, el bloque de seis marcas),
# estratos rol por medio, reparto por turnos hasta 150, azar dentro del estrato. Pesos de diseño N_h / n_h.
# Uso: python -I e_unir_adjudicacion.py --base <carpeta de la base> [--remuestreos 2000] [--permutaciones 20000]
import argparse, collections, json, math, os, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from e_comun import AQUI, BASE_POR_OMISION, SEMILLA, cargar_congelado, universo, leer_crudo, sha256_texto, t_comun
import e_libro, e_mensaje
import e_analizar as EA

MIN = 5
CAMPOS = e_libro.campos_analisis()
CLAVES = [c for c, _ in CAMPOS]
VALORES = dict(CAMPOS)
UMBRAL_KAPPA, UMBRAL_CONTROL, UMBRAL_ADJ = 0.6, 0.05, 0.80
# regla de control del diseño que corresponde a cada campo (las demas no tienen regla)
CONTROL = {"e1_responsable": "e1_grupo", "e2_quien_atribuye": "e2_ddhh", "e4_organismo_ddhh": "e4_ddhh",
           "e4_partido_reincorporacion": "e4_reinc", "e5_contexto": "e5_recuento"}


def wilson(k, n, z=1.959964):
    if not n:
        return None, None
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0.0, c - h), min(1.0, c + h)


def r4(v):
    return None if v is None else round(float(v), 4)


def cargar_codigos(base):
    ver, H = cargar_congelado()
    pares, D = universo(base)
    nombres = t_comun.nombres_lista()
    filas, textos, prob = [], {}, collections.Counter()
    for p in pares:
        d = e_mensaje.leer_nota(t_comun.TEXTO, p["id_nota"])
        if d is None:
            prob["sin_texto"] += 1
            continue
        n = nombres.get(p["id_victima"], ("", ""))
        cod = {}
        for pas in ("A", "B"):
            msg, _ = e_mensaje.mensaje(d, n[0], n[1], pas)
            r = leer_crudo(ver[pas], p)
            if r is None or r.get("sha_mensaje") != sha256_texto(msg) or "error" in r["resultado"]:
                prob[f"falla_{pas}"] += 1
                continue
            cod[pas] = r["resultado"]["codigos"]
        if len(cod) < 2:
            continue
        if p["id_nota"] not in textos:
            textos[p["id_nota"]] = e_mensaje.norm(" ".join([d.get("titulo") or "", d.get("descripcion") or ""] +
                                                         [x.get("t") or "" for x in d.get("parrafos") or []]))
        filas.append(dict(p, A=cod["A"], B=cod["B"]))
    if prob:
        raise SystemExit(f"respuestas incompletas o con otro mensaje: {dict(prob)}")
    return filas, textos, H


def desacuerdos(f):
    return [g for g in EA.GRUPO_ADJ if
            (any(f["A"][v] != f["B"][v] for v, _ in EA.VOCES) if g == "e4_voces" else f["A"][g] != f["B"][g])]


def rehacer_seleccion(filas, max_adj, por_sublote):
    """Misma logica y semilla que e_analizar.py (paso 3); devuelve {item: (par, orden)} y los N_h por estrato."""
    rng = random.Random(SEMILLA)
    con_des = [f for f in filas if desacuerdos(f)]
    estratos = collections.defaultdict(list)
    for f in con_des:
        estratos[(f["rol"], f["medio"])].append(f)
    N_h = {k: len(v) for k, v in estratos.items()}
    for k in estratos:
        rng.shuffle(estratos[k])
    elegidos, claves = [], sorted(estratos)
    while len(elegidos) < min(max_adj, len(con_des)):
        for k in claves:
            if estratos[k] and len(elegidos) < max_adj:
                elegidos.append(estratos[k].pop())
    rng.shuffle(elegidos)
    sel, nsub = {}, 0
    for s in range(0, len(elegidos), por_sublote):
        nsub += 1
        for j, f in enumerate(elegidos[s:s + por_sublote], 1):
            sel[f"S{nsub:02d}-{j:02d}"] = (f, rng.choice(["AB", "BA"]))
    return sel, N_h, len(con_des)


def leer_tablas_md(ruta):
    """{item: {campo: (cod1, cod2)}} leido de las tablas del sublote, fuera de los bloques de la nota."""
    out, item, cerca = {}, None, False
    for lin in open(ruta, encoding="utf-8"):
        lin = lin.rstrip("\n")
        if lin.strip() == "```":
            cerca = not cerca
            continue
        if cerca:
            continue
        m = re.match(r"^## Ítem (S\d\d-\d\d)\s*$", lin)
        if m:
            item = m.group(1); out[item] = {}
            continue
        if item and lin.startswith("| "):
            partes = [x.strip() for x in lin.strip().strip("|").split("|")]
            if len(partes) == 3 and partes[0] in CLAVES:
                out[item][partes[0]] = (partes[1], partes[2])
    return out


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--base", default=BASE_POR_OMISION)
    a.add_argument("--max-adjudicar", type=int, default=150)
    a.add_argument("--por-sublote", type=int, default=30)
    a.add_argument("--remuestreos", type=int, default=2000)
    a.add_argument("--permutaciones", type=int, default=20000)
    args = a.parse_args()
    nb = os.path.basename(os.path.normpath(args.base))
    d_sub = os.path.join(AQUI, "adjudicacion_LOCAL", nb)
    d_llave = os.path.join(AQUI, "adjudicacion_llave_LOCAL", nb)
    d_res = os.path.join(AQUI, "resultados", nb)
    out = os.path.join(d_res, "adjudicacion")
    os.makedirs(out, exist_ok=True)
    val = {}

    # ---------- 1. codigos A y B; el kappa debe reproducir resumen.json
    filas, textos, H = cargar_codigos(args.base)
    resumen_prev = json.load(open(os.path.join(d_res, "resumen.json"), encoding="utf-8"))
    kap, acu = {}, {}
    for c in CLAVES:
        po, ka, _ = EA.kappa_alfa([f["A"][c] for f in filas], [f["B"][c] for f in filas])
        kap[c], acu[c] = ka, po
    dif = {c: (r4(kap[c]), resumen_prev["acuerdo"][c]["kappa"]) for c in CLAVES if r4(kap[c]) != resumen_prev["acuerdo"][c]["kappa"]}
    if len(filas) != resumen_prev["pares_con_A_y_B"] or dif:
        raise SystemExit(f"no reproduce resumen.json: n={len(filas)} difs={dif}")
    val["1_kappa_reproduce_resumen"] = {"pares": len(filas), "campos": len(CLAVES), "ok": True}

    # ---------- 2. seleccion rehecha = llave
    llave = json.load(open(os.path.join(d_llave, "llave.json"), encoding="utf-8"))
    sel, N_h, n_con_des = rehacer_seleccion(filas, args.max_adjudicar, args.por_sublote)
    malos = [it for it, (f, o) in sel.items()
             if it not in llave or llave[it]["id_nota"] != f["id_nota"] or llave[it]["id_victima"] != f["id_victima"]
             or llave[it]["codificacion_1"] != o[0]]
    if malos or set(sel) != set(llave):
        raise SystemExit(f"la seleccion rehecha no coincide con la llave: {len(malos)} items")
    val["2_seleccion_rehecha_igual_a_llave"] = {"items": len(sel), "pares_con_algun_desacuerdo": n_con_des, "ok": True}

    # ---------- 3. tablas de los sublotes contra la llave
    md = {}
    for s in range(1, 6):
        md.update(leer_tablas_md(os.path.join(d_sub, f"sublote_{s:02d}.md")))
    n_celdas = n_iguales_AB = n_iguales_ok = 0
    fallos = []
    for it, (f, o) in sel.items():
        c1, c2 = (f["A"], f["B"]) if o == "AB" else (f["B"], f["A"])
        for c in CLAVES:
            n_celdas += 1
            t = md.get(it, {}).get(c)
            if t is None or t != (str(c1[c]), str(c2[c])):
                fallos.append((it, c))
            if f["A"][c] == f["B"][c]:
                n_iguales_AB += 1
                n_iguales_ok += t is not None and t[0] == t[1]
    if fallos or n_iguales_ok != n_iguales_AB:
        raise SystemExit(f"tablas de los sublotes no cuadran con la llave: {len(fallos)} celdas")
    val["3_tablas_sublote_cuadran"] = {"celdas": n_celdas, "celdas_con_A_igual_B": n_iguales_AB,
                                       "de_esas_cod1_igual_cod2": n_iguales_ok, "celdas_que_no_cuadran": 0, "ok": True}

    # ---------- 4. respuestas de los adjudicadores
    adj, sub_de = {}, {}
    prob = []
    for s in range(1, 6):
        js = json.load(open(os.path.join(d_sub, f"sublote_{s:02d}_respuestas.json"), encoding="utf-8"))
        for it, v in js.items():
            sub_de[it] = s
            for c in CLAVES:
                if c not in v or v[c] is None or v[c] not in VALORES[c] or type(v[c]) is not type(VALORES[c][0]):
                    prob.append((it, c))
            extra = set(v) - set(CLAVES) - {"_dudoso"}
            if extra or any(x not in CLAVES for x in v.get("_dudoso", [])):
                prob.append((it, "claves"))
            adj[it] = v
    if prob or set(adj) != set(llave) or len(adj) != 150:
        raise SystemExit(f"respuestas invalidas: {prob[:10]} items={len(adj)}")
    val["4_respuestas_validas"] = {"items": len(adj), "campos": len(CLAVES), "nulos": 0, "fuera_del_libro": 0, "ok": True}

    # union (local: lleva identificadores internos)
    items = []
    for it in sorted(sel):
        f, o = sel[it]
        items.append({"item": it, "sublote": sub_de[it], "estrato": (f["rol"], f["medio"]), "rol": f["rol"],
                      "medio": f["medio"], "anio": f["anio"], "id_nota": f["id_nota"], "id_hecho": f["id_hecho"],
                      "A": f["A"], "B": f["B"], "adj": {c: adj[it][c] for c in CLAVES},
                      "dudoso": list(adj[it].get("_dudoso", []))})
    json.dump([{k: (list(v) if k == "estrato" else v) for k, v in x.items()} for x in items],
              open(os.path.join(d_llave, "union_LOCAL.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # ---------- 5. coincidencia por campo: cruda en la muestra, ponderada por diseño y llevada al universo
    n_h = collections.Counter(x["estrato"] for x in items)
    w = np.array([N_h[x["estrato"]] / n_h[x["estrato"]] for x in items])
    estr_idx = collections.defaultdict(list)
    for i, x in enumerate(items):
        estr_idx[x["estrato"]].append(i)
    rng = np.random.default_rng(SEMILLA)
    boot = [np.concatenate([rng.choice(ix, size=len(ix), replace=True) for ix in estr_idx.values()])
            for _ in range(args.remuestreos)]
    N_univ = len(filas)

    def ponderada(y, idx=None):
        idx = np.arange(len(items)) if idx is None else idx
        return float((w[idx] * y[idx]).sum() / w[idx].sum())

    def postestrat(y, s, p_igual, idx=None):
        # universo = P(A=B en el campo) * media ponderada de y entre A=B + P(A!=B) * media ponderada entre A!=B
        idx = np.arange(len(items)) if idx is None else idx
        tot = 0.0
        for val_s, peso in ((1, p_igual), (0, 1 - p_igual)):
            m = idx[s[idx] == val_s]
            if len(m) == 0:
                m = idx
            tot += peso * float((w[m] * y[m]).sum() / w[m].sum())
        return tot

    coinc, coinc_json = [], {}
    for c in CLAVES:
        A = [x["A"][c] for x in items]; B = [x["B"][c] for x in items]; J = [x["adj"][c] for x in items]
        yA = np.array([a == j for a, j in zip(A, J)], float)
        yB = np.array([b == j for b, j in zip(B, J)], float)
        yAB = yA * yB
        s = np.array([a == b for a, b in zip(A, B)], int)
        p_igual = acu[c]
        fila = {"campo": c, "n_muestra": len(items), "n_A_igual_B_muestra": int(s.sum()),
                "prop_A_igual_B_muestra": r4(s.mean()), "prop_A_igual_B_universo": r4(p_igual),
                "dudosos": sum(c in x["dudoso"] for x in items)}
        for nom, y in (("A", yA), ("B", yB), ("ambas", yAB)):
            k = int(y.sum()); lo, hi = wilson(k, len(y))
            fila[f"coinc_{nom}_muestra"] = r4(k / len(y)); fila[f"ic_{nom}_muestra"] = f"{lo:.4f};{hi:.4f}"
            pw = ponderada(y); bw = [ponderada(y, b) for b in boot]
            pu = postestrat(y, s, p_igual); bu = [postestrat(y, s, p_igual, b) for b in boot]
            fila[f"coinc_{nom}_ponderada_con_desacuerdo"] = r4(pw)
            fila[f"ic_{nom}_ponderada_con_desacuerdo"] = f"{np.percentile(bw, 2.5):.4f};{np.percentile(bw, 97.5):.4f}"
            fila[f"coinc_{nom}_universo"] = r4(pu)
            fila[f"ic_{nom}_universo"] = f"{np.percentile(bu, 2.5):.4f};{np.percentile(bu, 97.5):.4f}"
        # codigo final (A = B): ¿el adjudicador lo confirma?
        m = s == 1
        k = int(yA[m].sum()); lo, hi = wilson(k, int(m.sum()))
        fila["n_final_muestra"] = int(m.sum()); fila["coinc_final_muestra"] = r4(k / m.sum()) if m.sum() else None
        fila["ic_final_muestra"] = f"{lo:.4f};{hi:.4f}" if m.sum() else None
        idx_m = np.where(m)[0]
        if len(idx_m):
            fila["coinc_final_ponderada"] = r4(ponderada(yA, idx_m))
            bf = [ponderada(yA, b[m[b]]) for b in boot if m[b].any()]
            fila["ic_final_ponderada"] = f"{np.percentile(bf, 2.5):.4f};{np.percentile(bf, 97.5):.4f}"
        # cuando A y B discrepan, ¿a quien da la razon el adjudicador?
        d = s == 0
        fila["n_A_distinto_B_muestra"] = int(d.sum())
        fila["discrepa_adj_da_A"] = int(yA[d].sum()); fila["discrepa_adj_da_B"] = int(yB[d].sum())
        fila["discrepa_adj_otro"] = int(d.sum() - yA[d].sum() - yB[d].sum())
        coinc.append(fila); coinc_json[c] = fila
    cols = list(coinc[0].keys())
    t_comun.escribir_csv(os.path.join(out, "coincidencia_adjudicador.csv"), coinc, cols)

    # ---------- 6. regla de entrada completa
    controles = json.load(open(os.path.join(d_res, "controles.json"), encoding="utf-8"))
    regla = []
    for c in CLAVES:
        f = coinc_json[c]
        rc = CONTROL.get(c)
        tA = controles["A"][rc]["tasa"] if rc else None
        tB = controles["B"][rc]["tasa"] if rc else None
        ctl_ok = True if rc is None else all(t is None or t < UMBRAL_CONTROL for t in (tA, tB))
        k_ok = kap[c] is not None and kap[c] >= UMBRAL_KAPPA
        adj_muestra = min(f["coinc_A_muestra"], f["coinc_B_muestra"])
        adj_univ = min(f["coinc_A_universo"], f["coinc_B_universo"])
        a_ok = adj_muestra >= UMBRAL_ADJ and adj_univ >= UMBRAL_ADJ
        motivo = [m for m, ok in (("kappa", k_ok), ("control", ctl_ok), ("adjudicador", a_ok)) if not ok]
        regla.append({"campo": c, "kappa": r4(kap[c]), "acuerdo_AB": r4(acu[c]), "pasa_kappa": int(k_ok),
                      "regla_control": rc or "sin regla", "fallo_control_A": tA, "fallo_control_B": tB,
                      "pasa_control": int(ctl_ok), "coinc_adj_A_muestra": f["coinc_A_muestra"],
                      "coinc_adj_B_muestra": f["coinc_B_muestra"], "coinc_adj_A_universo": f["coinc_A_universo"],
                      "coinc_adj_B_universo": f["coinc_B_universo"], "pasa_adjudicador": int(a_ok),
                      "entra": int(k_ok and ctl_ok and a_ok), "no_pasa": ";".join(motivo)})
    t_comun.escribir_csv(os.path.join(out, "regla_entrada.csv"), regla, list(regla[0].keys()))

    # diagnostico de la regla de control de E1 en la muestra: cuando un codificador dijo grupo nombrado y el texto no
    # tiene ningun nombre de la lista cerrada, ¿que dice el adjudicador?
    diag_e1 = collections.Counter()
    for x in items:
        for pas in ("A", "B"):
            if x[pas]["e1_responsable"] == "grupo_armado_nombrado" and not EA.RX_GRUPO.search(textos[x["id_nota"]]):
                diag_e1[f"{pas}:adj={x['adj']['e1_responsable']}"] += 1
    ab_grupo = [f for f in filas if f["A"]["e1_responsable"] == f["B"]["e1_responsable"] == "grupo_armado_nombrado"]
    falla_final = sum(not EA.RX_GRUPO.search(textos[f["id_nota"]]) for f in ab_grupo)

    # ---------- 7. ¿se nota entre sublotes el criterio distinto en e4_organismo_ddhh?
    c = "e4_organismo_ddhh"
    sub = np.array([x["sublote"] for x in items])
    jT = np.array([x["adj"][c] for x in items], float)
    aT = np.array([x["A"][c] for x in items], float); bT = np.array([x["B"][c] for x in items], float)
    dlt = jT - (aT + bT) / 2                         # >0: el adjudicador marca voz mas que los codificadores
    cand = np.array([bool(EA.RX_DDHH.search(textos[x["id_nota"]]) and EA.RX_RECUENTO.search(textos[x["id_nota"]]))
                     for x in items])                 # nota con organismo nombrado y una expresion de recuento
    disc = aT != bT

    def var_entre(y, grupos, mask=None):
        mask = np.ones(len(y), bool) if mask is None else mask
        ms = [y[mask & (grupos == g)].mean() for g in range(1, 6) if (mask & (grupos == g)).any()]
        return float(np.var(ms)) if len(ms) > 1 else 0.0

    prng = np.random.default_rng(SEMILLA + 1)
    perms = [prng.permutation(sub) for _ in range(args.permutaciones)]
    pruebas = {}
    for nom, y, mask in (("exceso_de_voz_adj_menos_codificadores", dlt, None),
                         ("adj_marca_voz_en_notas_con_organismo_y_recuento", jT, cand),
                         ("adj_marca_voz_cuando_A_y_B_discrepan", jT, disc),
                         ("adj_coincide_con_A", (jT == aT).astype(float), None)):
        obs = var_entre(y, sub, mask)
        pv = (1 + sum(var_entre(y, g, mask) >= obs - 1e-12 for g in perms)) / (1 + len(perms))
        pruebas[nom] = {"varianza_entre_sublotes": r4(obs), "p_permutacion": r4(pv)}
    por_sub = []
    for g in range(1, 6):
        m = sub == g
        fila = {"sublote": g, "n": int(m.sum()), "adj_voz": int(jT[m].sum()), "A_voz": int(aT[m].sum()),
                "B_voz": int(bT[m].sum()), "adj_igual_A": int((jT == aT)[m].sum()), "adj_igual_B": int((jT == bT)[m].sum()),
                "A_distinto_B": int(disc[m].sum()), "de_esos_adj_voz": int(jT[m & disc].sum()),
                "notas_organismo_y_recuento": int(cand[m].sum()), "de_esas_adj_voz": int(jT[m & cand].sum()),
                "de_esas_A_voz": int(aT[m & cand].sum()), "de_esas_B_voz": int(bT[m & cand].sum()),
                "adj_voz_con_A_y_B_sin_voz": int((m & (jT == 1) & (aT == 0) & (bT == 0)).sum()),
                "adj_sin_voz_con_A_y_B_voz": int((m & (jT == 0) & (aT == 1) & (bT == 1)).sum()),
                "dudoso_ddhh": sum(c in x["dudoso"] for x, mm in zip(items, m) if mm)}
        por_sub.append(fila)
    # comparacion: dispersion de la coincidencia con A entre sublotes en cada campo (para ver si ddhh es atipico)
    disp = {}
    for cc in CLAVES:
        y = np.array([x["adj"][cc] == x["A"][cc] for x in items], float)
        disp[cc] = [r4(y[sub == g].mean()) for g in range(1, 6)]
    t_comun.escribir_csv(os.path.join(out, "sublotes_e4_organismo_ddhh.csv"), por_sub, list(por_sub[0].keys()))

    # ---------- 8. tablas de los campos que entran (codigo final: A = B en el campo)
    entran = [r["campo"] for r in regla if r["entra"]]
    tablas, ic_rol, perdidas = [], [], []
    hechos = sorted({f["id_hecho"] for f in filas}); ih = {h: i for i, h in enumerate(hechos)}
    nr = np.random.default_rng(SEMILLA)
    W = nr.multinomial(len(hechos), [1 / len(hechos)] * len(hechos), size=args.remuestreos)
    for c in entran:
        vals = VALORES[c]
        es_bool = isinstance(vals[0], bool)
        mostrar = [True] if es_bool else vals
        final = [f for f in filas if f["A"][c] == f["B"][c]]
        for dim in ("total", "rol", "medio", "anio"):
            grupos = collections.defaultdict(list)
            for f in final:
                grupos["total" if dim == "total" else str(f[dim])].append(f["A"][c])
            if dim == "medio":
                chicos = [g for g, v in grupos.items() if len(v) < MIN]
                if chicos:
                    grupos["otros medios (agrupados)"] = sum((grupos.pop(g) for g in chicos), [])
            filas_dim = []
            for g, vs in sorted(grupos.items()):
                n = len(vs); cnt = collections.Counter(vs)
                for v in mostrar:
                    k = cnt[v]
                    ok = n >= MIN and (k == 0 or k >= MIN) and (not es_bool or (n - k == 0 or n - k >= MIN))
                    filas_dim.append({"campo": c, "dimension": dim, "grupo": g, "valor": str(v),
                                      "n_grupo": n if n >= MIN else None, "conteo": k if ok else None,
                                      "proporcion": r4(k / n) if ok else None})
            # Casillas con menos de cinco casos (o cuyo complemento tiene menos de cinco) se omiten. No se aplica
            # supresion complementaria: una omitida puede deducirse restando del total, y eso solo da un conteo
            # agregado de pares nota por victima, nunca un dato de una victima.
            tablas += filas_dim
        # lo que se pierde al quedarse con A = B, por rol
        for r in ("Lider", "Firmante"):
            tot = sum(f["rol"] == r for f in filas); q = sum(f["rol"] == r for f in final)
            perdidas.append({"campo": c, "rol": r, "pares": tot, "con_A_igual_B": q, "perdidos": tot - q,
                             "prop_perdida": r4((tot - q) / tot)})
        perdidas.append({"campo": c, "rol": "total", "pares": len(filas), "con_A_igual_B": len(final),
                         "perdidos": len(filas) - len(final), "prop_perdida": r4((len(filas) - len(final)) / len(filas))})
        # intervalos por remuestreo de hechos, por rol, y sensibilidad con cada pasada sola
        for v in mostrar:
            fila = {"campo": c, "valor": str(v)}
            props = {}
            for r in ("Lider", "Firmante"):
                M = np.zeros((len(hechos), 2))
                for f in final:
                    if f["rol"] == r:
                        M[ih[f["id_hecho"]], 0] += f["A"][c] == v; M[ih[f["id_hecho"]], 1] += 1
                k, n = M[:, 0].sum(), M[:, 1].sum()
                S = W @ M
                with np.errstate(divide="ignore", invalid="ignore"):
                    props[r] = S[:, 0] / S[:, 1]
                ok = n >= MIN and (k == 0 or k >= MIN) and (n - k == 0 or n - k >= MIN)
                fila[f"n_{r}"] = int(n) if n >= MIN else None
                fila[f"hechos_{r}"] = int((M[:, 1] > 0).sum())
                fila[f"prop_{r}"] = r4(k / n) if ok else None
                fila[f"ic_{r}"] = f"{np.nanpercentile(props[r], 2.5):.4f};{np.nanpercentile(props[r], 97.5):.4f}" if ok else None
                for pas in ("A", "B"):
                    sub_p = [f for f in filas if f["rol"] == r]
                    kk = sum(f[pas][c] == v for f in sub_p); nn = len(sub_p)
                    okp = (kk == 0 or kk >= MIN) and (nn - kk == 0 or nn - kk >= MIN)
                    fila[f"prop_{r}_solo_{pas}"] = r4(kk / nn) if okp else None
            okd = fila["prop_Firmante"] is not None and fila["prop_Lider"] is not None
            dd = props["Firmante"] - props["Lider"]
            fila["dif_firmante_menos_lider"] = r4(fila["prop_Firmante"] - fila["prop_Lider"]) if okd else None
            fila["ic_dif"] = f"{np.nanpercentile(dd, 2.5):.4f};{np.nanpercentile(dd, 97.5):.4f}" if okd else None
            ic_rol.append(fila)
    if tablas:
        t_comun.escribir_csv(os.path.join(out, "tablas_entran.csv"), tablas, list(tablas[0].keys()))
        t_comun.escribir_csv(os.path.join(out, "ic_rol_entran.csv"), ic_rol, list(ic_rol[0].keys()))
        t_comun.escribir_csv(os.path.join(out, "perdidas_entran.csv"), perdidas, list(perdidas[0].keys()))

    # ---------- 8 bis. los hallazgos son por rol: coincidencia con el adjudicador por rol, y su direccion
    coinc_rol = []
    for c in entran:
        for r in ("Lider", "Firmante"):
            ix = np.array([i for i, x in enumerate(items) if x["rol"] == r])
            fila = {"campo": c, "rol": r, "n_muestra": len(ix)}
            for pas in ("A", "B"):
                y = np.array([items[i]["adj"][c] == items[i][pas][c] for i in ix], float)
                k = int(y.sum()); lo, hi = wilson(k, len(y))
                fila[f"coinc_{pas}_muestra"] = r4(k / len(y)); fila[f"ic_{pas}_muestra"] = f"{lo:.4f};{hi:.4f}"
                fila[f"coinc_{pas}_ponderada"] = r4(float((w[ix] * y).sum() / w[ix].sum()))
            fin = [i for i in ix if items[i]["A"][c] == items[i]["B"][c]]
            kf = sum(items[i]["adj"][c] == items[i]["A"][c] for i in fin); lo, hi = wilson(kf, len(fin))
            fila["n_final_muestra"] = len(fin); fila["coinc_final_muestra"] = r4(kf / len(fin)) if fin else None
            fila["ic_final_muestra"] = f"{lo:.4f};{hi:.4f}" if fin else None
            fila["adj_marca_voz_muestra"] = sum(items[i]["adj"][c] is True for i in ix)
            fila["adj_marca_y_AB_no"] =sum(1 for i in ix if items[i]["A"][c] == items[i]["B"][c] is False and items[i]["adj"][c] is True)
            fila["adj_no_y_AB_si"] = sum(1 for i in ix if items[i]["A"][c] == items[i]["B"][c] is True and items[i]["adj"][c] is False)
            coinc_rol.append(fila)
    if coinc_rol:
        t_comun.escribir_csv(os.path.join(out, "coincidencia_adjudicador_por_rol_entran.csv"), coinc_rol, list(coinc_rol[0].keys()))

    # sensibilidad de e4_organismo_ddhh al criterio de la cifra general: cota estricta que quita toda voz en notas que
    # nombran un organismo y traen una expresion de recuento (regla de control del recuento); es una cota, no una medida
    sens = {}
    c = "e4_organismo_ddhh"
    if c in entran:
        es_cand = lambda f: bool(EA.RX_DDHH.search(textos[f["id_nota"]]) and EA.RX_RECUENTO.search(textos[f["id_nota"]]))
        final = [f for f in filas if f["A"][c] == f["B"][c]]
        props = {}
        for r in ("Lider", "Firmante"):
            M = np.zeros((len(hechos), 3))
            for f in final:
                if f["rol"] == r:
                    h = ih[f["id_hecho"]]
                    M[h, 0] += f["A"][c] is True; M[h, 1] += f["A"][c] is True and not es_cand(f); M[h, 2] += 1
            n, si, si_estricta = M[:, 2].sum(), M[:, 0].sum(), M[:, 1].sum()
            S = W @ M
            with np.errstate(divide="ignore", invalid="ignore"):
                props[r] = S[:, 1] / S[:, 2]
            sens[r] = {"n": int(n), "voz": int(si), "voz_en_notas_con_organismo_y_recuento": int(si - si_estricta),
                       "prop_inclusiva": r4(si / n), "prop_cota_estricta": r4(si_estricta / n),
                       "ic_cota_estricta": f"{np.nanpercentile(props[r], 2.5):.4f};{np.nanpercentile(props[r], 97.5):.4f}"}
        dd = props["Firmante"] - props["Lider"]
        sens["dif_cota_estricta"] = {"dif": r4(sens["Firmante"]["prop_cota_estricta"] - sens["Lider"]["prop_cota_estricta"]),
                                     "ic": f"{np.nanpercentile(dd, 2.5):.4f};{np.nanpercentile(dd, 97.5):.4f}"}
        # coincidencia con el adjudicador sin el sublote 2 y solo en el 2
        for nom, m in (("sin_sublote_2", sub != 2), ("solo_sublote_2", sub == 2)):
            sens[nom] = {"n": int(m.sum()), "coinc_A": r4((jT == aT)[m].mean()), "coinc_B": r4((jT == bT)[m].mean())}

    # ---------- 9. los que no entran (para «lo que no se afirma»)
    no_entran = [{"campo": r["campo"], "kappa": r["kappa"], "acuerdo_AB": r["acuerdo_AB"],
                  "coinc_adj_A_muestra": r["coinc_adj_A_muestra"], "coinc_adj_B_muestra": r["coinc_adj_B_muestra"],
                  "coinc_adj_A_universo": r["coinc_adj_A_universo"], "coinc_adj_B_universo": r["coinc_adj_B_universo"],
                  "fallo_control_A": r["fallo_control_A"], "fallo_control_B": r["fallo_control_B"],
                  "no_pasa": r["no_pasa"]} for r in regla if not r["entra"]]
    t_comun.escribir_csv(os.path.join(out, "no_entran.csv"), no_entran, list(no_entran[0].keys()))

    res = {"base": nb, "huellas": H["huellas"], "validacion": val,
           "diseno_muestra": {"universo": N_univ, "pares_con_algun_desacuerdo": n_con_des,
                              "pares_sin_ningun_desacuerdo": N_univ - n_con_des, "estratos_poblacion": len(N_h),
                              "estratos_muestra": len(n_h),
                              "N_h": {f"{k[0]}|{k[1]}": v for k, v in sorted(N_h.items())},
                              "n_h": {f"{k[0]}|{k[1]}": v for k, v in sorted(n_h.items())},
                              "peso_min": r4(w.min()), "peso_max": r4(w.max())},
           "entran": entran, "regla": regla,
           "control_e1_diagnostico_muestra": dict(diag_e1),
           "control_e1_en_codigo_final": {"n": len(ab_grupo), "fallas": t_comun.casilla(falla_final),
                                          "tasa": r4(falla_final / len(ab_grupo)) if ab_grupo else None},
           "ddhh_sublotes": {"pruebas": pruebas, "por_sublote": por_sub,
                             "coinc_con_A_por_sublote_todos_los_campos": disp},
           "coincidencia_por_rol_entran": coinc_rol, "sensibilidad_ddhh_cifra_general": sens,
           "dudosos_por_campo": {c: coinc_json[c]["dudosos"] for c in CLAVES},
           "dudosos_items_con_alguno": sum(bool(x["dudoso"]) for x in items),
           "remuestreos": args.remuestreos, "permutaciones": args.permutaciones}
    t_comun.escribir_json(os.path.join(out, "resumen_adjudicacion.json"), res)

    print(json.dumps(val, ensure_ascii=False))
    print("diseno:", json.dumps(res["diseno_muestra"], ensure_ascii=False))
    for f in coinc:
        print(f"{f['campo']:34s} dud={f['dudosos']:3d} A=B {f['n_A_igual_B_muestra']:3d} | A {f['coinc_A_muestra']} "
              f"[{f['ic_A_muestra']}] u {f['coinc_A_universo']} [{f['ic_A_universo']}] | B {f['coinc_B_muestra']} "
              f"u {f['coinc_B_universo']} | ambas {f['coinc_ambas_muestra']} | final {f['coinc_final_muestra']} "
              f"(n {f['n_final_muestra']}) pond {f.get('coinc_final_ponderada')} | disc A/B/otro "
              f"{f['discrepa_adj_da_A']}/{f['discrepa_adj_da_B']}/{f['discrepa_adj_otro']}")
    for r in regla:
        print(f"{r['campo']:34s} kappa {r['kappa']} ctl {r['fallo_control_A']}/{r['fallo_control_B']} "
              f"adj {r['coinc_adj_A_muestra']}/{r['coinc_adj_B_muestra']} u {r['coinc_adj_A_universo']}/"
              f"{r['coinc_adj_B_universo']} ENTRA={r['entra']} {r['no_pasa']}")
    print("e1 diag:", dict(diag_e1), "final:", res["control_e1_en_codigo_final"])
    print("ddhh:", json.dumps(pruebas), json.dumps(por_sub))
    print("disp:", json.dumps(disp))
    print("por rol:", json.dumps(coinc_rol))
    print("sens ddhh:", json.dumps(sens))


if __name__ == "__main__":
    main()
