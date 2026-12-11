"""Paso 2c: metadatos (Crossref) y resumen (OpenAlex) de candidatos con DOI hallados en las búsquedas,
más búsquedas por título en OpenAlex para obras sin DOI claro. Solo términos del tema.
Salida: ../trabajo/tercera_crudo.json. Uso: python -I -X utf8 tercera_pasada.py
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import red  # noqa: E402
from verifica_bib import resume_cr  # noqa: E402

TRAB = os.path.join(os.path.dirname(AQUI), "trabajo")
SAL = os.path.join(TRAB, "tercera_crudo.json")

DOIS = {
    "oliver1999": "10.1086/210267",
    "raleigh2010": "10.1177/0022343310378914",
    "neal2014": "10.1016/j.socnet.2014.06.001",
    "egami2023": "10.52202/075280-3000",
    "barrie2026": "10.1017/psrm.2026.10159",
    "pangakis2025": "10.1609/icwsm.v19i1.35883",
    "davenport2010": "10.1017/CBO9780511810985",
    "seybolt2013": "10.1093/acprof:oso/9780199977307.001.0001",
    "zapata2022perfiles": "10.18504/pl3060-012-2022",
    "uniminuto2023": "10.26620/uniminuto/978-958-763-689-5",
    "prq2023hrd": "10.1177/10659129231217282",
    "hrdtk2026": "10.1080/14754835.2026.2615685",
    "jhrp2021": "10.1093/jhuman/huab018",
    "culturacientifica2021": "10.38017/1657463x.705",
    "injprev2002": "10.1136/ip.8.2.121",
    "bjc2012newsworthy": "10.1093/bjc/azs047",
    "socprob2010": "10.1525/sp.2010.57.2.269",
    "prevmed2020": "10.1016/j.ypmed.2020.106275",
    "gaza2025arxiv": "10.48550/arxiv.2510.06453",
    "jogss2025": "10.1093/jogss/ogaf013",
    "scidata2022": "10.1038/s41597-022-01705-8",
    "donnay2018": "10.1177/0022002718777050",
    "lancet2025gaza": "10.1016/s0140-6736(24)02678-3",
    "heseltine2024": "10.1177/20531680241236239",
    "baumann2025": "10.48550/arxiv.2509.08825",
    "sscr2025llm": "10.1177/08944393251366243",
    "ecology2023sampling": "10.1002/ecy.3974",
    "cimini2018": "10.1007/s10955-018-2039-4",
    "rozo2019": None,
    "fernandez2024": "10.17533/udea.espo.n71a06",
    "cardenas2020": "10.15446/anpol.v33n98.89410",
    "rainey2026": "10.1093/jopres/xjag027",
    "hollenbach2017": "10.1177/2053168017730687",
    "dowd2020": "10.1177/2053168020937592",
    "vanderheijden2021": "10.1111/rssa.12731",
    "teblunthuis2024": "10.1080/19312458.2023.2293713",
    "jacobs2023": "10.1080/1461670x.2023.2246076",
    "trilling2020": "10.1080/21670811.2020.1839352",
}
OA_BUSCA = {
    "kalyvas2004": "The urban bias in research on civil wars",
    "sommers2016": "Missing white woman syndrome: an empirical analysis of race and gender disparities in online news coverage of missing persons",
    "prem2022": "Selective civilian targeting: the unintended consequences of partial peace",
    "chermak1995": "Victims in the news: crime and the American news media",
    "gargiulo2026": "From disparate lists to population estimates: a multiple systems estimation workflow for mortality analysis in conflict settings",
    "whosedeath2019": "Whose death matters? A quantitative analysis of media attention to deaths of Black Americans in police confrontations",
    "rasch1960": "Probabilistic models for some intelligence and attainment tests",
    "butler2009": "Frames of War: When Is Life Grievable?",
    "westfall1993": "Resampling-based multiple testing: examples and methods for p-value adjustment",
    "lideres_noticias": "líderes sociales asesinados noticias análisis de contenido Colombia",
    "defensores_medios": "asesinato defensores derechos humanos cobertura medios",
}


def main():
    sal = json.load(open(SAL, encoding="utf-8")) if os.path.exists(SAL) else {}
    for k, d in DOIS.items():
        if not d or sal.get(k):
            continue
        cr = None if "arxiv" in d else resume_cr(red.crossref_doi(d, proposito="verificar candidato"))
        w = red.openalex_doi(d, proposito="leer resumen")
        sal[k] = {"crossref": cr, "openalex": None if not w else {
            "titulo": w.get("title"), "anio": w.get("publication_year"), "resumen": red.resumen_openalex(w),
            "fuente": ((w.get("primary_location") or {}).get("source") or {}).get("display_name"),
            "autores": [a["author"]["display_name"] for a in w.get("authorships", [])], "biblio": w.get("biblio"),
            "citas": w.get("cited_by_count"), "tipo": w.get("type")}}
        json.dump(sal, open(SAL, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, q in OA_BUSCA.items():
        if sal.get("oa:" + k):
            continue
        res = red.openalex_busca(q, 5, proposito="verificar referencia")
        sal["oa:" + k] = [{"titulo": w.get("title"), "doi": w.get("doi"), "anio": w.get("publication_year"),
                           "fuente": ((w.get("primary_location") or {}).get("source") or {}).get("display_name"),
                           "biblio": w.get("biblio"), "autores": [a["author"]["display_name"] for a in w.get("authorships", [])][:8],
                           "url": (w.get("primary_location") or {}).get("landing_page_url"), "tipo": w.get("type"),
                           "resumen": red.resumen_openalex(w)[:900]} for w in res]
        json.dump(sal, open(SAL, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("listo")


if __name__ == "__main__":
    main()
