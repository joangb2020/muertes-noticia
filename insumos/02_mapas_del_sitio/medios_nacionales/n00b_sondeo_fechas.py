# n00b_sondeo_fechas.py: prueba de las dos fuentes que reemplazan a /wp-json/ (vetada) en los medios WordPress.
#  (a) feed mensual del archivo de WordPress (/AAAA/MM/feed/, con ?paged=N): trae titular y fecha de publicacion.
#  (b) mapas de Yoast de Las2orillas (post-sitemapN.xml): traen la ultima modificacion. Se compara con la fecha de publicacion
#      que la v9 obtuvo por /wp-json/ en 2024 (ext2024/datos/sitemaps/las2orillas.csv) para saber si sirve como fecha.
# Tarea nac_sondeo_wp (misma bitacora que n00), tope 40 en total.
import re, html, email.utils
import pandas as pd
from comun_nac import raspador, parse_urlset, EXT24

r = raspador("nac_sondeo_wp", tope=40)


def feed(body):
    filas = []
    for it in re.findall(r"<item>(.*?)</item>", body or "", flags=re.S):
        li = re.search(r"<link>\s*(.*?)\s*</link>", it, re.S)
        ti = re.search(r"<title>\s*(.*?)\s*</title>", it, re.S)
        pdx = re.search(r"<pubDate>\s*(.*?)\s*</pubDate>", it, re.S)
        if not li:
            continue
        t = re.sub(r"^<!\[CDATA\[(.*)\]\]>$", r"\1", ti.group(1) if ti else "", flags=re.S)
        f = email.utils.parsedate_to_datetime(pdx.group(1)).date().isoformat() if pdx else ""
        filas.append({"url": html.unescape(li.group(1)), "fecha": f, "titulo": html.unescape(t)})
    return filas


for host in ["verdadabierta.com", "www.colombiainforma.info"]:
    for pag in (1, 2):
        u = f"https://{host}/2023/03/feed/" + (f"?paged={pag}" if pag > 1 else "")
        d = r.bajar(u)
        f = feed(d["html"]) if d["http"] == 200 else []
        print(host, pag, d["http"], len(f), f[:2] + f[-1:], flush=True)

v9 = pd.read_csv(EXT24 / "datos" / "sitemaps" / "las2orillas.csv")
for n in (1, 55, 62):
    u = "https://www.las2orillas.co/post-sitemap.xml" if n == 1 else f"https://www.las2orillas.co/post-sitemap{n}.xml"
    d = r.bajar(u)
    f = pd.DataFrame(parse_urlset(d["html"]))
    print("las2orillas", n, d["http"], len(f), f.fecha.min() if len(f) else "", f.fecha.max() if len(f) else "", flush=True)
    if len(f):
        m = f.merge(v9.rename(columns={"fecha": "fecha_pub"}), on="url")
        if len(m):
            dif = (pd.to_datetime(m.fecha) - pd.to_datetime(m.fecha_pub)).dt.days
            print("   comparadas con /wp-json/ de la v9:", len(m), "dif. dias (lastmod - publicacion):", dif.describe().round(1).to_dict(),
                  "iguales:", int((dif == 0).sum()), "a 1 dia:", int((dif.abs() <= 1).sum()), flush=True)
        print("   orden de la pagina (primeras fechas):", f.fecha.head(5).tolist(), "ultimas:", f.fecha.tail(5).tolist())
