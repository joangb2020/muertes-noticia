# r05_emparejar.py <anio> [<anio> ...]: corre el instrumento v10 (02_datos/scripts/instrumento_v10, correr.correr_v10, modo v10)
# sobre los mapas de los medios regionales y marca el alcance de cada celda. No hay emparejador propio: se llama a la funcion del
# frente del instrumento con cuatro adaptaciones, todas fuera de su codigo (se cambian atributos de sus modulos solo en este
# proceso):
#   1. datos.mapa / datos.dias / datos.medios_disponibles leen crudos/mapas_regionales/<medio>/<anio>.csv (sin mapas diarios);
#   2. instrumento.MEDIOS recibe los medios regionales (tipo "regional"; Radio Nacional "publico");
#   3. datos.paginas_leidas suma las fechas de publicacion de las paginas bajadas por este frente (cuerpos_<medio>_<anio>.csv,
#      columna publicado_iso): con ellas el instrumento resuelve la fecha por la pagina (INS-18) en la segunda pasada;
#   4. Cobertura: los mapas de estos medios son listados del gestor de contenidos (Yoast, WordPress o Drupal listan toda entrada
#      publicada), asi que entran a instrumento.LISTADOS_COMPLETOS (sin regla de volumen: un festivo con dos notas no es un hueco).
#      El envoltorio agrega tres cosas: (a) corte en la primera fecha del mapa y en el ultimo dia completo (Periodico del Meta
#      termina el 16-ago-2025, Radio Nacional el 16-may-2026, el resto el 26-nov-2026, dia anterior a la descarga); (b) hueco de
#      archivo: tres dias seguidos o mas sin ninguna URL (Choco 7 Dias no tiene marzo ni abril de 2023, Periodico del Meta no tiene
#      febrero de 2023); (c) en los mapas de lo mas reciente a lo mas antiguo, armados con hojas de distintos momentos (La Nacion,
#      Minuto30, Periodico del Meta: ver NO_COMPLETOS), tambien la regla de volumen del v10. Como contraste se guarda la regla de
#      volumen del v10 aplicada a todos (con ella los festivos de los medios pequenos salen como huecos): columnas
#      cubierto_regla_volumen en cobertura y obs_estricta_volumen y estado_regla_volumen en celdas.
#   5. Un medio sin mapa en el anio (Periodico del Meta en 2026) aporta sus celdas como "ventana no observada" (sin archivo).
# Alcance (alcance_medios.csv, r04_alcance.py): la celda de una victima cuyo departamento no esta en la region del medio queda
# "fuera de alcance" (cero estructural; usable = 0); el resultado del instrumento se conserva en estado_instrumento.
# Salidas en intermedios/medios_regionales/: celdas_<anio>.csv, evidencia_<anio>.csv, candidatas_<anio>.csv,
# fecha_confiable_<anio>.csv y cobertura_<medio>_<anio>.csv.
import sys, json, pathlib, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
from comun_reg import MEDIOS, MAPAS, INTER, INSTR, HOY
sys.path.insert(0, str(INSTR))
import instrumento as I
import datos as D
import correr as C

TIPO = {m: ("publico" if m == "radionacional" else "regional") for m in MEDIOS}
ULTIMO_COMPLETO = HOY - dt.timedelta(days=1)


def mapa_reg(anio, medio, nuevos=True):
    f = MAPAS / medio / f"{anio}.csv"
    if not f.exists():
        return None
    m = pd.read_csv(f, dtype=str, keep_default_na=False)
    return m if len(m) else None


def disponibles(anio, medios, nuevos=True):
    return [m for m in medios if m in MEDIOS and mapa_reg(anio, m) is not None]


_pag_orig = D.paginas_leidas


def paginas():
    """Fechas de pagina conocidas: las del frente del instrumento, el registro acumulado de este frente (paginas_fechas_regionales.csv,
    toda URL bajada alguna vez por r06) y las tablas de cuerpos vigentes."""
    out = _pag_orig()
    for f in [INTER / "paginas_fechas_regionales.csv"] + sorted(INTER.glob("cuerpos_*_*.csv")):
        if not f.exists():
            continue
        t = pd.read_csv(f, dtype=str, keep_default_na=False)
        if "publicado_iso" not in t:
            continue
        for u, p in zip(t.url, t.publicado_iso):
            if u and p:
                out[u] = (p, "")
    return out


def limites():
    lim = {}
    for medio in MEDIOS:
        f = MAPAS / medio / "completo.csv"
        if not f.exists():
            continue
        fe = pd.read_csv(f, dtype=str, keep_default_na=False, usecols=["fecha"]).fecha
        fe = fe[fe != ""]
        hi = min(pd.Timestamp(fe.max()), pd.Timestamp(ULTIMO_COMPLETO))
        lim[medio] = (pd.Timestamp(fe.min()), hi)
    return lim


LIM = limites()
_cob_orig = I.cobertura


# Mapas armados con hojas de distintos momentos (orden de lo mas reciente a lo mas antiguo): La Nacion tiene saltos de hasta 34 horas
# justo en el borde entre hojas (108 de 265 bordes con un salto de mas de cinco espaciados tipicos, contra 0,2 % de pasos de mas de
# 20 horas dentro de una hoja) y Periodico del Meta saltos de meses; Minuto30, 13 de 82 bordes. En ellos el listado no es completo:
# ademas del hueco de archivo se aplica la regla de volumen del v10 (solo actua si la mediana diaria es 10 o mas).
NO_COMPLETOS = {"lanacion", "minuto30", "periodicodelmeta"}
RACHA = 3   # dias seguidos sin ninguna URL en el mapa: hueco de archivo


def hueco_archivo(cnt):
    z = (cnt == 0).astype(int)
    grupo = (z != z.shift()).cumsum()
    largo = z.groupby(grupo).transform("sum")
    return (z == 1) & (largo >= RACHA)


def cobertura_cortada(medio, fechas, DIAS, dias_df=None, modo="v10", variante="a03", **kw):
    ok, hueco, cnt = _cob_orig(medio, fechas, DIAS, dias_df, modo, variante, **kw)
    if medio in LIM:
        lo, hi = LIM[medio]
        ok = ok & (DIAS >= lo) & (DIAS <= hi)
        ha = hueco_archivo(cnt)
        ok = ok & ~ha
        hueco = hueco | ha
        if medio in NO_COMPLETOS:
            okv, hv, _ = _cob_orig("regla_volumen", fechas, DIAS, None, "v10")
            ok = ok & okv
            hueco = hueco | hv
    return ok, hueco, cnt


D.mapa, D.dias, D.medios_disponibles, D.paginas_leidas = mapa_reg, (lambda anio, medio, nuevos=True: None), disponibles, paginas
_es_v9_orig = getattr(D, "es_mapa_v9", None)
if _es_v9_orig is not None:   # version final de datos.py: los mapas regionales nunca son mapas de la v9
    D.es_mapa_v9 = lambda anio, medio, nuevos=True: False if medio in MEDIOS else _es_v9_orig(anio, medio, nuevos)
_listado_orig = getattr(D, "listado_pedido", None)
# inicio de lo pedido y piezas fallidas: el recorrido de r01 empieza antes de 2022 y ninguna hoja quedo sin respuesta 200
# (la hoja 46 de Minuto30 dio 502 dos veces y se recupero en la tercera corrida); el corte va en cobertura_cortada.
D.listado_pedido = lambda anio, medio: (None, ()) if medio in MEDIOS else _listado_orig(anio, medio)
I.MEDIOS.update(TIPO)
I.LISTADOS_COMPLETOS = set(I.LISTADOS_COMPLETOS) | set(MEDIOS)
# correr.notas_resueltas reemplaza la fuente de la fecha de los anios 2024 y 2025 (mapas de la v9, sin esa columna) por
# FUENTE_V9.get(medio, "publicacion"): sin esta linea los mapas regionales de esos anios pasarian por fecha de publicacion.
C.FUENTE_V9.update({m: ("publicacion (ruta)" if m == "laultima" else "lastmod") for m in MEDIOS})
I.cobertura = cobertura_cortada


def cobertura_volumen(anio, medio):
    """Regla de volumen del v10 (la de los medios que no son listados completos) con el mismo corte, como contraste."""
    m = mapa_reg(anio, medio)
    ini, fin = D.PERIODO[anio]; DIAS = pd.date_range(ini, fin)
    todas = I.preparar_notas(m[["url", "fecha", "titulo", "fuente_fecha"]], "v10", filtro_violencia=False)
    ok, hueco, cnt = _cob_orig("regla_volumen", todas.fecha, DIAS, None, "v10")
    lo, hi = LIM[medio]
    return ok & (DIAS >= lo) & (DIAS <= hi)


def celdas_sin_archivo(anio, medio):
    casos = D.casos_v10(anio)
    return pd.DataFrame({"id_caso": casos.id_caso, "medio": medio, "tipo_medio": TIPO[medio], "anio": anio, "y": 0, "y_np": 0, "solo_R": 0,
                         "incierta": 0, "regla": "", "n_notas": 0, "n_candidatas_instrumento": 0, "n_candidatas_extra": 0, "n_candidatas": 0,
                         "n_previas": 0, "obs_estricta": False, "estado_instrumento": "ventana no observada", "usable_instrumento": 0,
                         "modo": "v10", "nota_alcance": "sin mapa del medio en el anio"})


def region():
    a = pd.read_csv(INTER / "alcance_medios.csv", dtype=str, keep_default_na=False)
    return {r.medio: (None if r.region == "todo el pais" else set(x.strip() for x in r.region.split(";"))) for r in a.itertuples()}


def main(anios):
    REG = region()
    v = pd.read_csv(D.DATOS / "intermedios" / "victimas_2016_2026.csv", dtype=str, keep_default_na=False)
    dep = dict(zip(v.id, [I.canon_dep(x) for x in v.departamento]))
    for anio in anios:
        res = C.correr_v10(anio, medios=list(MEDIOS))
        cel, ev, cand, fiab, cob = res[:5]
        amp = res[5] if len(res) > 5 else pd.DataFrame()   # busqueda ampliada del v10 (VAL-02): se guarda, no se baja
        vol = {}
        for medio in cel.medio.unique():
            ok_v = cobertura_volumen(anio, medio); vol[medio] = ok_v
        fechas = dict(zip(*[D.casos_v10(anio)[k] for k in ("id_caso", "fecha")]))
        cel["obs_estricta_volumen"] = [I.ventana_cubierta(vol[m], fechas[i]) for i, m in zip(cel.id_caso, cel.medio)]
        cel["estado_regla_volumen"] = [I.estado_celda(o, y, inc, s) for o, y, inc, s in zip(cel.obs_estricta_volumen, cel.y, cel.incierta, cel.solo_R)]
        faltan = [m for m in MEDIOS if m not in set(cel.medio)]
        if faltan:
            cel = pd.concat([cel] + [celdas_sin_archivo(anio, m) for m in faltan], ignore_index=True)
            cel["estado_regla_volumen"] = cel.estado_regla_volumen.fillna("ventana no observada")
            print(anio, "medios sin mapa en el anio:", faltan, flush=True)
        cel["departamento_victima"] = cel.id_caso.map(dep)
        cel["alcance"] = ["dentro" if (REG.get(m) is None or d in REG[m]) else "fuera" for m, d in zip(cel.medio, cel.departamento_victima)]
        cel["estado"] = cel.estado_instrumento.where(cel.alcance == "dentro", "fuera de alcance")
        cel["usable"] = ((cel.alcance == "dentro") & (cel.usable_instrumento == 1)).astype(int)
        cel.to_csv(INTER / f"celdas_{anio}.csv", index=False)
        ev = ev.merge(cel[["id_caso", "medio", "alcance"]], on=["id_caso", "medio"], how="left")
        ev.to_csv(INTER / f"evidencia_{anio}.csv", index=False)
        if len(cand):
            dentro = ev[ev.alcance == "dentro"].groupby("url_canonica").id_caso.nunique()
            cand["victimas_dentro_alcance"] = cand.url_canonica.map(dentro).fillna(0).astype(int)
            cand["anio"] = anio
        cand.to_csv(INTER / f"candidatas_{anio}.csv", index=False)
        if len(amp):
            dentro = ev[ev.alcance == "dentro"].groupby("url_canonica").id_caso.nunique()
            amp["victimas_dentro_alcance"] = amp.url_canonica.map(dentro).fillna(0).astype(int)
            amp["anio"] = anio
        amp.to_csv(INTER / f"candidatas_ampliadas_{anio}.csv", index=False)
        fiab.to_csv(INTER / f"fecha_confiable_{anio}.csv", index=False)
        for medio, g in cob.groupby("medio"):
            g = g.rename(columns={"hueco_volumen": "hueco"})
            g["hueco_archivo"] = hueco_archivo(pd.Series(g.url_mapa.values, index=pd.to_datetime(g.dia))).astype(int).values
            g = g.assign(anio=anio, fuente_fecha_mapa=("publicacion (ruta)" if medio == "laultima" else "lastmod"),
                         regla=("listado, hueco de archivo y volumen" if medio in NO_COMPLETOS else "listado y hueco de archivo"),
                         primer_dia_mapa=str(LIM[medio][0].date()), ultimo_dia_mapa=str(LIM[medio][1].date()),
                         cubierto_regla_volumen=vol[medio].astype(int).values)
            g.to_csv(INTER / f"cobertura_{medio}_{anio}.csv", index=False)
        res = cel.groupby(["medio", "estado"]).size().unstack(fill_value=0)
        print(anio, "\n", res.to_string(), flush=True)


if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]])
