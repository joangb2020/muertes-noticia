# t_comun.py: carga comun del frente de texto. Solo lectura de la base (ruta como parametro), de notas.csv y de
# los cuerpos en cache (texto_LOCAL). Los nombres de la lista viven solo en memoria. Nada de lo que devuelve sale a disco
# salvo los agregados que escriben los guiones t1, t2 y t4 (con la regla de casillas de cinco o mas).
import argparse, csv, gzip, json, os, re, time, unicodedata, collections, hashlib

MN = r"D:\Maestria2024\Clases\Redes\Proyecto\MuertesNoticia"
INTER = os.path.join(MN, "02_datos", "intermedios")
CORPUS = os.path.join(INTER, "corpus_v10")
TEXTO = os.path.join(CORPUS, "texto_LOCAL")
AQUI = os.path.dirname(os.path.abspath(__file__))
BASE_POR_OMISION = os.path.join(MN, "02_datos", "base_v12_dirigida")
MIN_PALABRAS = 80          # nota con cuerpo (la del capitulo 6)
MIN_CASILLA = 5            # ninguna casilla agregada con menos de cinco casos
SEMILLA = 20261203


def argumentos(descripcion):
    a = argparse.ArgumentParser(description=descripcion)
    a.add_argument("--base", default=BASE_POR_OMISION, help="carpeta de la base (pares_v10.csv, victimas_v10.csv, medios_v10.csv)")
    a.add_argument("--universo", default="nucleo", choices=["nucleo", "todo"],
                   help="nucleo: once medios nacionales, 2024 y 2025; todo: 2022 a 2026, las dos capas, sin Pulzo")
    a.add_argument("--salida", default=None, help="carpeta de salida (por omision resultados/<base>/<universo>)")
    a.add_argument("--corte", type=int, default=None,
                   help="solo t4: medios minimos de una victima muy cubierta (por omision, la regla del decil); E17B, 5 dic")
    return a.parse_args()


def carpeta_salida(args):
    d = args.salida or os.path.join(AQUI, "resultados", os.path.basename(os.path.normpath(args.base)), args.universo)
    os.makedirs(d, exist_ok=True)
    return d


def sha256(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def leer_csv(ruta, intentos=5):
    for k in range(intentos):          # notas.csv lo puede estar reescribiendo otro proceso
        try:
            with open(ruta, encoding="utf-8", newline="") as f:
                return list(csv.DictReader(f))
        except (PermissionError, OSError):
            time.sleep(2)
    raise RuntimeError("no se pudo leer " + ruta)


def norm(s):
    """minusculas, sin tildes (la enie pasa a n), solo letras y digitos separados por un espacio"""
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", s)).strip()


def texto_nota(idn):
    f = os.path.join(TEXTO, idn[:2], idn + ".json.gz")
    if not os.path.exists(f):
        return None
    with gzip.open(f, "rt", encoding="utf-8") as g:
        d = json.load(g)
    cuerpo = [p.get("t", "") for p in (d.get("parrafos") or []) if p.get("papel") == "cuerpo" and (p.get("t") or "").strip()]
    return {"titulo": d.get("titulo") or "", "entradilla": d.get("descripcion") or "", "parrafos": cuerpo,
            "de_pago": int(d.get("de_pago") or 0), "solo_titular": int(d.get("solo_titular") or 0)}


def cargar(args):
    """Pares localizados del universo (codigo final 1 y dentro de la ventana), con victima, hecho y metadatos de la nota."""
    t0 = time.time()
    base = args.base
    V = {r["id_victima"]: r for r in leer_csv(os.path.join(base, "victimas_v10.csv"))}
    M = {r["medio"]: r for r in leer_csv(os.path.join(base, "medios_v10.csv"))}
    P = leer_csv(os.path.join(base, "pares_v10.csv"))
    once = {m for m, r in M.items() if r["marco"] == "once medios"}
    if args.universo == "nucleo":
        dentro = lambda r: r["medio"] in once and r["anio"] in ("2024", "2025") and r["capa"] == "nacional"
        vict_marco = {v for v, r in V.items() if r["anio"] in ("2024", "2025")}
        medios_marco = sorted(once)
    else:
        dentro = lambda r: r["medio"] != "pulzo"
        vict_marco = set(V)
        medios_marco = sorted(m for m in M if m != "pulzo")
    pares = [r for r in P if r["codigo_final"] == "1" and r["fuera_ventana"] != "1" and dentro(r)]
    N = {r["id_nota"]: r for r in leer_csv(os.path.join(CORPUS, "notas.csv"))}
    for r in pares:
        v = V[r["id_victima"]]
        r["id_hecho"] = v["id_hecho"]; r["rol"] = "Firmante" if v["rol"].startswith("F") else "Lider"
        r["victimas_hecho"] = int(float(v["victimas_hecho"] or 1))
        r["via"] = "ampliada" if r["tipo"] == "ampliada" else (r["regla"] if r["regla"] in ("N", "P", "R") else "otra")
    notas = {}
    for r in pares:
        n = r["id_nota"]
        if n not in notas:
            meta = N.get(n, {})
            notas[n] = {"medio": r["medio"], "anio": r["anio"], "capa": r["capa"], "victimas": set(), "hechos": set(),
                        "autor": meta.get("autor", ""), "fecha": meta.get("fecha_publicacion", "") or r.get("fecha_publicacion", ""),
                        "formato": meta.get("formato_url", ""), "de_pago_meta": meta.get("de_pago", ""),
                        "solo_titular_meta": meta.get("solo_titular", "")}
        notas[n]["victimas"].add(r["id_victima"]); notas[n]["hechos"].add(r["id_hecho"])
    sin_texto = 0
    for n, x in notas.items():
        t = texto_nota(n)
        if t is None:
            sin_texto += 1
            t = {"titulo": "", "entradilla": "", "parrafos": [], "de_pago": 0, "solo_titular": 1}
        x.update(t)
        x["palabras"] = sum(len(p.split()) for p in t["parrafos"])
        x["con_cuerpo"] = x["palabras"] >= MIN_PALABRAS
    entradas = {k: sha256(os.path.join(base, k)) for k in ("pares_v10.csv", "victimas_v10.csv")}
    info = {"base": os.path.basename(os.path.normpath(base)), "universo": args.universo, "entradas_sha256": entradas,
            "pares_localizados": len(pares), "notas": len(notas), "notas_sin_archivo_de_texto": sin_texto,
            "notas_con_cuerpo": sum(x["con_cuerpo"] for x in notas.values()),
            "victimas_del_marco": len(vict_marco), "victimas_con_nota": len({r["id_victima"] for r in pares}),
            "celdas_con_nota": len({(r["id_victima"], r["medio"]) for r in pares}),
            "segundos_carga": round(time.time() - t0, 1)}
    return {"V": V, "M": M, "pares": pares, "notas": notas, "vict_marco": vict_marco, "medios_marco": medios_marco, "info": info}


def nombres_lista():
    """id -> (nombre, seudonimo), solo en memoria"""
    out = {}
    for r in leer_csv(os.path.join(INTER, "victimas_nombres_LOCAL.csv")):
        out[r["id"]] = (r.get("nombre") or "", r.get("seudonimo") or "")
    return out


def casilla(n):
    """conteo publicable: None si es menor que el minimo"""
    return int(n) if n >= MIN_CASILLA else None


def escribir_json(ruta, obj):
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1, default=lambda o: round(float(o), 4) if hasattr(o, "__float__") else str(o))


def escribir_csv(ruta, filas, columnas):
    prohibidas = {"id", "id_victima", "id_nota", "id_hecho", "url", "titulo", "nombre", "municipio", "fecha", "iniciales"}
    assert not (set(columnas) & prohibidas), "columna prohibida en una salida agregada"
    with open(ruta, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columnas, extrasaction="ignore")
        w.writeheader()
        for r in filas:
            w.writerow(r)
