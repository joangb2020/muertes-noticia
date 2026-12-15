"""Paso 3: metadatos de revistas candidatas en OpenAlex (acceso abierto, DOAJ, cobro listado, país) y uno o dos
artículos de ese corte publicados en cada una (búsqueda temática filtrada por la revista).
Salida: ../trabajo/revistas_crudo.json. Uso: python -I -X utf8 revistas.py
"""
import json
import os
import sys
import urllib.parse

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import red  # noqa: E402

SAL = os.path.join(os.path.dirname(AQUI), "trabajo", "revistas_crudo.json")
# nombre: (ISSN para ubicar la fuente, términos para buscar ejemplos)
REV = {
    "Journal of Peace Research": ("0022-3433", "media reporting bias conflict event data"),
    "Research & Politics": ("2053-1680", "event data reporting bias media"),
    "Journal of the Royal Statistical Society Series A": ("0964-1998", "multiple systems estimation"),
    "Revista Colombiana de Estadística": ("0120-1751", "network"),
    "Social Networks": ("0378-8733", "two-mode network null model"),
    "Journal of Computational Social Science": ("2432-2717", "news media coverage"),
    "Applied Network Science": ("2364-8228", "bipartite network null model"),
    "EPJ Data Science": ("2193-1127", "news media coverage"),
    "Colombia Internacional": ("0121-5612", "líderes sociales violencia"),
    "Estudios Políticos": ("0121-5167", "líderes sociales"),
    "Análisis Político": ("0121-4705", "líderes sociales asesinato"),
    "Political Analysis": ("1047-1987", "measurement error event data"),
    "Statistics and Public Policy": ("2330-443X", "capture recapture"),
    "Digital Journalism": ("2167-0811", "news coverage computational content analysis"),
    "Communication Methods and Measures": ("1931-2458", "automated content analysis validation"),
    "Journalism Studies": ("1461-670X", "news values selection"),
    "Cuadernos.info": ("0719-3661", "cobertura periodística violencia"),
    "Palabra Clave": ("0122-8285", "cobertura noticiosa violencia"),
    "Comunicación y Sociedad": ("0188-252X", "cobertura violencia prensa"),
}


def main():
    sal = json.load(open(SAL, encoding="utf-8")) if os.path.exists(SAL) else {}
    for nombre, (issn, q) in REV.items():
        if sal.get(nombre):
            continue
        s = red.get("https://api.openalex.org/sources/issn:" + issn, "openalex", "revistas: metadatos")
        if not s:
            sal[nombre] = {"error": "sin fuente"}
            continue
        sid = s["id"].rsplit("/", 1)[-1]
        p = {"search": q, "filter": "primary_location.source.id:" + sid, "per-page": 5, "sort": "relevance_score:desc"}
        w = red.get("https://api.openalex.org/works?" + urllib.parse.urlencode(p), "openalex", "revistas: ejemplos")
        sal[nombre] = {
            "openalex_id": sid, "nombre_oa": s.get("display_name"), "editorial": s.get("host_organization_name"),
            "is_oa": s.get("is_oa"), "is_in_doaj": s.get("is_in_doaj"), "apc_usd": s.get("apc_usd"),
            "apc_prices": s.get("apc_prices"), "pais": s.get("country_code"), "trabajos": s.get("works_count"),
            "indice_h": (s.get("summary_stats") or {}).get("h_index"),
            "ejemplos": [{"titulo": x.get("title"), "anio": x.get("publication_year"), "doi": x.get("doi"),
                          "autores": [a["author"]["display_name"] for a in x.get("authorships", [])][:4],
                          "resumen": red.resumen_openalex(x)[:400]} for x in (w or {}).get("results", [])],
        }
        json.dump(sal, open(SAL, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("listo")


if __name__ == "__main__":
    main()
