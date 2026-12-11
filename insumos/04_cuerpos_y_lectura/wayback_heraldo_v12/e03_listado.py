# e03_listado.py: listado de direcciones de nota de El Heraldo del periodo sin mapa propio, con su fecha estimada. Sin red: solo
# lee de la caché las páginas del índice ya respondidas (piloto y este tarea) y los listados del 27 de noviembre.
# Tres formas de dirección (piloto, sección 5.4):
#   nuevo       /seccion/AAAA/MM/DD/slug[-id]   fecha de la ruta (el sitio nuevo dio direcciones con fecha a las notas viejas)
#   viejo_id    /seccion/slug-id                fecha por el reloj del identificador (crece con la fecha; interpolación)
#   viejo_corto /seccion/slug-cortado           sin identificador: fecha = primera captura (cota superior; la mediana de demora es 0)
# Fuentes del índice (todas en la caché): tabla CONSULTAS. Escribe listado_LOCAL.csv (trae direcciones: no sale de la máquina) y
# listado.json (conteos). Uso: python -I e03_listado.py
import sys, pathlib, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from e2_comun import *

P0, P1 = pd.Timestamp("2023-12-26"), pd.Timestamp("2024-09-30")      # unión de las ventanas del conjunto, con margen
# (prefijo, desde, hasta, etiqueta): consultas del índice por sección del sitio y rango de primera captura
CONSULTAS = [("elheraldo.co/colombia/", "20240201", "20240920", "piloto_colombia"),
             ("elheraldo.co/judicial/", "20240201", "20240920", "piloto_judicial")]
f_extra = SAL / "consultas_e2.csv"          # consultas de este tarea (las escribe e05_indice.py)
if f_extra.exists():
    q = pd.read_csv(f_extra, dtype=str, keep_default_na=False).drop_duplicates(["prefijo", "desde", "hasta"])
    CONSULTAS += [(a, b, c, d) for a, b, c, d in zip(q.prefijo, q.desde, q.hasta, q.etiqueta) if (a, b, c) not in {x[:3] for x in CONSULTAS}]


def listado_27nov():
    reg = pd.read_csv(W.SAL / "consultas_cdx.csv", dtype=str, keep_default_na=False)
    reg = reg[(reg.completa == "1") & (reg.medio == "heraldo") & reg.prefijo.str.contains("/2024/")].drop_duplicates("id_consulta", keep="last")
    fr = []
    for qid in reg.id_consulta:
        f = W.CDX / f"{qid}.csv.gz"
        if f.exists(): fr.append(pd.read_csv(f, dtype=str, keep_default_na=False).assign(origen="cdx_27nov"))
    return pd.concat(fr, ignore_index=True), len(fr)


def main():
    n27, nq27 = listado_27nov()
    fr, info_q = [n27], []
    for pre, de, ha, et in CONSULTAS:
        t, comp, pags, clave = cdx_desde_cache(pre, de, ha, 1000)
        info_q.append({"etiqueta": et, "prefijo": pre, "desde": de, "hasta": ha, "paginas": pags, "filas": len(t), "completa": comp})
        fr.append(t.assign(origen=et))
    t = pd.concat(fr, ignore_index=True)
    t["uc"] = t.original.map(W.canon)
    t = t.sort_values("timestamp").drop_duplicates("uc").copy()
    t["captura"] = pd.to_datetime(t.timestamp.str[:8], format="%Y%m%d", errors="coerce")
    t["seccion"] = t.uc.str.split("/").str[1]
    t["slug"] = t.uc.str.split("/").str[-1]
    t["f_ruta"] = pd.to_datetime(t.uc.str.extract(r"/(20\d\d/\d\d/\d\d)/")[0], format="%Y/%m/%d", errors="coerce")
    t["id"] = pd.to_numeric(t.slug.str.extract(RX_ID)[0], errors="coerce")
    nuevo = t.uc.map(lambda u: W.es_nota("heraldo", u))
    viejo = t.f_ruta.isna() & (t.uc.str.count("/") == 2) & (t.slug.str.count("-") >= 3)
    t["forma"] = np.where(nuevo, "nuevo", np.where(viejo & t.id.notna(), "viejo_id", np.where(viejo, "viejo_corto", "")))
    t = t[t.forma != ""].copy()
    # reloj del identificador (como wbp07 del piloto): pares (id, fecha de ruta) de las direcciones nuevas
    x = t[(t.forma == "nuevo") & t.id.notna() & (t.f_ruta >= "2023-12-01") & (t.f_ruta < "2024-09-10")].sort_values("id")
    ids = x.id.values.astype(float); dias = (x.f_ruta - pd.Timestamp("2024-01-01")).dt.days.values.astype(float)
    rho = float(x.id.rank().corr(x.f_ruta.rank()))
    vi = t.forma == "viejo_id"
    est = np.interp(t.loc[vi, "id"].values.astype(float), ids, dias, left=-9999, right=9999)
    t["fecha_est"] = pd.NaT
    t.loc[vi, "fecha_est"] = pd.Timestamp("2024-01-01") + pd.to_timedelta(np.round(est), unit="D")
    t.loc[t.forma == "nuevo", "fecha_est"] = t.f_ruta
    t.loc[t.forma == "viejo_corto", "fecha_est"] = t.captura
    t["fecha_est"] = pd.to_datetime(t.fecha_est)
    t["fuente_fecha_est"] = t.forma.map({"nuevo": "ruta", "viejo_id": "reloj_id", "viejo_corto": "captura"})
    # misma nota en dos formas: por identificador, o por slug igual sin identificador
    t["slug0"] = t.slug.str.replace(RX_ID, "", regex=True)
    t["en_periodo"] = t.fecha_est.between(P0, P1)
    p = t[t.en_periodo].copy()
    orden = {"viejo_id": 0, "viejo_corto": 1, "nuevo": 2}           # se prefiere la captura de la época
    p["o"] = p.forma.map(orden)
    p = p.sort_values(["o", "timestamp"])
    dup_id = p.id.notna() & p.duplicated("id")
    dup_slug = p.duplicated(["seccion", "slug0"])
    p["duplicada_de_otra_forma"] = (dup_id | dup_slug).astype(int)
    p.drop(columns=["o"]).to_csv(SAL / "listado_LOCAL.csv", index=False)
    u = p[p.duplicada_de_otra_forma == 0]
    res = {"consultas_27nov_usadas": nq27, "consultas_indice": info_q, "reloj": {"pares": len(x), "correlacion_rangos": round(rho, 4)},
           "direcciones_de_nota": len(t), "por_forma": t.forma.value_counts().to_dict(),
           "en_periodo": int(t.en_periodo.sum()), "en_periodo_por_forma": p.forma.value_counts().to_dict(),
           "en_periodo_sin_duplicar": len(u), "sin_duplicar_por_forma": u.forma.value_counts().to_dict(),
           "sin_duplicar_por_seccion": u.seccion.value_counts().to_dict(),
           "sin_duplicar_por_mes": u.fecha_est.dt.strftime("%Y-%m").value_counts().sort_index().to_dict()}
    (SAL / "listado.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
