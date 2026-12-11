# costo_ampliada.py: costo en URL de la búsqueda ampliada por año, antes de leerla. Uso: python -I costo_ampliada.py
# Por año: pares y URL distintas por prioridad (acumuladas), con la ventana completa y con la corta [t-1, t+5]; candidatas por celda
# (todas las celdas observadas, celdas sin candidatas en la primera pasada y, en 2024 y 2025, celdas cuya primera pasada ya quedó
# refutada con los códigos de la v9); cuántas ya están en una caché de lectura. Salida: intermedios\instrumento_v10\costo_ampliada.json.
import sys, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import datos as D


def resumen(n):
    n = pd.Series(n)
    return {"celdas": int(len(n)), "con_alguna": int((n > 0).sum()), "media": round(float(n.mean()), 2) if len(n) else 0,
            "mediana": float(n.median()) if len(n) else 0, "p90": float(n.quantile(0.9)) if len(n) else 0, "max": int(n.max()) if len(n) else 0}


def main():
    out = {}
    for anio in (2024, 2025, 2026):
        f = D.SAL / f"evidencia_{anio}.csv"
        if not f.exists(): continue
        ev = pd.read_csv(f); cel = pd.read_csv(D.SAL / f"celdas_{anio}.csv")
        amp = pd.read_csv(D.SAL / f"candidatas_ampliadas_{anio}.csv")
        e = ev[ev.tipo == "ampliada"]
        r = {"pares": len(e), "urls": int(e.url_canonica.nunique()), "ya_en_cache": int(amp.ya_leida_en_cache.sum())}
        for p in (1, 2, 3, 4, 5):
            s = e[e.prioridad_ampliada <= p]
            r[f"hasta_prioridad_{p}"] = {"pares": len(s), "urls": int(s.url_canonica.nunique()),
                                         "urls_ventana_corta": int(s[s.ventana_corta == 1].url_canonica.nunique())}
        obs = cel[cel.obs_estricta.astype(bool)]
        r["por_celda_observada"] = resumen(obs.n_ampliadas)
        r["por_celda_observada_p12"] = resumen(obs.n_ampliadas_p12)
        sin = obs[obs.n_candidatas == 0]
        r["celdas_sin_candidatas_primera_pasada"] = resumen(sin.n_ampliadas)
        r["urls_para_celdas_sin_candidatas"] = int(e.merge(sin[["id_caso", "medio"]]).url_canonica.nunique())
        vh = D.SAL / f"verdad_hoy_{anio}.csv"
        if vh.exists():
            v = pd.read_csv(vh)
            ref = obs.merge(v[v.estado_verdad_primera_pasada == "leida_sin_nota"][["id_caso", "medio"]])
            r["celdas_refutadas_primera_pasada"] = resumen(ref.n_ampliadas)
            r["urls_para_celdas_refutadas"] = int(e.merge(ref[["id_caso", "medio"]]).url_canonica.nunique())
            obj = pd.concat([sin[["id_caso", "medio"]], ref[["id_caso", "medio"]]])
            r["urls_celdas_objetivo"] = int(e.merge(obj).url_canonica.nunique())
            for p in (1, 2, 3, 4, 5):
                r[f"urls_celdas_objetivo_hasta_p{p}"] = int(e[e.prioridad_ampliada <= p].merge(obj).url_canonica.nunique())
        out[anio] = r
    (D.SAL / "costo_ampliada.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
