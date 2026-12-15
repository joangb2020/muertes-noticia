# m03_lectura_A.py: lector A (reglas) sobre todas las candidatas nota por masacre, 2022 a 2025. Sin red.
# Lector: m_lector.py (copia congelada de f4_lector v2: municipio, marca colectiva, fecha en ventana, trata del hecho,
# recuento, desempate por número). Texto: m_texto.py (corpus de la base, caché de la librería, archivo de Internet; si no hay
# texto, el titular del mapa o el slug).
# Regla N (nombre): los pares que la base emparejó por nombre con una víctima de la lista que murió en la masacre no los
# lee el lector A: heredan el código final de la base (lector A de la base, modelo local y adjudicador) para el par nota y
# víctima: 1 si la base dio 1 dentro de la ventana, M o X si dio eso. Se marcan con fuente_codigo = base_por_nombre.
# Escribe datos_LOCAL/lectura_A_LOCAL.csv.
import sys, pathlib, time
import numpy as np, pandas as pd
MN = pathlib.Path("<raiz_de_trabajo>")
AQUI = MN / "<carpeta_de_estudios>/masacres"
sys.path.insert(0, str(MN / "02_datos/scripts/instrumento_v10")); sys.path.insert(0, str(AQUI / "guiones"))
import instrumento as I
import m_lector as L
import m_texto as T


def masacres_preparadas():
    P = pd.read_csv(AQUI / "datos_LOCAL/masacres_LOCAL.csv", parse_dates=["fecha"])
    casos = pd.DataFrame({"id_caso": P.id_masacre, "nombre": "", "municipio": P.mun_n, "departamento": P.dep_n, "fecha": P.fecha})
    prep = I.preparar_casos(casos, "v10")
    MS = {}
    for i, c in enumerate(prep.CL):
        c.n = int(P.n_victimas[i]) if pd.notna(P.n_victimas[i]) else -1
        c.id = P.id_masacre[i]; MS[c.id] = c
    OTRAS = {k: [o for o in MS.values() if o.id != k and o.mun_n == c.mun_n and o.dep_n == c.dep_n and abs((o.fecha - c.fecha).days) <= 30]
             for k, c in MS.items()}
    M = pd.read_csv(MN / "articulo_2026-12/datos_nuevos/<carpeta_masacres_indepaz>/masacres_2020_2026.csv")
    muns = sorted(({I.norm_v10(x) for x in M.mun if len(I.norm_v10(x)) >= 4} | set(P.mun_n)) - I._MUN_COMUNES)
    return P, MS, OTRAS, muns


def main():
    t0 = time.time()
    P, MS, OTRAS, muns = masacres_preparadas()
    E = pd.read_csv(AQUI / "datos_LOCAL/candidatas_LOCAL.csv", keep_default_na=False, dtype={"wb_timestamp": str})
    E = E[E.saturada == 0].copy()
    NB = pd.read_csv(AQUI / "datos_LOCAL/pares_nombre_base_LOCAL.csv", dtype=str, keep_default_na=False)
    NB = {(a, b): (c, d) for a, b, c, d in zip(NB.id_nota, NB.id_masacre, NB.codigo_final, NB.fuera_ventana)}
    fiab = {a: pd.read_csv(MN / f"02_datos/intermedios/instrumento_v10/fecha_confiable_{a}.csv").set_index("medio") for a in (2022, 2023, 2024, 2025)}
    cache_txt, out = {}, []
    for r in E.itertuples():
        c = MS[r.id_masacre]
        kt = (r.url_c, r.fuente)
        if kt not in cache_txt:
            cache_txt[kt] = T.texto(r.url, r.id_nota, r.medio, r.fuente, r.wb_timestamp)
        t = cache_txt[kt]
        fz = fiab[r.anio].loc[r.medio] if r.medio in fiab[r.anio].index else None
        if t is not None:
            fuente = t["fuente"]
            fecha = pd.Timestamp(t["fecha_pagina"]) if t["fecha_pagina"] else pd.Timestamp(r.fecha_nota)
            fiable = bool(t["fecha_pagina"])
            cod, mot = L.leer(c, t["titulo"] or r.titulo, t["cuerpo"], fecha, fiable, OTRAS[c.id], muns, solo_titular=not t["cuerpo"])
        else:
            fuente = "titular_del_mapa" if r.fuente == "mapa" else "slug_del_archivo"
            fecha = pd.Timestamp(r.fecha_nota)
            dem = (fecha - c.fecha).days
            if r.fuente == "wayback":
                fiable = r.fuente_fecha == "wayback_ruta"
            else:
                fiable = (r.fuente_fecha == "pagina_datePublished" or r.fuente_fecha.startswith("mapa_lastmod") or
                          (fz is not None and (bool(fz.fecha_confiable) or (bool(fz.fecha_a_un_dia) and -2 <= dem <= 20))))
            cod, mot = L.leer(c, r.titulo or I.slug(r.url).replace("-", " "), [], fecha, fiable, OTRAS[c.id], muns, solo_titular=True)
        fcod = "lector_A"
        cod_lugar = cod                      # código por lugar, antes de la regla N (para medir qué recupera el nombre)
        if r.por_nombre == 1 and (r.id_nota, r.id_masacre) in NB:
            bc, fv = NB[(r.id_nota, r.id_masacre)]
            fcod = "base_por_nombre"
            if bc == "1" and fv != "1":
                cod, mot = "1", "nombre_victima_lista_base_1"
            elif bc == "1":
                cod, mot = "0", "nombre_victima_lista_fuera_de_ventana"
            elif cod != "1":
                cod, mot = bc, f"nombre_victima_lista_base_{bc}"
            else:
                fcod = "lector_A"   # la base dio M o X y A dio 1 por lugar: es un 1 del lector A, no de la base
        out.append({"id_masacre": r.id_masacre, "anio": r.anio, "medio": r.medio, "id_nota": r.id_nota, "url_c": r.url_c, "regla": r.regla,
                    "cierta": r.cierta, "fuente": r.fuente, "por_nombre": r.por_nombre, "fuente_texto": fuente,
                    "fecha_lectura": str(fecha.date()), "codigo_A": cod, "motivo_A": mot, "fuente_codigo": fcod, "codigo_lugar": cod_lugar})
    O = pd.DataFrame(out)
    O.to_csv(AQUI / "datos_LOCAL/lectura_A_LOCAL.csv", index=False)
    print("pares leídos:", len(O), f"({time.time() - t0:.0f} s)")
    O["ft"] = O.fuente_texto.str.replace("_solo_titular_de_pago", "+pago")
    print(pd.crosstab([O.anio, O.ft], O.codigo_A).to_string())
    print(pd.crosstab(O.regla, O.codigo_A).to_string())


if __name__ == "__main__":
    main()
