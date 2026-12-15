# t2_compartido.py: analisis 2 del tarea E8, texto compartido entre medios (sin modelo de lenguaje).
# Unidad: pareja de notas localizadas con cuerpo (80 palabras o mas) de medios distintos que tratan un mismo hecho.
# Medidas: contencion de tejas de cinco palabras (|A y B| / min(|A|, |B|), la del guion c09 del corpus) y coseno TF-IDF.
# Referencia: parejas de notas de medios distintos sobre hechos distintos del mismo anio (lo que dos notas del mismo tema
# comparten sin copiarse). Umbral de "casi iguales": contencion de 0,5 o mas (justificado con la distribucion y la referencia).
# Red: medio a medio, ponderada por las parejas casi iguales; se compara con la proyeccion medio a medio por victima compartida
# (la del documento) con correlacion de Spearman y una prueba QAP (permutacion de los rotulos de los medios).
# Salidas: solo agregados por medio y por pareja de medios. Uso: python -I t2_compartido.py --base <carpeta> [--universo ...]
import collections, itertools, math, os, random, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from t_comun import argumentos, carpeta_salida, cargar, norm, casilla, escribir_json, escribir_csv, MIN_CASILLA, SEMILLA

K_TEJA = 5
UMBRAL = 0.5          # casi iguales (validado en c09b del corpus: 4 de 4 parejas leidas eran replica)
UMBRAL_RED = 0.2      # texto compartido: la referencia (hechos distintos) pasa de 0,2 en el 0,01 % de sus parejas
RX_AGENCIA = re.compile(r"\bcolprensa\b|\befe\b|\beuropa press\b|\bafp\b|\breuters\b|\bassociated press\b|\bxinhua\b|\bsputnik\b")
RX_COMUNICADO = re.compile(r"\bcomunicado\b|\bpronunciamiento\b|\bboletin de prensa\b")


def tejas(tok):
    return {hash(tuple(tok[i:i + K_TEJA])) for i in range(len(tok) - K_TEJA + 1)}


def spearman(x, y):
    from scipy.stats import spearmanr
    r = spearmanr(x, y)
    return float(r.statistic if hasattr(r, "statistic") else r[0])


def main():
    args = argumentos(__doc__)
    t0 = time.time()
    rng = np.random.default_rng(SEMILLA); rnd = random.Random(SEMILLA)
    D = cargar(args)
    out_dir = carpeta_salida(args)
    notas = {n: x for n, x in D["notas"].items() if x["con_cuerpo"]}
    ids = sorted(notas)
    ix = {n: i for i, n in enumerate(ids)}
    tok = {n: norm(" ".join(notas[n]["parrafos"])).split() for n in ids}
    S = {n: tejas(tok[n]) for n in ids}
    agencia = {n: bool(RX_AGENCIA.search(norm(notas[n]["autor"])) or
                       RX_AGENCIA.search(norm(" ".join(notas[n]["parrafos"][:1] + notas[n]["parrafos"][-2:])))) for n in ids}
    comunicado = {n: bool(RX_COMUNICADO.search(" ".join(tok[n]))) for n in ids}
    # coseno TF-IDF de todas las parejas (matriz densa: el universo es pequeno)
    from sklearn.feature_extraction.text import TfidfVectorizer
    X = TfidfVectorizer(min_df=2, sublinear_tf=True, token_pattern=r"[a-z0-9]{2,}").fit_transform([" ".join(tok[n]) for n in ids])
    C = (X @ X.T).toarray()

    def cont(a, b):
        A, B = S[a], S[b]
        if not A or not B:
            return 0.0
        return len(A & B) / min(len(A), len(B))

    medio = {n: notas[n]["medio"] for n in ids}
    hechos = {n: notas[n]["hechos"] for n in ids}
    anio = {n: notas[n]["anio"] for n in ids}
    # parejas del mismo hecho
    por_hecho = collections.defaultdict(list)
    for n in ids:
        for h in hechos[n]:
            por_hecho[h].append(n)
    mismo = set()
    for h, ns in por_hecho.items():
        for a, b in itertools.combinations(sorted(ns), 2):
            mismo.add((a, b))
    A_dist = [(a, b) for a, b in mismo if medio[a] != medio[b]]
    A_igual = [(a, b) for a, b in mismo if medio[a] == medio[b]]
    # referencia: medios distintos, ningun hecho en comun, mismo anio; muestra
    por_anio = collections.defaultdict(list)
    for n in ids:
        por_anio[anio[n]].append(n)
    ref = set()
    intentos = 0
    objetivo = min(30000, sum(len(v) * (len(v) - 1) // 2 for v in por_anio.values()))
    while len(ref) < objetivo and intentos < 10 * objetivo:
        intentos += 1
        y = rnd.choice(list(por_anio)); a, b = rnd.sample(por_anio[y], 2)
        if medio[a] == medio[b] or (hechos[a] & hechos[b]):
            continue
        ref.add((min(a, b), max(a, b)))
    ref = list(ref)

    def medir(pares):
        c = np.array([cont(a, b) for a, b in pares]); s = np.array([C[ix[a], ix[b]] for a, b in pares])
        return c, s

    cA, sA = medir(A_dist); cI, sI = medir(A_igual); cR, sR = medir(ref)

    def dist(c, s):
        if len(c) == 0:
            return {"parejas": 0}
        return {"parejas": int(len(c)), "contencion": {"cero": round(float((c == 0).mean()), 4), "media": round(float(c.mean()), 4),
                "p50": round(float(np.quantile(c, .5)), 4), "p90": round(float(np.quantile(c, .9)), 4), "p99": round(float(np.quantile(c, .99)), 4),
                "p999": round(float(np.quantile(c, .999)), 4), "max": round(float(c.max()), 4),
                "0_2_o_mas": round(float((c >= .2).mean()), 4), "0_35_o_mas": round(float((c >= .35).mean()), 4),
                "0_5_o_mas": round(float((c >= .5).mean()), 4), "0_8_o_mas": round(float((c >= .8).mean()), 4)},
                "coseno_tfidf": {"p50": round(float(np.quantile(s, .5)), 4), "p90": round(float(np.quantile(s, .9)), 4),
                                 "p99": round(float(np.quantile(s, .99)), 4), "p999": round(float(np.quantile(s, .999)), 4)}}

    # histograma de la contencion en el mismo hecho (para justificar el umbral: donde esta el valle)
    bordes = [0, 1e-9, .05, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1.0001]
    hist = np.histogram(cA, bins=bordes)[0].tolist()
    histR = np.histogram(cR, bins=bordes)[0].tolist()
    etiquetas = ["0", "(0, 0,05)", "[0,05, 0,1)", "[0,1, 0,2)", "[0,2, 0,3)", "[0,3, 0,4)", "[0,4, 0,5)", "[0,5, 0,6)", "[0,6, 0,7)",
                 "[0,7, 0,8)", "[0,8, 0,9)", "[0,9, 1]"]
    casi = [(a, b) for (a, b), c in zip(A_dist, cA) if c >= UMBRAL]
    comp = [(a, b) for (a, b), c in zip(A_dist, cA) if c >= UMBRAL_RED]
    cont_par = {p: c for p, c in zip(A_dist, cA)}
    casi_cos = [(a, b) for (a, b), s in zip(A_dist, sA) if s >= float(np.quantile(sR, .999))]
    # concordancia entre las dos medidas
    cos_umbral = float(np.quantile(sR, .999))
    ambos = len(set(casi) & set(casi_cos))
    # ------------------------------------------------------------------ redes medio a medio
    medios = sorted({medio[n] for n in ids})
    mi = {m: i for i, m in enumerate(medios)}
    k = len(medios)
    W_txt = np.zeros((k, k)); W_co = np.zeros((k, k))
    for a, b in A_dist:
        i, j = mi[medio[a]], mi[medio[b]]; W_co[i, j] += 1; W_co[j, i] += 1
    W_suma = np.zeros((k, k))
    for a, b in comp:
        i, j = mi[medio[a]], mi[medio[b]]; W_txt[i, j] += 1; W_txt[j, i] += 1
    for (a, b), c in cont_par.items():
        i, j = mi[medio[a]], mi[medio[b]]; W_suma[i, j] += c; W_suma[j, i] += c
    W_media = np.divide(W_suma, W_co, out=np.zeros_like(W_suma), where=W_co > 0)
    # proyeccion por victima compartida (todas las notas localizadas del universo, con o sin cuerpo)
    vm = collections.defaultdict(set)
    for r in D["pares"]:
        vm[r["id_victima"]].add(r["medio"])
    W_vic = np.zeros((k, k))
    for v, ms in vm.items():
        ms = [m for m in ms if m in mi]
        for a, b in itertools.combinations(sorted(ms), 2):
            W_vic[mi[a], mi[b]] += 1; W_vic[mi[b], mi[a]] += 1
    iu = np.triu_indices(k, 1)

    def qap(W1, W2, veces=5000):
        x, y = W1[iu], W2[iu]
        obs = spearman(x, y)
        cuenta = 0
        for _ in range(veces):
            p = rng.permutation(k)
            if spearman(W1[np.ix_(p, p)][iu], y) >= obs:
                cuenta += 1
        return round(obs, 4), round((cuenta + 1) / (veces + 1), 4)

    rho_vic, p_vic = qap(W_txt, W_vic)
    rho_co, p_co = qap(W_txt, W_co)
    rho_media, p_media = qap(W_media, W_vic)
    # la tasa (texto compartido sobre parejas del mismo hecho) frente a la proyeccion, en parejas de medios con 20 o mas
    sel = [(i, j) for i, j in zip(*iu) if W_co[i, j] >= 20]
    tasa = np.array([W_txt[i, j] / W_co[i, j] for i, j in sel]); pv = np.array([W_vic[i, j] for i, j in sel])
    rho_tasa = round(spearman(tasa, pv), 4) if len(sel) >= 5 else None
    # heterogeneidad entre parejas de medios con el hecho fijo: se permuta la marca de texto compartido entre las parejas de
    # notas de un mismo hecho (cada pareja va a su primer hecho comun) y se compara la ji cuadrado por pareja de medios
    estrato = [sorted(hechos[a] & hechos[b])[0] for a, b in A_dist]
    marca = np.array([c >= UMBRAL_RED for c in cA]); clave = np.array([mi[medio[a]] * k + mi[medio[b]] if mi[medio[a]] < mi[medio[b]] else mi[medio[b]] * k + mi[medio[a]] for a, b in A_dist])
    grupos = collections.defaultdict(list)
    for t, h in enumerate(estrato):
        grupos[h].append(t)
    grupos = [np.array(v) for v in grupos.values() if len(v) > 1]

    def ji(m):
        obs = np.bincount(clave, weights=m.astype(float), minlength=k * k); tot = np.bincount(clave, minlength=k * k)
        esp = tot * m.mean()
        ok = esp > 0
        return float((((obs - esp) ** 2)[ok] / esp[ok]).sum())

    ji_obs = ji(marca); mayores = 0; nulos = []
    for _ in range(2000):
        m2 = marca.copy()
        for g in grupos:
            m2[g] = marca[rng.permutation(g)]
        v = ji(m2); nulos.append(v); mayores += v >= ji_obs
    heterog = {"ji_obs": round(ji_obs, 2), "ji_nulo_mediana": round(float(np.median(nulos)), 2), "p": round((mayores + 1) / 2001, 4),
               "nota": "permutacion de la marca entre parejas de notas del mismo hecho (2 000 veces)"}
    # tasa: parejas casi iguales sobre parejas del mismo hecho, por pareja de medios
    filas_par = []
    for i, j in zip(*iu):
        if W_co[i, j] == 0 and W_vic[i, j] == 0:
            continue
        filas_par.append({"medio_a": medios[i], "medio_b": medios[j], "victimas_compartidas": int(W_vic[i, j]),
                          "parejas_de_notas_mismo_hecho": int(W_co[i, j]) if W_co[i, j] >= MIN_CASILLA else ("<5" if W_co[i, j] else 0),
                          "parejas_con_texto_compartido": int(W_txt[i, j]) if (W_txt[i, j] == 0 or W_txt[i, j] >= MIN_CASILLA) else "<5",
                          "contencion_media": round(float(W_media[i, j]), 4) if W_co[i, j] >= 20 else None,
                          "tasa_texto_compartido": round(W_txt[i, j] / W_co[i, j], 4) if (W_co[i, j] >= 20 and (W_txt[i, j] == 0 or W_txt[i, j] >= MIN_CASILLA)) else None})
    escribir_csv(os.path.join(out_dir, "t2_parejas_de_medios.csv"), filas_par, list(filas_par[0].keys()) if filas_par else ["medio_a"])
    # por medio: parte de sus notas (de hechos con otro medio) que tienen una gemela casi igual en otro medio
    con_otro = collections.defaultdict(set); con_gemela = collections.defaultdict(set)
    for a, b in A_dist:
        con_otro[medio[a]].add(a); con_otro[medio[b]].add(b)
    for a, b in comp:
        con_gemela[medio[a]].add(a); con_gemela[medio[b]].add(b)
    filas_m = []
    for m in medios:
        nm = [n for n in ids if medio[n] == m]
        g = len(con_gemela[m]); o = len(con_otro[m]); ag = sum(agencia[n] for n in nm)
        filas_m.append({"medio": m, "notas_con_cuerpo": len(nm), "notas_con_otro_medio_en_el_hecho": o,
                        "notas_con_texto_compartido": g if (g == 0 or g >= MIN_CASILLA) else "<5",
                        "parte_con_texto_compartido": round(g / o, 4) if (o >= 20 and (g == 0 or g >= MIN_CASILLA)) else None,
                        "grado_en_red_de_texto": int((W_txt[mi[m]] > 0).sum()), "fuerza_en_red_de_texto": int(W_txt[mi[m]].sum()),
                        "grado_en_proyeccion_por_victima": int((W_vic[mi[m]] > 0).sum()),
                        "notas_con_marca_de_agencia": ag if (ag == 0 or ag >= MIN_CASILLA) else "<5"})
    escribir_csv(os.path.join(out_dir, "t2_por_medio.csv"), filas_m, list(filas_m[0].keys()))
    # direccion por fecha de publicacion (dia): quien publica antes en las parejas casi iguales
    antes = collections.Counter(); despues = collections.Counter(); mismo_dia = 0; sin_fecha = 0
    for a, b in comp:
        fa, fb = (notas[a]["fecha"] or "")[:10], (notas[b]["fecha"] or "")[:10]
        if not fa or not fb:
            sin_fecha += 1; continue
        if fa == fb:
            mismo_dia += 1; continue
        x, y = (a, b) if fa < fb else (b, a)
        antes[medio[x]] += 1; despues[medio[y]] += 1
    # marcas de agencia y de comunicado en las parejas casi iguales frente al resto del mismo hecho
    ag_casi = sum(1 for a, b in comp if agencia[a] or agencia[b]); ag_resto = sum(1 for (a, b), c in zip(A_dist, cA) if c < UMBRAL_RED and (agencia[a] or agencia[b]))
    co_casi = sum(1 for a, b in comp if comunicado[a] and comunicado[b]); co_resto = sum(1 for (a, b), c in zip(A_dist, cA) if c < UMBRAL_RED and comunicado[a] and comunicado[b])
    hechos_casi = {h for a, b in comp for h in (hechos[a] & hechos[b])}
    hechos_casi_iguales = {h for a, b in casi for h in (hechos[a] & hechos[b])}
    hechos_dos = {h for a, b in A_dist for h in (hechos[a] & hechos[b])}
    res = {"info": D["info"], "definiciones": {
               "contencion": "tejas de cinco palabras normalizadas del cuerpo: |A y B| / min(|A|, |B|)",
               "casi iguales": "contencion de %s o mas" % UMBRAL,
               "texto compartido": "contencion de %s o mas (la red se arma con este umbral)" % UMBRAL_RED,
               "referencia": "parejas al azar de notas de medios distintos, del mismo anio y sin ningun hecho en comun",
               "coseno": "TF-IDF de palabras del cuerpo (min_df 2, tf sublineal); umbral alterno: percentil 99,9 de la referencia",
               "proyeccion por victima": "numero de victimas con nota localizada en los dos medios (todas las notas, con o sin cuerpo)",
               "QAP": "Spearman entre los pesos de las parejas de medios; p por 5 000 permutaciones de los rotulos de los medios"},
           "notas_con_cuerpo": len(ids), "medios": medios,
           "mismo_hecho_distinto_medio": dist(cA, sA), "mismo_hecho_mismo_medio": dist(cI, sI), "referencia_hechos_distintos": dist(cR, sR),
           "histograma_contencion": {"tramos": etiquetas, "mismo_hecho_distinto_medio": [casilla(h) if h else 0 for h in hist],
                                     "referencia": [casilla(h) if h else 0 for h in histR]},
           "umbral_casi_iguales": UMBRAL, "parejas_casi_iguales": len(casi), "umbral_red": UMBRAL_RED,
           "parejas_con_texto_compartido": len(comp), "hechos_con_alguna_pareja_casi_igual": len(hechos_casi_iguales),
           "hechos_con_dos_medios_o_mas_con_cuerpo": len(hechos_dos), "hechos_con_texto_compartido": len(hechos_casi),
           "umbral_coseno_p999_referencia": round(cos_umbral, 4), "parejas_sobre_umbral_coseno": len(casi_cos),
           "parejas_casi_iguales_tambien_sobre_umbral_coseno": ambos,
           "red_texto": {"medios_con_alguna_arista": int((W_txt.sum(axis=1) > 0).sum()), "aristas": int((W_txt[iu] > 0).sum()),
                         "aristas_posibles": int(len(iu[0]))},
           "proyeccion_por_victima": {"aristas": int((W_vic[iu] > 0).sum()), "aristas_posibles": int(len(iu[0]))},
           "spearman_texto_vs_victima": {"rho": rho_vic, "p_qap": p_vic},
           "spearman_texto_vs_parejas_mismo_hecho": {"rho": rho_co, "p_qap": p_co},
           "spearman_contencion_media_vs_victima": {"rho": rho_media, "p_qap": p_media},
           "spearman_tasa_vs_victima (parejas de medios con 20 parejas de notas o mas)": {"rho": rho_tasa, "parejas_de_medios": len(sel)},
           "tasa_global_texto_compartido": round(len(comp) / len(A_dist), 4) if A_dist else None,
           "heterogeneidad_por_pareja_de_medios_con_el_hecho_fijo": heterog,
           "direccion_por_dia": {"mismo_dia": mismo_dia, "sin_fecha": sin_fecha,
                                 "antes": {m: casilla(v) for m, v in antes.items()}, "despues": {m: casilla(v) for m, v in despues.items()}},
           "marca_de_agencia (texto compartido frente al resto)": {"compartido_con_marca": ag_casi, "parte_compartido": round(ag_casi / len(comp), 4) if comp else None,
                                "resto_con_marca": ag_resto, "parte_resto": round(ag_resto / max(1, len(A_dist) - len(comp)), 4)},
           "comunicado_en_las_dos (texto compartido frente al resto)": {"compartido": co_casi, "parte_compartido": round(co_casi / len(comp), 4) if comp else None,
                                     "resto": co_resto, "parte_resto": round(co_resto / max(1, len(A_dist) - len(comp)), 4)},
           "segundos": round(time.time() - t0, 1)}
    escribir_json(os.path.join(out_dir, "t2_compartido.json"), res)
    print("t2 listo:", out_dir, res["segundos"], "s;", len(A_dist), "parejas mismo hecho;", len(casi), "casi iguales;", len(comp), "con texto compartido")


if __name__ == "__main__":
    main()
