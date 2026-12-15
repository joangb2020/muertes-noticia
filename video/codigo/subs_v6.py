"""Corte de un bloque de subtítulo en uno o dos renglones; lo usan las escenas (subtítulo dibujado) y el SRT, para que
ambos tengan exactamente los mismos renglones.
Objetivo: renglones de 40 a 42 caracteres; se prefiere cortar tras un signo de puntuación y nunca después de un artículo,
preposición o conjunción; número y unidad («15,3 %», «20 000», «0,05 entre 25» no se separa del número) quedan juntos.
"""
import re

ANCHO = 42
DEBILES = {"de", "del", "la", "el", "los", "las", "y", "o", "a", "al", "en", "con", "por", "un", "una", "que", "se",
           "su", "sus", "para", "entre", "sin", "lo", "no", "ni", "pero"}


def bloques(txt, ancho=ANCHO):
    txt = re.sub(r"(\d) (%|\d{3}\b)", "\\1\u00a0\\2", txt)
    if len(txt) <= ancho:
        return [txt]
    pal = txt.split(" ")
    mejor, pen = None, 10 ** 9
    for i in range(1, len(pal)):
        a, b = " ".join(pal[:i]), " ".join(pal[i:])
        p = abs(len(a) - len(b)) + 4 * max(0, max(len(a), len(b)) - ancho)
        if a[-1] in ",.;:?":
            p -= 8
        if pal[i - 1].lower() in DEBILES:
            p += 12
        if (pal[i - 1], pal[i].rstrip(".,")) in (("nota", "localizada"), ("seguirían", "siendo"), ("razón", "de")):
            p += 12
        if re.fullmatch(r"[\d,\u00a0%]+", pal[i - 1]) and pal[i] in ("%", "pares", "víctimas", "redes", "veces", "matrices"):
            p += 12
        if p < pen:
            mejor, pen = [a, b], p
    return mejor


def renglones_srt(txt):
    return "\n".join(r.replace("\u00a0", " ") for r in bloques(txt))
