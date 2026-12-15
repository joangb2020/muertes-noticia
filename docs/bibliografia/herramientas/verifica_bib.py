"""Paso 1: consulta Crossref (por DOI o por búsqueda bibliográfica) y arXiv para cada entrada de los .bib del manuscrito.

Salida: ../trabajo/verif_crudo.json (metadatos de la fuente por clave) y ../trabajo/verif_auto.csv (comparación automática).
Uso: python -I -X utf8 verifica_bib.py
"""
import csv
import json
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import red  # noqa: E402
from bibutil import lee_bib, delatex, parecido, apellidos  # noqa: E402

DIR_BIB = os.path.dirname(AQUI)
MAN = os.path.join(os.path.dirname(DIR_BIB), "<carpeta_del_articulo>", "manuscrito")
TRAB = os.path.join(DIR_BIB, "trabajo")
os.makedirs(TRAB, exist_ok=True)
CRUDO = os.path.join(TRAB, "verif_crudo.json")


def resume_cr(m):
    if not m:
        return None
    def anio(k):
        d = m.get(k, {}).get("date-parts", [[None]])
        return d[0][0] if d and d[0] else None
    return {
        "doi": m.get("DOI"), "tipo": m.get("type"), "titulo": " ".join(m.get("title", [])),
        "subtitulo": " ".join(m.get("subtitle", [])),
        "revista": " ".join(m.get("container-title", [])), "volumen": m.get("volume"), "numero": m.get("issue"),
        "paginas": m.get("page"), "articulo": m.get("article-number"),
        "anio_issued": anio("issued"), "anio_print": anio("published-print"), "anio_online": anio("published-online"),
        "autores": [(a.get("family") or a.get("name") or "", a.get("given") or "") for a in m.get("author", [])],
        "editorial": m.get("publisher"), "isbn": m.get("ISBN"),
    }


def arxiv_meta(aid):
    x = red.arxiv_id(aid)
    if not x or "<entry>" not in x:
        return None
    e = x.split("<entry>", 1)[1]
    t = re.search(r"<title>(.*?)</title>", e, re.S)
    p = re.search(r"<published>(\d{4})", e)
    au = re.findall(r"<name>(.*?)</name>", e)
    d = re.search(r'<arxiv:doi[^>]*>(.*?)</arxiv:doi>', e)
    j = re.search(r'<arxiv:journal_ref[^>]*>(.*?)</arxiv:journal_ref>', e, re.S)
    return {"titulo": " ".join(t.group(1).split()) if t else "", "anio_issued": int(p.group(1)) if p else None,
            "autores": [(a.split()[-1], " ".join(a.split()[:-1])) for a in au],
            "doi_publicado": d.group(1) if d else None, "journal_ref": " ".join(j.group(1).split()) if j else None}


def main():
    crudo = json.load(open(CRUDO, encoding="utf-8")) if os.path.exists(CRUDO) else {}
    filas = []
    for archivo in ("referencias.bib", "referencias_nuevas.bib"):
        for e in lee_bib(os.path.join(MAN, archivo)):
            k, c = e["clave"], e["campos"]
            if k not in crudo:
                r = {"archivo": archivo, "tipo_bib": e["tipo"], "via": None, "fuente": None, "candidatos": []}
                if c.get("doi"):
                    r["via"] = "crossref-doi"
                    r["fuente"] = resume_cr(red.crossref_doi(c["doi"]))
                elif c.get("eprint"):
                    r["via"] = "arxiv"
                    r["fuente"] = arxiv_meta(c["eprint"])
                elif e["tipo"] in ("article", "inproceedings", "book", "incollection", "manual") or "arxiv" in c.get("howpublished", "").lower():
                    m = re.search(r"arXiv:(\S+)", c.get("howpublished", ""))
                    if m:
                        r["via"] = "arxiv"
                        r["fuente"] = arxiv_meta(m.group(1))
                    else:
                        r["via"] = "crossref-busqueda"
                        ap = apellidos(c.get("author", ""))
                        q = delatex(c.get("title", "")) + " " + (ap[0] if ap else "") + " " + c.get("year", "")
                        r["candidatos"] = [resume_cr(x) for x in red.crossref_busca(q, 3)]
                else:
                    r["via"] = "sin-consulta"
                crudo[k] = r
                json.dump(crudo, open(CRUDO, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            r = crudo[k]
            f = r["fuente"] or (r["candidatos"][0] if r["candidatos"] else None)
            if f:
                sim = parecido(c.get("title", ""), (f.get("titulo") or "") + " " + (f.get("subtitulo") or ""))
                ap_bib = [a.lower() for a in apellidos(c.get("author", ""))]
                ap_src = [a[0].lower() for a in f.get("autores", [])]
                filas.append([k, archivo, r["via"], round(sim, 2), c.get("year", ""), f.get("anio_print") or f.get("anio_issued"),
                              f.get("anio_issued"), c.get("volume", ""), f.get("volumen"), c.get("number", ""), f.get("numero"),
                              c.get("pages", ""), f.get("paginas") or f.get("articulo"), c.get("doi", ""), f.get("doi"),
                              "|".join(ap_bib), "|".join(ap_src), f.get("revista") or f.get("journal_ref"), f.get("titulo")])
            else:
                filas.append([k, archivo, r["via"], "", c.get("year", "")] + [""] * 14)
    with open(os.path.join(TRAB, "verif_auto.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["clave", "archivo", "via", "sim_titulo", "anio_bib", "anio_fuente_print", "anio_fuente_issued", "vol_bib", "vol_fuente",
                    "num_bib", "num_fuente", "pag_bib", "pag_fuente", "doi_bib", "doi_fuente", "autores_bib", "autores_fuente",
                    "revista_fuente", "titulo_fuente"])
        w.writerows(filas)
    print(len(filas), "entradas")


if __name__ == "__main__":
    main()
