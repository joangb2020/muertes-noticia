# w04_confirmar.py: baja las candidatas de w03_instrumento.py que están en la muestra y las confirma por el cuerpo.
# Para cada URL distinta: primero el sitio del medio (si la URL responde 200 y no redirige a otra página); si no, la captura de la
# Wayback (sufijo id_, la primera captura listada). Extrae texto y fecha de publicación con la librería (extraer, fecha_publicacion)
# y aplica instrumento.confirmar_por_cuerpo con el nombre de la víctima (lista local de nombres). Nunca se da 1 sin el nombre.
# Decisión automática por par (víctima, URL):
#   confirmada: el cuerpo trae el nombre (resultado "nombre") y la fecha de publicación cae en [t-3, t+21] (con un día de margen
#               si la fecha sale de la ruta o de la primera captura);
#   dudosa (lectura humana): el cuerpo identifica sin nombre (municipio, fecha y rol), o trae el nombre pero la fecha no se pudo leer
#               o cae a 7 días o menos fuera de la ventana, o el cuerpo no se pudo extraer (menos de 80 palabras);
#   no: lo demás.
# Una confirmada cuyo cuerpo nombra además a dos o más víctimas de la lista (balances) queda marcada como posible mención (M y no 1).
# Confirmadas y dudosas van todas a dudosos_lectura_humana.csv.
# Escribe intermedios\wayback\paginas_candidatas.csv (una fila por URL, sin texto), resultados.csv (una fila por par) y
# dudosos_lectura_humana.csv. El texto de las notas queda solo en la caché de la librería. Uso: python -I w04_confirmar.py [--cupo N]
import sys, gzip, pathlib, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from comun_wb import *
import instrumento as I
import datos as D
from prensa_web import extraer, fecha_publicacion, TopeAlcanzado

MIN_PALABRAS = 80


def misma_pagina(pedida, final):
    a, b = canon(pedida), canon(final)
    return a == b or a.split("/")[-1] == b.split("/")[-1]


def bajar_una(medio, anio, original, timestamp, cupo):
    """Devuelve dict con fuente, http del sitio y de la Wayback, html."""
    r = raspador(medio, anio, cupo=cupo, timeout=60)
    out = {"http_sitio": "", "http_wayback": "", "fuente_cuerpo": "", "html": "", "url_final": ""}
    u = original if original.startswith("http") else "https://" + original
    u = re.sub(r"^http://", "https://", u)
    d = r.bajar(u)
    out["http_sitio"] = d["http"]
    if d["http"] == 200 and d["html"] and misma_pagina(u, d.get("url_final", u)):
        out.update(fuente_cuerpo="sitio", html=d["html"], url_final=d.get("url_final", u))
        m = extraer(d["html"], out["url_final"])
        if m.get("palabras", 0) >= MIN_PALABRAS:
            return out, m
    r = raspador(medio, anio, cupo=cupo, timeout=90)
    d = r.wayback_pagina(timestamp, original)
    out["http_wayback"] = d["http"]
    if d["http"] == 200 and d["html"]:
        out.update(fuente_cuerpo="wayback", html=d["html"], url_final=original)
        return out, extraer(d["html"], original)
    if out["html"]:
        return out, extraer(out["html"], out["url_final"])
    return out, {}


def main(argv):
    cupo = int(argv[argv.index("--cupo") + 1]) if "--cupo" in argv else TOPE_GLOBAL
    C = pd.read_csv(SAL / "candidatas_wayback.csv", dtype={"id_caso": str})
    C = C[C.en_muestra == 1].copy()
    if len(C) == 0:
        print("sin candidatas en la muestra"); return
    nombres = pd.concat([D.casos_v10(a)[["id_caso", "nombre", "municipio", "departamento", "fecha"]] for a in ANIOS]).drop_duplicates("id_caso").set_index("id_caso")
    orig, razon = {}, {}
    for medio in C.medio.unique():
        w = pd.read_csv(SAL / f"urls_wayback_{medio}.csv.gz", dtype=str, keep_default_na=False)
        orig.update({u: (o, t) for u, o, t in zip(w.url_canonica, w.original, w.timestamp)})
        razon.update(dict(zip(w.url_canonica, w.razon_variante)))
    pag_f = SAL / "paginas_candidatas.csv"
    previas = pd.read_csv(pag_f, dtype=str, keep_default_na=False) if pag_f.exists() else pd.DataFrame(columns=["url_canonica"])
    hechas = set(previas.url_canonica)
    usadas0 = usadas_global()
    # primero el bloque 1 (las 200 ventanas), luego el bloque 2; dentro, por prioridad de lectura
    urls = C.sort_values(["bloque", "prioridad_lectura", "prioridad_ampliada"]).drop_duplicates("url_canonica")[["url_canonica", "medio", "anio"]]
    nuevas = []
    for k, x in enumerate(urls.itertuples()):
        if x.url_canonica in hechas: continue
        gastadas = usadas_global() - usadas0
        if gastadas >= cupo:
            print("cupo agotado", gastadas, flush=True); break
        o, t = orig.get(x.url_canonica, ("https://" + x.url_canonica, ""))
        try:
            info, m = bajar_una(x.medio, x.anio, o, t, cupo - gastadas)
        except TopeAlcanzado as e:
            print("TOPE", e, flush=True); break
        f, ff = fecha_publicacion(m) if m else ("", "")
        nuevas.append({"url_canonica": x.url_canonica, "medio": x.medio, "original": o, "timestamp": t, "http_sitio": info["http_sitio"],
                       "http_wayback": info["http_wayback"], "fuente_cuerpo": info["fuente_cuerpo"], "palabras": m.get("palabras", 0) if m else 0,
                       "fecha_publicacion": f, "fuente_fecha_publicacion": ff, "titulo_pagina": (m.get("titulo") or m.get("h1") or "") if m else ""})
        if (k + 1) % 10 == 0:
            print(k + 1, "de", len(urls), "peticiones globales", usadas_global(), flush=True)
            pd.concat([previas, pd.DataFrame(nuevas)]).to_csv(pag_f, index=False)
    P = pd.concat([previas, pd.DataFrame(nuevas)])
    P.to_csv(pag_f, index=False)
    # confirmación por el cuerpo (con la caché: no hay peticiones nuevas)
    from prensa_web import Raspador
    pmap = P.drop_duplicates("url_canonica", keep="last").set_index("url_canonica")
    filas = []
    textos = {}
    for c in C.itertuples():
        if c.url_canonica not in pmap.index:
            continue
        p = pmap.loc[c.url_canonica]
        if c.url_canonica not in textos:
            texto = ""
            if p.fuente_cuerpo:
                r = raspador(c.medio, c.anio, cupo=0)
                o, t = p.original, p.timestamp
                try:
                    if p.fuente_cuerpo == "sitio":
                        u = re.sub(r"^http://", "https://", o if o.startswith("http") else "https://" + o)
                        d = r.bajar(u)
                    else:
                        d = r.wayback_pagina(t, o)
                except TopeAlcanzado:
                    d = {}
                if d.get("desde_cache"):
                    m = extraer(d["html"], o)
                    texto = (m.get("titulo") or "") + " . " + (m.get("texto") or "")
            textos[c.url_canonica] = texto
        texto = textos[c.url_canonica]
        v = nombres.loc[c.id_caso]
        t = pd.Timestamp(v.fecha)
        fp = p.fecha_publicacion or ""
        fecha_nota = fp if fp else c.fecha
        dif = (pd.Timestamp(fecha_nota) - t).days if fecha_nota else np.nan
        margen = 0 if fp else 1
        en_vent = int(VENT[0] - margen <= dif <= VENT[1] + margen) if dif == dif else -1
        if texto.strip():
            cb = I.confirmar_por_cuerpo(texto, v.nombre, v.municipio, fecha_hecho=t, fecha_nota=fecha_nota or None)
        else:
            cb = {"resultado": "sin_cuerpo", "sugerencia": "", "forma": ""}
        palabras = int(float(p.palabras or 0))
        cerca = dif == dif and (VENT[0] - 7 <= dif <= VENT[1] + 7)
        # posible mención: el cuerpo nombra además a dos o más víctimas de la lista con hechos a 90 días o menos (balances, listados)
        otras = 0
        if cb["resultado"] == "nombre":
            cerca_t = nombres[(pd.to_datetime(nombres.fecha) - t).abs().dt.days.le(90) & (nombres.index != c.id_caso)]
            otras = sum(I.confirmar_por_cuerpo(texto, o.nombre)["resultado"] == "nombre" for o in cerca_t.itertuples())
        if fp and not cerca:
            dec, mot = "no", f"publicada fuera de la ventana ({int(dif)} días del hecho)"
        elif cb["resultado"] == "nombre" and en_vent == 1:
            dec, mot = "confirmada", "nombre en el cuerpo y fecha en la ventana" + (f"; posible mención: nombra a {otras} víctimas más" if otras >= 2 else "")
        elif cb["resultado"] == "nombre" and (not fp or cerca):
            dec, mot = "dudosa", "nombre en el cuerpo; fecha de publicación " + ("no leída" if not fp else f"a {int(dif)} días del hecho")
        elif cb["resultado"] == "identifica_sin_nombre":
            dec, mot = "dudosa", "identifica sin nombre (municipio, fecha y rol)"
        elif cb["resultado"] == "sin_cuerpo" or palabras < MIN_PALABRAS:
            dec, mot = "dudosa", "cuerpo no extraído (menos de 80 palabras)"
        else:
            dec, mot = "no", "sin nombre ni identificación" if cb["resultado"] == "no" else f"nombre fuera de la ventana ({int(dif)} días)"
        filas.append({"id_caso": c.id_caso, "medio": c.medio, "anio": c.anio, "url_canonica": c.url_canonica, "tipo": c.tipo, "regla": c.regla,
                      "cierta": c.cierta, "motivo_instrumento": c.motivo, "prioridad_lectura": c.prioridad_lectura,
                      "prioridad_ampliada": c.prioridad_ampliada, "fuente_cuerpo": p.fuente_cuerpo, "http_sitio": p.http_sitio,
                      "http_wayback": p.http_wayback, "palabras": palabras, "fecha_publicacion": fp, "fecha_instrumento": c.fecha,
                      "dias_desde_hecho": dif, "en_ventana": en_vent, "confirmacion_cuerpo": cb["resultado"], "sugerencia": cb["sugerencia"],
                      "razon_slug_mas_parecido_del_mapa": razon.get(c.url_canonica, ""), "otras_victimas_nombradas": otras, "posible_mencion": int(otras >= 2), "decision_automatica": dec, "motivo_decision": mot,
                      "revisar_humano": int(dec in ("dudosa", "confirmada"))})
    R = pd.DataFrame(filas)
    R.to_csv(SAL / "resultados.csv", index=False)
    if len(R):
        # para lectura humana: todas las confirmadas (ninguna nota la leyó una persona) y todas las dudosas
        R[R.revisar_humano == 1].to_csv(SAL / "dudosos_lectura_humana.csv", index=False)
        print(R.groupby(["medio", "decision_automatica"]).size().unstack(fill_value=0))
    print("peticiones globales wb_*:", usadas_global())


if __name__ == "__main__":
    main(sys.argv[1:])
