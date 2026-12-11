"""Paso 1b: repite las consultas que fallaron (429 o tiempo agotado) y busca por DOI candidato las que la búsqueda no halló.

Los DOI candidatos de abajo se escribieron para consultarlos: solo cuentan si Crossref los devuelve con el título correcto.
Salida: ../trabajo/segunda_crudo.json. Uso: python -I -X utf8 segunda_pasada.py
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import red  # noqa: E402
from verifica_bib import resume_cr, arxiv_meta  # noqa: E402

TRAB = os.path.join(os.path.dirname(AQUI), "trabajo")
SAL = os.path.join(TRAB, "segunda_crudo.json")

DOI = {
    "hoff2002": "10.1198/016214502388618906",
    "hunter2008ergm": "10.18637/jss.v024.i03",
    "monroe2008": "10.1093/pan/mpn018",
    "latapy2008": "10.1016/j.socnet.2007.04.006",
    "newman2006": "10.1073/pnas.0601602103",
    "davison1997": "10.1017/CBO9780511802843",
    "efron1993": "10.1201/9780429246593",
    "wasserman1994": "10.1017/CBO9780511815478",
}
BUSCA = {
    "restrepo2004": "The dynamics of the Colombian civil conflict: a new data set Restrepo Spagat Vargas Homo Oeconomicus",
    "rao1996": "A Markov chain Monte Carlo method for generating random (0,1)-matrices with given marginals Rao Jana Bandyopadhyay Sankhya",
    "boumans2018": "The agency makes the (online) news world go round: the impact of news agency content on print and online news Boumans",
    "holm1979": "A simple sequentially rejective multiple test procedure Holm Scandinavian Journal of Statistics",
    "watanabe2010": "Asymptotic equivalence of Bayes cross validation and widely applicable information criterion in singular learning theory",
}
ARXIV = {"anderson2025": "2509.04523", "sosa2025metal": "2512.10254"}
OPENALEX = {  # para lo que no tiene DOI: buscar en OpenAlex
    "rao1996": "A Markov chain Monte Carlo method for generating random (0,1)-matrices with given marginals",
    "boumans2018": "The agency makes the (online) news world go round",
    "holm1979": "A simple sequentially rejective multiple test procedure",
    "watanabe2010": "Asymptotic equivalence of Bayes cross validation and widely applicable information criterion",
    "restrepo2004": "The dynamics of the Colombian civil conflict: a new data set",
}


def main():
    sal = json.load(open(SAL, encoding="utf-8")) if os.path.exists(SAL) else {}
    for k, d in DOI.items():
        if sal.get("doi:" + k) is None:
            sal["doi:" + k] = resume_cr(red.crossref_doi(d))
            json.dump(sal, open(SAL, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, q in BUSCA.items():
        if not sal.get("busca:" + k):
            sal["busca:" + k] = [resume_cr(x) for x in red.crossref_busca(q, 3)]
            json.dump(sal, open(SAL, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, a in ARXIV.items():
        if sal.get("arxiv:" + k) is None:
            sal["arxiv:" + k] = arxiv_meta(a)
            json.dump(sal, open(SAL, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, q in OPENALEX.items():
        if not sal.get("oa:" + k):
            res = red.openalex_busca(q, 3, proposito="verificar referencia")
            sal["oa:" + k] = [{"titulo": w.get("title"), "doi": w.get("doi"), "anio": w.get("publication_year"),
                               "fuente": ((w.get("primary_location") or {}).get("source") or {}).get("display_name"),
                               "biblio": w.get("biblio"), "autores": [a["author"]["display_name"] for a in w.get("authorships", [])],
                               "url": (w.get("primary_location") or {}).get("landing_page_url")} for w in res]
            json.dump(sal, open(SAL, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("listo")


if __name__ == "__main__":
    main()
