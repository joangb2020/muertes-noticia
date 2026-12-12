# g06: lector B de la atribucion: modelo local qwen3:8b por Ollama, con los parametros del instrumento del proyecto
# (02_datos\scripts\codificacion_v10\b_modelo.py: temperatura 0, semilla 20261127, top_k 1, contexto 16 384,
# num_predict 900, razonamiento apagado, salida con esquema JSON). Ciego al lector A: recibe solo el texto de la nota
# con personas y lugares enmascarados (texto_m de la tabla de notas) y el grupo a codificar.
# Candado compartido con F14: <carpeta_de_estudios>\OLLAMA_EN_USO.lock. Si existe y no es de F15, sale sin hacer nada.
# Reanudable: cada salida cruda queda en LOCAL\b_crudo\<id_unidad>.json y no se repite.
# Uso: python -I -X utf8 g06_lector_modelo.py [max_unidades]
import os, sys, json, time, hashlib, pathlib, urllib.request, datetime as dt
import pandas as pd

MN = r"<raiz_de_trabajo>"
AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, os.path.join(MN, "exposicion_2026-12", "texto_nuevo"))
from comun_texto import cargar_notas  # noqa: E402

OLLAMA = "http://localhost:11434"
MODELO = "qwen3:8b"
OPCIONES = {"temperature": 0, "seed": 20261127, "num_ctx": 16384, "num_predict": 900, "top_k": 1}
CANDADO = AQUI.parent / "OLLAMA_EN_USO.lock"
ROTULO = "grupos_armados"
CRUDO = AQUI / "LOCAL" / "b_crudo"
CRUDO.mkdir(parents=True, exist_ok=True)
SISTEMA = (AQUI / "prompts" / "atrib_v1_sistema.md").read_text(encoding="utf-8")
ESQUEMA = json.loads((AQUI / "prompts" / "atrib_v1_esquema.json").read_text(encoding="utf-8"))
HUELLA = hashlib.sha1((SISTEMA + json.dumps(ESQUEMA, sort_keys=True) + json.dumps(OPCIONES, sort_keys=True)).encode()).hexdigest()[:10]
NOMBRES = {
    "Clan del Golfo": "Clan del Golfo (también llamado AGC, Autodefensas Gaitanistas de Colombia, EGC, Ejército Gaitanista de Colombia o Urabeños)",
    "ELN": "ELN (Ejército de Liberación Nacional)",
    "EMC": "Estado Mayor Central, EMC (disidencia de las FARC; incluye sus frentes y a alias Mordisco)",
    "EMBF": "Estado Mayor de Bloques y Frentes, EMBF (disidencia de las FARC de alias Calarcá)",
    "Segunda Marquetalia y CNEB": "Segunda Marquetalia o Coordinadora Nacional Ejército Bolivariano, CNEB (incluye Comandos de la Frontera)",
    "ACSN": "Autodefensas Conquistadoras de la Sierra Nevada, ACSN (Los Pachenca)",
    "Pepes y Costeños": "Los Pepes o Los Costeños (bandas del Atlántico)",
    "Shottas y Espartanos": "Los Shottas o Los Espartanos (bandas de Buenaventura)",
    "Tren de Aragua": "Tren de Aragua",
    "EPL o Pelusos": "EPL o Los Pelusos",
    "Los Caparros": "Los Caparros",
}
MAX_PALABRAS = 3000


def mensaje(nota, grupo):
    t = nota.texto_m
    pal = t.split()
    if len(pal) > MAX_PALABRAS:
        t = " ".join(pal[:MAX_PALABRAS]) + " (…)"
    return (f"NOTA DE PRENSA\nMedio: {nota.medio_nombre}\nFecha de publicación: {nota.fecha_publicacion}\n\n{t}\n\n"
            f"GRUPO A CODIFICAR: {NOMBRES[grupo]}\n\n"
            f"¿Qué relación establece la nota entre este grupo y el asesinato que reporta?")


def llamar(usuario):
    cuerpo = {"model": MODELO, "stream": False, "think": False, "format": ESQUEMA, "keep_alive": "30m", "options": OPCIONES,
              "messages": [{"role": "system", "content": SISTEMA}, {"role": "user", "content": usuario}]}
    req = urllib.request.Request(OLLAMA + "/api/chat", data=json.dumps(cuerpo).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=900) as r:
        out = json.load(r)
    txt = out.get("message", {}).get("content", "")
    try:
        js = json.loads(txt)
    except Exception:
        js = {"error": "json_invalido", "crudo": txt[:500]}
    js["_t"] = {"segundos": round(time.time() - t0, 2), "prompt_tokens": out.get("prompt_eval_count")}
    return js


def main():
    maxu = int(sys.argv[1]) if len(sys.argv) > 1 else 10 ** 9
    if CANDADO.exists() and ROTULO not in CANDADO.read_text(encoding="utf-8", errors="ignore"):
        print("candado ocupado por otro frente:", CANDADO.read_text(encoding="utf-8", errors="ignore")[:200])
        return 2
    CANDADO.write_text(f"{ROTULO} pid={os.getpid()} desde {dt.datetime.now().isoformat(timespec='seconds')}\n", encoding="utf-8")
    try:
        with urllib.request.urlopen(OLLAMA + "/api/tags", timeout=30) as r:
            dig = {m["name"]: m["digest"][:12] for m in json.load(r)["models"]}
        print("modelo", MODELO, dig.get(MODELO), "| huella de la instruccion", HUELLA)
        UN = pd.read_csv(AQUI / "LOCAL" / "unidades_atribucion_LOCAL.csv")
        N = cargar_notas().set_index("id_nota")
        hechas = 0
        for u in UN.itertuples():
            f = CRUDO / f"{u.id_unidad}.json"
            if f.exists():
                continue
            if hechas >= maxu:
                break
            js = llamar(mensaje(N.loc[u.id_nota], u.grupo_armado))
            js["_meta"] = {"id_unidad": u.id_unidad, "modelo": MODELO, "digest": dig.get(MODELO), "huella": HUELLA}
            f.write_text(json.dumps(js, ensure_ascii=False), encoding="utf-8")
            hechas += 1
            if hechas % 25 == 0:
                print(dt.datetime.now().strftime("%H:%M:%S"), "hechas", hechas, flush=True)
        print("terminado; nuevas:", hechas, "| total en disco:", len(list(CRUDO.glob("*.json"))))
    finally:
        if CANDADO.exists() and ROTULO in CANDADO.read_text(encoding="utf-8", errors="ignore"):
            CANDADO.unlink()
    return 0


if __name__ == "__main__":
    sys.exit(main())
