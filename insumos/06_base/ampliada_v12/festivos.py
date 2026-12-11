# festivos.py: regla de festivos de la base ampliada (decisión de Joan del 3 de diciembre de 2026: «sí, salvo Cambio»).
# Una celda de 2024 o 2025 de La Silla Vacía, Vanguardia o Blu cuya ventana no está observada pasa a observada si TODOS sus días sin
# cubrir en la ventana [t-3, t+21] son huecos de la regla de volumen del instrumento (menos del 20 % de la mediana del mismo día de la
# semana) con el mapa bien bajado (mapa diario con respuesta 200 y filas en Vanguardia; mapa completo en La Silla Vacía y Blu), y:
#   festivo  (regla escrita, por omisión) cada uno de esos días es festivo oficial en Colombia o cae en la temporada de fin de año
#            (24 de diciembre a 12 de enero);
#   volumen  (variante amplia, para sensibilidad) basta con que sea hueco de la regla de volumen con el mapa bien bajado;
#   no       sin la regla.
# Cambio queda fuera siempre (sigue sin archivo: el archivo de Internet no permite contrastar). No se edita verdad.py ni el
# instrumento: activar() envuelve base_comun.cargar_celdas para poner obs_estricta = True en esas celdas al leerlas.
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import av_comun as av
sys.path.insert(0, str(av.IV)); sys.path.insert(0, str(av.CV))
import datos as D

MEDIOS = ("lasilla", "vanguardia", "blu")
FESTIVOS = set(pd.to_datetime([
    "2023-12-25", "2024-01-01", "2024-01-08", "2024-03-25", "2024-03-28", "2024-03-29", "2024-05-01", "2024-05-13", "2024-06-03",
    "2024-06-10", "2024-07-01", "2024-07-20", "2024-08-07", "2024-08-19", "2024-10-14", "2024-11-04", "2024-11-11", "2024-12-08",
    "2024-12-25", "2025-01-01", "2025-01-06", "2025-03-24", "2025-04-17", "2025-04-18", "2025-05-01", "2025-06-02", "2025-06-23",
    "2025-06-30", "2025-07-20", "2025-08-07", "2025-08-18", "2025-10-13", "2025-11-03", "2025-11-17", "2025-12-08", "2025-12-25",
    "2026-01-01", "2026-01-12"]))


def temporada(d):
    return (d.month == 12 and d.day >= 24) or (d.month == 1 and d.day <= 12)


def celdas_festivo(variante):
    """({(anio, False): {(id_caso, medio)}} de las celdas que la regla vuelve observadas, tabla con el detalle de cada celda)."""
    out, filas = {}, []
    if variante == "no":
        return out, pd.DataFrame()
    assert variante in ("festivo", "volumen")
    from cv_comun import cargar_victimas
    V = cargar_victimas()
    for anio in (2024, 2025):
        C = pd.read_csv(av.INST / f"celdas_{anio}.csv", dtype=str)
        C = C[~C.obs_estricta.isin(["1", "True", "true", "1.0"])]
        cob = pd.read_csv(av.INST / f"cobertura_{anio}.csv", dtype=str); cob["dia"] = pd.to_datetime(cob.dia)
        for medio in MEDIOS:
            c = cob[cob.medio == medio].set_index("dia")
            bien = pd.Series(True, index=c.index)
            if medio == "vanguardia":                                  # el único de los tres con mapa diario
                dd = D.dias(anio, medio, nuevos=True).drop_duplicates("dia", keep="last")
                s = dd.set_index(pd.to_datetime(dd.dia))
                bien = pd.Series([(x in s.index) and str(s.loc[x, "code"]) == "200" and int(s.loc[x, "n"]) > 0 for x in c.index], index=c.index)
            regla = (c.hueco_volumen == "1") & bien
            for r in C[C.medio == medio].itertuples():
                t = V.loc[r.id_caso, "fecha"]
                vent = pd.date_range(t + pd.Timedelta(days=-3), t + pd.Timedelta(days=21))
                no_cub = [d for d in vent if not (d in c.index and c.cubierto[d] == "1")]
                de_regla = [d for d in no_cub if d in c.index and regla[d]]
                fest = [d for d in de_regla if d in FESTIVOS or temporada(d)]
                ok = len(no_cub) > 0 and len(de_regla) == len(no_cub) and (variante == "volumen" or len(fest) == len(no_cub))
                filas.append({"anio": str(anio), "id_victima": r.id_caso, "medio": medio, "dias_sin_cubrir": len(no_cub),
                              "dias_regla_volumen": len(de_regla), "dias_festivo_o_temporada": len(fest), "aplica": int(ok)})
                if ok:
                    out.setdefault((str(anio), False), set()).add((r.id_caso, medio))
    return out, pd.DataFrame(filas)


def activar(bc, variante):
    """Envuelve bc.cargar_celdas con la regla. Devuelve (FEST, tabla)."""
    FEST, T = celdas_festivo(variante)
    cargar0 = bc.cargar_celdas

    def cargar_celdas(anio, regional):
        C = cargar0(anio, regional)
        s = FEST.get((str(anio), bool(regional)), set())
        if s:
            m = pd.Series([(a, b) in s for a, b in zip(C.id_caso, C.medio)], index=C.index)
            C.loc[m, "obs_estricta"] = True
        return C

    bc.cargar_celdas = cargar_celdas
    return FEST, T
