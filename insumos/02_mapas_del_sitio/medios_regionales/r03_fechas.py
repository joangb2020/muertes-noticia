# r03_fechas.py <medio> [<n_por_anio>]: mide si la fecha del mapa es de publicacion o de ultima modificacion.
# Muestra aleatoria (semilla 2026) de n URL por anio de calendario (2024, 2025 y 2026, por la fecha del mapa) del mapa completo
# del medio; baja cada pagina con la libreria (tarea reg_fechas_<medio>; el HTML queda en la cache) y compara la fecha del mapa
# (hora de Bogota) con la fecha de publicacion de la pagina (comun_reg.fecha_pub). Sin texto en la salida.
# La Ultima no se muestrea: su URL trae la fecha de publicacion (/AAAA/MM/DD/) y se compara con el lastmod del mapa entero.
# Salida: intermedios/medios_regionales/fechas_muestra_<medio>.csv (url, anio_mapa, fecha_mapa, lastmod, http, fecha_pagina,
# fuente_pagina, crudo_pagina, modificado_pagina, dif_dias = fecha_mapa - fecha_pagina).
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
from comun_reg import MEDIOS, MAPAS, INTER, raspador, texto, fecha_pub, de_pago
from prensa_web import extraer, TopeAlcanzado


def main(medio, n):
    cfg = MEDIOS[medio]
    m = pd.read_csv(MAPAS / medio / "completo.csv", dtype=str, keep_default_na=False).drop_duplicates("url")
    m = m[m.fecha != ""]
    m["anio_mapa"] = m.fecha.str[:4]
    if medio == "laultima":
        m["fecha_pagina"] = m.publicacion
        m["lastmod_bog"] = m.lastmod.map(lambda s: __import__("comun_reg").a_bogota(s))
        m["dif_dias"] = (pd.to_datetime(m.lastmod_bog) - pd.to_datetime(m.fecha_pagina)).dt.days
        out = m[m.anio_mapa.isin(["2022", "2023", "2024", "2025", "2026"])][["url", "anio_mapa", "fecha", "lastmod", "fecha_pagina", "dif_dias"]]
        out = out.rename(columns={"fecha": "fecha_ruta"})
        out.to_csv(INTER / f"fechas_muestra_{medio}.csv", index=False)
        print(out.groupby("anio_mapa").dif_dias.describe().to_string())
        return
    muestras = []
    for anio in ("2024", "2025", "2026"):
        s = m[m.anio_mapa == anio]
        if len(s):
            muestras.append(s.sample(min(n, len(s)), random_state=2026))
    s = pd.concat(muestras)
    r = raspador(f"reg_fechas_{medio}", tope=len(s) + 5, host=cfg["host"])
    filas = []
    for x in s.itertuples():
        try:
            d = r.bajar(x.url)
        except TopeAlcanzado as e:
            print("TOPE", e, flush=True); break
        f = {"url": x.url, "anio_mapa": x.anio_mapa, "fecha_mapa": x.fecha, "lastmod": x.lastmod, "http": d["http"]}
        html = texto(d)
        if d["http"] == 200 and html:
            meta = extraer(html, d.get("url_final", x.url))
            fp, fu, crudo = fecha_pub(meta, html)
            f.update({"fecha_pagina": fp, "fuente_pagina": fu, "crudo_pagina": crudo,
                      "modificado_pagina": (meta.get("ld_modificado") or meta.get("og_modificado") or "")[:30], "de_pago": de_pago(html),
                      "palabras": "" if de_pago(html) else meta.get("palabras", 0)})   # regla de pago: del cuerpo, nada
        filas.append(f)
        print(medio, len(filas), f.get("http"), f.get("fecha_mapa"), f.get("fecha_pagina"), flush=True)
    out = pd.DataFrame(filas)
    if "fecha_pagina" in out:
        out["dif_dias"] = (pd.to_datetime(out.fecha_mapa, errors="coerce") - pd.to_datetime(out.fecha_pagina, errors="coerce")).dt.days
    out.to_csv(INTER / f"fechas_muestra_{medio}.csv", index=False)
    print(medio, "peticiones de red:", r.n, flush=True)
    if "dif_dias" in out:
        print(out.dif_dias.value_counts(dropna=False).sort_index().to_string())


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 10)
