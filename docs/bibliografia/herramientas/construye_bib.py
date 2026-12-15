"""Paso 3: arma referencias_verificadas.bib y verificacion_bib.csv.

Toma las entradas de los dos .bib del manuscrito, aplica las correcciones decididas al comparar con la fuente
(trabajo/verif_crudo.json, segunda_crudo.json y páginas leídas, ver bitacora_red.csv), conserva las claves,
retira las no halladas y añade al final las nuevas de nuevas_verificadas.bib (escritas a mano tras leer su resumen).
Uso: python -I -X utf8 construye_bib.py
"""
import csv
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from bibutil import lee_bib  # noqa: E402

DIR_BIB = os.path.dirname(AQUI)
MAN = os.path.join(os.path.dirname(DIR_BIB), "<carpeta_del_articulo>", "manuscrito")

CR = "Crossref (api.crossref.org/works/DOI)"
CRB = "Crossref, búsqueda bibliográfica"
AX = "arXiv (export.arxiv.org, metadatos)"

# clave: (estado, qué se corrigió o completó, fuente, {campo: valor nuevo o None para quitar})
D = {
    "cardenas2022": ("correcta", "Crossref registra el 64 como número (la revista no usa volumen); se deja en volume para que la plantilla lo imprima sin aviso", CR, {}),
    "osorio2018": ("correcta", "Crossref registra el 43 como número (la revista no usa volumen); se deja en volume", CR, {}),
    "correa2024": ("correcta", "", CR, {}),
    "cruz2023": ("corregida", "dos coautoras mal escritas: Martínez-Calderón (no Calderón-Martínez) y Acosta-Angulo (no Rojas-Angulo)", CR,
                 {"author": "Cruz-Castillo, Alba Luc{\\'i}a and Mart{\\'i}nez-Calder{\\'o}n, Alejandra and Acosta-Angulo, Juanita and V{\\'a}squez-G{\\'o}mez, Mar{\\'i}a Paula and Barrera-Rinc{\\'o}n, Andr{\\'e}s Felipe"}),
    "dearteaga2019": ("correcta", "", AX, {}),
    "valencia2021": ("corregida", "el título registrado es «El asesinato de excombatientes en Colombia» (sin «Editorial.»); nombre completo del autor", CR,
                     {"author": "Valencia Agudelo, Germ{\\'a}n Dar{\\'i}o", "title": "El asesinato de excombatientes en {Colombia}"}),
    "sorenson1998": ("correcta", "", CR, {}),
    "gruenewald2013": ("correcta", "", CR, {}),
    "pritchard1997": ("correcta", "", CR, {}),
    "schildkraut2012": ("corregida", "faltaba el subtítulo", CR, {"title": "Murder in black: A media distortion analysis of homicides in {Baltimore} in 2010"}),
    "paulsen2003": ("corregida", "faltaba el subtítulo", CR, {"title": "Murder in black and white: The newspaper coverage of homicide in {Houston}"}),
    "honey2020": ("corregida", "tipo de trabajo según la ficha del repositorio (tesis de maestría en Ciencia Política); dirección de la ficha HTML en lugar del PDF", "Repositorio institucional del CIDE, ficha 1011/925",
                  {"title": "¿{La} procedencia social determina el valor medi{\\'a}tico de las v{\\'i}ctimas de homicidio?: {La} cobertura period{\\'i}stica de la violencia en {M{\\'e}xico}",
                   "type": "Tesis de maestr{\\'i}a en Ciencia Pol{\\'i}tica", "url": "https://cide.repositorioinstitucional.mx/jspui/handle/1011/925"}),
    "molina2018": ("corregida", "Crossref registra el año de publicación 2019 (volumen 26, número 2) y el título en inglés «Homicide: multipurpose criterion in the media coverage»; se conserva el título en español del bib", CR, {"year": "2019"}),
    "earl2004": ("correcta", "se añade número 1", CR, {"number": "1"}),
    "mccarthy1996": ("correcta", "", CR, {}),
    "ortiz2005": ("correcta", "", CR, {}),
    "parkinson2024": ("correcta", "", CR, {}),
    "eck2012": ("correcta", "", CR, {}),
    "baum2015": ("correcta", "", CR, {}),
    "restrepo2004": ("correcta", "sin DOI; confirmada en RePEc/IDEAS (Homo Oeconomicus 21, 2004, 396-429)", "IDEAS/RePEc, ficha hom/homoec/v21y2004p396-429", {}),
    "restrepo2006": ("correcta", "se añade número y DOI", CRB, {"doi": "10.1177/0022343306059924"}),
    "anderson2025": ("correcta", "", AX, {}),
    "hendrix2015": ("correcta", "", CR, {}),
    "feldman2017": ("correcta", "", CR, {}),
    "siegler2008": ("correcta", "tiene 22 autores; «and others» es aceptable", CR, {}),
    "dahab2019": ("correcta", "", CR, {}),
    "cook2017": ("correcta", "", CR, {}),
    "weidmann2016": ("correcta", "", CR, {}),
    "davenport2002": ("correcta", "", CR, {}),
    "ball2018lideres": ("correcta", "nombre completo del segundo autor (César Rodríguez)", "hrdag.org, página de la publicación",
                        {"author": "Ball, Patrick and Rodr{\\'i}guez, C{\\'e}sar and Rozo, Valentina"}),
    "rozo2024lideres": ("correcta", "confirmada en hrdag.org/colombia (versión inglesa del 18 de diciembre de 2024) y en la portada del informe según el buscador; la dirección apunta a un PDF que no se abrió", "hrdag.org/colombia; búsqueda web", {}),
    "jep2022": ("correcta", "confirmada en hrdag.org/colombia (18 de agosto de 2022; hay versión revisada del 6 de marzo de 2025); la dirección apunta a un PDF que no se abrió", "hrdag.org/colombia", {}),
    "gargiulo2024verdata": ("correcta", "", CR, {}),
    "gargiulo2025": ("correcta", "preimpresión correcta; hrdag.org/colombia la lista como artículo de Demography 2026: ver gargiulo2026 si se confirma", CR, {}),
    "manrique2016": ("correcta", "", CR, {}),
    "sadinle2018": ("correcta", "", CR, {}),
    "lum2013": ("correcta", "", CR, {}),
    "manrique2022": ("correcta", "se añaden páginas 15-31", CR, {"pages": "15--31"}),
    "aleshin2024": ("correcta", "se añade número de artículo ujad028", CR, {"pages": "ujad028"}),
    "binette2022": ("correcta", "", CR, {}),
    "silverman2020": ("correcta", "", CR, {}),
    "rendon2019": ("correcta", "", CR, {}),
    "manrique2019rap": ("correcta", "se añaden volumen 6 y número 1", CR, {"volume": "6", "number": "1"}),
    "hoovergreen2013": ("correcta", "", "hrdag.org, página de la nota (26 de marzo de 2013)", {}),
    "zens2026": ("correcta", "", AX, {}),
    "ponocny2001": ("correcta", "", CR, {}),
    "rao1996": ("correcta", "sin DOI; confirmada en el repositorio del Indian Statistical Institute (Sankhya 58(2), 225-242, 1996); la serie A no aparece en la ficha", "dspace.isical.ac.in, ficha del artículo", {}),
    "aoki2005": ("correcta", "", CR, {}),
    "carstens2015": ("correcta", "", CR, {}),
    "strona2014": ("correcta", "", CR, {}),
    "verhelst2008": ("correcta", "", CR, {}),
    "snijders1991": ("correcta", "", CR, {}),
    "chen2005rasch": ("correcta", "", CR, {}),
    "darroch1993": ("correcta", "el DOI del bib (10.2307/2290811, de JSTOR) resuelve en Crossref al registro canónico 10.1080/01621459.1993.10476387, que se deja", CR, {"doi": "10.1080/01621459.1993.10476387"}),
    "agresti1994": ("correcta", "", CR, {}),
    "fienberg1999": ("correcta", "", CR, {}),
    "kossinets2006": ("correcta", "", CR, {}),
    "handcock2010": ("correcta", "", CR, {}),
    "koskinen2013": ("correcta", "", CR, {}),
    "sun2022": ("corregida", "publicado en línea en 2022, pero el volumen 11(5) es de 2023", CR, {"year": "2023"}),
    "manski2003": ("correcta", "", CR, {}),
    "leskovec2009": ("correcta", "", CR, {}),
    "boumans2018": ("correcta", "sin DOI; confirmada en OpenAlex con enlace a ijoc.org (artículo 7109)", "OpenAlex", {"url": "https://ijoc.org/index.php/ijoc/article/view/7109"}),
    "vliegenthart2008": ("correcta", "", CR, {}),
    "bouchard2007": ("correcta", "", CR, {}),
    "datta2019": ("correcta", "", CR, {}),
    "tsay2001": ("correcta", "", CR, {}),
    "kimhahm2023": ("correcta", "", CR, {}),
    "sosa2026rce": ("correcta", "", CR, {}),
    "sosa2023ce": ("correcta", "", CR, {}),
    "albert1993": ("correcta", "", CR, {}),
    "chao1987": ("correcta", "", CR, {}),
    "chao1992": ("correcta", "", CR, {}),
    "lee1994": ("correcta", "", CR, {}),
    "zelterman1988": ("correcta", "", CR, {}),
    "burnham1978": ("correcta", "", CR, {}),
    "sanathanan1972": ("correcta", "", CR, {}),
    "huggins1989": ("correcta", "", CR, {}),
    "coull1999": ("correcta", "", CR, {}),
    "royle2007": ("correcta", "", CR, {}),
    "baillargeon2007": ("correcta", "", CR, {}),
    "manrique2023lcmcr": ("correcta", "versión 0.4.14 publicada el 2023-12-13 según CRAN", "CRAN, página del paquete; Crossref", {}),
    "sundberg2013": ("correcta", "", CR, {}),
    "hogbladh2026ged": ("corregida", "la página de descargas de UCDP confirma el libro de códigos de GED 26.1 (ged261.pdf) pero no nombra autor personal; se pasa a autor institucional", "ucdp.uu.se/downloads",
                        {"author": "{Uppsala Conflict Data Program}"}),
    "hegre2020": ("correcta", "", CR, {}),
    "hogbladh2026candidate": ("corregida", "la página de descargas confirma el libro de códigos 1.5 del Candidate Events Dataset pero no nombra autor personal; se pasa a autor institucional", "ucdp.uu.se/downloads",
                              {"author": "{Uppsala Conflict Data Program}"}),
    "indepaz2026": ("no reabierta", "página institucional fuera del permiso de esta revisión; la abrió la revisión de literatura del 2026-12-05", "revisión de literatura (LITERATURA.md)", {}),
    "indepaz2025": ("no reabierta", "informe institucional (PDF) fuera del permiso de esta revisión; lo registró la revisión de literatura del 2026-12-05", "revisión de literatura (LITERATURA.md)", {}),
    "dane2025proyecciones": ("no reabierta", "página oficial fuera del permiso de esta revisión; la abrió la revisión de literatura del 2026-12-05", "revisión de literatura (LITERATURA.md)", {}),
    "dane2020ipm": ("no reabierta", "boletín oficial (PDF) fuera del permiso de esta revisión; lo registró la revisión de literatura del 2026-12-05", "revisión de literatura (LITERATURA.md)", {}),
    "colombia2017pdet": ("no reabierta", "norma oficial fuera del permiso de esta revisión; la abrió la revisión de literatura del 2026-12-05", "revisión de literatura (LITERATURA.md)", {}),
    "sosa2023asmbi": ("corregida", "título exacto «A Bayesian record linkage model incorporating relational data»; nombre del coautor (Abel Rodríguez); DOI", CRB,
                      {"author": "Sosa, Juan and Rodr{\\'i}guez, Abel", "title": "A {Bayesian} record linkage model incorporating relational data", "doi": "10.1002/asmb.2792"}),
    "sosa2024jas": ("correcta", "se completa el nombre del coautor y el DOI (en línea desde 2022)", CRB,
                    {"author": "Sosa, Juan and Rodr{\\'i}guez, Abel", "doi": "10.1080/02664763.2022.2118678"}),
    "betancourt2022": ("corregida", "título exacto «A prior for record linkage based on allelic partitions»; volumen 172 (no 177), artículo 107474; nombres de pila; DOI", CRB,
                       {"author": "Betancourt, Brenda and Sosa, Juan and Rodr{\\'i}guez, Abel", "title": "A prior for record linkage based on allelic partitions",
                        "volume": "172", "pages": "107474", "doi": "10.1016/j.csda.2022.107474"}),
    "sosa2026jcgs": ("correcta", "se completa el nombre del coautor y el DOI", CRB, {"author": "Sosa, Juan and Mart{\\'i}nez, Carlos", "doi": "10.1080/10618600.2026.2627454"}),
    "sosa2022csda": ("correcta", "se completa el nombre de la coautora y el DOI", CRB, {"author": "Sosa, Juan and Betancourt, Brenda", "doi": "10.1016/j.csda.2022.107432"}),
    "sosa2021socnet": ("correcta", "se completa el nombre del coautor y el DOI", CRB, {"author": "Sosa, Juan and Rodr{\\'i}guez, Abel", "doi": "10.1016/j.socnet.2020.12.002"}),
    "sosa2021rce": ("correcta", "se completa el nombre de la coautora y el DOI", CRB, {"author": "Sosa, Juan and Buitrago, Lina", "doi": "10.15446/rce.v44n1.89369"}),
    "sosa2025metal": ("correcta", "se completan los nombres de las coautoras", AX, {"author": "Sosa, Juan and Mart{\\'i}nez, Erika and Cruz-Reyes, Danna L."}),
    "perdomo2026": ("corregida", "el subtítulo dice «A stochastic block model analysis» (no «A SBM analysis»); nombres de pila; DOI", CRB,
                    {"author": "Perdomo-Londo{\\~n}o, Natalia and Sosa, Juan and Camargo-D{\\'i}az, Emma",
                     "title": "Network dynamics and spatial shifts in civilian targeting: A stochastic block model analysis of the {Colombian} armed conflict",
                     "doi": "10.1177/15741699261456611"}),
    "sosa2025hybrid": ("correcta", "se completan los nombres de las coautoras", AX, {"author": "Sosa, Juan and Dilma, Eleni and Betancourt, Brenda"}),
    "sosa2026jep": ("corregida", "título completo («... del Caso 03 de la Jurisdicción Especial para la Paz (JEP)»); autor registrado como Sosa Martinez, Juan Camilo; nombres de pila; DOI", CRB,
                    {"author": "Sosa Martinez, Juan Camilo and Urrego-L{\\'o}pez, Alejandro and Prieto, Cesar and Camargo-D{\\'i}az, Emma",
                     "title": "Construyendo la verdad: miner{\\'i}a de texto y redes ling{\\\"u}{\\'i}sticas en audiencias p{\\'u}blicas del {Caso} 03 de la {Jurisdicci{\\'o}n Especial para la Paz} ({JEP})",
                     "doi": "10.15446/rce.v49n1.119765"}),
    "sosa2026ai": ("correcta", "se completa el nombre de la coautora", AX, {"author": "Sosa, Juan and Betancourt, Brenda"}),
    "sosa2025bayesway": ("corregida", "arXiv registra a la tercera autora como «Danna Cruz» (no Cruz-Reyes); nombres de pila", AX,
                         {"author": "Sosa, Juan and Mart{\\'i}nez, Carlos A. and Cruz, Danna"}),
    # referencias_nuevas.bib
    "bradley1952": ("correcta", "se añade DOI", CRB, {"doi": "10.2307/2334029"}),
    "hunter2004": ("correcta", "se añade DOI", CRB, {"doi": "10.1214/aos/1079120141"}),
    "almeidaneto2008": ("correcta", "se añade DOI", CRB, {"doi": "10.1111/j.0030-1299.2008.16644.x"}),
    "dhillon2001": ("correcta", "se añade DOI", CRB, {"doi": "10.1145/502512.502550"}),
    "traag2019": ("correcta", "se añade DOI", CRB, {"doi": "10.1038/s41598-019-41695-z"}),
    "blondel2008": ("correcta", "se añaden volumen 2008, número 10 y DOI", CRB, {"volume": "2008", "number": "10", "doi": "10.1088/1742-5468/2008/10/P10008"}),
    "mcinnes2018": ("correcta", "", AX, {}),
    "deerwester1990": ("correcta", "se añade DOI", CRB, {"doi": "10.1002/(SICI)1097-4571(199009)41:6<391::AID-ASI1>3.0.CO;2-9"}),
    "salton1988": ("correcta", "se añade DOI", CRB, {"doi": "10.1016/0306-4573(88)90021-0"}),
    "monroe2008": ("correcta", "se añade DOI", CR, {"doi": "10.1093/pan/mpn018"}),
    "guimera2005": ("correcta", "se añaden número 7028 y DOI", CRB, {"number": "7028", "doi": "10.1038/nature03288"}),
    "latapy2008": ("correcta", "se añade DOI", CR, {"doi": "10.1016/j.socnet.2007.04.006"}),
    "barber2007": ("correcta", "se añaden número 6 y DOI", CRB, {"number": "6", "doi": "10.1103/PhysRevE.76.066102"}),
    "newman2006": ("correcta", "se añade DOI", CR, {"doi": "10.1073/pnas.0601602103"}),
    "newman2002": ("correcta", "se añaden número 20 y DOI", CRB, {"number": "20", "doi": "10.1103/PhysRevLett.89.208701"}),
    "cohen1960": ("correcta", "se añade DOI", CRB, {"doi": "10.1177/001316446002000104"}),
    "efron1993": ("corregida", "el registro de Crossref del libro (Chapman and Hall/CRC) da 1994; se deja el año del registro y la editorial completa", CR,
                  {"year": "1994", "publisher": "Chapman and Hall/CRC", "address": "Nueva York", "doi": "10.1201/9780429246593"}),
    "davison1997": ("correcta", "se añade DOI", CR, {"doi": "10.1017/CBO9780511802843"}),
    "wilson1927": ("correcta", "se añade DOI", CRB, {"doi": "10.1080/01621459.1927.10502953"}),
    "holm1979": ("correcta", "sin DOI; confirmada en OpenAlex (volumen 6, 65-70); el número 2 no aparece en la ficha", "OpenAlex", {}),
    "hubert1985": ("correcta", "se añade DOI", CRB, {"doi": "10.1007/BF01908075"}),
    "hoff2002": ("correcta", "se añade DOI", CR, {"doi": "10.1198/016214502388618906"}),
    "nowicki2001": ("correcta", "se añade DOI", CRB, {"doi": "10.1198/016214501753208735"}),
    "biernacki2000": ("correcta", "se añade DOI", CRB, {"doi": "10.1109/34.865189"}),
    "hunter2008ergm": ("correcta", "se añade DOI", CR, {"doi": "10.18637/jss.v024.i03"}),
    "phipson2010": ("correcta", "se añade DOI", CRB, {"doi": "10.2202/1544-6115.1585"}),
    "broder1997": ("correcta", "se añade DOI", CRB, {"doi": "10.1109/SEQUEN.1997.666900"}),
    "galtung1965": ("correcta", "se añade DOI", CRB, {"doi": "10.1177/002234336500200104"}),
    "borgatti1997": ("correcta", "se añade DOI", CRB, {"doi": "10.1016/S0378-8733(96)00301-2"}),
    "gelman1992": ("correcta", "se añade DOI", CRB, {"doi": "10.1214/ss/1177011136"}),
    "watanabe2010": ("correcta", "se añade número 116; sin DOI", "jmlr.org, página del artículo", {"number": "116"}),
    "gail1981": ("correcta", "se añade DOI", CRB, {"doi": "10.1093/biomet/68.3.703"}),
    "wasserman1994": ("correcta", "se añade DOI", CR, {"doi": "10.1017/CBO9780511815478"}),
}

ORDEN = ["author", "title", "journal", "booktitle", "editor", "school", "institution", "type", "publisher", "address", "series",
         "howpublished", "volume", "number", "pages", "year", "eprint", "archiveprefix", "primaryclass", "doi", "url", "note"]


def escribe(e, cambios):
    c = dict(e["campos"])
    for k, v in cambios.items():
        if v is None:
            c.pop(k, None)
        else:
            c[k] = v
    claves = [k for k in ORDEN if k in c] + [k for k in c if k not in ORDEN]
    ancho = max(len(k) for k in claves)
    nombre = {"archiveprefix": "archivePrefix", "primaryclass": "primaryClass"}
    cuerpo = ",\n".join("  %s = {%s}" % (nombre.get(k, k).ljust(ancho), c[k]) for k in claves)
    return "@%s{%s,\n%s\n}\n" % (e["tipo"], e["clave"], cuerpo)


def main():
    filas, salida, faltan = [], [], []
    for archivo in ("referencias.bib", "referencias_nuevas.bib"):
        for e in lee_bib(os.path.join(MAN, archivo)):
            k = e["clave"]
            if k not in D:
                faltan.append(k)
                continue
            estado, que, fuente, cambios = D[k]
            filas.append([k, archivo, estado, que, fuente, e["campos"].get("doi", "") or cambios.get("doi", "") or ""])
            if estado != "no hallada":
                salida.append(escribe(e, cambios))
    if faltan:
        print("SIN DECISIÓN:", faltan)
    with open(os.path.join(DIR_BIB, "verificacion_bib.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["clave", "archivo_origen", "estado", "que_se_corrigio_o_completo", "fuente_de_la_verificacion", "doi"])
        w.writerows(filas)
    cab = ("% referencias_verificadas.bib (revisión bibliográfica, 11 de diciembre de 2026)\n"
           "% Parte 1: entradas del manuscrito (referencias.bib y referencias_nuevas.bib) verificadas contra Crossref, arXiv, OpenAlex o la\n"
           "% página de la editorial; claves conservadas. Detalle por clave en verificacion_bib.csv.\n"
           "% Las marcadas «no reabierta» (Indepaz, DANE, decreto PDET) son fuentes institucionales fuera del permiso de esta revisión.\n\n")
    nuevas = os.path.join(DIR_BIB, "trabajo", "nuevas_verificadas.bib")
    extra = ""
    if os.path.exists(nuevas):
        extra = "\n% ---------------- Parte 2: referencias nuevas (revisión bibliográfica) ----------------\n\n" + open(nuevas, encoding="utf-8").read()
    with open(os.path.join(DIR_BIB, "referencias_verificadas.bib"), "w", encoding="utf-8") as f:
        f.write(cab + "\n".join(salida) + extra)
    from collections import Counter
    print(Counter(r[2] for r in filas), len(salida), "entradas escritas")


if __name__ == "__main__":
    main()
