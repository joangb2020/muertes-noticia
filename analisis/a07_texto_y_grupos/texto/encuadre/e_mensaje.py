# e_mensaje.py: arma el mensaje de usuario del encuadre (e_v1) a partir del texto de la nota en la cache local y del
# nombre de la persona. Sin ficha de la lista: ni rol, ni municipio, ni fecha, ni medio, ni Indepaz.
# A: titular y entradilla con [0], parrafos numerados desde [1]. B: los mismos parrafos sin numero, separados por una
# linea en blanco. El recorte de notas muy largas es el mismo en las dos (parrafos enteros, como b_modelo.py).
# La huella de este archivo entra en la huella del mensaje: cualquier cambio aqui obliga a congelar de nuevo.
import gzip, json, os, re, unicodedata

MAX_PALABRAS = 6500
CLAVES_FIJAS = ["asesin", "atribu", "responsab", "autor", "captur", "disidenc", "eln", "clan del golfo", "grupo armado",
                "sicari", "hombres armados", "fiscal", "lider", "firmante"]


def norm(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", s)).strip()


def leer_nota(ruta_texto, idn):
    f = os.path.join(ruta_texto, idn[:2], idn + ".json.gz")
    if not os.path.exists(f):
        return None
    with gzip.open(f, "rt", encoding="utf-8") as g:
        return json.load(g)


def _parrafos(d):
    return [(p.get("papel"), (p.get("t") or "").strip()) for p in (d.get("parrafos") or [])
            if p.get("papel") in ("cuerpo", "pie") and (p.get("t") or "").strip()]


def _recortar(parrafos, claves):
    tot = sum(len(t.split()) for _, t in parrafos)
    if tot <= MAX_PALABRAS:
        return list(range(len(parrafos))), 0
    sel, n = [], 0
    for k, (_, t) in enumerate(parrafos):
        nt = norm(t)
        if k < 2 or any(c in nt for c in claves):
            if n + len(t.split()) > MAX_PALABRAS:
                continue
            sel.append(k); n += len(t.split())
    return sel, len(parrafos) - len(sel)


def mensaje(d, nombre, seudonimo, pasada):
    """d: json de la nota; devuelve (texto, info). El nombre solo vive en memoria y en el mensaje."""
    pars = _parrafos(d)
    claves = [w for w in norm(nombre).split() if len(w) >= 4] + CLAVES_FIJAS
    sel, omitidos = _recortar(pars, claves)
    titulo = (d.get("titulo") or "").strip()
    entr = (d.get("descripcion") or "").strip()
    persona = nombre + (f" (también conocida como {seudonimo})" if (seudonimo or "").strip() else "")
    if pasada == "A":
        lin = ["NOTA DE PRENSA", f"[0] Titular: {titulo}"]
        if entr:
            lin.append(f"[0] Entradilla: {entr}")
        for k in sel:
            papel, t = pars[k]
            lin.append(f"[{k + 1}] {'(pie de foto) ' if papel == 'pie' else ''}{t}")
    else:
        lin = ["NOTA DE PRENSA", "", f"Titular: {titulo}"]
        if entr:
            lin += ["", f"Entradilla: {entr}"]
        for k in sel:
            papel, t = pars[k]
            lin += ["", f"{'(pie de foto) ' if papel == 'pie' else ''}{t}"]
    if omitidos:
        lin += ["", f"(Se omitieron {omitidos} párrafos largos sin relación aparente.)"]
    lin += ["", f"Persona: {persona}", "Si la nota trata varias muertes, codifica lo que dice de esta persona."]
    info = {"parrafos": len(pars), "omitidos": omitidos, "palabras_enviadas": sum(len(pars[k][1].split()) for k in sel)}
    return "\n".join(lin), info
