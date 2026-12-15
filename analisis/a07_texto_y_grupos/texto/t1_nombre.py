# t1_nombre.py: analisis 1 del tarea E8, como nombran a la victima (sin modelo de lenguaje).
# Unidad: par nota por victima localizado (codigo final 1, dentro de la ventana). Mide, con reglas:
#   - donde aparece por primera vez el nombre (titular, entradilla, numero de parrafo del cuerpo) y si queda enterrado;
#   - cuantas victimas de la lista nombra la nota (barrido de toda la lista por pares de palabras del nombre);
#   - si la victima es protagonista, una entre pocas o una mencion en una lista;
#   - que parte del cuerpo va en parrafos que la nombran;
#   - con que rol la presenta (titular, entradilla y parrafo de la primera mencion).
# Contraste: la via por la que el instrumento hallo la nota (N nombre, P municipio, R rol, ampliada, otra), porque la via N
# exige el nombre en el titular o la direccion; y el rol de la lista. Salidas: solo agregados (casillas de cinco o mas).
# Uso: python -I t1_nombre.py --base <carpeta de la base> [--universo nucleo|todo]
import collections, statistics, time, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))     # python -I no pone la carpeta del guion en la ruta
from t_comun import (argumentos, carpeta_salida, cargar, nombres_lista, norm, casilla, escribir_json, escribir_csv, MIN_CASILLA)
import os

PARTICULAS = {"del", "las", "los", "de", "la", "y", "el"}
COMUNES_NOMBRE = set("""paz luz cruz rosa flor esperanza rios campo campos montes sierra leal prado rey leon victoria gloria dolores
mercedes pastor nieves fuentes vega mar sol angel reyes blanco blanca franco bravo guerra alegria amor salud consuelo milagros
socorro pilar rosario valle santa san del las los libertad justicia santos mesa montana lago rincon cuesta parra pena palma rivera
puerto cabildo comunal union nueva nuevo grande real solo alto llano llanos monte selva lider social firmante""".split())

ROLES = {   # expresiones sobre texto normalizado (sin tildes, minusculas); una nota puede dar varios
    "firmante de paz": r"\bfirmantes? (de (la )?paz|del acuerdo|de los acuerdos)\b|\bfirmantes?\b",
    "excombatiente o exguerrillero": r"\bex ?combatientes?\b|\bex ?guerriller[oa]s?\b|\bex ?farc\b|\bexintegrantes? de las farc\b|\bdesmovilizad[oa]s?\b|\bex ?militantes? de las farc\b",
    "en reincorporacion": r"\breincorporad[oa]s?\b|\bproceso de reincorporacion\b|\betcr\b|\bespacio territorial\b",
    "lider social o defensor": r"\blider(es|esa|esas)? sociales?\b|\bdefensor(a|es|as)? de (los )?derechos humanos\b|\bdefensor(a|es|as)? de ddhh\b|\blider(es|esa|esas)?\b",
    "comunal": r"\baccion comunal\b|\bpresident[ae]s? de (la )?junta\b|\blider(esa)? comunal\b|\bjac\b|\bdignatari[oa]s?\b|\bjunta de accion\b",
    "etnico": r"\bindigenas?\b|\bgobernador(a)? (indigena|del cabildo|del resguardo)\b|\bautoridad(es)? (indigena|tradicional|ancestral)\b|\bcomuner[oa]s?\b|\bguardia indigena\b|\bafro\w*\b|\bconsejo comunitario\b|\bcabildo\b|\bresguardo\b",
    "campesino": r"\bcampesin[oa]s?\b|\blider(esa)? agrari[oa]\b|\basociacion campesina\b",
    "ambiental": r"\bambientalistas?\b|\bdefensor(a)? (ambiental|del territorio|del agua)\b",
    "sindical o docente": r"\bsindical\w*\b|\bdocentes?\b|\bprofesor(a)?\b|\bmaestr[oa]\b|\beducador(a)?\b",
    "politico": r"\bconcejal(a)?\b|\bedil(es)?\b|\bex ?concejal\b|\bcandidat[oa]\b|\bmilitante\b|\bdiputad[oa]\b",
}
import re
RX_ROLES = {k: re.compile(v) for k, v in ROLES.items()}


def patrones(nombre, seud):
    """pares de palabras que identifican a la persona (siempre con un apellido) y apellidos sueltos (mencion debil)"""
    tok = [t for t in norm(nombre).split() if len(t) >= 3 and t not in PARTICULAS]
    fuertes, debiles = set(), set()
    if len(tok) == 2:
        fuertes.add(tok[0] + " " + tok[1]); S = [tok[1]]
    elif len(tok) == 3:
        fuertes |= {tok[0] + " " + tok[2], tok[1] + " " + tok[2], tok[0] + " " + tok[1] if tok[1] not in GIVEN_COMUNES else ""}
        S = tok[1:]
    elif len(tok) >= 4:
        G, S = tok[:-2], tok[-2:]
        fuertes |= {g + " " + s for g in G for s in S} | {S[0] + " " + S[1]}
    else:
        S = tok
    fuertes.discard("")
    st = norm(seud).split()
    if len(st) >= 2:
        fuertes |= {st[i] + " " + st[i + 1] for i in range(len(st) - 1)}
    debiles = {s for s in S if len(s) >= 4 and s not in COMUNES_NOMBRE}
    return fuertes, debiles


# nombres de pila frecuentes como segundo nombre: con tres palabras, "nombre + nombre" no identifica (se descarta ese par)
GIVEN_COMUNES = set("""jose maria juan carlos luis antonio manuel jesus alberto enrique fernando andres eduardo alfonso javier
francisco miguel angel pablo rafael alexander alexis fabio hernan arley wilson jhon john edwin david daniel camilo esteban
alejandro alejandra andrea patricia isabel cristina elena teresa ines lucia paola marcela milena yaneth janeth del""".split())


def bigramas(s):
    t = s.split()
    return {t[i] + " " + t[i + 1] for i in range(len(t) - 1)}, set(t)


def parte(n, d):
    return round(n / d, 4) if d else None


def resumen_pos(filas):
    """distribucion de la primera mencion fuerte; filas: lista de dicts del par"""
    n = len(filas)
    c = collections.Counter(f["pos"] for f in filas)
    orden = ["titular", "entradilla", "parrafo 1 o 2", "parrafo 3 a 5", "parrafo 6 o mas", "no hallado"]
    out = {"pares": n}
    for k in orden:
        out[k] = {"n": casilla(c[k]) if c[k] else 0, "p": parte(c[k], n) if (c[k] == 0 or c[k] >= MIN_CASILLA) else None}
    cab = sum(1 for f in filas if f["pos"] in ("titular", "entradilla"))
    out["en titular o entradilla"] = {"n": casilla(cab) if cab else 0, "p": parte(cab, n) if (cab == 0 or cab >= MIN_CASILLA) else None}
    largos = [f for f in filas if f["n_parr"] >= 4 and f["pos"] not in ("no hallado",)]
    ent = sum(1 for f in largos if f["enterrado"])
    out["enterrado (primera mencion en la segunda mitad del cuerpo, fuera de titular y entradilla; notas de 4 parrafos o mas)"] = {
        "base": len(largos), "n": casilla(ent) if ent else 0, "p": parte(ent, len(largos)) if (ent == 0 or ent >= MIN_CASILLA) else None}
    return out


def main():
    args = argumentos(__doc__)
    t0 = time.time()
    D = cargar(args)
    out_dir = carpeta_salida(args)
    NM = nombres_lista()
    # barrido de toda la lista: par de palabras -> victimas
    idx = collections.defaultdict(set)
    pat = {}
    for vid, (nom, seud) in NM.items():
        f, d = patrones(nom, seud)
        pat[vid] = (f, d)
        for b in f:
            idx[b].add(vid)
    # anio de cada victima de la lista (para acotar el barrido: el diagnostico t1b muestra muchos aciertos por homonimia en
    # victimas de anios lejanos o posteriores a la nota)
    from t_comun import leer_csv, INTER
    anio_lista = {r["id"]: r["anio"] for r in leer_csv(os.path.join(INTER, "victimas_2016_2026.csv"))}
    filas = []
    por_nota = {}
    for n, x in D["notas"].items():
        tn, en = norm(x["titulo"]), norm(x["entradilla"])
        pn = [norm(p) for p in x["parrafos"]]
        segs = [bigramas(tn), bigramas(en)] + [bigramas(p) for p in pn]
        todos_b = set().union(*[s[0] for s in segs]) if segs else set()
        nombradas = set().union(*[idx[b] for b in todos_b if b in idx]) if todos_b else set()
        def cerca(v):
            try:
                return 0 <= int(x["anio"]) - int(anio_lista.get(v, "")) <= 1
            except ValueError:
                return False
        acotado = set(x["victimas"]) | {v for v in nombradas if cerca(v)}
        por_nota[n] = {"nombradas_lista": len(nombradas), "nombradas_acotado": len(acotado), "segs": segs, "pn": pn, "tn": tn, "en": en}
    for r in D["pares"]:
        n, vid = r["id_nota"], r["id_victima"]
        x, z = D["notas"][n], por_nota[n]
        f, d = pat.get(vid, (set(), set()))
        fuerte = [bool(s[0] & f) for s in z["segs"]]
        debil = [bool(s[1] & d) for s in z["segs"]]
        npar = len(z["pn"])
        pos, k1 = "no hallado", None
        if fuerte[0]:
            pos = "titular"
        elif fuerte[1]:
            pos = "entradilla"
        for k in range(npar):
            if fuerte[2 + k]:
                k1 = k + 1
                break
        if pos == "no hallado" and k1 is not None:
            pos = "parrafo 1 o 2" if k1 <= 2 else ("parrafo 3 a 5" if k1 <= 5 else "parrafo 6 o mas")
        hallado = any(fuerte)
        enterrado = bool(pos.startswith("parrafo") and k1 is not None and npar >= 4 and k1 > npar / 2)
        # parte del cuerpo en parrafos que la nombran (fuerte, o apellido si hay una mencion fuerte en la nota)
        palabras = [len(p.split()) for p in z["pn"]]
        if hallado:
            dedic = sum(w for k, w in enumerate(palabras) if fuerte[2 + k] or debil[2 + k])
        else:
            dedic = 0
        parte_texto = (dedic / sum(palabras)) if sum(palabras) else None
        cab = pos in ("titular", "entradilla")
        nl = z["nombradas_lista"]
        # tipo principal: victimas que la base asigna a la nota y hechos que cubre (los enlaces del instrumento)
        nv, nh = len(x["victimas"]), len(x["hechos"])
        if not hallado:
            tipo = "sin nombre hallado"
        elif cab or (nv == 1 and nh == 1):
            tipo = "protagonista"
        elif nv <= 3 and nh == 1:
            tipo = "una entre pocas"
        else:
            tipo = "mencion en una lista"
        # sensibilidad: con el barrido de la lista acotado a victimas del anio de la nota o del anterior
        na = z["nombradas_acotado"]
        if not hallado:
            tipo_b = "sin nombre hallado"
        elif cab or na <= 1:
            tipo_b = "protagonista"
        elif na <= 3:
            tipo_b = "una entre pocas"
        else:
            tipo_b = "mencion en una lista"
        # ventana del rol: titular, entradilla y parrafo de la primera mencion (o el primero si no hay)
        ventana = " ".join([z["tn"], z["en"], z["pn"][k1 - 1] if k1 else (z["pn"][0] if z["pn"] else "")])
        roles = [k for k, rx in RX_ROLES.items() if rx.search(ventana)]
        roles_tit = [k for k, rx in RX_ROLES.items() if rx.search(z["tn"])]
        filas.append({"medio": r["medio"], "anio": r["anio"], "via": r["via"], "rol": r["rol"], "pos": pos, "n_parr": npar,
                      "enterrado": enterrado, "hallado": hallado, "hallado_debil": hallado or any(debil),
                      "parte_texto": parte_texto, "tipo": tipo, "tipo_barrido": tipo_b, "nombradas_lista": nl, "nombradas_acotado": na,
                      "victimas_base": len(x["victimas"]), "hechos_base": len(x["hechos"]), "roles": roles, "roles_tit": roles_tit,
                      "con_cuerpo": x["con_cuerpo"], "B_nombra": r.get("B_nombra", ""), "B_rol": r.get("B_rol_nombrado", ""),
                      "titular_vacio": not z["tn"]})
    # ------------------------------------------------------------------ agregados
    res = {"info": D["info"], "definiciones": {
        "mencion fuerte": "dos palabras seguidas del nombre de la lista que incluyen un apellido (o el seudonimo de dos palabras o mas)",
        "apellido": "un apellido de cuatro letras o mas que no es palabra comun; solo cuenta para la parte del texto si hay una mencion fuerte",
        "posicion": "primera mencion fuerte: titular, entradilla (descripcion de la pagina) o numero de parrafo del cuerpo",
        "enterrado": "primera mencion en la segunda mitad de los parrafos del cuerpo, sin mencion en titular ni entradilla",
        "protagonista": "nombrada en titular o entradilla, o la base le asigna a la nota solo esta victima (un hecho)",
        "una entre pocas": "la base asigna a la nota dos o tres victimas de un mismo hecho y esta no va en titular ni entradilla",
        "mencion en una lista": "la base asigna a la nota cuatro o mas victimas o victimas de dos hechos o mas, y esta no va en titular ni entradilla",
        "tipo_barrido (sensibilidad)": "lo mismo, contando las victimas de la lista halladas en el texto con la mencion fuerte, acotadas al anio de la nota o al anterior",
        "victimas de la lista nombradas": "barrido de toda la lista 2016 a 2026 con la mencion fuerte (sin acotar: incluye homonimos, ver t1b)",
        "rol presentado": "expresiones en el titular, la entradilla y el parrafo de la primera mencion; una nota puede dar varios"}}
    res["todas"] = resumen_pos(filas)
    res["con_cuerpo_80"] = resumen_pos([f for f in filas if f["con_cuerpo"]])
    res["por_via"] = {v: resumen_pos([f for f in filas if f["via"] == v]) for v in ("N", "P", "R", "ampliada", "otra")
                      if sum(1 for f in filas if f["via"] == v) >= MIN_CASILLA}
    res["por_via_P_o_R_o_ampliada"] = resumen_pos([f for f in filas if f["via"] in ("P", "R", "ampliada")])
    res["por_rol"] = {k: resumen_pos([f for f in filas if f["rol"] == k]) for k in ("Lider", "Firmante")}
    res["por_rol_sin_via_N"] = {k: resumen_pos([f for f in filas if f["rol"] == k and f["via"] != "N"]) for k in ("Lider", "Firmante")}
    res["por_anio"] = {a: resumen_pos([f for f in filas if f["anio"] == a]) for a in sorted({f["anio"] for f in filas})}
    # victimas de la lista nombradas por nota (barrido) frente a las victimas que la base le asigna
    notas_vistas = {}
    for r, f in zip(D["pares"], filas):
        notas_vistas[r["id_nota"]] = (f["nombradas_lista"], f["victimas_base"], f["hechos_base"], f["con_cuerpo"], f["nombradas_acotado"])
    def tramo(k):
        return "0" if k == 0 else "1" if k == 1 else "2" if k == 2 else "3" if k == 3 else "4 a 9" if k <= 9 else "10 o mas"
    cb = collections.Counter(tramo(v[0]) for v in notas_vistas.values())
    cba = collections.Counter(tramo(v[4]) for v in notas_vistas.values())
    cbase = collections.Counter(tramo(v[1]) for v in notas_vistas.values())
    res["victimas_nombradas_por_nota"] = {"notas": len(notas_vistas),
        "barrido_de_la_lista_sin_acotar": {k: casilla(cb[k]) for k in ("0", "1", "2", "3", "4 a 9", "10 o mas")},
        "barrido_acotado_mas_asignadas": {k: casilla(cba[k]) for k in ("1", "2", "3", "4 a 9", "10 o mas")},
        "victimas_asignadas_por_la_base": {k: casilla(cbase[k]) for k in ("1", "2", "3", "4 a 9", "10 o mas")},
        "notas_de_varios_hechos_en_la_base": casilla(sum(1 for v in notas_vistas.values() if v[2] >= 2))}
    # tipo de mencion
    def tipos(sub):
        c = collections.Counter(f["tipo"] for f in sub); n = len(sub)
        o = {"pares": n}
        for k in ("protagonista", "una entre pocas", "mencion en una lista", "sin nombre hallado"):
            o[k] = {"n": casilla(c[k]) if c[k] else 0, "p": parte(c[k], n) if (c[k] == 0 or c[k] >= MIN_CASILLA) else None}
        pt = [f["parte_texto"] for f in sub if f["parte_texto"] is not None and f["hallado"]]
        o["mediana_parte_del_cuerpo_en_parrafos_que_la_nombran"] = round(statistics.median(pt), 4) if len(pt) >= MIN_CASILLA else None
        for k in ("protagonista", "una entre pocas", "mencion en una lista"):
            pk = [f["parte_texto"] for f in sub if f["tipo"] == k and f["parte_texto"] is not None]
            o["mediana_parte_" + k.replace(" ", "_")] = round(statistics.median(pk), 4) if len(pk) >= MIN_CASILLA else None
        return o
    res["tipo_de_mencion"] = {"todas": tipos(filas), "Lider": tipos([f for f in filas if f["rol"] == "Lider"]),
                              "Firmante": tipos([f for f in filas if f["rol"] == "Firmante"]),
                              "sin_via_N": tipos([f for f in filas if f["via"] != "N"])}
    alt = [dict(f, tipo=f["tipo_barrido"]) for f in filas]
    res["tipo_de_mencion_sensibilidad_barrido_acotado"] = {"Lider": tipos([f for f in alt if f["rol"] == "Lider"]),
                                                           "Firmante": tipos([f for f in alt if f["rol"] == "Firmante"])}
    # brecha de "mencion en una lista" entre firmantes y lideres, dejando fuera un medio cada vez (que no la haga un solo medio)
    def p_lista(sub):
        return sum(1 for f in sub if f["tipo"] == "mencion en una lista") / len(sub) if sub else None
    brechas = {}
    for m in sorted({f["medio"] for f in filas}):
        sub = [f for f in filas if f["medio"] != m]
        a = p_lista([f for f in sub if f["rol"] == "Firmante"]); b = p_lista([f for f in sub if f["rol"] == "Lider"])
        brechas[m] = round(a - b, 4)
    res["brecha_lista_firmante_menos_lider"] = {"con_todos": round(p_lista([f for f in filas if f["rol"] == "Firmante"]) - p_lista([f for f in filas if f["rol"] == "Lider"]), 4),
        "dejando_fuera_un_medio_min": min(brechas.values()), "dejando_fuera_un_medio_max": max(brechas.values()),
        "sin_via_N": round(p_lista([f for f in filas if f["rol"] == "Firmante" and f["via"] != "N"]) - p_lista([f for f in filas if f["rol"] == "Lider" and f["via"] != "N"]), 4)}
    # remuestreo de hechos para la brecha (las notas de un hecho no son independientes)
    import random
    rnd = random.Random(20261203)
    por_hecho = collections.defaultdict(list)
    for r, f in zip(D["pares"], filas):
        por_hecho[r["id_hecho"]].append(f)
    hs = list(por_hecho)
    bs = []
    for _ in range(2000):
        sub = [f for h in (rnd.choice(hs) for _ in hs) for f in por_hecho[h]]
        a = p_lista([f for f in sub if f["rol"] == "Firmante"]); b = p_lista([f for f in sub if f["rol"] == "Lider"])
        if a is not None and b is not None:
            bs.append(a - b)
    bs.sort()
    res["brecha_lista_firmante_menos_lider"]["ic95_remuestreo_de_hechos"] = [round(bs[int(0.025 * len(bs))], 4), round(bs[int(0.975 * len(bs)) - 1], 4)]
    res["brecha_lista_firmante_menos_lider"]["hechos"] = len(hs)
    # por victima: protagonista en alguna nota, solo mencionada (entre pocas o en lista), o sin nombre hallado en ninguna
    pv = collections.defaultdict(list); rolv = {}
    for r, f in zip(D["pares"], filas):
        pv[r["id_victima"]].append(f["tipo"]); rolv[r["id_victima"]] = r["rol"]
    def clase_v(ts):
        if "protagonista" in ts: return "protagonista en alguna nota"
        if "una entre pocas" in ts or "mencion en una lista" in ts: return "solo mencionada, nunca protagonista"
        return "sin nombre hallado en ninguna nota"
    res["por_victima"] = {}
    for k in ("Lider", "Firmante"):
        vs = [v for v in pv if rolv[v] == k]
        c = collections.Counter(clase_v(pv[v]) for v in vs)
        res["por_victima"][k] = {"victimas_con_nota": len(vs), **{q: {"n": casilla(c[q]) if c[q] else 0,
                                 "p": parte(c[q], len(vs)) if (c[q] == 0 or c[q] >= MIN_CASILLA) else None}
                                 for q in ("protagonista en alguna nota", "solo mencionada, nunca protagonista", "sin nombre hallado en ninguna nota")}}
    # rol presentado, por rol de la lista
    def roles(sub):
        n = len(sub); o = {"pares": n}
        for k in list(ROLES) + ["ninguno"]:
            c = sum(1 for f in sub if (k in f["roles"]) or (k == "ninguno" and not f["roles"]))
            o[k] = {"n": casilla(c) if c else 0, "p": parte(c, n) if (c == 0 or c >= MIN_CASILLA) else None}
        ct = sum(1 for f in sub if f["roles_tit"]); o["algun rol en el titular"] = {"n": casilla(ct) if ct else 0, "p": parte(ct, n) if (ct == 0 or ct >= MIN_CASILLA) else None}
        return o
    res["rol_presentado"] = {"Lider": roles([f for f in filas if f["rol"] == "Lider"]),
                             "Firmante": roles([f for f in filas if f["rol"] == "Firmante"]),
                             "Lider_sin_via_R": roles([f for f in filas if f["rol"] == "Lider" and f["via"] != "R"]),
                             "Firmante_sin_via_R": roles([f for f in filas if f["rol"] == "Firmante" and f["via"] != "R"])}
    # firmantes: como se nombra la condicion (excluyentes, en orden: firmante, excombatiente sin firmante, solo reincorporacion, ninguno)
    fi = [f for f in filas if f["rol"] == "Firmante"]
    def cond(f):
        if "firmante de paz" in f["roles"]: return "firmante"
        if "excombatiente o exguerrillero" in f["roles"]: return "excombatiente o exguerrillero, sin firmante"
        if "en reincorporacion" in f["roles"]: return "solo reincorporacion"
        return "ninguna de las tres"
    cc = collections.Counter(cond(f) for f in fi)
    res["firmantes_condicion_nombrada"] = {"pares": len(fi), **{k: {"n": casilla(v), "p": parte(v, len(fi)) if v >= MIN_CASILLA else None} for k, v in cc.items()}}
    # concordancia con el campo de B (rol con que se nombra) en los pares con B
    conc = collections.Counter()
    for f in filas:
        if not f["B_rol"] or f["B_rol"] in ("no_aplica",):
            continue
        b_firm = f["B_rol"] == "firmante_paz"
        r_firm = ("firmante de paz" in f["roles"]) or ("excombatiente o exguerrillero" in f["roles"]) or ("en reincorporacion" in f["roles"])
        b_sin = f["B_rol"] == "sin_rol"; r_sin = not f["roles"]
        conc["pares_con_B"] += 1
        conc["acuerdo_firmante_si_no"] += int(b_firm == r_firm)
        conc["acuerdo_sin_rol_si_no"] += int(b_sin == r_sin)
    res["concordancia_con_B_rol_nombrado"] = {"pares_con_B": conc["pares_con_B"],
        "acuerdo_en_firmante_o_condicion_de_reincorporacion": parte(conc["acuerdo_firmante_si_no"], conc["pares_con_B"]),
        "acuerdo_en_sin_rol": parte(conc["acuerdo_sin_rol_si_no"], conc["pares_con_B"])}
    # B dice que nombra (completo, parcial o variante) frente a la mencion fuerte
    bn = [f for f in filas if f["B_nombra"]]
    res["concordancia_con_B_nombra"] = {"pares_con_B": len(bn),
        "B_nombra_y_regla_halla": parte(sum(1 for f in bn if f["B_nombra"] != "no" and f["hallado"]), len(bn)),
        "B_nombra_y_regla_no_halla": parte(sum(1 for f in bn if f["B_nombra"] != "no" and not f["hallado"]), len(bn)),
        "B_no_nombra_y_regla_halla": parte(sum(1 for f in bn if f["B_nombra"] == "no" and f["hallado"]), len(bn)),
        "B_no_nombra_y_regla_no_halla": parte(sum(1 for f in bn if f["B_nombra"] == "no" and not f["hallado"]), len(bn))}
    # por medio: tabla para el cuerpo (medios con 20 pares o mas)
    tab = []
    for m in sorted({f["medio"] for f in filas}):
        sub = [f for f in filas if f["medio"] == m]
        if len(sub) < 20:
            continue
        rp = resumen_pos(sub); tp = tipos(sub); sv = [f for f in sub if f["via"] != "N"]
        rps = resumen_pos(sv) if len(sv) >= 20 else None
        tab.append({"medio": m, "pares": len(sub), "titular": rp["titular"]["p"], "titular_o_entradilla": rp["en titular o entradilla"]["p"],
                    "no_hallado": rp["no hallado"]["p"], "enterrado": rp[[k for k in rp if k.startswith("enterrado")][0]]["p"],
                    "protagonista": tp["protagonista"]["p"], "mencion_en_lista": tp["mencion en una lista"]["p"],
                    "mediana_parte_cuerpo": tp["mediana_parte_del_cuerpo_en_parrafos_que_la_nombran"],
                    "pares_sin_via_N": len(sv), "titular_sin_via_N": rps["titular"]["p"] if rps else None})
    escribir_csv(os.path.join(out_dir, "t1_por_medio.csv"), tab, list(tab[0].keys()) if tab else ["medio"])
    res["por_medio"] = tab
    res["segundos"] = round(time.time() - t0, 1)
    escribir_json(os.path.join(out_dir, "t1_nombre.json"), res)
    print("t1 listo:", out_dir, res["segundos"], "s;", res["info"]["pares_localizados"], "pares")


if __name__ == "__main__":
    main()
