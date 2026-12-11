# 01_bajar_listas.py: baja (o toma de la cache de la libreria) las paginas de Indepaz con los listados anuales de lideres y
# firmantes asesinados de 2016 a 2026 y los PDF enlazados que traen listados nominales. Guarda cada archivo byte a byte en
# crudos/indepaz/ con fecha de consulta y SHA-256 en MANIFIESTO.csv, e inventaria tablas y enlaces a PDF de cada pagina.
# Las URL salen de crudos/indepaz/descubrimiento/candidatas.csv (00_descubrir.py), revisadas a mano.
import re, csv, sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from comun_indepaz import raspador, guardar_crudo, escribir_manifiesto, CRUDOS
from bs4 import BeautifulSoup

B = "https://indepaz.org.co/"
PAGINAS = {  # nombre de archivo -> URL (paginas HTML)
    "html/2016_listado_actualizado.html": B + "listado-actualizado-lideres-organizaciones-sociales-defensores-ddhh-asesinados-2016/",
    "html/2016_informe_anual.html": B + "informe-anual-sobre-lideres-de-organizaciones-sociales-y-defensores-de-derechos-humanos-asesinados-en-el-2016/",
    "html/2017_enero.html": B + "listado-de-lideres-y-defensores-de-derechos-humanos-asesinados-en-enero-de-2017/",
    "html/2017_farc_familiares.html": B + "radiografia-integrantes-de-las-farc-y-familiares-asesinados-en-lo-corrido-del-2017/",
    "html/2018_todos_los_nombres_lanzamiento.html": B + "lanzamiento-del-informe-todos-los-nombres-todos-los-rostros/",
    "html/2018_todos_los_nombres_separata.html": B + "separata-de-actualizacion-de-informe-todos-los-nombres-todos-los-rostros/",
    "html/2018_todos_los_nombres_separata_nov.html": B + "informe-todos-los-nombres-todos-los-rostros-separata-19-11-2018/",
    "html/2019_separata_abril.html": B + "separata-de-actualizacion-de-informe-todos-los-nombres-todos-los-rostros-abril-30-de-2019/",
    "html/2019_al_26_julio.html": B + "informe-lideres-y-defensores-de-ddhh-asesinados-al-26-de-julio-de-2019/",
    "html/2019_566_lideres.html": B + "566-lideres-sociales-y-defensores-de-derechos-humanos-han-sido-asesinados-desde-el-2016-al-10-de-enero-de-2019/",
    "html/2019_excombatientes_victimas.html": B + "excombatientes-victimas/",
    "html/2019_informes_lideres.html": B + "informes-sobre-lideres-sociales-defensores-de-ddhh/",
    "html/2020_observatorio_lideres.html": B + "observatorio-de-derechos-humanos-y-conflictividades/lideres/",
    "html/2020_informe_21_dic.html": B + "informe-lideres-y-defensores-de-derechos-humanos-21-de-diciembre-2020/",
    "html/2020_desde_2020.html": B + "listado-lideres-y-defensores-de-ddhh-asesinados-desde-2020/",
    "html/2021_lideres_eternos.html": B + "lideres-eternos/",
    "html/2021_lideres_y_defensores.html": B + "lideres-sociales-y-defensores-de-derechos-humanos-asesinados-en-2021/",
    "html/2022_lideres_y_firmantes.html": B + "lideres-sociales-defensores-de-dd-hh-y-firmantes-de-acuerdo-asesinados-en-2022/",
    "html/2023_lideres_y_firmantes.html": B + "lideres-sociales-defensores-de-dd-hh-y-firmantes-de-acuerdo-asesinados-en-2023/",
    "html/2024_2026_lideres_y_firmantes.html": B + "?p=18125",
    "html/pazparaliderar.html": B + "observatorio-de-derechos-humanos-y-conflictividades/pazparaliderar/",
    "html/2023_situacion_firmantes.html": B + "informe-situacion-de-seguridad-de-los-firmantes-del-acuerdo-de-paz/",
    "html/2021_mil_lideres.html": B + "1-000-lideres-y-defensores-de-ddhh/",
    # informes recientes con totales por anio (para contrastar conteos; no traen listas nominales)
    "html/2026_100_dias_costo_humano.html": B + "100-dias-el-costo-humano-de-la-violencia/",
    "html/2026_100_dias_balance_2016_2026.html": B + "los-primeros-100-dias-del-gobierno-de-abelardo-de-la-espriella-por-johan-david-restrepo/",
}
# Capturas del archivo de Internet (sufijo id_: HTML original sin la barra de la Wayback); ver 01b_wayback_consultar.py
WAYBACK = {
    "wayback/paz_al_liderazgo_social_20200118.html": "https://web.archive.org/web/20200118231743id_/http://www.indepaz.org.co/paz-al-liderazgo-social/",
}
# PDF con listados nominales (se agregan tras revisar el inventario de enlaces; ver informe)
PDFS = json.loads((pathlib.Path(__file__).resolve().parent / "pdfs_elegidos.json").read_text(encoding="utf-8")) \
    if (pathlib.Path(__file__).resolve().parent / "pdfs_elegidos.json").exists() else {}

r = raspador()
man, inv = [], []
for nombre, url in PAGINAS.items():
    d, destino = guardar_crudo(r, url, nombre, "pagina HTML de Indepaz (listado o informe)", man)
    if d["http"] != 200:
        print("FALLO", d["http"], url); inv.append({"archivo": nombre, "url": url, "http": d["http"]}); continue
    html = destino.read_bytes().decode("utf-8", "replace")
    s = BeautifulSoup(html, "lxml")
    tablas = []
    for t in s.find_all("table"):
        trs = t.find_all("tr")
        cab = [x.get_text(" ", strip=True) for x in trs[0].find_all(["td", "th"])] if trs else []
        tablas.append({"filas": len(trs), "cabecera": cab[:8]})
    pdfs = sorted({a["href"] for a in s.find_all("a", href=True) if re.search(r"\.pdf($|\?)", a["href"], re.I)})
    xls = sorted({a["href"] for a in s.find_all("a", href=True) if re.search(r"\.(xlsx?|csv)($|\?)", a["href"], re.I)})
    ifr = sorted({i.get("src", "") for i in s.find_all("iframe")})
    tit = s.title.get_text(strip=True) if s.title else ""
    pub = (s.find("meta", attrs={"property": "article:published_time"}) or {}).get("content", "") if s.find("meta", attrs={"property": "article:published_time"}) else ""
    mod = (s.find("meta", attrs={"property": "article:modified_time"}) or {}).get("content", "") if s.find("meta", attrs={"property": "article:modified_time"}) else ""
    inv.append({"archivo": nombre, "url": url, "url_final": d.get("url_final", url), "http": d["http"], "titulo": tit, "publicado": pub,
                "modificado": mod, "tablas": tablas, "pdfs": pdfs, "hojas": xls, "iframes": ifr})
    print(nombre, d["http"], "tablas:", [(t["filas"], t["cabecera"][:3]) for t in tablas], "pdf:", len(pdfs), flush=True)
for nombre, url in WAYBACK.items():
    d, destino = guardar_crudo(r, url, nombre, "captura del archivo de Internet de una pagina de Indepaz", man)
    print(nombre, d["http"], destino.stat().st_size if destino.exists() else 0, flush=True)
for nombre, url in PDFS.items():
    d, destino = guardar_crudo(r, url, nombre, "PDF de Indepaz con listado nominal", man)
    print(nombre, d["http"], destino.stat().st_size if destino.exists() else 0, flush=True)
(CRUDOS / "inventario_paginas.json").write_text(json.dumps(inv, ensure_ascii=False, indent=1), encoding="utf-8")
escribir_manifiesto(man)
print("peticiones de red en la tarea:", r.n)
