# f4_lector.py: lector de reglas para el par nota por masacre (módulo; sin red ni escritura).
#
# Equivalente del libro de códigos de la base para un hecho sin nombre. En la base, «ningún 1 sin el nombre de la víctima en
# la nota». Aquí la regla equivalente es: ningún 1 sin, a la vez,
#   (a) el MUNICIPIO de la masacre en la nota (formas de prensa y trampas del instrumento v10), con departamento compatible
#       (si el titular o la entrada nombran otro departamento y el de la masacre no aparece en la nota: 0; municipio
#       homónimo sin su departamento: X);
#   (b) una MARCA DE HECHO COLECTIVO: «masacre», triple homicidio o un número de víctimas de 3 o más pegado a un sustantivo
#       de persona (regla de número del instrumento);
#   (c) la FECHA de publicación en la ventana [t-3, t+21] (fecha de la página si se leyó; si no, la del mapa);
#   (d) que la nota TRATE del hecho: municipio y marca de muerte en el titular o en los tres primeros párrafos; si no, M
#       (mención: recuento o contexto). Una nota cuyo titular no nombra el municipio y cuya entrada (titular y tres primeros
#       párrafos) nombra tres o más municipios de la lista de masacres distintos del de esta es un recuento: M.
#   (e) DESEMPATE: si otra masacre de la lista ocurrió en el mismo municipio a 30 días o menos y la nota cae en la ventana
#       de las dos, decide el número de víctimas que dé la nota; si no lo da o no distingue, X.
# Versión 2 (tras la primera muestra a ciegas, f4_08, semilla 20261211): (i) X solo si la nota es de t-1 a t+3 (muerte en el
# municipio sin marca colectiva, o marca colectiva sin municipio); más lejos, 0; (ii) «otro departamento» solo con municipio
# homónimo; (iii) la entrada son el titular y los cuatro primeros párrafos, y un titular con marca colectiva y el departamento
# también vale como «trata del hecho». Como la versión 2 se ajustó mirando la primera muestra, se midió con una segunda muestra.
# Códigos: 1, M, 0, X como en la base; además «pendiente» cuando solo se leyó el titular y no alcanza (se necesita el cuerpo).
# Diferencias con la base: no hay nombre; el lector es solo de reglas (no hay lector B ni adjudicador); el titular basta para
# un 1 si cumple (a), (b) y (c) con fecha fiable (en la base, las notas de pago también se leen solo por el titular).
import re, sys, pathlib
import pandas as pd
MN = pathlib.Path("<raiz_de_trabajo>")
sys.path.insert(0, str(MN / "02_datos/scripts/instrumento_v10"))
import instrumento as I

RX_COLECTIVO = re.compile(r"\b(masacre\w*|triple\w* homicidio\w*|triple\w* asesinato\w*|triple crimen|multiple\w* homicidio\w*|"
                          r"cuadruple\w*|quintuple\w*)\b")
NUMS = {"tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7, "ocho": 8, "nueve": 9, "diez": 10, "once": 11, "doce": 12}
RX_N = re.compile(r" (tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce|[3-9]|1[0-2]) (?:\w+ )?" + I.PERS + " ")


def n_declarados(tx):
    """Números de víctimas (3 a 12) pegados a un sustantivo de persona."""
    return {NUMS.get(x, None) or int(x) for x in RX_N.findall(tx)}


def colectivo(tx):
    return bool(RX_COLECTIVO.search(tx)) or bool(n_declarados(tx)) or I.numero_victimas(tx) >= 3


def leer(c, titulo, parrafos, fecha_nota, fecha_fiable, otras, muns_lista, solo_titular=False):
    """c: masacre preparada (NS del instrumento con formas, trampas, dep_n, homonimo, fecha) más n_victimas.
    titulo: texto; parrafos: lista de párrafos de cuerpo (vacía si solo titular). fecha_nota: Timestamp.
    otras: masacres preparadas del mismo municipio a 30 días o menos. muns_lista: municipios normalizados de la lista.
    Devuelve (codigo, motivo)."""
    tt = " " + I.norm_v10(titulo) + " "
    cuerpo = [" " + I.norm_v10(p) + " " for p in parrafos]
    lead = tt + " ".join(cuerpo[:4])
    todo = tt + " ".join(cuerpo)
    dem = (pd.Timestamp(fecha_nota) - c.fecha).days
    if not (I.VENT[0] <= dem <= I.VENT[1]):
        if fecha_fiable: return "0", "fuera_de_ventana"
        return "pendiente", "fecha_por_confirmar"
    cerca = -1 <= dem <= 3          # v2: X solo si la nota es de los días del hecho (como confirmar_por_cuerpo de la base)
    lugar_t = I.municipio_en(tt, c)
    lugar = I.municipio_en(todo, c)
    viol = bool(I.VIOL10.search(todo))
    col = colectivo(todo)
    deps = I.deps_en(todo)
    deps_lead = I.deps_en(lead)
    if not lugar:
        if solo_titular: return "pendiente", "titular_sin_municipio"
        if col and (c.dep_n in deps or any(f" {s} " in todo for s in c.subreg)):
            return ("X", "colectivo_sin_municipio") if cerca else ("0", "colectivo_sin_municipio_lejos")
        return "0", "sin_municipio"
    # otro departamento (v2): solo cuenta si el municipio es homónimo; un municipio sin homónimo ya fija el departamento
    if c.homonimo and deps_lead and c.dep_n not in deps:
        return "0", "otro_departamento"
    if c.homonimo and c.dep_n not in deps:
        return ("pendiente" if solo_titular else "X"), "homonimo_sin_departamento"
    if not col:
        if solo_titular: return "pendiente", "titular_sin_marca_colectiva"
        if not viol: return "0", "sin_muerte"
        return ("X", "muerte_sin_marca_colectiva") if cerca else ("0", "muerte_sin_marca_colectiva_lejos")
    if not solo_titular:
        en_lead = I.municipio_en(lead, c) and (I.VIOL10.search(lead) or RX_COLECTIVO.search(lead))
        # v2: titular con marca colectiva y el departamento de la masacre, y el municipio en el cuerpo, también trata del hecho
        tit_col = bool(RX_COLECTIVO.search(tt) or n_declarados(tt)) and (c.dep_n in I.deps_en(tt) or lugar_t)
        if not (en_lead or tit_col):
            return "M", "solo_en_el_cuerpo"
        otros = {m for m in muns_lista if f" {m} " in lead and m not in c.formas}
        if len(otros) >= 3 and not lugar_t:
            return "M", "recuento"
    if otras:
        vivas = [o for o in otras if I.VENT[0] <= (pd.Timestamp(fecha_nota) - o.fecha).days <= I.VENT[1]]
        if vivas:
            ns = n_declarados(todo)
            if c.n in ns and not any(o.n in ns for o in vivas): return "1", "desempate_por_numero"
            if any(o.n in ns for o in vivas) and c.n not in ns: return "0", "es_otra_masacre"
            return ("pendiente" if solo_titular else "X"), "dos_masacres_mismo_municipio"
    if solo_titular and not fecha_fiable:
        return "pendiente", "titular_fecha_no_fiable"
    return "1", "titular" if solo_titular else "cuerpo"
