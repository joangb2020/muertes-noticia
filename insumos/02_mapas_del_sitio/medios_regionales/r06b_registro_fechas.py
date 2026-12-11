# r06b_registro_fechas.py: rehace intermedios/medios_regionales/paginas_fechas_regionales.csv con TODAS las paginas que bajaron las
# tareas reg_cuerpos_<medio> y reg_fechas_<medio> (URL con respuesta 200 en sus bitacoras), leidas de la cache de la libreria. Sin red.
# Una fila por URL: url, medio, http, publicado_iso, fuente_publicado (comun_reg.fecha_pub). r05_emparejar.py lo usa como fechas de
# pagina conocidas.
import sys, glob, json, gzip, hashlib, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
from comun_reg import DATOS, INTER, fecha_pub
from prensa_web import extraer

filas = []
for f in sorted(glob.glob(str(DATOS / "bitacoras" / "reg_cuerpos_*.csv")) + glob.glob(str(DATOS / "bitacoras" / "reg_fechas_*.csv"))):
    medio = pathlib.Path(f).stem.split("_", 2)[2]
    b = pd.read_csv(f, dtype=str, keep_default_na=False)
    for u in b[(b.http == "200") & ~b.motivo.str.contains("robots")].url.unique():
        k = hashlib.sha1(u.encode("utf-8")).hexdigest()
        c = DATOS / "cache_web" / k[:2] / f"{k}.json.gz"
        if not c.exists():
            continue
        with gzip.open(c, "rt", encoding="utf-8") as fh:
            d = json.load(fh)
        html = d.get("html") or ""
        p, fu, _ = fecha_pub(extraer(html, d.get("url_final", u)), html) if html else ("", "", "")
        filas.append({"url": u, "medio": medio, "http": 200, "publicado_iso": p, "fuente_publicado": fu})
t = pd.DataFrame(filas).drop_duplicates("url", keep="last")
t.to_csv(INTER / "paginas_fechas_regionales.csv", index=False)
print(len(t), "paginas;", t.groupby("medio").size().to_dict(), "sin fecha:", int((t.publicado_iso == "").sum()))
