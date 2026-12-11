# b_modelo.py: codificador B (modelo de lenguaje local por Ollama). Ciego al codificador A, al instrumento y a su regla:
# solo recibe el texto limpio de la nota y la ficha de la victima (con las otras victimas cercanas para desambiguar).
# Determinista: temperatura 0, semilla fija, modo de razonamiento apagado, salida JSON con esquema. Cada salida cruda se
# guarda en codificacion_v10\b_crudo_LOCAL\<version>\ (puede traer citas y nombres: no se redistribuye).
import json, time, hashlib, pathlib, urllib.request
import pandas as pd
from cv_comun import AQUI, COD, SEMILLA, norm, leer_texto

OLLAMA = "http://localhost:11434"
PROMPTS = AQUI / "prompts"
OPCIONES = {"temperature": 0, "seed": SEMILLA, "num_ctx": 16384, "num_predict": 900, "top_k": 1}
MAX_PALABRAS = 6500            # por encima, recorte por parrafos enteros (se registra)
ROL_LISTA = {"Líder": "líder social o defensor de derechos humanos", "Firmante": "firmante del Acuerdo de Paz (excombatiente)"}


def cargar_version(v="b_v1"):
    sistema = (PROMPTS / f"{v}_sistema.md").read_text(encoding="utf-8")
    esquema = json.loads((PROMPTS / f"{v}_esquema.json").read_text(encoding="utf-8"))
    cfg = PROMPTS / f"{v}_config.json"
    plantilla = json.loads(cfg.read_text(encoding="utf-8"))["plantilla"] if cfg.exists() else "usuario_v1"
    huella = hashlib.sha1((sistema + json.dumps(esquema, sort_keys=True) + json.dumps(OPCIONES, sort_keys=True) + plantilla).encode()).hexdigest()[:10]
    return {"version": v, "sistema": sistema, "esquema": esquema, "huella": huella, "plantilla": plantilla}


def digest_modelo(modelo):
    with urllib.request.urlopen(OLLAMA + "/api/tags", timeout=30) as r:
        for m in json.load(r)["models"]:
            if m["name"] == modelo:
                return m["digest"][:12]
    return ""


def recortar(parrafos, claves):
    """Si la nota es muy larga: titular aparte, dos primeros parrafos y los que traen una clave (nombre, municipio, verbo de
    atribucion), hasta MAX_PALABRAS. Devuelve (lista de (indice, texto)), indices omitidos."""
    tot = sum(len(t.split()) for _, t in parrafos)
    if tot <= MAX_PALABRAS:
        return parrafos, []
    sel, n = [], 0
    for k, (i, t) in enumerate(parrafos):
        nt = norm(t)
        if k < 2 or any(c in nt for c in claves):
            if n + len(t.split()) > MAX_PALABRAS:
                continue
            sel.append((i, t)); n += len(t.split())
    omit = [i for i, _ in parrafos if i not in {j for j, _ in sel}]
    return sel, omit


def mensaje_usuario(nota, vic, otras, claves, plantilla="usuario_v1"):
    if plantilla == "usuario_v2":
        return mensaje_usuario_v2(nota, vic, otras, claves)
    return mensaje_usuario_v1(nota, vic, otras, claves)


def _nota_lineas(nota, claves):
    cuerpo = [(i + 1, p["t"]) for i, p in enumerate(nota.get("parrafos", [])) if p.get("papel") in ("cuerpo", "pie")]
    papel = {i + 1: p.get("papel") for i, p in enumerate(nota.get("parrafos", []))}
    sel, omit = recortar(cuerpo, claves)
    lin = ["NOTA DE PRENSA", f"Medio: {nota.get('medio_nombre', nota.get('medio', ''))}",
           f"Fecha de publicación: {nota.get('fecha_publicacion') or 'desconocida'}",
           f"[0] Titular: {nota.get('titulo', '')}"]
    if nota.get("descripcion"):
        lin.append(f"    Entradilla: {nota['descripcion']}")
    for i, t in sel:
        lin.append(f"[{i}] {'(pie de foto) ' if papel.get(i) == 'pie' else ''}{t}")
    if omit:
        lin.append(f"(Se omitieron {len(omit)} párrafos largos sin relación aparente.)")
    if nota.get("solo_titular"):
        lin.append("(Nota de pago: por regla del proyecto solo se usan el titular y la entradilla; el cuerpo no se lee.)")
    return lin, {"truncado": int(bool(omit)), "parrafos_omitidos": len(omit), "palabras_enviadas": sum(len(t.split()) for _, t in sel)}


def mensaje_usuario_v2(nota, vic, otras, claves):
    """v2: la nota; luego las otras victimas (marcando las del mismo hecho); al final, aparte, la victima a codificar."""
    lin, info = _nota_lineas(nota, claves)
    hecho = otras[otras.id_hecho == vic.get("id_hecho")] if "id_hecho" in otras.columns else otras.iloc[0:0]
    if len(otras):
        lin += ["", "OTRAS VÍCTIMAS DE LA LISTA EN EL MISMO DEPARTAMENTO, 30 DÍAS ANTES O DESPUÉS (NO son la víctima a codificar):"]
        for o in otras.itertuples():
            marca = " [murió en el mismo hecho que la víctima a codificar]" if o.id in set(hecho.id) else ""
            lin.append(f"- {o.nombre}, {o.municipio}, {pd.Timestamp(o.fecha).date()}, {ROL_LISTA.get(o.rol, o.rol).split(' (')[0]}{marca}")
    lin += ["", "VÍCTIMA A CODIFICAR (ficha de la lista de Indepaz)", f"Nombre: {vic['nombre']}"]
    if isinstance(vic.get("seudonimo"), str) and vic["seudonimo"].strip():
        lin.append(f"También conocido como: {vic['seudonimo']}")
    lin += [f"Rol en la lista: {ROL_LISTA.get(vic['rol'], vic['rol'])}",
            f"Sector: {vic.get('sector_indepaz') if isinstance(vic.get('sector_indepaz'), str) else vic.get('sector', '')}",
            f"Municipio: {vic['municipio']} (departamento de {vic['departamento']})",
            f"Fecha del hecho: {pd.Timestamp(vic['fecha']).date()}"]
    if len(hecho):
        lin.append(f"Murió en un mismo hecho con {len(hecho)} víctima(s) más de la lista (marcadas arriba).")
    lin += ["", f"Codifica la relación entre esta nota y la víctima a codificar: {vic['nombre']}."]
    return "\n".join(lin), info


def mensaje_usuario_v1(nota, vic, otras, claves):
    """nota: dict de texto limpio (titulo, descripcion, parrafos [{t, papel}], medio, fecha); vic: fila de victima;
    otras: DataFrame de otras victimas cercanas. Devuelve (texto, info de recorte)."""
    cuerpo = [(i + 1, p["t"]) for i, p in enumerate(nota.get("parrafos", [])) if p.get("papel") in ("cuerpo", "pie")]
    papel = {i + 1: p.get("papel") for i, p in enumerate(nota.get("parrafos", []))}
    sel, omit = recortar(cuerpo, claves)
    lin = ["NOTA DE PRENSA", f"Medio: {nota.get('medio_nombre', nota.get('medio', ''))}",
           f"Fecha de publicación: {nota.get('fecha_publicacion') or 'desconocida'}",
           f"[0] Titular: {nota.get('titulo', '')}"]
    if nota.get("descripcion"):
        lin.append(f"    Entradilla: {nota['descripcion']}")
    for i, t in sel:
        lin.append(f"[{i}] {'(pie de foto) ' if papel.get(i) == 'pie' else ''}{t}")
    if omit:
        lin.append(f"(Se omitieron {len(omit)} párrafos largos sin relación aparente.)")
    lin += ["", "FICHA DE LA VÍCTIMA (lista de Indepaz)", f"Nombre: {vic['nombre']}"]
    if isinstance(vic.get("seudonimo"), str) and vic["seudonimo"].strip():
        lin.append(f"También conocido como: {vic['seudonimo']}")
    lin += [f"Rol en la lista: {ROL_LISTA.get(vic['rol'], vic['rol'])}",
            f"Sector: {vic.get('sector_indepaz') if isinstance(vic.get('sector_indepaz'), str) else vic.get('sector', '')}",
            f"Municipio: {vic['municipio']} (departamento de {vic['departamento']})",
            f"Fecha del hecho: {pd.Timestamp(vic['fecha']).date()}"]
    if len(otras):
        lin.append("Otras víctimas de la lista en el mismo departamento entre 30 días antes y 30 días después (no confundir):")
        for o in otras.itertuples():
            lin.append(f"- {o.nombre}, {o.municipio}, {pd.Timestamp(o.fecha).date()}, {ROL_LISTA.get(o.rol, o.rol).split(' (')[0]}")
    lin += ["", "Codifica la relación entre esta nota y esta víctima según el libro de códigos."]
    return "\n".join(lin), {"truncado": int(bool(omit)), "parrafos_omitidos": len(omit), "palabras_enviadas": sum(len(t.split()) for _, t in sel)}


def llamar(ver, modelo, usuario, opciones=None, pensar=False, reintentos=2):
    cuerpo = {"model": modelo, "stream": False, "think": pensar, "format": ver["esquema"], "keep_alive": "60m",
              "options": dict(OPCIONES, **(opciones or {})),
              "messages": [{"role": "system", "content": ver["sistema"]}, {"role": "user", "content": usuario}]}
    datos = json.dumps(cuerpo).encode("utf-8")
    for k in range(reintentos + 1):
        t0 = time.time()
        try:
            req = urllib.request.Request(OLLAMA + "/api/chat", data=datos, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=900) as r:
                out = json.load(r)
            break
        except Exception as e:
            if k == reintentos:
                return {"error": str(e)[:200], "segundos": round(time.time() - t0, 2)}
            time.sleep(5)
    txt = out.get("message", {}).get("content", "")
    try:
        js = json.loads(txt)
    except Exception:
        js = {"error": "json_invalido", "crudo": txt[:2000]}
    js["_t"] = {"segundos": round(time.time() - t0, 2), "prompt_tokens": out.get("prompt_eval_count"), "salida_tokens": out.get("eval_count"),
                "prompt_s": round((out.get("prompt_eval_duration") or 0) / 1e9, 2), "salida_s": round((out.get("eval_duration") or 0) / 1e9, 2)}
    return js


def validar(js, esquema):
    """Comprueba requeridos y enumeraciones. Devuelve lista de problemas (vacia si esta bien)."""
    p = []
    if "error" in js:
        return [js["error"]]
    for k in esquema["required"]:
        if k not in js:
            p.append(f"falta {k}")
    for k, d in esquema["properties"].items():
        if k in js and "enum" in d and js[k] not in d["enum"]:
            p.append(f"{k} fuera de la escala: {js[k]}")
    return p


def archivo_crudo(ver, modelo, idn, idv):
    d = COD / "b_crudo_LOCAL" / f"{ver['version']}_{ver['huella']}_{modelo.replace(':', '-')}"
    d.mkdir(parents=True, exist_ok=True)
    return d / f"{idn[:16]}_{idv}.json"
