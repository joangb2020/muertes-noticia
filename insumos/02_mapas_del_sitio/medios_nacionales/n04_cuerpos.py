# n04_cuerpos.py: baja el HTML de las notas candidatas (queda en 02_datos/cache_web, la cache de prensa_web) y guarda una
# fila de metadatos por URL, SIN el texto. Generaliza pruebas_v9/A/ext2024/scripts/a04_bajar_cuerpos_2024.py, con dos cambios
# pedidos en el protocolo: (1) se bajan TODAS las URL candidatas, sin tope por celda; (2) la extraccion es la de la libreria
# (extraer y fecha_publicacion) y no se codifica si la nota es de la victima (eso lo hace otro frente).
#
# Uso:
#   python -I n04_cuerpos.py <anio> [--provisional]   celdas con positivo (estado nota localizada o nota en ventana incompleta,
#        reglas N, P y R) y celdas con lectura incierta (incierta = 1: lectura ambigua y, despues, las de ventana no observada).
#        Lee celdas_<anio>[_provisional].csv y evidencia_urls_<anio>[_provisional].csv de intermedios/medios_nacionales.
#   python -I n04_cuerpos.py <anio> --v10              candidatas a leer del instrumento v10 (las que fija el protocolo
#        desde el 27-nov, 03:40): intermedios/instrumento_v10/candidatas_a_leer_<anio>.csv, prioridades 1 a 6 del v10.
#   python -I n04_cuerpos.py <anio> --ampliadas        busqueda ampliada del v10 hasta la prioridad 3 (tarea de las 04:15).
#   python -I n04_cuerpos.py <anio> --muestra45        muestra de las prioridades 4 y 5 de la busqueda ampliada.
#   --presupuesto=N: se detiene cuando las tareas nac_* suman N peticiones de red (tope del frente: 14 000 desde las 04:15).
#   python -I n04_cuerpos.py <anio> --extra            candidatas que agregan las correcciones v10 (candidatas_extra_<anio>.csv).
#   python -I n04_cuerpos.py <anio> [--provisional] --unir   une las partes por medio (cuerpos_partes/) en cuerpos_<anio>.csv.
#   Con --medios=a,b solo esos sitios (un proceso por sitio cuando hay otro proceso del mismo sitio en curso).
#   python -I n04_cuerpos.py pend                     candidatas de las 33 celdas "positivo sin leer" de la v9 en 2024 y 2025
#        (entrega/data/celdas.csv: nota localizada o en ventana incompleta, sin z_relectura, z_validacion ni z_reglas, once medios
#        sin Pulzo ni La Ultima); URL en ext2024/resultados/evidencia_urls_2024.csv y pruebas_v6/.../evidencia_urls_2025_v2.csv.
# Salida: intermedios/medios_nacionales/cuerpos_<anio>.csv (una fila por URL: candidatas v9 y extra; para pend: cuerpos_2024.csv
# y cuerpos_2025.csv). La seleccion de candidatas es provisional (reglas v9); el HTML bajado no lo es.
# Tareas: nac_cuerpos<anio>_<medio> (pend: nac_cuerpospend_<medio>); los sitios se intercalan y prensa_web pone 3,5 s por sitio.
import sys, re, json, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
from comun_nac import INTER, V9, EXT24, PIL, raspador
from prensa_web import extraer, fecha_publicacion, TopeAlcanzado

CAMPOS = ["url", "medio", "prioridad", "celdas", "http", "url_final", "desde_cache", "bajado", "titulo", "fecha_original",
          "fuente_fecha", "publicado_crudo", "fecha_modificada", "seccion", "autor", "etiquetas", "palabras", "imagen", "pie", "imagen_alt", "muro_pago",
          "leida_en_v9"]
MURO = re.compile(r'"isAccessibleForFree"\s*:\s*"?(false|False)"?')


def plan_anio(anio, suf):
    cel = pd.read_csv(INTER / f"celdas_{anio}{suf}.csv")
    ev = pd.read_csv(INTER / f"evidencia_urls_{anio}{suf}.csv")
    ev = ev.merge(cel[["id_caso", "medio", "estado", "incierta", "y"]], on=["id_caso", "medio"])
    ev["prioridad"] = 9
    ev.loc[ev.y == 1, "prioridad"] = 1                                                   # celdas con positivo (N, P o R)
    ev.loc[(ev.y == 0) & (ev.incierta == 1) & (ev.estado == "lectura ambigua"), "prioridad"] = 2
    ev.loc[(ev.y == 0) & (ev.incierta == 1) & (ev.estado != "lectura ambigua"), "prioridad"] = 3   # inciertas en ventana no observada
    ev = ev[ev.prioridad < 9]
    return {anio: ev}


def plan_v10(anio):
    """Candidatas a leer del instrumento v10 (02_datos/intermedios/instrumento_v10/candidatas_a_leer_<anio>.csv, del frente
    del instrumento): una fila por URL con su prioridad (1 a 6) y las victimas (ids separados por punto y coma)."""
    c = pd.read_csv(INTER.parent / "instrumento_v10" / f"candidatas_a_leer_{anio}.csv")
    c = c[c.prioridad <= PMAX_V10]   # desde las 04:06 la prioridad 6 son las ampliadas: van aparte (plan_ampliadas)
    c["id_caso"] = c.ids.astype(str).str.split(";")
    return {anio: c.explode("id_caso")[["url", "medio", "prioridad", "id_caso"]]}


def plan_ampliadas(anio, cual="corte3"):
    """Busqueda ampliada del v10 (seccion 10 de informes/instrumento_v10.md). cual = "corte3": candidatas hasta la prioridad 3
    (candidatas_ampliadas_corte3_<anio>.csv o, si no existe, candidatas_ampliadas_<anio>.csv con prioridad <= 3); cual =
    "muestra": muestra de las prioridades 4 y 5 (muestra_ampliadas_p45_<anio>.csv, una fila por celda y URL).
    Prioridad propia = 10 + prioridad ampliada (11 a 15)."""
    d = INTER.parent / "instrumento_v10"
    if cual == "corte3":
        f3 = d / f"candidatas_ampliadas_corte3_{anio}.csv"
        c = pd.read_csv(f3) if f3.exists() else pd.read_csv(d / f"candidatas_ampliadas_{anio}.csv")
        c = c[c.prioridad <= 3]
        c = c.assign(prioridad=10 + c.prioridad.astype(int), id_caso=c.ids.astype(str).str.split(";")).explode("id_caso")
    else:
        fm = d / f"muestra_ampliadas_p45_{anio}.csv"
        if not fm.exists():
            print("AVISO: no existe", fm.name, flush=True)
            return {anio: pd.DataFrame(columns=["url", "medio", "prioridad", "id_caso"])}
        c = pd.read_csv(fm)
        c = c.assign(prioridad=10 + c.prioridad_ampliada.astype(int))
    return {anio: c[["url", "medio", "prioridad", "id_caso"]]}


def plan_extra(anio):
    """Candidatas que agregan las correcciones v10 (n03_candidatas_extra.py): prioridad 4."""
    ev = pd.read_csv(INTER / f"candidatas_extra_{anio}.csv")
    ev["prioridad"] = 4
    return {anio: ev}


def plan_pend():
    c = pd.read_csv(V9 / "entrega" / "data" / "celdas.csv")
    pos = c[c.estado.isin(["nota localizada", "nota en ventana incompleta"]) & ~c.medio.isin(["pulzo", "laultima"])]
    sin = pos[pos.z_relectura.isna() & pos.z_validacion.isna() & pos.z_reglas.isna()][["id", "medio", "anio", "estado", "regla", "n_notas"]]
    sin.to_csv(INTER / "pendientes_v9_celdas.csv", index=False)
    print("celdas positivo sin leer de la v9:", len(sin), flush=True)
    e24 = pd.read_csv(EXT24 / "resultados" / "evidencia_urls_2024.csv").assign(anio=2024)
    e25 = pd.read_csv(PIL / "resultados" / "evidencia_urls_2025_v2.csv").assign(anio=2025)
    ev = pd.concat([e24, e25]).merge(sin.rename(columns={"id": "id_caso"})[["id_caso", "medio", "anio"]], on=["id_caso", "medio", "anio"])
    ev["prioridad"] = 1
    return {a: g for a, g in ev.groupby("anio")}


def leidas_v9():
    """URL cuya nota ya leyo la v9 (caches de notas en JSON, sin HTML): se marca, no cambia la descarga."""
    urls = set()
    for carpeta in (EXT24 / "cache_notas", V9 / "cache_notas"):
        if carpeta.exists():
            for f in carpeta.glob("*.json"):
                try:
                    u = json.loads(f.read_text(encoding="utf-8")).get("url")
                    if u: urls.add(u)
                except Exception:
                    pass
    return urls


def fila_de(url, medio, prio, ncel, d, leidas):
    f = {"url": url, "medio": medio, "prioridad": prio, "celdas": ncel, "http": d["http"], "url_final": d.get("url_final", url),
         "desde_cache": int(bool(d.get("desde_cache"))), "bajado": d.get("bajado", ""), "leida_en_v9": int(url in leidas)}
    html = d.get("html", "") if isinstance(d.get("html", ""), str) else ""
    if d["http"] == 200 and html:
        m = extraer(html, f["url_final"])
        fe, fu = fecha_publicacion(m)
        f.update({"titulo": m.get("titulo") or m.get("ld_titulo") or m.get("h1", ""), "fecha_original": fe, "fuente_fecha": fu,
                  "publicado_crudo": (m.get(fu) or "")[:40] if fu else "",
                  "fecha_modificada": (m.get("ld_modificado") or m.get("og_modificado") or m.get("fecha_actualizada") or "")[:25],
                  "seccion": m.get("ld_seccion") or m.get("og_seccion") or m.get("categorias", ""),
                  "autor": m.get("ld_autor") or m.get("autor", ""), "etiquetas": m.get("etiquetas") or m.get("ld_palabras_clave", ""),
                  "palabras": m.get("palabras", 0), "imagen": m.get("imagen") or m.get("ld_imagen", ""), "pie": m.get("img_pie", ""),
                  "imagen_alt": m.get("img_alt", ""), "muro_pago": int(bool(MURO.search(html)))})
    return f


PARTES = INTER / "cuerpos_partes"
PMAX_V10 = 5
PRESUPUESTO = next((int(a.split("=", 1)[1]) for a in sys.argv if a.startswith("--presupuesto=")), 0)


def usadas_red():
    """Peticiones de red de todas las tareas nac_* (filas con desde_cache = 0 de sus bitacoras)."""
    from comun_nac import DATOS
    n = 0
    for f in (DATOS / "bitacoras").glob("nac_*.csv"):
        try:
            n += int((pd.read_csv(f, usecols=["desde_cache"]).desde_cache == 0).sum())
        except Exception:
            pass
    return n


def bajar(etiqueta, ev, leidas, salida, medios=None):
    # una URL una vez (la menor prioridad gana); cola por medio; turnos intercalados entre sitios. Con medios, solo esos
    # (un proceso por sitio evita que el candado de prensa_web deje esperando a un proceso detras de otro del mismo sitio).
    g = ev.sort_values("prioridad").groupby("url", sort=False).agg(medio=("medio", "first"), prioridad=("prioridad", "min"),
                                                                     celdas=("id_caso", "nunique")).reset_index()
    g = g.sort_values(["prioridad"], kind="stable")
    if medios:
        g = g[g.medio.isin(medios)]
    print(etiqueta, "URL:", len(g), g.prioridad.value_counts().to_dict(), g.medio.value_counts().to_dict(), flush=True)
    colas = collections.OrderedDict()
    for r in g.itertuples():
        colas.setdefault((r.prioridad, r.medio), []).append(r)
    rasp, filas, k = {}, [], 0
    usado0 = usadas_red() if PRESUPUESTO else 0
    agotado = False
    for prio in sorted({p for p, _ in colas}):
        if agotado:
            break
        qs = {m: list(v) for (p, m), v in colas.items() if p == prio}
        while any(qs.values()) and not agotado:
            for m in list(qs):
                if not qs[m]:
                    continue
                if PRESUPUESTO and usado0 + sum(x.n - x.n0 for x in rasp.values()) >= PRESUPUESTO:
                    print(etiqueta, "PRESUPUESTO agotado:", PRESUPUESTO, "peticiones de red en las tareas nac_", flush=True)
                    agotado = True; break
                r = qs[m].pop(0)
                if m not in rasp:
                    tope = int(len(g[g.medio == m]) * 1.15) + 15   # URL del plan del medio, mas robots.txt y reintentos
                    rasp[m] = raspador(f"nac_cuerpos{etiqueta}_{m}", tope=tope); rasp[m].n0 = rasp[m].n
                try:
                    d = rasp[m].bajar(r.url)
                except TopeAlcanzado as e:
                    print("TOPE", e, flush=True); qs[m] = []; continue
                filas.append(fila_de(r.url, m, r.prioridad, r.celdas, d, leidas))
                k += 1
                if k % 100 == 0:
                    pd.DataFrame(filas).reindex(columns=CAMPOS).to_csv(salida, index=False)
                    print(etiqueta, k, "de", len(g), "peticiones de red:", sum(x.n for x in rasp.values()), flush=True)
    out = pd.DataFrame(filas).reindex(columns=CAMPOS)
    PARTES.mkdir(exist_ok=True)
    for m, x in out.groupby("medio"):
        x.to_csv(PARTES / f"{etiqueta}_{m}.csv", index=False)
    if not medios:
        out.to_csv(salida, index=False)
    print(etiqueta, "listo:", len(out), "http:", out.http.value_counts().to_dict(), "peticiones de red de las tareas:",
          {m: x.n for m, x in rasp.items()}, flush=True)


def unir(etiquetas, salida):
    """Une las partes por medio de una o varias etiquetas (<anio>v10, <anio>_provisional, <anio>extra o pend<anio>) en el
    archivo del anio; una fila por URL. La columna plan dice de que lista salio la URL (la primera etiqueta manda: v10 antes que
    el emparejamiento provisional v9 y sus candidatas extra); la prioridad es la de esa lista."""
    tablas = []
    for orden, e in enumerate(etiquetas):
        for f in sorted(PARTES.glob(f"{e}_*.csv")):
            tablas.append(pd.read_csv(f).assign(plan=e, _orden=orden))
    out = pd.concat(tablas).sort_values(["_orden", "prioridad", "medio", "url"]).drop_duplicates("url", keep="first")
    out = out.reindex(columns=CAMPOS + ["plan"])
    out.to_csv(salida, index=False)
    print("unido", salida.name, len(out), "URL de", len(tablas), "partes", flush=True)


if __name__ == "__main__":
    medios = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--medios=")), None)
    if sys.argv[1] == "pend":
        if "--unir" in sys.argv:
            for anio in (2024, 2025): unir([f"pend{anio}"], INTER / f"cuerpos_{anio}.csv")
            sys.exit()
        leidas = leidas_v9()
        for anio, ev in plan_pend().items():
            bajar(f"pend{anio}", ev, leidas, INTER / f"cuerpos_{anio}.csv", medios)
    else:
        anio = int(sys.argv[1]); suf = "_provisional" if "--provisional" in sys.argv else ""
        if "--unir" in sys.argv:
            unir([f"{anio}v10", f"{anio}ampl", f"{anio}muestra", f"{anio}{suf}", f"{anio}extra"], INTER / f"cuerpos_{anio}.csv"); sys.exit()
        leidas = leidas_v9()
        if "--ampliadas" in sys.argv or "--muestra45" in sys.argv:
            cual, etq = ("corte3", "ampl") if "--ampliadas" in sys.argv else ("muestra", "muestra")
            for a, ev in plan_ampliadas(anio, cual).items():
                if len(ev):
                    bajar(f"{a}{etq}", ev, leidas, INTER / f"cuerpos_{a}.csv", medios or list(ev.medio.unique()))
            sys.exit()
        if "--v10" in sys.argv:
            for a, ev in plan_v10(anio).items():
                bajar(f"{a}v10", ev, leidas, INTER / f"cuerpos_{a}.csv", medios or list(ev.medio.unique()))
            sys.exit()
        if "--extra" in sys.argv:
            for a, ev in plan_extra(anio).items():
                bajar(f"{a}extra", ev, leidas, INTER / f"cuerpos_{a}extra.csv", medios or list(ev.medio.unique()))
            sys.exit()
        for a, ev in plan_anio(anio, suf).items():
            bajar(f"{a}{suf}", ev, leidas, INTER / f"cuerpos_{a}.csv", medios)
