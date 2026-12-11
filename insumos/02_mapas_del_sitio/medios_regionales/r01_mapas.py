# r01_mapas.py <medio> [--limite AAAA-MM-DD]: mapa del sitio de un medio regional desde lo mas reciente hacia atras.
# Lee el indice de mapas (robots.txt verificado por la libreria), toma solo las hojas de entradas (post) y las recorre de la mas
# reciente a la mas antigua. Para cuando dos hojas seguidas tienen el 95 % o mas de sus fechas antes del limite (por defecto el
# inicio del periodo de 2022, 29-dic-2021): la primera ya no aporta notas del periodo y la segunda es margen. La regla vale para
# los tres ordenes vistos en el sondeo (por fecha de modificacion, por fecha de publicacion o por identificador), porque una nota
# nunca se modifica antes de publicarse.
# Salidas en 02_datos/crudos/mapas_regionales/<medio>/:
#   completo.csv  todas las filas de las hojas bajadas (url, fecha, titulo, fuente_fecha, publicacion, lastmod, pieza, orden)
#   <anio>.csv    filas con fecha dentro del periodo del anio (comun_reg.PERIODOS), mismo formato que crudos/mapas/<anio>/<medio>.csv
#                 del frente nacional mas la columna orden (posicion de la fila en el recorrido del mapa)
#   hojas_log.csv pieza, url, http, n, fecha_min, fecha_max, frac_antes_limite, desde_cache
# Tarea de la libreria: reg_mapas_<medio> (tope en comun_reg.MEDIOS).
import sys, csv, json, pathlib, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from comun_reg import MEDIOS, MAPAS, PERIODOS, LIMITE_ANTIGUO, RX_HOJA, raspador, texto, parse_urlset
from prensa_web import TopeAlcanzado, mapa_urls

CAMPOS = ["url", "fecha", "titulo", "fuente_fecha", "publicacion", "lastmod", "pieza", "orden"]


def hojas(r, cfg):
    res = r.bajar(cfg["indice"])
    tipo, filas = mapa_urls(texto(res)) if res["http"] == 200 else ("", [])
    if tipo != "indice" and cfg["cms"] == "wpcore":
        res = r.bajar(cfg["indice"].replace("/sitemap.xml", "/wp-sitemap.xml"))
        tipo, filas = mapa_urls(texto(res)) if res["http"] == 200 else ("", [])
    rx = RX_HOJA[cfg["cms"]]
    out = []
    for loc, lastmod, _ in filas:
        m = rx.search(loc)
        if m:
            out.append((int(m.group(1) or 1), loc, lastmod))
    out.sort(reverse=cfg["orden"] == "asc")   # primero la hoja mas reciente
    return res["http"], out


def main(medio, limite):
    cfg = MEDIOS[medio]
    r = raspador(f"reg_mapas_{medio}", cfg["tope_mapas"], cfg["host"])
    print(medio, "pausa", r.pausa, flush=True)
    http_idx, lista = hojas(r, cfg)
    print(medio, "indice", http_idx, "hojas de entradas", len(lista), flush=True)
    filas, log, pasadas, orden = [], [], 0, 0
    try:
        for num, loc, lm_idx in lista:
            res = r.bajar(loc)
            f = parse_urlset(texto(res)) if res["http"] == 200 else []
            for x in f:
                x["pieza"] = f"hoja {num}"
                if cfg.get("slug_en_titulo") and not x["titulo"]:
                    # Minuto30: la URL termina en un identificador numerico (/<slug>/<id>/) y el instrumento solo lee el ultimo
                    # segmento; el mapa no trae titular, asi que el slug descriptivo va en la columna titulo (marcado en pieza).
                    seg = [s for s in x["url"].split("?")[0].rstrip("/").split("/") if s]
                    if len(seg) >= 2 and seg[-1].isdigit():
                        x["titulo"] = seg[-2].replace("-", " ")
                        x["pieza"] += " (titulo = slug)"
                x["orden"] = orden; orden += 1
            fechas = sorted(x["fecha"] for x in f if x["fecha"])
            antes = sum(1 for x in fechas if x < str(limite))
            frac = antes / len(fechas) if fechas else 0.0
            log.append({"pieza": f"hoja {num}", "url": loc, "http": res["http"], "n": len(f), "fecha_min": fechas[0] if fechas else "",
                        "fecha_max": fechas[-1] if fechas else "", "frac_antes_limite": round(frac, 3), "desde_cache": int(res["desde_cache"]),
                        "lastmod_indice": lm_idx})
            print(medio, num, res["http"], len(f), log[-1]["fecha_min"], log[-1]["fecha_max"], round(frac, 3), flush=True)
            filas += f
            if fechas and frac >= 0.95:
                pasadas += 1
                if pasadas >= 2:
                    break
            else:
                pasadas = 0
    except TopeAlcanzado as e:
        print(medio, "TOPE", e, flush=True)
    out = MAPAS / medio
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "completo.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=CAMPOS); w.writeheader(); w.writerows(filas)
    with open(out / "hojas_log.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(log[0].keys()) if log else ["pieza"]); w.writeheader(); w.writerows(log)
    vistos = set()
    unicas = []
    for x in filas:                       # una fila por URL (la primera vista: la de la hoja mas reciente)
        if x["url"] in vistos:
            continue
        vistos.add(x["url"]); unicas.append(x)
    resumen = {"medio": medio, "hojas_bajadas": len(log), "hojas_en_indice": len(lista), "filas": len(filas), "url_unicas": len(unicas),
               "peticiones_red_tarea": r.n, "pausa_s": r.pausa}
    for anio, (ini, fin) in PERIODOS.items():
        sel = [x for x in unicas if x["fecha"] and str(ini) <= x["fecha"] <= str(fin)]
        with open(out / f"{anio}.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=CAMPOS); w.writeheader(); w.writerows(sel)
        resumen[f"filas_{anio}"] = len(sel)
    (out / "resumen.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(resumen, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    lim = LIMITE_ANTIGUO
    if "--limite" in sys.argv:
        lim = dt.date.fromisoformat(sys.argv[sys.argv.index("--limite") + 1])
    main(sys.argv[1], lim)
