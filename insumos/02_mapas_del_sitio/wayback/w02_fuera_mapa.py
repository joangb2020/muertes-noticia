# w02_fuera_mapa.py: compara los listados del CDX (w01_cdx.py) con los mapas del sitio del medio (unión de 2022 a 2026). Sin red.
# Para cada medio con consultas completas:
#   - URL de nota de la Wayback (patrón NOTA de comun_wb, URL canónica en minúsculas, una fila por URL con su primera captura);
#   - fecha de la nota: la de la ruta (/AAAA/MM/DD/) si la URL la trae; si no, la del mapa si la URL está en él; si no, la primera
#     captura listada, que es una cota superior de la publicación (medios sin fecha en la URL: El Espectador, Blu, La Silla);
#   - ventanas de la muestra que contienen cada URL ([t-3, t+21] con un día de margen a cada lado si la fecha es de la ruta, y
#     [t-3, t+21+30] si es la primera captura, que puede ser posterior a la publicación);
#   - fracción de URL de la Wayback que el mapa no trae, dentro de la unión de las ventanas de la muestra, por medio y año;
#   - calibración: fracción de las URL de nota del mapa (mismas secciones y días) que la Wayback tiene.
# Escribe intermedios\wayback\urls_wayback_<medio>.csv.gz (todas las URL de nota listadas, con en_mapa), urls_fuera_del_mapa.csv,
# fraccion_fuera_mapa.csv, cobertura_wayback_del_mapa.csv y ventanas_conteos.csv. Uso: python -I w02_fuera_mapa.py [medios]
import sys, gzip, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from comun_wb import *

MARGEN_RUTA = 1
MARGEN_CAPTURA = 30
RX_VIEJO = {"espectador": re.compile(r"-article(-\d+)?$")}   # formato de URL de El Espectador anterior a 2022 (sufijo -article)
UN_DIA = np.timedelta64(1, "D")
UMBRAL_VARIANTE = 85


def secciones_del_plan(medio, plan):
    """Prefijos canónicos consultados (sin {Y}/{MM}) para filtrar el mapa a las mismas secciones."""
    out = set()
    for p in plan[plan.medio == medio].prefijo:
        p = re.sub(r"20\d\d/(\d\d/)?$", "", p)
        out.add(p)
    return sorted(out)


def cargar_listado(medio, plan, reg):
    ids = plan[(plan.medio == medio)].id_consulta
    ok = reg[(reg.medio == medio) & (reg.completa == "1")].id_consulta.unique()
    filas = []
    for i in ids:
        f = CDX / f"{i}.csv.gz"
        if i not in ok or not f.exists(): continue
        t = pd.read_csv(f, dtype=str, keep_default_na=False)
        t["id_consulta"] = i
        filas.append(t)
    if not filas: return None, [i for i in ids if i not in ok]
    t = pd.concat(filas)
    t["url_canonica"] = t.original.map(canon)
    t = t[t.url_canonica.map(lambda u: es_nota(medio, u))]
    t = t.sort_values("timestamp").drop_duplicates("url_canonica", keep="first")
    return t, [i for i in ids if i not in ok]


def main(argv):
    plan = pd.read_csv(SAL / "plan_consultas.csv", dtype=str, keep_default_na=False)
    reg = pd.read_csv(SAL / "consultas_cdx.csv", dtype=str, keep_default_na=False)
    reg = reg.sort_values("hora").drop_duplicates("id_consulta", keep="last")
    mu = pd.read_csv(SAL / "muestra_ventanas.csv", dtype={"id_caso": str})
    medios = [m for m in (argv or list(MEDIOS)) if m in MEDIOS]
    fuera_todas, frac, cobs, conteos, cob_q = [], [], [], [], []
    for medio in medios:
        wb, faltan = cargar_listado(medio, plan, reg)
        if wb is None:
            print(medio, "sin consultas completas"); continue
        mp = mapa_union(medio)
        secc = secciones_del_plan(medio, plan)
        wb["en_mapa"] = wb.url_canonica.isin(mp).astype(int)
        wb["fecha_mapa"] = wb.url_canonica.map(lambda u: mp.get(u, "")[:10])
        wb["primera_captura"] = wb.timestamp.str[:4] + "-" + wb.timestamp.str[4:6] + "-" + wb.timestamp.str[6:8]
        fu = wb.url_canonica.map(lambda u: fecha_url(medio, u))
        dia = fu.str.len() == 10
        wb["fecha"] = np.where(dia, fu, np.where(wb.fecha_mapa != "", wb.fecha_mapa, wb.primera_captura))
        wb["fuente_fecha"] = np.where(dia, "ruta", np.where(wb.fecha_mapa != "", "mapa", "primera_captura"))
        if medio == "cambio":   # Cambio trae año y mes en la ruta: si la URL no está en el mapa, día = primera captura si cae en ese mes
            mes = fu.str[:7]
            pc_ok = wb.primera_captura.str[:7] == mes
            wb["fecha"] = np.where(wb.fecha_mapa != "", wb.fecha_mapa, np.where(pc_ok, wb.primera_captura, mes + "-15"))
            wb["fuente_fecha"] = np.where(wb.fecha_mapa != "", "mapa", np.where(pc_ok, "primera_captura", "mes_de_la_ruta"))
        wb["formato_viejo"] = wb.url_canonica.map(lambda u: int(bool(RX_VIEJO.get(medio, re.compile(r"$^")).search(u))))
        wb["medio"] = medio
        # ¿la URL fuera del mapa es una variante de una URL del mapa (slug editado después de la captura, o la misma nota en otra
        # sección)? Se compara el slug con los del mapa del mismo día, con un día de margen (o de los 30 días anteriores a la primera
        # captura si la URL no trae fecha): razón de rapidfuzz >= 85 (ejemplo real: Infobae cambió "asesinato-multiple-en-cimitarra-..."
        # por "masacre-en-cimitarra-...", razón 86,6).
        from rapidfuzz import process, fuzz
        porfecha = {}
        for u, f_ in mp.items():
            if es_nota(medio, u):
                fd = fecha_url(medio, u) if medio in CON_FECHA_EN_URL and medio != "cambio" else (f_ or "")[:10]
                porfecha.setdefault(fd, []).append(u)
        var_u, var_s = [], []
        for u, en, f_, ff in zip(wb.url_canonica, wb.en_mapa, wb.fecha, wb.fuente_fecha):
            if en == 1:
                var_u.append(""); var_s.append(np.nan); continue
            t = pd.Timestamp(f_)
            dias_c = range(-1, 2) if ff == "ruta" else range(-30, 1)
            cands = [s_ for k in dias_c for s_ in porfecha.get(str((t + pd.Timedelta(days=k)).date()), [])]
            best = process.extractOne(u.split("/")[-1], [c_.split("/")[-1] for c_ in cands], scorer=fuzz.ratio) if cands else None
            var_u.append(cands[best[2]] if best and best[1] >= UMBRAL_VARIANTE else ""); var_s.append(round(best[1], 1) if best else np.nan)
        wb["variante_url_mapa"] = var_u; wb["razon_variante"] = var_s
        wb["variante_de_mapa"] = (wb.variante_url_mapa != "").astype(int)
        # ventanas de la muestra que contienen cada URL
        s = mu[mu.medio == medio]
        fe = pd.to_datetime(wb.fecha, errors="coerce").values.astype("datetime64[D]")
        captura = (wb.fuente_fecha == "primera_captura").values
        ruta = (wb.fuente_fecha == "ruta").values
        n_vent = np.zeros(len(wb), int); anios_v = [set() for _ in range(len(wb))]
        for v in s.itertuples():
            a = np.datetime64(v.ventana_desde, "D"); b = np.datetime64(v.ventana_hasta, "D")
            dentro = np.where(ruta, (fe >= a - MARGEN_RUTA * UN_DIA) & (fe <= b + MARGEN_RUTA * UN_DIA),
                              np.where(captura, (fe >= a) & (fe <= b + MARGEN_CAPTURA * UN_DIA), (fe >= a) & (fe <= b)))
            n_vent += dentro
            for k in np.flatnonzero(dentro): anios_v[k].add(v.anio)
            conteos.append({"id_caso": v.id_caso, "medio": medio, "anio": v.anio, "urls_wayback": int(dentro.sum()),
                            "urls_wayback_fuera_mapa": int((dentro & (wb.en_mapa.values == 0)).sum()),
                            "urls_wayback_fuera_mapa_violencia": 0})
        wb["n_ventanas"] = n_vent
        wb["anios_ventana"] = [";".join(str(x) for x in sorted(a)) for a in anios_v]
        with gzip.open(SAL / f"urls_wayback_{medio}.csv.gz", "wt", encoding="utf-8", newline="") as fh:
            wb[["medio", "original", "url_canonica", "timestamp", "primera_captura", "fecha", "fuente_fecha", "en_mapa", "fecha_mapa",
                "formato_viejo", "variante_de_mapa", "variante_url_mapa", "razon_variante", "n_ventanas", "anios_ventana", "id_consulta"]].to_csv(fh, index=False)
        f = wb[(wb.en_mapa == 0) & (wb.n_ventanas > 0)]
        fuera_todas.append(f[["medio", "original", "url_canonica", "timestamp", "primera_captura", "fecha", "fuente_fecha", "formato_viejo",
                              "variante_de_mapa", "variante_url_mapa", "razon_variante", "n_ventanas", "anios_ventana", "id_consulta"]])
        # fracción fuera del mapa, por año de ventana y total (URL en alguna ventana de la muestra)
        for anio in ["todos"] + [str(a) for a in ANIOS]:
            x = wb[wb.n_ventanas > 0] if anio == "todos" else wb[wb.anios_ventana.str.contains(anio)]
            xs = x[x.formato_viejo == 0]
            xv = xs[xs.variante_de_mapa == 0]
            frac.append({"medio": medio, "anio": anio, "urls_wayback": len(x), "fuera_mapa": int((x.en_mapa == 0).sum()),
                         "frac_fuera_mapa": round(float((x.en_mapa == 0).mean()), 4) if len(x) else np.nan,
                         "urls_sin_formato_viejo": len(xs), "fuera_mapa_sin_formato_viejo": int((xs.en_mapa == 0).sum()),
                         "frac_fuera_sin_formato_viejo": round(float((xs.en_mapa == 0).mean()), 4) if len(xs) else np.nan,
                         "fuera_mapa_variantes_de_slug": int(((xs.en_mapa == 0) & (xs.variante_de_mapa == 1)).sum()),
                         "frac_fuera_sin_viejo_ni_variante": round(float((xv.en_mapa == 0).mean()), 4) if len(xv) else np.nan,
                         "fuente_fecha_dominante": x.fuente_fecha.value_counts().index[0] if len(x) else "",
                         "consultas_faltantes": ";".join(faltan)})
        # calibración: notas del mapa que una consulta completa debió listar (mismo prefijo y, sin fecha en la URL, publicadas
        # dentro del rango de captura menos 30 días) y cuya fecha cae en la unión de las ventanas de la muestra; ¿las tiene la Wayback?
        dias = set()
        for v in s.itertuples():
            dias.update(str(d.date()) for d in pd.date_range(v.ventana_desde, v.ventana_hasta))
        mm = pd.DataFrame({"url_canonica": list(mp.keys()), "fecha": [x[:10] for x in mp.values()]})
        mm = mm[mm.url_canonica.map(lambda u: es_nota(medio, u))]
        if medio in CON_FECHA_EN_URL and medio != "cambio":
            mm["fecha"] = mm.url_canonica.map(lambda u: fecha_url(medio, u))
        mm = mm[mm.fecha.isin(dias)]
        qok = plan[(plan.medio == medio) & plan.id_consulta.isin(reg[reg.completa == "1"].id_consulta)]
        cubre = np.zeros(len(mm), bool)
        wset = set(wb.url_canonica)
        tiene_todo = mm.url_canonica.isin(wset).to_numpy()
        for q in qok.itertuples():
            pm = mm.url_canonica.str.startswith(q.prefijo.rstrip("/")).to_numpy().copy()
            if q.desde:
                d0 = f"{q.desde[:4]}-{q.desde[4:6]}-{q.desde[6:]}"
                d1 = str((pd.Timestamp(q.hasta) - pd.Timedelta(days=DIAS_DESPUES_CAPTURA)).date())
                pm = pm & ((mm.fecha >= d0) & (mm.fecha <= d1)).to_numpy()
            cubre |= pm
            listadas = int((wb.id_consulta == q.id_consulta).sum())
            fuera_q = int(((wb.id_consulta == q.id_consulta) & (wb.en_mapa == 0) & (wb.n_ventanas > 0)).sum())
            cob_q.append({"id_consulta": q.id_consulta, "medio": medio, "prefijo": q.prefijo, "desde": q.desde, "hasta": q.hasta,
                          "notas_mapa_en_ventanas": int(pm.sum()), "en_wayback": int((pm & tiene_todo).sum()),
                          "frac": round(float((pm & tiene_todo).sum() / pm.sum()), 4) if pm.sum() else np.nan,
                          "urls_nota_listadas": listadas, "fuera_mapa_en_ventanas": fuera_q})
        mm = mm[cubre]
        tiene = mm.url_canonica.isin(wset)
        for anio in ["todos"]:
            cobs.append({"medio": medio, "anio": anio, "notas_mapa": len(mm), "en_wayback": int(tiene.sum()),
                         "frac_mapa_en_wayback": round(float(tiene.mean()), 4) if len(mm) else np.nan})
        print(medio, "URL de nota en la Wayback:", len(wb), "en ventanas:", int((wb.n_ventanas > 0).sum()), "fuera del mapa en ventanas:", len(f),
              "| mapa en ventanas:", len(mm), "en la Wayback:", int(tiene.sum()), "| faltan consultas:", len(faltan), flush=True)
    if fuera_todas:
        pd.concat(fuera_todas).to_csv(SAL / "urls_fuera_del_mapa.csv", index=False)
    pd.DataFrame(frac).to_csv(SAL / "fraccion_fuera_mapa.csv", index=False)
    pd.DataFrame(cobs).to_csv(SAL / "cobertura_wayback_del_mapa.csv", index=False)
    pd.DataFrame(conteos).to_csv(SAL / "ventanas_conteos.csv", index=False)
    pd.DataFrame(cob_q).to_csv(SAL / "cobertura_por_consulta.csv", index=False)
    print(pd.DataFrame(frac).to_string()); print(pd.DataFrame(cobs).to_string())


if __name__ == "__main__":
    main(sys.argv[1:])
