"""Paso 2d: Kalyvas 2004 por DOI candidato y resumen de Crossref para obras sin resumen en OpenAlex.
Salida: ../trabajo/cuarta_crudo.json. Uso: python -I -X utf8 cuarta_pasada.py
"""
import json
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import red  # noqa: E402
from verifica_bib import resume_cr  # noqa: E402

SAL = os.path.join(os.path.dirname(AQUI), "trabajo", "cuarta_crudo.json")
DOIS = {
    "kalyvas2004": "10.1080/09636410490914022",
    "neal2014": "10.1016/j.socnet.2014.06.001",
    "butts2003": "10.1016/s0378-8733(02)00038-2",
    "newman2018noisy": "10.1038/s41567-018-0076-1",
    "zweig2011": "10.1007/s13278-011-0021-0",
    "prevmed2020": "10.1016/j.ypmed.2020.106275",
    "cimini2018": "10.1007/s10955-018-2039-4",
    "gargiulo2026": "10.1215/00703370-12782880",
    "prem2022": "10.1561/100.00020088",
}


def main():
    sal = {}
    for k, d in DOIS.items():
        m = red.crossref_doi(d, proposito="verificar candidato")
        w = red.openalex_doi(d, proposito="leer resumen") if k in ("kalyvas2004", "gargiulo2026", "prem2022") else None
        ab = re.sub(r"<[^>]+>", " ", (m or {}).get("abstract", "") or "")
        sal[k] = {"crossref": resume_cr(m), "resumen_crossref": " ".join(ab.split()),
                  "resumen_openalex": red.resumen_openalex(w) if w else ""}
        json.dump(sal, open(SAL, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("listo")


if __name__ == "__main__":
    main()
