# f04_mapas_locales.py: paso 3 del estudio del marco ampliado. Mapas del sitio de medios locales de los departamentos donde quedan
# víctimas sin nota, elegidos SOLO entre los que ya figuran en los catálogos (fuentes colombianas de Media Cloud,
# dominios de GDELT) y que Media Cloud no cubre en 2024 y 2025 o cubre poco (cobertura_fuente_anio.csv).
# Es el instrumento principal del proyecto (catálogo por mapa del sitio) con la herramienta del proyecto:
# herramientas/prensa_web.py, tarea marco_ampliado_2026-12-11b (tope de la tarea 600; aquí hasta TOPE acumulado y
# como mucho POR_SITIO peticiones por sitio). Respeta robots.txt (la herramienta lo verifica por URL) y su Crawl-delay.
# Solo XML de mapas (no comprimidos .gz). Recorre las hojas de entradas de la más reciente a la más antigua y para
# cuando dos hojas seguidas tienen el 95 % o más de sus fechas antes del 29 de diciembre de 2023 (regla de r01_mapas.py).
# Salidas: f04_mapas_LOCAL.csv (direcciones: no compartir) y f04_sitios.csv (solo conteos por sitio). Uso: python f04_mapas_locales.py
import pathlib
import re
import sys

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
AQUI = pathlib.Path(__file__).resolve().parent
MN = pathlib.Path(r"<raiz_de_trabajo>")
sys.path.insert(0, str(MN / "02_datos" / "scripts" / "medios_regionales"))
from comun_reg import crawl_delay, parse_urlset, texto      # noqa: E402
from prensa_web import Raspador, TopeAlcanzado, mapa_urls   # noqa: E402

TAREA, TOPE, POR_SITIO = "marco_ampliado_2026-12-11b", 400, 18
LIMITE = "2023-12-29"
# sitio -> departamento de la zona (para el informe solo se usa el departamento)
SITIOS = [
    ("lavozdelcinaruco.com", "Arauca"), ("meridiano70.co", "Arauca"), ("canalcncarauca.com", "Arauca"),
    ("elnuevoliberal.com", "Cauca"), ("diariodelcauca.com.co", "Cauca"), ("comarcadigital.com", "Cauca"),
    ("llanoalmundo.com", "Meta"), ("eldiariodelllano.com", "Meta"), ("villavonoticias.com", "Meta"), ("viveelmeta.com", "Meta"),
    ("tucaqueta.com", "Caquetá"), ("ellider.com.co", "Caquetá"),
    ("noticiasuraba.com", "Antioquia"), ("elnordeste.com", "Antioquia"),
    ("wichosinforma.com", "Norte de Santander"), ("asiescucuta.com", "Norte de Santander"),
    ("casanarenoticias.com", "Casanare"),
]
RX_POST = re.compile(r"(post-sitemap|posts-post|posttype-post|sitemap-post|/post\b|sitemap_post|noticia|news-sitemap-\d|articulo)", re.I)
RX_NO = re.compile(r"(page-sitemap|category|tag|author|attachment|image|video|product|wp-sitemap-(taxonomies|users)|\.gz$)", re.I)
RX_FECHA = re.compile(r"(20\d\d)[-_/]?(0[1-9]|1[0-2])")

r = Raspador(raiz=str(MN / "02_datos"), tarea=TAREA, tope=TOPE)
filas, resumen = [], []
for host, depto in SITIOS:
    n0, estado, hojas_ok, idx_url = r.n, "", 0, ""
    try:
        rp = r.robots(f"https://{host}/")
        cab = (MN / "02_datos" / "robots" / f"{host}.txt")
        if cab.exists() and cab.read_text(encoding="utf-8").split("\n", 1)[0].endswith("http=0"):
            raise RuntimeError("robots sin respuesta")
        r.pausa = max(3.5, crawl_delay(host))
        rob = (MN / "02_datos" / "robots" / f"{host}.txt").read_text(encoding="utf-8") if (MN / "02_datos" / "robots" / f"{host}.txt").exists() else ""
        cand = [c if c.startswith("http") else f"https://{host}/{c.lstrip('/')}"   # mapas declarados con ruta relativa
                for c in re.findall(r"(?im)^\s*sitemap\s*:\s*(\S+)", rob)]
        cand += [f"https://{host}/sitemap_index.xml", f"https://{host}/wp-sitemap.xml", f"https://{host}/sitemap.xml"]
        tipo, hijos, urlset = "", [], []
        for c in dict.fromkeys(cand):
            if c.endswith(".gz") or r.n - n0 >= POR_SITIO:
                continue
            d = r.bajar(c)
            if d["http"] in (0, 503, 521, 522, 523, 524):   # sitio caído: no se insiste (cada intento tarda minutos)
                estado = f"sin respuesta ({d['http']})"
                break
            if d["http"] != 200:
                continue
            t = texto(d)
            tipo, xs = mapa_urls(t)
            if tipo == "indice" and xs:
                hijos, idx_url = xs, c
                break
            if tipo == "urlset" and xs:
                urlset, idx_url = parse_urlset(t), c
                break
        if hijos:
            # índices anidados (un índice de índices): se abre un nivel más para los que parecen de entradas
            sub = [h for h in hijos if "index" in h[0].lower() and RX_POST.search(h[0])]
            for s in sub[:2]:
                if r.n - n0 >= POR_SITIO:
                    break
                d = r.bajar(s[0])
                if d["http"] == 200:
                    t2, xs2 = mapa_urls(texto(d))
                    if t2 == "indice":
                        hijos += xs2
            post = [h for h in hijos if RX_POST.search(h[0]) and not RX_NO.search(h[0]) and "index" not in h[0].lower()]
            if not post:
                post = [h for h in hijos if not RX_NO.search(h[0]) and "index" not in h[0].lower()]
            con_fecha = [h for h in post if RX_FECHA.search(h[0])]
            if len(con_fecha) >= max(3, len(post) // 2):
                sel = []
                for h in con_fecha:
                    m = RX_FECHA.search(h[0])
                    ym = f"{m.group(1)}-{m.group(2)}"
                    if "2023-12" <= ym <= "2026-01":
                        sel.append(h)
                sel.sort(key=lambda h: h[0], reverse=True)
                parar_por_fecha = False
            else:
                sel = sorted(post, key=lambda h: (h[1] or "", h[0]), reverse=True)
                parar_por_fecha = True
            viejas = 0
            for loc, lm, _ in sel:
                if r.n - n0 >= POR_SITIO:
                    estado = "tope del sitio"
                    break
                d = r.bajar(loc)
                if d["http"] != 200:
                    continue
                f = parse_urlset(texto(d))
                hojas_ok += 1
                for x in f:
                    x.update(medio=host, depto_zona=depto, hoja=loc)
                filas += f
                fe = [x["fecha"] for x in f if x["fecha"]]
                frac = sum(1 for z in fe if z < LIMITE) / len(fe) if fe else 0
                viejas = viejas + 1 if frac >= 0.95 else 0
                if parar_por_fecha and viejas >= 2:
                    break
        elif urlset:
            for x in urlset:
                x.update(medio=host, depto_zona=depto, hoja=idx_url)
            filas += urlset
            hojas_ok = 1
        estado = estado or ("sin mapa" if not (hijos or urlset) else "ok")
    except TopeAlcanzado:
        estado = "tope de la tarea"
    except RuntimeError:
        estado = "sin respuesta (robots)"
    sitio = [x for x in filas if x["medio"] == host]
    fe = sorted(x["fecha"] for x in sitio if x["fecha"])
    en = [z for z in fe if "2023-12-29" <= z <= "2026-01-21"]
    resumen.append({"sitio": host, "departamento_zona": depto, "estado": estado, "peticiones": r.n - n0, "hojas": hojas_ok,
                    "urls": len(sitio), "urls_periodo_nucleo": len(en), "fecha_min": fe[0][:7] if fe else "",
                    "fecha_max": fe[-1][:7] if fe else "", "robots_permite_raiz": int(rp.can_fetch("*", f"https://{host}/")) if 'rp' in dir() else ""})
    print(resumen[-1], "| peticiones de la tarea:", r.n, flush=True)
    if estado == "tope de la tarea":
        break

pd.DataFrame(filas).to_csv(AQUI / "f04_mapas_LOCAL.csv", index=False)
pd.DataFrame(resumen).to_csv(AQUI / "f04_sitios.csv", index=False)
print("filas:", len(filas), "| peticiones de la tarea:", r.n)
