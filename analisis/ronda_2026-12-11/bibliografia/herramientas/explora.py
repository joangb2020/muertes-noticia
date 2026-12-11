"""Paso 2b: búsquedas exploratorias en OpenAlex con términos del tema, para hallar lo más cercano ya publicado.

Salida: ../trabajo/explora_crudo.json. Uso: python -I -X utf8 explora.py
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import red  # noqa: E402

TRAB = os.path.join(os.path.dirname(AQUI), "trabajo")
SAL = os.path.join(TRAB, "explora_crudo.json")

CONSULTAS = [
    "media coverage killings social leaders Colombia",
    "asesinato de líderes sociales Colombia prensa cobertura",
    "human rights defenders killings Colombia data sources",
    "líderes sociales asesinados Colombia subregistro fuentes",
    "newsworthiness homicide victims newspaper coverage",
    "news coverage of homicide victims selection",
    "media coverage of civilian deaths underreporting casualty records comparison",
    "capture-recapture news media deaths",
    "bipartite network news outlets coverage events",
    "news media coverage network analysis outlets victims",
    "regional newspapers proximity coverage violence",
    "urban bias capital city reporting conflict event data",
    "media coverage of police killings database comparison",
    "femicide news coverage Latin America",
    "large language model text annotation validation human coders",
    "nestedness null model fixed marginals bipartite",
    "conflict event data reporting bias Colombia",
]


def main():
    sal = json.load(open(SAL, encoding="utf-8")) if os.path.exists(SAL) else {}
    for q in CONSULTAS:
        if q in sal:
            continue
        res = red.openalex_busca(q, 15, proposito="explorar literatura")
        sal[q] = [{"titulo": w.get("title"), "doi": w.get("doi"), "anio": w.get("publication_year"),
                   "fuente": ((w.get("primary_location") or {}).get("source") or {}).get("display_name"),
                   "citas": w.get("cited_by_count"), "tipo": w.get("type"),
                   "autores": [a["author"]["display_name"] for a in w.get("authorships", [])][:6],
                   "resumen": red.resumen_openalex(w)[:1500]} for w in res]
        json.dump(sal, open(SAL, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(sal), "consultas")


if __name__ == "__main__":
    main()
