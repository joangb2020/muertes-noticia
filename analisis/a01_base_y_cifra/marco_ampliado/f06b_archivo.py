# f06b_archivo.py: las direcciones de f06 que dieron 404, buscadas en el archivo de Internet (CDX exacto, con y sin barra
# final; hasta tres capturas). Misma tarea y tope acumulado de 600. Actualiza f06_bajadas_LOCAL.csv con url_leida y http.
import pathlib
import sys
from urllib.parse import urlsplit

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
AQUI = pathlib.Path(__file__).resolve().parent
MN = pathlib.Path(r"<raiz_de_trabajo>")
sys.path.insert(0, str(MN / "articulo_2026-12" / "fuentes_externas" / "cruce" / "marco_ampliado_2026-12-11"))
import ma_comun as M                                   # noqa: E402
from prensa_web import Raspador, TopeAlcanzado         # noqa: E402

B = pd.read_csv(AQUI / "f06_bajadas_LOCAL.csv", dtype=str, keep_default_na=False)
if "url_leida" not in B:
    B["url_leida"] = B.url.where(B.http == "200", "")
r = Raspador(raiz=str(MN / "02_datos"), tarea="marco_ampliado_2026-12-11b", tope=600)
for i in B.index[B.http == "404"]:
    u = B.at[i, "url"]
    sp = urlsplit(u)
    base = sp.netloc + sp.path
    try:
        caps = r.wayback_cdx(base, tipo="exact", filtros=("statuscode:200",))
        if not caps:
            caps = r.wayback_cdx(base[:-1] if base.endswith("/") else base + "/", tipo="exact", filtros=("statuscode:200",))
        for c in sorted(caps, key=lambda z: z["timestamp"])[:3]:
            d = r.wayback_pagina(c["timestamp"], c["original"])
            if d["http"] == 200:
                n = M.nota_de_html(u, B.at[i, "medio"], html=d["html"], url_final=c["original"])
                B.at[i, "http"] = "200"
                B.at[i, "url_leida"] = f"https://web.archive.org/web/{c['timestamp']}id_/{c['original']}"
                if n and n["palabras_cuerpo"] >= 50:
                    break
        print("capturas:", len(caps))
    except TopeAlcanzado:
        print("tope")
B.to_csv(AQUI / "f06_bajadas_LOCAL.csv", index=False)
print("peticiones de la tarea:", r.n, "| estado:", B.http.value_counts().to_dict())
