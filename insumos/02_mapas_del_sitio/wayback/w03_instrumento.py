# w03_instrumento.py: aplica el instrumento v10 (primera pasada N, P y R, candidatas extra y búsqueda ampliada) a las URL de la
# Wayback que el mapa del sitio no trae (salida de w02_fuera_mapa.py). Sin red.
# Las víctimas son todas las del año (la ambigüedad de P y R depende de cuántas víctimas caen en la ventana); se guardan las
# coincidencias de todas las celdas y se marcan las de la muestra (en_muestra = 1), que son las únicas que se bajan y confirman.
# La URL de la Wayback no trae titular: el instrumento corre sobre el slug, como en nueve de los once medios del marco.
# Fecha de la nota y márgenes:
#   ruta (/AAAA/MM/DD/): los márgenes de fecha_confiable_<año>.csv del instrumento (un día a cada lado en Arc salvo Vanguardia);
#   primera captura (sin fecha en la URL): la publicación es anterior o igual; margen de 30 días después de t+21 (como lastmod), y la
#     búsqueda ampliada con la ventana [t-3, t+51] en la fecha de captura;
#   mes de la ruta (Cambio sin día): 15 días a cada lado.
# Escribe intermedios\wayback\candidatas_wayback.csv. Uso: python -I w03_instrumento.py
import sys, gzip, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from comun_wb import *
import instrumento as I
import datos as D

UMBRAL_RARO = 0.0005
PRIORIDAD = {("instrumento", "N", 1): 1, ("instrumento", "P", 1): 2, ("instrumento", "R", 1): 3}


def frecuencias(anio):
    """Frecuencia de cada clave de token en los slugs y titulares de los mapas del año (todos los medios), como correr.py."""
    ini, fin = D.PERIODO[anio]
    cnt = collections.Counter(); N = 0
    for medio in I.MEDIOS:
        m = D.mapa(anio, medio)
        if m is None or len(m) == 0: continue
        f = pd.to_datetime(m.fecha.str[:10], errors="coerce")
        m = m[(f >= ini) & (f <= fin)]
        for u, t in zip(m.url, m.titulo if "titulo" in m else [""] * len(m)):
            cnt.update({I.key(w) for w in I.texto_emparejable(u, t).split()}); N += 1
    return cnt, N


def main():
    mu = pd.read_csv(SAL / "muestra_ventanas.csv", dtype={"id_caso": str})
    if "bloque" not in mu: mu["bloque"] = 1
    bloque_de = dict(zip(zip(mu.id_caso, mu.medio), mu.bloque))
    en_muestra = set(bloque_de)
    filas = []
    for anio in ANIOS:
        casos = D.casos_v10(anio)
        prep = I.preparar_casos(casos, "v10")
        cas = prep.casos
        fc = pd.read_csv(INS / f"fecha_confiable_{anio}.csv").set_index("medio")
        frec, N = frecuencias(anio)
        for medio in MEDIOS:
            f = SAL / f"urls_wayback_{medio}.csv.gz"
            if not f.exists(): continue
            wb = pd.read_csv(f, dtype=str, keep_default_na=False)
            # sin las URL con el formato anterior a 2022 de El Espectador (sufijo -article): son notas viejas recapturadas
            # ni las variantes de slug de una URL del mapa (la nota está en el mapa con otra URL)
            wb = wb[(wb.en_mapa == "0") & (wb.formato_viejo == "0") & (wb.variante_de_mapa == "0") & wb.anios_ventana.str.contains(str(anio))].copy()
            if len(wb) == 0: continue
            wb["url"] = "https://" + wb.url_canonica
            wb["titulo"] = ""
            ma = int(fc.loc[medio, "margen_antes"]) if medio in fc.index else 1
            md = int(fc.loc[medio, "margen_despues"]) if medio in fc.index else 1
            wb["margen"] = np.select([wb.fuente_fecha == "ruta", wb.fuente_fecha == "primera_captura", wb.fuente_fecha == "mes_de_la_ruta"],
                                     [md, 30, 15], 0)
            wb["margen_antes"] = np.select([wb.fuente_fecha == "ruta", wb.fuente_fecha == "mes_de_la_ruta"], [ma, 15], 0)
            notas = I.preparar_notas(wb[["url", "fecha", "titulo", "fuente_fecha", "margen", "margen_antes", "primera_captura"]], "v10")
            res = I.emparejar_medio(notas, prep, extras=True, frec=frec, umbral_raro=UMBRAL_RARO * N, ya_preparadas=True) if len(notas) else {"hits": {}, "extras": [], "previas": []}
            pc = dict(zip(wb.url_canonica, wb.primera_captura))
            ts = dict(zip(wb.url_canonica, wb.timestamp))
            fu = dict(zip(wb.url_canonica, wb.fuente_fecha))

            def fila(i, url, url_c, fecha, tipo, regla="", cierta=0, motivo="", prio=5, prio_amp="", demora=""):
                idc = cas.id_caso[i]
                return {"id_caso": idc, "medio": medio, "anio": anio, "en_muestra": int((idc, medio) in en_muestra), "bloque": bloque_de.get((idc, medio), ""), "url": url,
                        "url_canonica": url_c.lower(), "fecha": str(pd.Timestamp(fecha).date()), "fuente_fecha": fu.get(url_c.lower(), ""),
                        "primera_captura": pc.get(url_c.lower(), ""), "timestamp": ts.get(url_c.lower(), ""), "tipo": tipo, "regla": regla,
                        "cierta": int(cierta), "motivo": motivo, "prioridad_lectura": prio, "prioridad_ampliada": prio_amp, "demora_dias": demora}
            ya = set()
            for i, hs in res["hits"].items():
                for h in hs:
                    ya.add((i, h.url_c))
                    filas.append(fila(i, h.url, h.url_c, cas.fecha[i] + pd.Timedelta(days=h.demora), "instrumento", h.regla, h.cierta,
                                      h.motivo, PRIORIDAD.get(("instrumento", h.regla, int(h.cierta)), 4), "", h.demora))
            sinrol = collections.Counter(e["i"] for e in res["extras"] if e["motivo"] == "violencia_municipio_sin_rol")
            for e in res["extras"]:
                ya.add((e["i"], e["url_c"]))
                mot = e["motivo"] + ("_saturada" if e["motivo"] == "violencia_municipio_sin_rol" and sinrol[e["i"]] > 5 else "")
                filas.append(fila(e["i"], e["url"], e["url_c"], e["fecha"], "extra", "", 0, mot, 5, "", e["demora"]))
            # búsqueda ampliada, por fuente de fecha (la ventana se ensancha donde la fecha es una cota)
            sinf = I.preparar_notas(wb[["url", "fecha", "titulo", "fuente_fecha"]], "v10", filtro_violencia=False)
            for fuente, vent in (("ruta", (VENT[0] - ma, VENT[1] + md)), ("primera_captura", (VENT[0], VENT[1] + 30)),
                                 ("mes_de_la_ruta", (VENT[0] - 15, VENT[1] + 15)), ("mapa", VENT)):
                x = sinf[sinf.fuente_fecha == fuente]
                if len(x) == 0: continue
                for e in I.buscar_ampliada(x.reset_index(drop=True), prep, vent=vent, ya=ya):
                    filas.append(fila(e["i"], e["url"], e["url_c"], e["fecha"], "ampliada", "", 0, e["anclas"], 6, e["prioridad"], e["demora"]))
            print(anio, medio, "URL fuera del mapa en ventanas:", len(wb), "con violencia:", len(notas), "pares:", len(filas), flush=True)
    C = pd.DataFrame(filas)
    if len(C):
        C = C.sort_values(["en_muestra", "medio", "anio", "id_caso", "prioridad_lectura"], ascending=[False, True, True, True, True])
    C.to_csv(SAL / "candidatas_wayback.csv", index=False)
    if len(C):
        print(C.groupby(["medio", "en_muestra", "tipo"]).size().unstack(fill_value=0))
        print("URL distintas en la muestra:", C[C.en_muestra == 1].url_canonica.nunique())


if __name__ == "__main__":
    main()
