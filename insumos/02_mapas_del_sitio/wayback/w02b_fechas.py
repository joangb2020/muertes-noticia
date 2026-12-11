# w02b_fechas.py: en los medios sin fecha en la URL (El Espectador, Blu, La Silla Vacía), la fecha de una URL que el mapa no trae
# es la primera captura listada, que solo acota la publicación por arriba: muchas son notas viejas recapturadas. Para corregir la
# fracción fuera del mapa se baja una muestra aleatoria simple (semilla fija) de 40 de esas URL por medio (todas si hay menos),
# sin el formato viejo ni las variantes de slug, y se lee la fecha de publicación de la página (sitio; si no responde, Wayback).
# Escribe intermedios\wayback\fechas_muestra_fuera_mapa.csv (una fila por URL, sin texto).
# Uso: python -I w02b_fechas.py [--cupo N] [medios]
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from comun_wb import *
from prensa_web import extraer, fecha_publicacion, TopeAlcanzado
from w04_confirmar import bajar_una

N_MUESTRA = 40


def main(argv):
    cupo = int(argv[argv.index("--cupo") + 1]) if "--cupo" in argv else 200
    medios = [a for a in argv if a in MEDIOS] or [m for m in MEDIOS if m not in CON_FECHA_EN_URL]
    mu = pd.read_csv(SAL / "muestra_ventanas.csv", dtype={"id_caso": str})
    out_f = SAL / "fechas_muestra_fuera_mapa.csv"
    prev = pd.read_csv(out_f, dtype=str, keep_default_na=False) if out_f.exists() else pd.DataFrame(columns=["url_canonica"])
    filas = []
    usadas0 = usadas_global()
    for k, medio in enumerate(medios):
        f = SAL / f"urls_wayback_{medio}.csv.gz"
        if not f.exists(): continue
        w = pd.read_csv(f, dtype=str, keep_default_na=False)
        x = w[(w.en_mapa == "0") & (w.formato_viejo == "0") & (w.variante_de_mapa == "0") & (w.n_ventanas.astype(int) > 0)]
        x = x.sort_values("url_canonica").reset_index(drop=True)
        rng = np.random.default_rng([SEMILLA, 77, k])
        idx = sorted(rng.choice(len(x), size=min(N_MUESTRA, len(x)), replace=False)) if len(x) else []
        s = mu[mu.medio == medio]
        for i in idx:
            r = x.iloc[i]
            if r.url_canonica in set(prev.url_canonica): continue
            gastadas = usadas_global() - usadas0
            if gastadas >= cupo: print("cupo agotado"); break
            anio = int(r.anios_ventana.split(";")[0])
            try:
                info, m = bajar_una(medio, anio, r.original, r.timestamp, cupo - gastadas)
            except TopeAlcanzado as e:
                print("TOPE", e); break
            fp, ffp = fecha_publicacion(m) if m else ("", "")
            en_v = ""
            if fp:
                t = pd.Timestamp(fp)
                en_v = int(any(pd.Timestamp(a) <= t <= pd.Timestamp(b) for a, b in zip(s.ventana_desde, s.ventana_hasta)))
            filas.append({"medio": medio, "url_canonica": r.url_canonica, "primera_captura": r.primera_captura, "marco": len(x),
                          "muestra": len(idx), "fuente_cuerpo": info["fuente_cuerpo"], "http_sitio": info["http_sitio"],
                          "http_wayback": info["http_wayback"], "fecha_publicacion": fp, "fuente_fecha": ffp,
                          "publicada_desde_2022": int(fp >= "2022-01-01") if fp else "", "en_ventanas_de_la_muestra": en_v,
                          "dias_hasta_primera_captura": (pd.Timestamp(r.primera_captura) - pd.Timestamp(fp)).days if fp else ""})
            print(medio, r.url_canonica[:90], fp, en_v, flush=True)
    P = pd.concat([prev, pd.DataFrame(filas)])
    P.to_csv(out_f, index=False)
    print(P.groupby("medio").agg(n=("url_canonica", "size")).to_string())


if __name__ == "__main__":
    main(sys.argv[1:])
