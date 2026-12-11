# w05_resumen.py: cifras del frente Wayback. Sin red.
# 1. Fracción de URL de nota de la Wayback que el mapa no trae, por medio (de fraccion_fuera_mapa.csv) y cobertura de la Wayback
#    sobre las notas del mapa (cobertura_wayback_del_mapa.csv).
# 2. Notas de víctimas en la Wayback: n11 = notas de víctimas del mapa (pares víctima y URL con coincidencia N o P cierta del
#    instrumento v10) en las celdas de la muestra que la Wayback capturó; n01 = notas de víctimas que solo están en la Wayback
#    (pares confirmados por el cuerpo en w04_confirmar.py). m = n11 + n01. Fracción fuera del mapa = n01 / m (Lincoln y Petersen sin
#    dependencia, que con dependencia positiva es cota inferior), intervalo de Clopper y Pearson y, si n01 = 0, cota superior
#    1 - 0,05^(1/m). Versión ponderada por el diseño (peso de la celda) con tamaño efectivo de Kish.
# 3. Celdas: proporción de celdas sin nota del mapa que tienen una nota de la víctima solo en la Wayback (ponderada por el diseño).
# Todo se calcula con el diseño de 200 ventanas por medio (bloque 1, pesos exactos) y con el de 275 (bloques 1 y 2, pesos aproximados).
# Escribe intermedios\wayback\resumen_wayback.json y tablas resumen_*.csv. Uso: python -I w05_resumen.py
import sys, gzip, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from comun_wb import *
from scipy.stats import beta


def cp(k, n, a=0.05):
    if n == 0: return (np.nan, np.nan)
    lo = 0.0 if k == 0 else beta.ppf(a / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a / 2, k + 1, n - k)
    return (round(float(lo), 4), round(float(hi), 4))


def cota_cero(m):
    return round(1 - 0.05 ** (1 / m), 4) if m > 0 else np.nan


def kish(w):
    w = np.asarray(w, float)
    return float(w.sum() ** 2 / (w ** 2).sum()) if len(w) else 0.0


def textos_en_cache():
    """url -> función que devuelve el texto de la nota desde las cachés locales (cachés de lectura de la v9 y caché de la librería)."""
    import ast, hashlib, gzip as gz
    from prensa_web import extraer
    v9 = {}
    for d in (PROP / "pruebas_v9" / "A" / "cache_notas", PROP / "pruebas_v9" / "A" / "ext2024" / "cache_notas"):
        for f in d.glob("*.json"):
            try:
                j = json.loads(f.read_text(encoding="utf-8"))
            except Exception:
                continue
            if isinstance(j, dict) and j.get("url"): v9[canon(j["url"])] = j

    def texto(url):
        j = v9.get(canon(url))
        if j:
            p = j.get("parrafos", "")
            try:
                p = " ".join(ast.literal_eval(p)) if isinstance(p, str) and p.startswith("[") else (" ".join(p) if isinstance(p, list) else str(p))
            except Exception:
                p = str(p)
            return (j.get("titulo") or "") + " . " + p
        for u in {url, url.rstrip("/") + "/", url.rstrip("/")}:
            h = hashlib.sha1(u.encode("utf-8")).hexdigest()
            f = DATOS / "cache_web" / h[:2] / f"{h}.json.gz"
            if f.exists():
                try:
                    with gz.open(f, "rt", encoding="utf-8") as fh:
                        d = json.load(fh)
                    m = extraer(d.get("html", ""), u)
                    return (m.get("titulo") or "") + " . " + (m.get("texto") or "")
                except Exception:
                    pass
        return ""
    return texto



DISENOS = {"200": ("bloque 1 (200 ventanas por medio, probabilidades exactas)", "peso"),
           "275": ("bloques 1 y 2 (275 ventanas por medio, probabilidades aproximadas)", "peso_275")}


def main():
    import instrumento as I
    import datos as D
    MU = pd.read_csv(SAL / "muestra_ventanas.csv", dtype={"id_caso": str})
    if "bloque" not in MU: MU["bloque"] = 1; MU["peso_275"] = MU.peso
    texto_de = textos_en_cache()
    nombres = pd.concat([D.casos_v10(a)[["id_caso", "nombre", "municipio", "fecha"]] for a in ANIOS]).drop_duplicates("id_caso").set_index("id_caso")
    plan = pd.read_csv(SAL / "plan_consultas.csv", dtype=str, keep_default_na=False)
    reg = pd.read_csv(SAL / "consultas_cdx.csv", dtype=str, keep_default_na=False).sort_values("hora").drop_duplicates("id_consulta", keep="last")
    ok = set(reg[reg.completa == "1"].id_consulta)
    # medios medidos = todas sus consultas completas; parciales = algún año con todas sus consultas completas
    medidos = [m for m in MEDIOS if len(plan[plan.medio == m]) and set(plan[plan.medio == m].id_consulta) <= ok]
    parciales = [m for m in MEDIOS if m not in medidos and len(set(plan[plan.medio == m].id_consulta) & ok)]
    print("medios medidos:", medidos, "parciales:", parciales)
    R = pd.read_csv(SAL / "resultados.csv", dtype={"id_caso": str}) if (SAL / "resultados.csv").exists() else pd.DataFrame(
        columns=["id_caso", "medio", "url_canonica", "decision_automatica", "tipo", "regla", "cierta"])
    C = pd.read_csv(SAL / "candidatas_wayback.csv", dtype={"id_caso": str}) if (SAL / "candidatas_wayback.csv").exists() else pd.DataFrame()
    # notas de víctimas del mapa (pares con coincidencia N o P cierta del instrumento v10) en las celdas de la muestra
    ev = []
    for a in ANIOS:
        e = pd.read_csv(INS / f"evidencia_{a}.csv", dtype=str, keep_default_na=False)
        e = e[(e.tipo == "instrumento") & (e.cierta == "1") & e.regla.isin(["N", "P"])]
        ev.append(e[["id_caso", "medio", "url", "regla"]].assign(anio=a))
    ev = pd.concat(ev)
    ev["url_canonica"] = ev.url.map(canon)
    ev = ev.merge(MU[["id_caso", "medio"]], on=["id_caso", "medio"]).drop_duplicates(["id_caso", "medio", "url_canonica"])
    # control del lado del mapa (una vez): comparable (prefijo consultado), capturada por la Wayback y nombre en el cuerpo en caché
    ctl = []
    for medio in medidos + parciales:
        w = pd.read_csv(SAL / f"urls_wayback_{medio}.csv.gz", dtype=str, keep_default_na=False)
        wset = set(w.url_canonica) | set(w.variante_url_mapa[w.variante_url_mapa != ""])   # la nota del mapa capturada con otro slug
        pref = [p.rstrip("/") for p in plan[(plan.medio == medio) & plan.id_consulta.isin(ok)].prefijo]
        e = ev[ev.medio == medio].copy()
        e["comparable"] = e.url_canonica.map(lambda u: any(u.startswith(p) for p in pref)).astype(int)
        e["en_wayback"] = e.url_canonica.isin(wset).astype(int)
        cb = []
        for x in e.itertuples():
            tx = texto_de(x.url) if x.comparable else ""
            if not tx.strip(): cb.append("sin_cuerpo"); continue
            v = nombres.loc[x.id_caso]
            cb.append(I.confirmar_por_cuerpo(tx, v.nombre, v.municipio)["resultado"])
        e["cuerpo_mapa"] = cb
        ctl.append(e)
    E = pd.concat(ctl) if ctl else pd.DataFrame(columns=list(ev.columns) + ["comparable", "en_wayback", "cuerpo_mapa"])
    E[["id_caso", "medio", "anio", "regla", "url_canonica", "comparable", "en_wayback", "cuerpo_mapa"]].to_csv(SAL / "notas_victimas_mapa_en_wayback.csv", index=False)
    salida = {"medios_medidos": medidos, "medios_parciales": parciales}
    todasP, todasC = [], []
    for dis, (desc, wcol) in DISENOS.items():
        mu = MU if dis == "275" else MU[MU.bloque == 1]
        mu = mu.assign(peso=mu[wcol])
        filas_p, filas_c = [], []
        for medio in medidos + parciales:
            mvs = mu[mu.medio == medio]
            e = E[(E.medio == medio) & E.id_caso.isin(mvs.id_caso)]
            if medio in parciales:   # solo las ventanas cuyo año tiene todas sus consultas completas
                anios_ok = [a for a in ANIOS if set(plan[(plan.medio == medio) & (plan.anio_tarea == str(a))].id_consulta) <= ok]
                mvs = mvs[mvs.anio.isin(anios_ok)]; e = e[e.anio.isin(anios_ok)]
            e = e.merge(mvs[["id_caso", "peso"]], on="id_caso")
            r = R[(R.medio == medio) & (R.decision_automatica == "confirmada")]
            r = r[r.id_caso.isin(mvs.id_caso)].drop_duplicates(["id_caso", "url_canonica"]).merge(mvs[["id_caso", "peso", "nota"]], on="id_caso")
            rd = R[(R.medio == medio) & (R.decision_automatica == "dudosa")]
            rd = rd[rd.id_caso.isin(mvs.id_caso)].drop_duplicates(["id_caso", "url_canonica"])
            ci = C[(C.medio == medio) & (C.en_muestra == 1) & (C.tipo == "instrumento") & (C.cierta == 1) & C.regla.isin(["N", "P"])] if len(C) else pd.DataFrame(columns=["id_caso", "url_canonica"])
            ci = ci[ci.id_caso.isin(mvs.id_caso)].drop_duplicates(["id_caso", "url_canonica"])
            ec = e[e.comparable == 1]
            n_mapa = len(ec); n11 = int(ec.en_wayback.sum()); n01 = len(r); m = n11 + n01
            n11_nombre = int(((ec.en_wayback == 1) & (ec.cuerpo_mapa == "nombre")).sum())
            n_cuerpo = int((ec.cuerpo_mapa != "sin_cuerpo").sum()); n_nombre = int((ec.cuerpo_mapa == "nombre").sum())
            wpos = np.concatenate([ec[ec.en_wayback == 1].peso.values, r.peso.values])
            wm = float(wpos.sum()); w01 = float(r.peso.sum())
            filas_p.append({"diseno": dis, "medio": medio, "ventanas": len(mvs), "notas_mapa_comparables": n_mapa,
                            "notas_mapa_no_comparables": int((e.comparable == 0).sum()), "n11_mapa_y_wayback": n11,
                            "cobertura_wayback_notas_victimas": round(n11 / n_mapa, 4) if n_mapa else np.nan,
                            "n01_solo_wayback_confirmadas": n01, "dudosas_lectura_humana": len(rd), "n01_variante_instrumento_NP": len(ci), "m": m,
                            "frac_fuera_mapa": round(n01 / m, 4) if m else np.nan, "ic95_bajo": cp(n01, m)[0], "ic95_alto": cp(n01, m)[1],
                            "cota95_si_cero": cota_cero(m) if n01 == 0 else np.nan,
                            "frac_ponderada": round(w01 / wm, 4) if wm else np.nan, "m_efectivo_kish": round(kish(wpos), 1),
                            "mapa_con_cuerpo_en_cache": n_cuerpo, "mapa_cuerpo_con_nombre": n_nombre, "n11_con_nombre_en_cuerpo": n11_nombre,
                            "m_estricto": n11_nombre + n01, "cota95_si_cero_estricto": cota_cero(n11_nombre + n01) if n01 == 0 else np.nan})
            for nota in (0, 1):
                s = mvs[mvs.nota == nota]
                hit = s.id_caso.isin(set(r.id_caso)).astype(int)
                k = int(hit.sum())
                filas_c.append({"diseno": dis, "medio": medio, "nota_mapa": nota, "celdas": len(s), "con_nota_solo_wayback": k,
                                "prop": round(float(hit.mean()), 4) if len(s) else np.nan, "ic95_bajo": cp(k, len(s))[0],
                                "ic95_alto": cp(k, len(s))[1], "cota95_si_cero": cota_cero(len(s)) if k == 0 else np.nan,
                                "prop_ponderada": round(float((s.peso * hit).sum() / s.peso.sum()), 4) if len(s) else np.nan,
                                "n_efectivo_kish": round(kish(s.peso.values), 1)})
        P = pd.DataFrame(filas_p); Cc = pd.DataFrame(filas_c)
        if len(P):
            tot = {"diseno": dis, "medio": "total"}
            for c in ("ventanas", "notas_mapa_comparables", "notas_mapa_no_comparables", "n11_mapa_y_wayback", "n01_solo_wayback_confirmadas",
                      "dudosas_lectura_humana", "n01_variante_instrumento_NP", "m", "mapa_con_cuerpo_en_cache", "mapa_cuerpo_con_nombre",
                      "n11_con_nombre_en_cuerpo", "m_estricto"):
                tot[c] = int(P[c].sum())
            k, m = tot["n01_solo_wayback_confirmadas"], tot["m"]
            tot["cobertura_wayback_notas_victimas"] = round(tot["n11_mapa_y_wayback"] / tot["notas_mapa_comparables"], 4) if tot["notas_mapa_comparables"] else np.nan
            tot["frac_fuera_mapa"] = round(k / m, 4) if m else np.nan
            tot["ic95_bajo"], tot["ic95_alto"] = cp(k, m)
            tot["cota95_si_cero"] = cota_cero(m) if k == 0 else np.nan
            tot["cota95_si_cero_estricto"] = cota_cero(tot["m_estricto"]) if k == 0 else np.nan
            P = pd.concat([P, pd.DataFrame([tot])])
        if len(Cc):
            for nota in (0, 1):
                s = Cc[Cc.nota_mapa == nota]
                k, n = int(s.con_nota_solo_wayback.sum()), int(s.celdas.sum())
                Cc = pd.concat([Cc, pd.DataFrame([{"diseno": dis, "medio": "total", "nota_mapa": nota, "celdas": n, "con_nota_solo_wayback": k,
                                                   "prop": round(k / n, 4) if n else np.nan, "ic95_bajo": cp(k, n)[0], "ic95_alto": cp(k, n)[1],
                                                   "cota95_si_cero": cota_cero(n) if k == 0 else np.nan}])])
        todasP.append(P); todasC.append(Cc)
        salida[dis] = {"descripcion": desc, "notas": P.to_dict("records"), "celdas": Cc.to_dict("records")}
    P = pd.concat(todasP); Cc = pd.concat(todasC)
    P.to_csv(SAL / "resumen_notas_victimas.csv", index=False)
    Cc.to_csv(SAL / "resumen_celdas.csv", index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
    print(pd.read_csv(SAL / "fraccion_fuera_mapa.csv").drop(columns=["consultas_faltantes"]).to_string())
    print(pd.read_csv(SAL / "cobertura_wayback_del_mapa.csv").to_string()); print(P.to_string()); print(Cc.to_string())
    json.dump(salida, open(SAL / "resumen_wayback.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)


if __name__ == "__main__":
    main()
