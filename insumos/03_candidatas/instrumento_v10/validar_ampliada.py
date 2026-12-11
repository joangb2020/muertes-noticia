# validar_ampliada.py: la búsqueda ampliada frente a las notas que halló la validación empírica (00_revision\construccion\validacion_empirica\
# decisiones.csv; lectura automática con modelo de lenguaje, no humana). Para cada nota con decisión 1, 1h o 1e dice si la v10 la propone
# como candidata (primera pasada o ampliada, con su prioridad) y, si no, por qué. Prueba también confirmar_por_cuerpo con los cuerpos que
# hay en caché (lecturas de la v9 y caché web de la fase 1), sin red.
# Salidas en intermedios\instrumento_v10\: validacion_ampliada.csv (sin URL: md5) y validacion_ampliada.json.
import sys, pathlib, json, hashlib, gzip, re, urllib.parse
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import instrumento as I, datos as D, correr as C

VAL = D.RAIZ / "00_revision" / "construccion" / "validacion_empirica"
sys.path.insert(0, str(D.RAIZ / "herramientas"))


def canon_corta(e):
    e = str(e).strip()
    if not e.startswith("http"): e = "https://" + e
    return I.url_canonica(e)


def cuerpo(url):
    """Texto del cuerpo desde las cachés locales (v9: párrafos; fase 1: HTML de la librería, extraído con trafilatura)."""
    h = hashlib.md5(url.encode()).hexdigest()
    for d in (D.V9 / "cache_notas", D.EXT / "cache_notas"):
        f = d / f"{h}.json"
        if f.exists():
            try:
                j = json.loads(f.read_text(encoding="utf-8"))
                return " ".join([j.get("titulo", "")] + list(j.get("parrafos", []))), j.get("publicado", "")
            except Exception:
                pass
    try:
        import prensa_web as P
        k = P._clave(url); f = D.DATOS / "cache_web" / k[:2] / f"{k}.json.gz"
        if f.exists():
            with gzip.open(f, "rt", encoding="utf-8") as fh: j = json.load(fh)
            x = P.extraer(j.get("html", ""), url)
            return x.get("texto", ""), x.get("fecha_publicacion", "") or x.get("fecha_traf", "")
    except Exception:
        pass
    return None, ""


def main():
    dec = pd.read_csv(VAL / "decisiones.csv", dtype=str, keep_default_na=False)
    rev = pd.read_csv(VAL / "datos" / "victimas_sin_nota_revisadas.csv")
    v21 = set(rev[rev.n_medios > 0].id)
    pos = dec[dec.decision_modelo.isin(["1", "1h", "1e"]) & (dec.evidencia != "")].copy()
    pos["url_canonica"] = pos.evidencia.map(canon_corta)
    filas = []
    nombres = pd.concat([D.casos_v10(a) for a in (2024, 2025)]).set_index("id_caso")
    for anio in (2024, 2025):
        ev = pd.read_csv(D.SAL / f"evidencia_{anio}.csv", dtype={"prioridad_ampliada": float})
        idx = {}
        RANGO = {"instrumento": 0, "extra": 1, "ampliada": 2, "extra_saturada": 3, "previa": 4}
        for r in ev.sort_values("prioridad_ampliada").itertuples():   # por par: primera pasada antes que ampliada; la mejor prioridad
            k = (r.id_caso, r.url_canonica)
            if k not in idx or RANGO.get(r.tipo, 9) < RANGO.get(idx[k][0], 9): idx[k] = (r.tipo, r.prioridad_ampliada, r.demora_dias)
        mapas = {}
        for r in pos[pos.anio == str(anio)].itertuples():
            t = idx.get((r.id, r.url_canonica))
            razon = ""
            if r.medio not in mapas:
                m = D.mapa(anio, r.medio, nuevos=True); mapas[r.medio] = {I.url_canonica(u): (u, f, ti) for u, f, ti in zip(m.url, m.fecha, m.titulo)} if m is not None else {}
            x = mapas[r.medio].get(r.url_canonica)
            if t is None:
                if x is None: razon = "no está en el mapa"
                else:
                    tx = I.texto_emparejable(x[0], x[2])
                    if not I.VIOL_AMPLIA.search(tx): razon = "sin palabra de muerte ni violencia en slug o titular"
                    else: razon = "sin ancla en slug o titular (o fuera de ventana por la fecha resuelta)"
            texto_c, pub = cuerpo(x[0]) if x is not None else (None, "")
            conf = ""
            if texto_c and r.id in nombres.index:
                v = nombres.loc[r.id]
                conf = I.confirmar_por_cuerpo(texto_c, v.nombre, v.municipio, fecha_hecho=v.fecha, fecha_nota=None)["resultado"]
            filas.append({"id_caso": r.id, "medio": r.medio, "anio": anio, "paso": r.paso, "estado_v9": r.estado_v9, "decision": r.decision_modelo,
                          "de_las_21": int(r.id in v21), "tipo_v10": t[0] if t else "", "prioridad_ampliada": t[1] if t else np.nan,
                          "demora": t[2] if t else np.nan, "razon_si_no": razon, "cuerpo_en_cache": int(texto_c is not None), "confirmar_por_cuerpo": conf,
                          "url_md5": hashlib.md5(r.url_canonica.encode()).hexdigest()})
    t = pd.DataFrame(filas)
    t["dentro_corte3"] = (t.tipo_v10.isin(["instrumento", "extra"]) | ((t.tipo_v10 == "ampliada") & (t.prioridad_ampliada <= 3))).astype(int)
    t.to_csv(D.SAL / "validacion_ampliada.csv", index=False)
    s21 = t[t.de_las_21 == 1]
    res = {"notas_positivas": len(t), "propuestas": int((t.tipo_v10 != "").sum()),
           "por_tipo": t.tipo_v10.replace("", "no propuesta").value_counts().to_dict(),
           "ampliadas_por_prioridad": t[t.tipo_v10 == "ampliada"].prioridad_ampliada.value_counts().sort_index().to_dict(),
           "razones_no": t[t.tipo_v10 == ""].razon_si_no.value_counts().to_dict(),
           "dentro_corte3": int(t.dentro_corte3.sum()),
           "21_victimas_dentro_corte3": int(t[(t.de_las_21 == 1) & (t.dentro_corte3 == 1)].id_caso.nunique()),
           "21_notas_dentro_corte3": int(t[(t.de_las_21 == 1)].dentro_corte3.sum()),
           "21_victimas": {"notas": len(s21), "propuestas": int((s21.tipo_v10 != "").sum()), "victimas": int(s21.id_caso.nunique()),
                           "victimas_con_alguna_propuesta": int(s21[s21.tipo_v10 != ""].id_caso.nunique()),
                           "victimas_sin_propuesta": sorted(set(s21.id_caso) - set(s21[s21.tipo_v10 != ""].id_caso))},
           "cuerpo": t[t.cuerpo_en_cache == 1].groupby(["decision", "confirmar_por_cuerpo"]).size().reset_index().values.tolist()}
    (D.SAL / "validacion_ampliada.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
