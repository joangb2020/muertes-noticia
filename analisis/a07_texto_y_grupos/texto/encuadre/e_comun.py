# e_comun.py: rutas, universo, huellas, llamada a Ollama y cache de respuestas crudas del encuadre (e_v1).
# El texto de las notas y los nombres viven solo en memoria y en la cache local (crudo_LOCAL, que guarda las respuestas
# del modelo: solo codigos y numeros de parrafo, sin citas). Nada de esto se redistribuye.
import argparse, hashlib, json, os, sys, time, urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
TEXTO_DIR = os.path.dirname(AQUI)                       # 04_analisis\v12\texto (t_comun.py)
sys.path.insert(0, TEXTO_DIR)
import t_comun                                          # noqa: E402

MN = t_comun.MN
BASE_POR_OMISION = os.path.join(MN, "02_datos", "base_v12_ampliada")
VERSION = "e_v1"
CONGELADO = os.path.join(AQUI, "congelado", VERSION)
CRUDO = os.path.join(AQUI, "crudo_LOCAL")
OLLAMA = "http://localhost:11434"
MODELO = "qwen3:8b"
SEMILLA = 20261203
OPCIONES = {"temperature": 0, "seed": SEMILLA, "num_ctx": 16384, "num_predict": 600, "top_k": 1}
# num_predict subio de 300 a 600 tras el piloto (formato): la salida de A llegaba a 298 fichas, al borde del corte.
PASADAS = ("A", "B")


def sha256_texto(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def sha256_archivo(ruta):
    with open(ruta, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def huella_de(sistema, esquema, opciones, modelo, sha_mensaje, pasada):
    s = "\n".join([VERSION, pasada, sistema, json.dumps(esquema, sort_keys=True, ensure_ascii=False),
                   json.dumps(opciones, sort_keys=True), modelo, sha_mensaje])
    return sha256_texto(s)[:12]


def cargar_congelado():
    """Lee los archivos congelados y comprueba que e_mensaje.py y las opciones no cambiaron desde que se congelaron."""
    h = json.load(open(os.path.join(CONGELADO, "HUELLAS.json"), encoding="utf-8"))
    sha_msg_actual = sha256_archivo(os.path.join(AQUI, "e_mensaje.py"))
    if sha_msg_actual != h["sha256_e_mensaje"]:
        raise SystemExit("e_mensaje.py cambio desde el congelado: correr e_congelar.py de nuevo")
    if h["opciones"] != OPCIONES or h["modelo"] != MODELO:
        raise SystemExit("opciones o modelo distintos de los congelados: correr e_congelar.py de nuevo")
    ver = {}
    for p in PASADAS:
        sis = open(os.path.join(CONGELADO, f"sistema_{p}.md"), encoding="utf-8").read()
        esq = json.load(open(os.path.join(CONGELADO, f"esquema_{p}.json"), encoding="utf-8"))
        hu = huella_de(sis, esq, OPCIONES, MODELO, sha_msg_actual, p)
        if hu != h["huellas"][p]:
            raise SystemExit(f"huella de la pasada {p} distinta de la congelada")
        ver[p] = {"pasada": p, "sistema": sis, "esquema": esq, "huella": hu}
    return ver, h


def universo(base):
    """Pares nota por victima del nucleo con codigo final 1 y cuerpo de 80 palabras o mas, ordenados por un barajado fijo
    de las notas (los primeros k son una muestra al azar) con las victimas de una nota seguidas (reusa la cache de Ollama)."""
    D = t_comun.cargar(argparse.Namespace(base=base, universo="nucleo"))
    N = D["notas"]
    vistos, pares = set(), []
    for r in D["pares"]:
        k = (r["id_nota"], r["id_victima"])
        if k in vistos or not N[r["id_nota"]]["con_cuerpo"]:
            continue
        vistos.add(k)
        pares.append({"id_nota": r["id_nota"], "id_victima": r["id_victima"], "medio": r["medio"], "anio": r["anio"],
                      "rol": r["rol"], "id_hecho": r["id_hecho"], "victimas_hecho": r["victimas_hecho"]})
    orden = lambda p: (sha256_texto(f"{SEMILLA}:{p['id_nota']}"), p["id_victima"])
    pares.sort(key=orden)
    return pares, D


def ruta_crudo(ver, p):
    d = os.path.join(CRUDO, f"{ver['pasada']}_{ver['huella']}")
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, f"{p['id_nota']}__{p['id_victima']}.json")


def leer_crudo(ver, p):
    f = ruta_crudo(ver, p)
    if not os.path.exists(f):
        return None
    try:
        return json.load(open(f, encoding="utf-8"))
    except Exception:
        return None


def validar(js, esquema):
    if not isinstance(js, dict):
        return ["no_es_objeto"]
    prob = []
    for k in esquema["required"]:
        if k not in js:
            prob.append(f"falta:{k}")
    for k, d in esquema["properties"].items():
        if k not in js:
            continue
        v = js[k]
        if d["type"] == "string" and v not in d.get("enum", [v]):
            prob.append(f"fuera_de_escala:{k}")
        if d["type"] == "boolean" and not isinstance(v, bool):
            prob.append(f"no_booleano:{k}")
        if d["type"] == "integer" and (not isinstance(v, int) or isinstance(v, bool)):
            prob.append(f"no_entero:{k}")
    return prob


def llamar(ver, usuario, reintentos=2):
    cuerpo = {"model": MODELO, "stream": False, "think": False, "format": ver["esquema"], "keep_alive": "60m",
              "options": OPCIONES,
              "messages": [{"role": "system", "content": ver["sistema"]}, {"role": "user", "content": usuario}]}
    datos = json.dumps(cuerpo).encode("utf-8")
    t0 = time.time()
    out, err = None, None
    for k in range(reintentos + 1):
        t0 = time.time()
        try:
            req = urllib.request.Request(OLLAMA + "/api/chat", data=datos, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=900) as r:
                out = json.load(r)
            break
        except Exception as e:
            err = str(e)[:200]
            time.sleep(10)
    if out is None:
        return {"error": "llamada:" + (err or ""), "segundos": round(time.time() - t0, 2)}
    txt = out.get("message", {}).get("content", "") or ""
    res = {"crudo": txt, "done_reason": out.get("done_reason"),
           "t": {"segundos": round(time.time() - t0, 2), "prompt_tokens": out.get("prompt_eval_count"),
                 "salida_tokens": out.get("eval_count"),
                 "prompt_s": round((out.get("prompt_eval_duration") or 0) / 1e9, 2),
                 "salida_s": round((out.get("eval_duration") or 0) / 1e9, 2)}}
    if not txt.strip():
        res["error"] = "vacia"
        return res
    try:
        res["codigos"] = json.loads(txt)
    except Exception:
        res["error"] = "cortada" if out.get("done_reason") == "length" else "json_invalido"
        return res
    prob = validar(res["codigos"], ver["esquema"])
    if prob:
        res["error"] = "formato"; res["problemas"] = prob
    return res


def digest_modelo():
    try:
        with urllib.request.urlopen(OLLAMA + "/api/tags", timeout=30) as r:
            for m in json.load(r)["models"]:
                if m["name"] == MODELO:
                    return m["digest"][:12]
    except Exception:
        pass
    return ""
