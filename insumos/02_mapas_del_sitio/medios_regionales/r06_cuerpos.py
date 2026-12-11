# r06_cuerpos.py <medio> [--extra]: baja el HTML de las candidatas de un medio regional (queda en 02_datos/cache_web, la cache de
# prensa_web) y escribe una fila de metadatos por URL, SIN el texto, en intermedios/medios_regionales/cuerpos_<medio>_<anio>.csv.
# Plan: candidatas_<anio>.csv (r05_emparejar.py) de todos los anios, solo las que tocan alguna celda dentro del alcance del medio,
# con prioridad 1 a 4 (coincidencia del instrumento: N, P o R cierta, o P o R incierta, es decir celdas con positivo y ambiguas)
# y las extra "fecha_por_confirmar" (antes "fecha_lastmod_posterior": nota que coincide pero cuyo lastmod cae despues de la ventana; su fecha de publicacion
# decide si es positiva) y las demas extra de prioridad 5 (municipio y violencia sin rol, apellido raro). Con --extra tambien la
# prioridad 6 (cobertura previa al deceso y, desde la version final del v10, las de la busqueda ampliada): no se usa; el corte de la
# busqueda ampliada lo baja r10_ampliadas.py.
# Una URL se baja una vez aunque sea candidata en varios anios. Extraccion con prensa_web.extraer y fecha de publicacion con
# comun_reg.fecha_pub (fecha_publicacion de la libreria mas el formato dia/mes/anio de los sitios Drupal).
# Tarea: reg_cuerpos_<medio>. La codificacion (si la nota es de la victima) la hace otro frente.
# Notas de pago (comun_reg.de_pago): de_pago = 1 y solo titular, descripcion, fechas y seccion; su cuerpo no se usa aunque este en
# la cache (el frente de codificacion debe saltar toda URL con de_pago = 1).
import sys, json, pathlib, hashlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
from comun_reg import MEDIOS, MAPAS, INTER, PROP, ANIOS, raspador, texto, fecha_pub, de_pago, SOLO_DE_PAGO
from prensa_web import extraer, TopeAlcanzado

CAMPOS = ["url", "medio", "anio", "prioridad", "motivos", "n_victimas", "victimas_dentro_alcance", "http", "url_final", "desde_cache",
          "bajado", "titulo", "descripcion", "fecha_mapa", "lastmod_mapa", "publicado_iso", "fuente_publicado", "publicado_crudo", "dif_dias_mapa_pagina",
          "fecha_modificada", "seccion", "autor", "etiquetas", "palabras", "imagen", "pie", "imagen_alt", "de_pago", "leida_en_v9"]


def leidas_v9():
    urls = set()
    for carpeta in (PROP / "pruebas_v9" / "A" / "ext2024" / "cache_notas", PROP / "pruebas_v9" / "A" / "cache_notas"):
        if carpeta.exists():
            for f in carpeta.glob("*.json"):
                try:
                    u = json.loads(f.read_text(encoding="utf-8")).get("url")
                    if u: urls.add(u)
                except Exception:
                    pass
    return urls


def plan(medio, extra):
    partes = []
    for anio in ANIOS:
        f = INTER / f"candidatas_{anio}.csv"
        if not f.exists() or f.stat().st_size < 10:
            continue
        c = pd.read_csv(f, dtype={"motivos": str}, keep_default_na=False)
        c = c[(c.medio == medio) & (c.victimas_dentro_alcance > 0)]
        sel = (c.prioridad <= 5) | c.motivos.str.contains("fecha_lastmod_posterior|fecha_por_confirmar")
        if extra:
            sel = sel | (c.prioridad >= 6)
        partes.append(c[sel].assign(anio=anio))
    if not partes:
        return pd.DataFrame()
    return pd.concat(partes, ignore_index=True)


def fila_de(x, d, mapa, leidas):
    url = x.url
    f = {"url": url, "medio": x.medio, "anio": x.anio, "prioridad": x.prioridad, "motivos": x.motivos, "n_victimas": x.n_victimas,
         "victimas_dentro_alcance": x.victimas_dentro_alcance, "http": d["http"], "url_final": d.get("url_final", url),
         "desde_cache": int(bool(d.get("desde_cache"))), "bajado": d.get("bajado", ""), "leida_en_v9": int(url in leidas)}
    fm = mapa.get(url, ("", ""))
    f["fecha_mapa"], f["lastmod_mapa"] = fm
    html = texto(d)
    if d["http"] == 200 and html:
        m = extraer(html, f["url_final"])
        p, fu, crudo = fecha_pub(m, html)
        f.update({"titulo": m.get("titulo") or m.get("ld_titulo") or m.get("h1", ""), "descripcion": m.get("descripcion", ""),
                  "publicado_iso": p, "fuente_publicado": fu,
                  "publicado_crudo": crudo, "fecha_modificada": (m.get("ld_modificado") or m.get("og_modificado") or m.get("fecha_actualizada") or "")[:30],
                  "seccion": m.get("ld_seccion") or m.get("og_seccion") or m.get("categorias", ""), "autor": m.get("ld_autor") or m.get("autor", ""),
                  "etiquetas": m.get("etiquetas") or m.get("ld_palabras_clave", ""), "palabras": m.get("palabras", 0),
                  "imagen": m.get("imagen") or m.get("ld_imagen", ""), "pie": m.get("img_pie", ""), "imagen_alt": m.get("img_alt", ""),
                  "de_pago": de_pago(html)})
        if f["de_pago"]:   # nota de pago: solo titular, descripcion, fechas y seccion (lo que se ve sin pagar)
            for k in SOLO_DE_PAGO:
                f[k] = ""
        if p and fm[0]:
            f["dif_dias_mapa_pagina"] = (pd.Timestamp(fm[0]) - pd.Timestamp(p)).days
    return f


def main(medio, extra):
    cfg = MEDIOS[medio]
    pl = plan(medio, extra)
    if len(pl) == 0:
        print(medio, "sin candidatas", flush=True); return
    urls = pl.sort_values(["prioridad", "anio"]).drop_duplicates("url")
    print(medio, "candidatas (filas por anio):", len(pl), "URL distintas:", len(urls), urls.prioridad.value_counts().sort_index().to_dict(), flush=True)
    mp = pd.read_csv(MAPAS / medio / "completo.csv", dtype=str, keep_default_na=False).drop_duplicates("url")
    mapa = dict(zip(mp.url, zip(mp.fecha, mp.lastmod)))
    r = raspador(f"reg_cuerpos_{medio}", tope=int(len(urls) * 1.05) + 15, host=cfg["host"])
    print(medio, "pausa", r.pausa, "peticiones previas de la tarea", r.n, flush=True)
    leidas = leidas_v9()
    bajados, k = {}, 0
    for x in urls.itertuples():
        try:
            bajados[x.url] = r.bajar(x.url)
        except TopeAlcanzado as e:
            print("TOPE", e, flush=True); break
        k += 1
        if k % 25 == 0:
            print(medio, k, "de", len(urls), "peticiones de red de la tarea:", r.n, flush=True)
    todas = []
    for anio, g in pl.groupby("anio"):
        filas = [fila_de(x, bajados[x.url], mapa, leidas) for x in g.itertuples() if x.url in bajados]
        pd.DataFrame(filas).reindex(columns=CAMPOS).to_csv(INTER / f"cuerpos_{medio}_{anio}.csv", index=False)
        todas += filas
        print(medio, anio, "filas", len(filas), flush=True)
    # Registro acumulado de fechas de pagina (todas las URL bajadas alguna vez, aunque ya no sean candidatas). r05 lo lee: asi el
    # conjunto de fechas conocidas solo crece y el emparejamiento no oscila entre dos estados al cambiar las candidatas.
    reg = INTER / "paginas_fechas_regionales.csv"
    nuevo = pd.DataFrame([{"url": f["url"], "medio": medio, "http": f["http"], "publicado_iso": f.get("publicado_iso", ""),
                           "fuente_publicado": f.get("fuente_publicado", "")} for f in todas])
    if reg.exists():
        nuevo = pd.concat([pd.read_csv(reg, dtype=str, keep_default_na=False), nuevo.astype(str)], ignore_index=True)
    nuevo.drop_duplicates("url", keep="last").to_csv(reg, index=False)
    print(medio, "listo; peticiones de red de la tarea (acumuladas):", r.n, flush=True)


if __name__ == "__main__":
    main(sys.argv[1], "--extra" in sys.argv)
