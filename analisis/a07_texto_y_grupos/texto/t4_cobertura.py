# t4_cobertura.py: analisis 4 del tarea E8, que distingue a las victimas muy cubiertas (sin modelo de lenguaje).
# Unidades: victima del marco (para la comparacion por grupos de cobertura), hecho (notas y medios por hecho), y celda
# victima por medio con nota (por medio y por anio). Medidas: medios con nota (grado en la bipartita), notas, notas por medio,
# dias entre la primera y la ultima nota (dias desde el hecho de cada par localizado; la ventana es de -3 a +21), dias
# distintos con nota, palabras del cuerpo, parte de notas de una sola victima. Las notas por celda son cota inferior mientras
# el instrumento haya dejado de leer candidatas al hallar el primer 1 de una celda.
# Salidas: solo agregados con casillas de cinco o mas. Uso: python -I t4_cobertura.py --base <carpeta> [--universo ...]
import collections, os, random, statistics, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from t_comun import argumentos, carpeta_salida, cargar, casilla, escribir_json, escribir_csv, MIN_CASILLA, SEMILLA


def med(v, d=1):
    v = [x for x in v if x is not None]
    return round(float(statistics.median(v)), d) if len(v) >= MIN_CASILLA else None


def media(v, d=2):
    v = [x for x in v if x is not None]
    return round(float(sum(v) / len(v)), d) if len(v) >= MIN_CASILLA else None


def prop(v):
    v = [x for x in v if x is not None]
    s = sum(1 for x in v if x)
    if len(v) < MIN_CASILLA or (0 < s < MIN_CASILLA):
        return None
    return round(s / len(v), 4)


def dias(r):
    try:
        return int(float(r["dias_desde_hecho"]))
    except (ValueError, TypeError, KeyError):
        return None


def tramo_grado(g):
    return "0" if g == 0 else "1" if g == 1 else "2 o 3" if g <= 3 else "4 o 5" if g <= 5 else "6 o mas"


def main():
    args = argumentos(__doc__)
    t0 = time.time()
    D = cargar(args)
    out_dir = carpeta_salida(args)
    V, notas, pares = D["V"], D["notas"], D["pares"]
    pv = collections.defaultdict(list)
    for r in pares:
        pv[r["id_victima"]].append(r)
    filas = []
    for vid in D["vict_marco"]:
        v = V[vid]; ps = pv.get(vid, [])
        ns = sorted({r["id_nota"] for r in ps})
        ms = {r["medio"] for r in ps}
        ds = [dias(r) for r in ps if dias(r) is not None]
        pal = [notas[n]["palabras"] for n in ns if notas[n]["con_cuerpo"]]
        filas.append({"grado": len(ms), "notas": len(ns), "notas_por_medio": (len(ns) / len(ms)) if ms else None,
                      "seguimiento": (max(ds) - min(ds)) if ds else None, "dias_distintos": len(set(ds)) if ds else None,
                      "primera": min(ds) if ds else None, "despues_dia_3": (max(ds) > 3) if ds else None,
                      "despues_dia_7": (max(ds) > 7) if ds else None, "palabras_mediana": statistics.median(pal) if pal else None,
                      "parte_notas_una_victima": (sum(1 for n in ns if len(notas[n]["victimas"]) == 1 and len(notas[n]["hechos"]) == 1) / len(ns)) if ns else None,
                      "firmante": v["rol"].startswith("F"), "hecho_varias": int(float(v["victimas_hecho"] or 1)) >= 2,
                      "figura_publica": str(v.get("figura_publica", "")).strip().lower() in ("1", "true", "si", "sí"),
                      "ventana_electoral": str(v.get("ventana_electoral", "")).strip().lower() in ("1", "true", "si", "sí"),
                      "anio": v["anio"], "hecho": v["id_hecho"]})
    dist_grado = collections.Counter(tramo_grado(f["grado"]) for f in filas)
    con = [f for f in filas if f["grado"] > 0]
    # muy cubiertas: el decil superior del grado entre las victimas con nota (se fija el corte entero que deja 10 % o menos)
    gs = sorted(f["grado"] for f in con)
    corte = next((c for c in range(1, max(gs) + 2) if sum(1 for g in gs if g >= c) / len(gs) <= 0.10), max(gs))
    if args.corte:      # umbral fijo pedido por parametro (E17B: seis medios o mas); sin parametro, el decil de arriba
        corte = args.corte
    def grupo(f):
        if f["grado"] == 0: return "sin nota"
        if f["grado"] >= corte: return "muy cubiertas"
        if f["grado"] == 1: return "un medio"
        return "intermedias"
    tab = []
    for gname in ("sin nota", "un medio", "intermedias", "muy cubiertas"):
        sub = [f for f in filas if grupo(f) == gname]
        tab.append({"grupo": gname, "victimas": len(sub) if len(sub) >= MIN_CASILLA else "<5",
                    "medios_mediana": med([f["grado"] for f in sub]), "notas_mediana": med([f["notas"] for f in sub]),
                    "notas_media": media([f["notas"] for f in sub]), "notas_por_medio_media": media([f["notas_por_medio"] for f in sub]),
                    "seguimiento_dias_mediana": med([f["seguimiento"] for f in sub]), "dias_distintos_mediana": med([f["dias_distintos"] for f in sub]),
                    "con_nota_despues_del_dia_3": prop([f["despues_dia_3"] for f in sub]), "con_nota_despues_del_dia_7": prop([f["despues_dia_7"] for f in sub]),
                    "primera_nota_dia_mediana": med([f["primera"] for f in sub]), "palabras_mediana": med([f["palabras_mediana"] for f in sub], 0),
                    "parte_notas_de_una_sola_victima_media": media([f["parte_notas_una_victima"] for f in sub], 3),
                    "firmantes": prop([f["firmante"] for f in sub]), "hecho_con_varias_victimas": prop([f["hecho_varias"] for f in sub]),
                    "figura_publica": prop([f["figura_publica"] for f in sub]), "ventana_electoral": prop([f["ventana_electoral"] for f in sub])})
    escribir_csv(os.path.join(out_dir, "t4_grupos_de_cobertura.csv"), tab, list(tab[0].keys()))
    # asociacion del grado con cada rasgo entre las victimas con nota (Spearman, intervalo por remuestreo de hechos)
    from scipy.stats import spearmanr
    rnd = random.Random(SEMILLA)
    por_h = collections.defaultdict(list)
    for f in con:
        por_h[f["hecho"]].append(f)
    hs = list(por_h)
    rasgos = ["notas_por_medio", "seguimiento", "dias_distintos", "palabras_mediana", "parte_notas_una_victima", "primera"]
    asoc = {}
    for x in rasgos:
        sub = [f for f in con if f[x] is not None]
        rho = spearmanr([f["grado"] for f in sub], [f[x] for f in sub]).statistic
        bs = []
        for _ in range(1000):
            s = [f for h in (rnd.choice(hs) for _ in hs) for f in por_h[h] if f[x] is not None]
            if len(s) > 10:
                bs.append(spearmanr([f["grado"] for f in s], [f[x] for f in s]).statistic)
        bs.sort()
        asoc[x] = {"victimas": len(sub), "rho": round(float(rho), 4), "ic95": [round(float(bs[int(.025 * len(bs))]), 4), round(float(bs[int(.975 * len(bs)) - 1]), 4)]}
    # hechos: notas y medios por hecho segun el numero de victimas del hecho en la lista
    ph = collections.defaultdict(lambda: {"notas": set(), "medios": set(), "victimas": 0})
    for vid in D["vict_marco"]:
        ph[V[vid]["id_hecho"]]["victimas"] += 1
    for r in pares:
        ph[r["id_hecho"]]["notas"].add(r["id_nota"]); ph[r["id_hecho"]]["medios"].add(r["medio"])
    hechos_tab = []
    for k, cond in (("1 victima", lambda x: x == 1), ("2 victimas", lambda x: x == 2), ("3 o mas", lambda x: x >= 3)):
        sub = [h for h in ph.values() if cond(h["victimas"])]
        hechos_tab.append({"victimas_del_hecho_en_la_lista": k, "hechos": len(sub) if len(sub) >= MIN_CASILLA else "<5",
                           "con_alguna_nota": prop([len(h["notas"]) > 0 for h in sub]),
                           "notas_mediana": med([len(h["notas"]) for h in sub]), "notas_media": media([len(h["notas"]) for h in sub]),
                           "medios_mediana": med([len(h["medios"]) for h in sub]), "medios_media": media([len(h["medios"]) for h in sub])})
    escribir_csv(os.path.join(out_dir, "t4_hechos.csv"), hechos_tab, list(hechos_tab[0].keys()))
    # celdas con nota: por medio y por anio
    pc = collections.defaultdict(list)
    for r in pares:
        pc[(r["id_victima"], r["medio"])].append(r)
    def celda(ps):
        ns = {r["id_nota"] for r in ps}; ds = [dias(r) for r in ps if dias(r) is not None]
        pal = [notas[n]["palabras"] for n in ns if notas[n]["con_cuerpo"]]
        return {"notas": len(ns), "dos_o_mas": len(ns) >= 2, "dias_distintos_2": len(set(ds)) >= 2 if ds else None,
                "seguimiento": (max(ds) - min(ds)) if len(set(ds)) >= 2 else None, "primera": min(ds) if ds else None,
                "palabras": statistics.median(pal) if pal else None, "medio": ps[0]["medio"], "anio": ps[0]["anio"]}
    cs = [celda(ps) for ps in pc.values()]
    def fila_c(nombre, sub):
        return {"grupo": nombre, "celdas_con_nota": len(sub), "notas_por_celda_media": media([c["notas"] for c in sub]),
                "celdas_con_dos_notas_o_mas": prop([c["dos_o_mas"] for c in sub]), "celdas_con_notas_en_dos_dias_o_mas": prop([c["dias_distintos_2"] for c in sub]),
                "seguimiento_dias_mediana_si_hay_dos_dias": med([c["seguimiento"] for c in sub]),
                "primera_nota_dia_mediana": med([c["primera"] for c in sub]), "palabras_mediana": med([c["palabras"] for c in sub], 0)}
    tabm = [fila_c(m, [c for c in cs if c["medio"] == m]) for m in sorted({c["medio"] for c in cs}) if sum(1 for c in cs if c["medio"] == m) >= 20]
    taba = [fila_c(a, [c for c in cs if c["anio"] == a]) for a in sorted({c["anio"] for c in cs})]
    tabma = [fila_c(m + " " + a, [c for c in cs if c["medio"] == m and c["anio"] == a]) for m in sorted({c["medio"] for c in cs})
             for a in sorted({c["anio"] for c in cs}) if sum(1 for c in cs if c["medio"] == m and c["anio"] == a) >= 20]
    escribir_csv(os.path.join(out_dir, "t4_celdas_por_medio.csv"), tabm, list(tabm[0].keys()))
    escribir_csv(os.path.join(out_dir, "t4_celdas_por_anio.csv"), taba, list(taba[0].keys()))
    escribir_csv(os.path.join(out_dir, "t4_celdas_por_medio_y_anio.csv"), tabma, list(tabma[0].keys()))
    res = {"info": D["info"], "definiciones": {
               "grado": "medios del universo con al menos una nota localizada de la victima",
               "muy cubiertas": ("victimas con nota cuyo grado es igual o mayor que el corte entero que deja el 10 % o menos de ellas"
                                 if not args.corte else "victimas con %d medios con nota o mas (corte fijo)" % args.corte),
               "seguimiento": "dias entre la primera y la ultima nota localizada (dias desde el hecho; ventana de -3 a +21)",
               "aviso": "notas por celda y seguimiento son cota inferior donde el instrumento dejo de leer al hallar el primer 1"},
           "distribucion_del_grado": {k: casilla(dist_grado[k]) if dist_grado[k] else 0 for k in ("0", "1", "2 o 3", "4 o 5", "6 o mas")},
           "corte_muy_cubiertas_medios": corte, "victimas_con_nota": len(con),
           "grupos": tab, "asociacion_con_el_grado": asoc, "hechos": hechos_tab,
           "celdas_todas": fila_c("todas", cs), "celdas_por_anio": taba, "celdas_por_medio": tabm,
           "segundos": round(time.time() - t0, 1)}
    escribir_json(os.path.join(out_dir, "t4_cobertura.json"), res)
    print("t4 listo:", out_dir, res["segundos"], "s; corte", corte)


if __name__ == "__main__":
    main()
