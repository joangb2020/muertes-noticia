# e04_instrumento.py: pasa el instrumento v10 (sin editarlo) sobre el listado de El Heraldo del periodo sin mapa propio, para las
# víctimas de 2024, y se queda con los pares de las celdas del conjunto. Sin red.
# Igual que correr.py (modo v10): preparar_casos con todas las víctimas del año (la ambigüedad entre víctimas cuenta),
# emparejar_medio con extras y búsqueda ampliada (buscar_ampliada) fuera de los pares ya candidatos. Diferencias declaradas:
#   - las direcciones no traen titular: el texto emparejable es solo el slug (cortado en las viejas de titular largo);
#   - fecha estimada (e03): ruta (margen 0), reloj del identificador (margen de un día a cada lado), primera captura (cota superior:
#     margen de 7 días después de t+21 en el instrumento y ventana ampliada hasta t+28 en la búsqueda ampliada);
#   - sin frecuencias documentales (frec=None): no hay extras de «apellido raro» (prioridad 5, que no se lee);
#   - se descartan los pares con fecha estimada desde el 6-sep-2024 (esos días ya tienen mapa propio y su instrumento).
# Prioridad de lectura (la de correr.candidatas y c07): 1 N cierta, 2 P cierta, 3 R cierta, 4 incierta, 5 extra; ampliada 10 + la suya.
# Escribe evidencia_LOCAL.csv (pares con dirección) y candidatas.json (conteos). Uso: python -I e04_instrumento.py
import sys, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from e2_comun import *
import instrumento as I
import datos as D

MARGEN = {"ruta": (0, 0), "reloj_id": (1, 1), "captura": (0, 7)}      # (antes, después) en días


def main():
    L = pd.read_csv(SAL / "listado_LOCAL.csv", dtype=str, keep_default_na=False)
    L = L[L.duplicada_de_otra_forma == "0"].copy()
    L["fecha_est"] = pd.to_datetime(L.fecha_est)
    L = L[L.fecha_est < MIGRACION]
    notas = pd.DataFrame({"url": L.original, "fecha": L.fecha_est, "titulo": "", "fuente_fecha": L.fuente_fecha_est})
    notas["margen_antes"] = notas.fuente_fecha.map(lambda f: MARGEN[f][0])
    notas["margen"] = notas.fuente_fecha.map(lambda f: MARGEN[f][1])
    conj = pd.read_csv(SAL / "conjunto.csv", dtype=str)
    objetivo = set(conj.id_victima)
    sin_nota = set(conj[conj.sin_nota == "1"].id_victima)
    casos = D.casos_v10(2024)
    prep = I.preparar_casos(casos, "v10")
    cas = prep.casos
    print("víctimas de 2024:", len(cas), "| del conjunto en casos:", len(objetivo & set(cas.id_caso)), "| notas:", len(notas), flush=True)
    m = I.preparar_notas(notas, "v10")
    res = I.emparejar_medio(m, prep, extras=True, frec=None, ya_preparadas=True)
    ev = []
    for i, hs in res["hits"].items():
        for h in hs:
            ev.append(dict(i=i, url=h.url, url_c=h.url_c, tipo="instrumento", regla=h.regla, cierta=int(h.cierta), motivo=h.motivo,
                           demora=h.demora, fuente_fecha=h.fuente_fecha,
                           prioridad={"N": 1, "P": 2, "R": 3}[h.regla] if h.cierta else 4, prioridad_ampliada=""))
    for e in res["extras"]:
        ev.append(dict(i=e["i"], url=e["url"], url_c=e["url_c"], tipo="extra", regla="", cierta=0, motivo=e["motivo"], demora=e["demora"],
                       fuente_fecha=e["fuente_fecha"], prioridad=5, prioridad_ampliada=""))
    ya = {(x["i"], x["url_c"]) for x in ev}
    sinf = I.preparar_notas(notas, "v10", filtro_violencia=False)
    amp = I.buscar_ampliada(sinf[sinf.fuente_fecha != "captura"], prep, ya=ya)
    amp += [a for a in I.buscar_ampliada(sinf[sinf.fuente_fecha == "captura"], prep, vent=(-3, 28), ya=ya)]
    for a in amp:
        ev.append(dict(i=a["i"], url=a["url"], url_c=a["url_c"], tipo="ampliada", regla="", cierta=0, motivo=a["anclas"], demora=a["demora"],
                       fuente_fecha=a["fuente_fecha"], prioridad=10 + a["prioridad"], prioridad_ampliada=a["prioridad"]))
    E = pd.DataFrame(ev)
    E["id_victima"] = [cas.id_caso[i] for i in E.i]
    todos = len(E)
    E = E[E.id_victima.isin(objetivo)].drop(columns=["i"])
    E["sin_nota"] = E.id_victima.isin(sin_nota).astype(int)
    E = E.sort_values("prioridad").drop_duplicates(["id_victima", "url_c"]).reset_index(drop=True)
    E["id_nota"] = E.url.map(lambda u: __import__("hashlib").sha1(I.url_canonica(u).encode("utf-8")).hexdigest())
    lf = L.set_index("original")
    E["forma"] = E.url.map(lf.forma); E["timestamp"] = E.url.map(lf.timestamp); E["seccion"] = E.url.map(lf.seccion)
    E["fecha_est"] = E.url.map(lf.fecha_est.dt.strftime("%Y-%m-%d"))
    E.to_csv(SAL / "evidencia_LOCAL.csv", index=False)
    cnt = lambda s: {str(k): int(v) for k, v in collections.Counter(s).items()}
    lect = E[(E.prioridad <= 3) | ((E.prioridad >= 11) & (E.prioridad <= 13))]
    res = {"pares_todas_las_victimas": todos, "pares_conjunto": len(E), "notas_distintas_conjunto": int(E.id_nota.nunique()),
           "pares_por_prioridad": cnt(E.prioridad), "pares_por_prioridad_sin_nota": cnt(E[E.sin_nota == 1].prioridad),
           "celdas_con_algun_par": int(E.id_victima.nunique()), "celdas_sin_nota_con_algun_par": int(E[E.sin_nota == 1].id_victima.nunique()),
           "pares_por_forma": cnt(E.forma), "pares_por_seccion": cnt(E.seccion),
           "a_leer_hasta_p3": {"pares": len(lect), "notas": int(lect.id_nota.nunique()), "celdas": int(lect.id_victima.nunique()),
                               "notas_de_victimas_sin_nota": int(lect[lect.sin_nota == 1].id_nota.nunique()),
                               "celdas_sin_nota": int(lect[lect.sin_nota == 1].id_victima.nunique()),
                               "notas_por_seccion": cnt(lect.drop_duplicates("id_nota").seccion),
                               "notas_por_forma": cnt(lect.drop_duplicates("id_nota").forma)}}
    (SAL / "candidatas.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
