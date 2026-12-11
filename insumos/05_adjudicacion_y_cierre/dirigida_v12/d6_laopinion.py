# d6_laopinion.py: titular de las notas de pago sin texto visible (las 121 de La Opinión), desde el HTML guardado. Sin red.
# Causa (hallada el 3-dic-2026): la fecha de La Opinión viene en un formato ("Mié, 03/01/2024 - 10:30") que htmldate manda a
# dateparser, y dateparser pide el módulo "regex", que no está instalado en el Python del proyecto. La excepción tumba toda la
# extracción de metadatos de trafilatura (prensa_web.extraer la atrapa y sigue), así que titular y entradilla quedaron vacíos; la
# página no tiene <h1> que sirviera de respaldo. El JSON-LD sí se extrajo: el titular ya estaba en la extracción cruda (ld_titulo).
# Arreglo (no cambia la librería ni el Python: lo demás se sigue extrayendo igual que en el cierre):
#   titular     = headline del JSON-LD (ld_titulo de la extracción cruda), solo si coincide con og:title de la misma página y al
#                 menos la mitad de las palabras del slug de la URL están en él; si no, la nota se deja como estaba y se cuenta;
#   entradilla  = og:description de la página (la regla de pago usa titular y entradilla, como en El Espectador y Cambio);
#   fecha       = datePublished del JSON-LD leído como día/mes/año, solo si el día de la semana escrito coincide con esa fecha.
# Lo escribe en la extracción cruda de la nota (corpus_v10\extraccion_LOCAL\, respaldada), que es de donde c02 arma el texto limpio:
# al correr c02 (lo hace d5_lectura_A.py) el texto limpio de esas notas queda con titular y entradilla y sin cuerpo (regla de pago).
# Salida: intermedios\dirigida_v12\laopinion_titular.csv (id_nota y banderas; sin texto) y laopinion_titular.json (conteos).
# Uso: python -I d6_laopinion.py [--simular]
import sys, re, json, gzip, pathlib, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import dv_comun as dv
sys.path.insert(0, str(dv.CV)); sys.path.insert(0, str(dv.CIERRE))
import pandas as pd
from bs4 import BeautifulSoup
from cv_comun import norm
import c02_corpus_extraer as c02
import base_comun as bc

DIAS = {"lun": 0, "mar": 1, "mie": 2, "jue": 3, "vie": 4, "sab": 5, "dom": 6}
simular = "--simular" in sys.argv
N = pd.read_csv(dv.CORPUS / "notas.csv", dtype=str).fillna("").set_index("id_nota")
ids = sorted(bc.notas_sin_texto_visible())
if not ids:
    sys.exit("ninguna nota sin texto visible: el arreglo ya está aplicado (laopinion_titular.csv no se toca)")
filas = []
for idn in ids:
    r = N.loc[idn]
    f = c02.CRUDO / idn[:2] / f"{idn}.json.gz"
    x = json.load(gzip.open(f, "rt", encoding="utf-8"))
    h = (c02.html_cache(r.url) or {}).get("html") or ""
    s = BeautifulSoup(h, "lxml")

    def m(*nombres):
        for n in nombres:
            t = s.find("meta", attrs={"property": n}) or s.find("meta", attrs={"name": n})
            if t and t.get("content"):
                return t["content"].strip()
        return ""
    ld = str(x["meta"].get("ld_titulo") or "").strip(); og = m("og:title"); de = m("og:description", "description")
    slug = [t for t in norm(pathlib.PurePosixPath(r.url.split("://", 1)[-1]).name.replace("-", " ")).split() if len(t) > 3 and not t.isdigit()]
    tit = {t for t in norm(ld).split()}
    en_slug = sum(t in tit for t in slug) / max(len(slug), 1)
    fiable = bool(ld) and norm(ld) == norm(og) and en_slug >= 0.5
    fecha = ""
    mm = re.match(r"\s*(\w{3})\w*,\s*(\d{2})/(\d{2})/(\d{4})", str(x["meta"].get("ld_publicado") or ""))
    if mm:
        try:
            d = dt.date(int(mm.group(4)), int(mm.group(3)), int(mm.group(2)))
            if DIAS.get(norm(mm.group(1))[:3]) == d.weekday():
                fecha = d.isoformat()
        except ValueError:
            pass
    filas.append({"id_nota": idn, "medio": r.medio, "titular_fiable": int(fiable), "ld_igual_og": int(norm(ld) == norm(og)),
                  "fraccion_slug_en_titular": round(en_slug, 2), "palabras_titular": len(ld.split()), "palabras_entradilla": len(de.split()),
                  "fecha": fecha, "dif_fecha_mapa": (pd.Timestamp(fecha) - pd.Timestamp(r.fecha_mapa)).days if fecha and r.fecha_mapa else ""})
    if fiable and not simular:
        x["meta"].update(titulo=ld, descripcion=de)
        if fecha:
            x["meta"].update(fecha_publicacion=fecha, fuente_fecha="ld_publicado")
        x["meta"]["parche_dirigida_v12"] = "titulo=ld_titulo; descripcion=og:description; fecha=ld_publicado (dd/mm/aaaa)"
        tmp = f.with_suffix(".tmp")
        with gzip.open(tmp, "wt", encoding="utf-8") as g:
            json.dump(x, g, ensure_ascii=False)
        tmp.replace(f)
F = pd.DataFrame(filas)
F.to_csv(dv.DIRIGIDA / "laopinion_titular.csv", index=False)
sal = {"notas_sin_texto_visible": len(F), "por_medio": F.medio.value_counts().to_dict(), "titular_fiable": int(F.titular_fiable.sum()),
       "jsonld_igual_a_og": int(F.ld_igual_og.sum()), "slug_en_titular_080_o_mas": int((F.fraccion_slug_en_titular >= 0.8).sum()),
       "slug_en_titular_050_o_mas": int((F.fraccion_slug_en_titular >= 0.5).sum()), "con_entradilla": int((F.palabras_entradilla > 0).sum()),
       "con_fecha_validada_por_dia_de_semana": int((F.fecha != "").sum()),
       "fecha_igual_a_la_del_mapa": int((F.dif_fecha_mapa.astype(str) == "0").sum()),
       "fecha_a_mas_de_un_dia_del_mapa": int(pd.to_numeric(F.dif_fecha_mapa, errors="coerce").abs().gt(1).sum()),
       "con_fecha_del_mapa": int((F.dif_fecha_mapa.astype(str) != "").sum()),
       "palabras_titular_mediana": float(F.palabras_titular.median()), "simulacion": simular}
(dv.DIRIGIDA / "laopinion_titular.json").write_text(json.dumps(sal, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(sal, indent=1, ensure_ascii=False))
