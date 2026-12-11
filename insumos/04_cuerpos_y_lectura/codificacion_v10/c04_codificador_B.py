# c04_codificador_B.py: corre el codificador B (b_modelo.py) sobre una lista de pares nota y victima.
# Ciego: no lee ni recibe el codigo A, la regla del instrumento ni ninguna columna de la lista de pares salvo los ids.
# Orden: notas barajadas con semilla fija; los pares de una misma nota van seguidos (Ollama reutiliza el prefijo del texto).
# Reanudable: cada par se guarda crudo en b_crudo_LOCAL\<version>_<huella>_<modelo>\ y no se vuelve a pedir.
# Texto: el limpio del corpus v10 (texto_LOCAL); si falta, el de la cache de la v9 limpiado con las mismas reglas
# (fuente_texto = cache_v9).
# Uso: python -I c04_codificador_B.py <pares.csv> <salida.csv> [--modelo qwen3:8b] [--version b_v1] [--max N]
import sys, json, time, hashlib
sys.path.insert(0, __import__("pathlib").Path(__file__).resolve().parent.as_posix())
import numpy as np, pandas as pd
from cv_comun import SEMILLA, MEDIO_HOST, norm, leer_texto, cargar_victimas, v9_cache, id_nota
import b_modelo as B
from limpieza import etiquetar

NOMBRE_MEDIO = {"espectador": "El Espectador", "caracol": "Caracol Radio", "infobae": "Infobae", "blu": "Blu Radio", "cambio": "Cambio",
                "pulzo": "Pulzo", "heraldo": "El Heraldo", "vanguardia": "Vanguardia", "lasilla": "La Silla Vacía", "las2orillas": "Las2orillas",
                "colombiainforma": "Colombia Informa", "verdadabierta": "Verdad Abierta", "laultima": "La Última",
                "laopinion": "La Opinión", "lanacion": "La Nación", "minuto30": "Minuto30", "proclama": "Proclama del Cauca",
                "radionacional": "Radio Nacional", "periodicodelmeta": "Periódico del Meta", "choco7dias": "Chocó 7 Días"}
VERBOS = ["dijo", "denunci", "segun", "inform", "senal", "asegur", "rechaz", "indic", "afirm", "manifest", "explic", "comunicado"]
_V9 = None


INVERTIR = False               # recorre la lista al reves (segunda cola sobre la misma lista; la cache evita repetir)
PREFERIR_V9 = False            # solo para iterar la instruccion en desarrollo con un texto fijo (--texto v9)


def texto_nota(idn):
    global _V9
    t = None if PREFERIR_V9 else leer_texto(idn)
    if t is not None:
        return t
    if _V9 is None:
        _V9 = {id_nota(x["url"]): x for _, _, x in v9_cache()}
    x = _V9.get(idn)
    if x is None:
        return None
    return {"id_nota": idn, "url": x["url"], "medio": x.get("medio", ""), "titulo": x.get("titulo") or x.get("h1") or "",
            "descripcion": x.get("descripcion", ""), "fecha_publicacion": (x.get("publicado") or "")[:10],
            "parrafos": etiquetar(x.get("parrafos", []), x.get("autor", ""), x.get("img_pie", "")), "fuente_texto": "cache_v9"}


def otras_victimas(V, vic, k=12):
    o = V[(V.departamento == vic["departamento"]) & (V.id != vic["id"]) & ((V.fecha - vic["fecha"]).abs() <= pd.Timedelta(days=30))].copy()
    o["d"] = (o.fecha - vic["fecha"]).abs()
    return o.sort_values("d").head(k)


def codigo_final_B(js):
    """Regla de consistencia declarada: ningun 1 sin el nombre de la victima.
    Un 1 de B con nombra = "no" (cobertura colectiva o identificacion solo por lugar y fecha) pasa a X, que va a lectura humana."""
    c = js.get("codigo", "")
    return "X" if c == "1" and js.get("nombra") == "no" else c


def aplanar(js):
    voces = js.get("voces") or []
    return {"codigo_B": codigo_final_B(js), "B_codigo_crudo": js.get("codigo", ""),
            "B_regla_sin_nombre": int(js.get("codigo") == "1" and js.get("nombra") == "no"),
            "B_ficha_mismo_hecho": js.get("ficha_mismo_hecho", ""), "B_nombra": js.get("nombra", ""), "B_parrafo": js.get("parrafo", ""),
            "B_trata_muerte": js.get("trata_muerte", ""), "B_otras_victimas": js.get("otras_victimas", ""),
            "B_rol_nombrado": js.get("rol_nombrado", ""), "B_responsable": js.get("responsable", ""), "B_atribuye": js.get("atribuye", ""),
            "B_voces": ";".join(sorted({f"{v.get('fuente')}:{v.get('tipo')}" for v in voces if isinstance(v, dict)})),
            "B_estigma": js.get("estigma", ""), "B_quien_estigma": js.get("quien_estigma", ""), "B_agencia": js.get("agencia", ""),
            "B_organizacion_social": int(bool(str(js.get("organizacion_social") or "").strip())),
            "B_hecho_colectivo": js.get("hecho_colectivo", ""), "B_replica_agencia": js.get("replica_agencia", ""), "B_formato": js.get("formato", ""),
            "B_es_otra_victima": js.get("es_otra_victima", ""), "B_apellido_coincide": js.get("apellido_coincide", "")}


def correr(P, salida, modelo="qwen3:8b", version="b_v1", maximo=None, opciones=None, pensar=False, etiqueta=""):
    V = cargar_victimas()
    ver = B.cargar_version(version); dig = B.digest_modelo(modelo)
    P = P.drop_duplicates(["id_nota", "id_victima"])
    notas = P.id_nota.drop_duplicates().to_numpy().copy()
    np.random.default_rng(SEMILLA).shuffle(notas)
    orden = {n: k for k, n in enumerate(notas)}
    P = P.assign(_o=P.id_nota.map(orden)).sort_values(["_o", "id_victima"], ascending=not INVERTIR)
    if maximo:
        P = P.head(maximo)
    filas, t0, nuevos = [], time.time(), 0
    for k, r in enumerate(P.itertuples()):
        fa = B.archivo_crudo(ver, modelo + etiqueta, r.id_nota, r.id_victima)
        nota = texto_nota(r.id_nota)
        if nota is None or r.id_victima not in V.index:
            filas.append({"id_nota": r.id_nota, "id_victima": r.id_victima, "codigo_B": "", "B_problemas": "sin_texto"}); continue
        vic = V.loc[r.id_victima]
        nota = dict(nota, medio_nombre=NOMBRE_MEDIO.get(nota.get("medio", ""), nota.get("medio", "")))
        claves = [t for t in norm(vic["nombre"]).split() if len(t) > 3] + [norm(vic["municipio"])] + VERBOS
        msg, info = B.mensaje_usuario(nota, vic, otras_victimas(V, vic), claves, ver["plantilla"])
        sha = hashlib.sha1(msg.encode()).hexdigest()[:12]
        g = json.loads(fa.read_text(encoding="utf-8")) if fa.exists() else None
        if g is None or g["entrada"].get("mensaje_sha1") != sha or "error" in g["salida"]:   # el texto cambio o hubo error: se vuelve a pedir
            js = B.llamar(ver, modelo, msg, opciones=opciones, pensar=pensar)
            g = {"entrada": {"id_nota": r.id_nota, "id_victima": r.id_victima, "version": ver["version"], "huella": ver["huella"], "modelo": modelo,
                             "digest": dig, "fuente_texto": nota.get("fuente_texto", ""), "mensaje_sha1": sha, **info},
                 "salida": js}
            fa.write_text(json.dumps(g, ensure_ascii=False), encoding="utf-8")
            nuevos += 1
            if nuevos % 25 == 0:
                print(time.strftime("%H:%M:%S"), f"{k + 1}/{len(P)} pares; {nuevos} nuevos; {(time.time() - t0) / nuevos:.1f} s por par", flush=True)
        js, e = g["salida"], g["entrada"]
        filas.append({"id_nota": r.id_nota, "id_victima": r.id_victima, **aplanar(js), "B_problemas": "|".join(B.validar(js, ver["esquema"])),
                      "B_segundos": js.get("_t", {}).get("segundos", ""), "B_prompt_tokens": js.get("_t", {}).get("prompt_tokens", ""),
                      "B_salida_tokens": js.get("_t", {}).get("salida_tokens", ""), "B_version": e["version"], "B_huella": e["huella"],
                      "B_modelo": e["modelo"], "B_digest": e["digest"], "fuente_texto": e["fuente_texto"], "B_truncado": e.get("truncado", 0)})
    out = pd.DataFrame(filas)
    out.to_csv(salida, index=False)
    return out


if __name__ == "__main__":
    a = sys.argv
    op = lambda n, d=None: a[a.index(n) + 1] if n in a else d
    P = pd.read_csv(a[1], dtype=str)
    INVERTIR = "--invertir" in a
    if op("--texto") == "v9":
        PREFERIR_V9 = True
    if op("--particion"):
        P = P[P.particion == op("--particion")]
    if op("--muestra"):                                  # muestra aleatoria de notas (semilla fija), p. ej. para comparar modelos
        notas = P.id_nota.drop_duplicates().sample(frac=1, random_state=SEMILLA).head(int(op("--muestra")))
        P = P[P.id_nota.isin(notas)]
    pensar = op("--pensar", False)                       # algunos modelos locales no apagan el razonamiento: acepta "low", "medium" o "high"
    out = correr(P, a[2], modelo=op("--modelo", "qwen3:8b"), version=op("--version", "b_v1"), maximo=int(op("--max", 0)) or None,
                 pensar=pensar)
    print(out.codigo_B.value_counts().to_dict(), "problemas:", int((out.B_problemas.fillna("") != "").sum()))
