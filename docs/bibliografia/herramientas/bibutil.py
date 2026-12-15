"""Lectura simple de BibTeX y utilidades de comparación."""
import re
import unicodedata

ACENTOS = {"'": "\u0301", "`": "\u0300", "^": "\u0302", '"': "\u0308", "~": "\u0303", "=": "\u0304", "c": "\u0327", "aa": "\u030a"}


def lee_bib(ruta):
    txt = open(ruta, encoding="utf-8").read()
    entradas = []
    i = 0
    while True:
        m = re.compile(r"@(\w+)\s*\{\s*([^,\s]+)\s*,").search(txt, i)
        if not m:
            break
        tipo, clave = m.group(1).lower(), m.group(2)
        j = m.end()
        nivel = 1
        k = j
        while nivel and k < len(txt):
            if txt[k] == "{":
                nivel += 1
            elif txt[k] == "}":
                nivel -= 1
            k += 1
        cuerpo = txt[j:k - 1]
        entradas.append({"tipo": tipo, "clave": clave, "campos": campos(cuerpo), "crudo": txt[m.start():k]})
        i = k
    return entradas


def campos(cuerpo):
    out = {}
    i = 0
    pat = re.compile(r"\s*(\w+)\s*=\s*")
    while i < len(cuerpo):
        m = pat.match(cuerpo, i)
        if not m:
            i += 1
            continue
        nombre = m.group(1).lower()
        k = m.end()
        if k < len(cuerpo) and cuerpo[k] == "{":
            nivel, s = 1, k + 1
            k += 1
            while nivel and k < len(cuerpo):
                if cuerpo[k] == "{":
                    nivel += 1
                elif cuerpo[k] == "}":
                    nivel -= 1
                k += 1
            val = cuerpo[s:k - 1]
        elif k < len(cuerpo) and cuerpo[k] == '"':
            e = cuerpo.index('"', k + 1)
            val = cuerpo[k + 1:e]
            k = e + 1
        else:
            m2 = re.match(r"[^,\n]+", cuerpo[k:])
            val = m2.group(0).strip() if m2 else ""
            k += len(m2.group(0)) if m2 else 1
        out[nombre] = val.strip()
        c = cuerpo.find(",", k)
        i = len(cuerpo) if c < 0 else c + 1
    return out


def delatex(s):
    s = s or ""
    s = re.sub(r"\{\\(['`^\"~=c])\s*\{?\\?([a-zA-Z])\}?\}", lambda m: m.group(2) + ACENTOS[m.group(1)], s)
    s = re.sub(r"\\(['`^\"~=])\{?\\?([a-zA-Z])\}?", lambda m: m.group(2) + ACENTOS[m.group(1)], s)
    s = s.replace("{\\aa}", "å").replace("\\&", "&").replace("--", "-")
    s = s.replace("{", "").replace("}", "")
    return unicodedata.normalize("NFC", s)


def norm(s):
    s = delatex(s).lower()
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return " ".join(s.split())


def parecido(a, b):
    a, b = set(norm(a).split()), set(norm(b).split())
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def apellidos(author_field):
    out = []
    for a in re.split(r"\s+and\s+", delatex(author_field)):
        a = a.strip()
        if not a or a == "others":
            continue
        out.append(a.split(",")[0].strip() if "," in a else a.split()[-1])
    return out
