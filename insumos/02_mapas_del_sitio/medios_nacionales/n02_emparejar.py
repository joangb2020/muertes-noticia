# n02_emparejar.py: envoltorio del instrumento (instrumento.py) para un anio: carga victimas y mapas, empareja, calcula la
# cobertura del archivo y los tres estados, y escribe las salidas con el formato de la v9.
#
# Uso:
#   python -I n02_emparejar.py prueba 2024   reproduce la v9 de 2024 con sus propias entradas (casos del piloto y mapas de
#                                            ext2024) en intermedios/medios_nacionales/prueba_v9/ y compara con ext2024/resultados
#   python -I n02_emparejar.py prueba 2025   idem con el piloto de 2025 (solo emparejamiento: celdas_2025_v2 y evidencia)
#   python -I n02_emparejar.py 2026 [--final] anio nuevo: victimas de intermedios/victimas_2016_2026.csv (+ nombres LOCAL) y
#                                            mapas de crudos/mapas/<anio>/. Sin --final las salidas llevan sufijo _provisional.
# Salidas (anio nuevo): celdas_<anio>[_provisional].csv (tres estados, formato de celdas_tres_estados_2024.csv),
#   evidencia_urls_<anio>[_provisional].csv (formato de evidencia_urls_2024.csv), cobertura_<anio>.csv (medio y dia),
#   cobertura_medios_<anio>.csv (resumen por medio, formato de cobertura_medios_2024.csv) y resumen_<anio>[_provisional].json.
# Para 2026 los dias desde la fecha del ultimo mapa (comun_nac.HOY, dia de la descarga, mapa parcial) no cuentan como
# cubiertos: la victima cuya ventana [t-3, t+21] no termina antes de esa fecha queda como no observada.
import sys, os, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import instrumento as ins
from comun_nac import MAPAS, INTER, DATOS, PERIODOS, EXT24, PIL, HOY, FECHA_MODIFICACION


def leer_mapas(carpeta, medios=ins.MEDIOS):
    mapas, dias = {}, {}
    for m in medios:
        if not (carpeta / f"{m}.csv").exists():   # mapa aun sin bajar: medio sin cobertura (todas sus celdas no observadas)
            print("AVISO: falta el mapa de", m, "en", carpeta, flush=True)
            mapas[m] = pd.DataFrame(columns=["url", "fecha", "titulo"])
            dias[m] = pd.DataFrame(columns=["dia", "code", "n"]) if m in ins.DIARIOS else None
            continue
        mapas[m] = pd.read_csv(carpeta / f"{m}.csv")
        f = carpeta / f"{m}_dias.csv"
        dias[m] = pd.read_csv(f, names=["dia", "code", "n"]) if (f.exists() and m in ins.DIARIOS) else None
    return mapas, dias


def casos_piloto(anio):
    casos = pd.read_csv(PIL / "datos" / "casos_2024_2026.csv", parse_dates=["fecha"])
    return casos[(casos.anio_lista == anio) & casos.fecha.notna() & (casos.duplicado_de.fillna("") == "")].reset_index(drop=True)


def casos_nuevos(anio):
    """Victimas del anio de la lista comun (intermedios/victimas_2016_2026.csv, sin nombres) unidas a sus nombres
    (victimas_nombres_LOCAL.csv). Se adapta a los nombres de columna del esquema de la v9 (id o id_caso, anio o anio_lista)."""
    v = pd.read_csv(DATOS / "intermedios" / "victimas_2016_2026.csv")
    n = pd.read_csv(DATOS / "intermedios" / "victimas_nombres_LOCAL.csv")
    idv = "id_caso" if "id_caso" in v.columns else "id"
    idn = "id_caso" if "id_caso" in n.columns else "id"
    extra = [c for c in ("duplicado_de",) if c in n.columns and c not in v.columns]
    v = v.merge(n[[idn, "nombre"] + extra].rename(columns={idn: idv}), on=idv, how="left")
    v = v.rename(columns={idv: "id_caso"})
    col_anio = "anio_lista" if "anio_lista" in v.columns else "anio"
    v["fecha"] = pd.to_datetime(v.fecha, errors="coerce")
    sel = (v[col_anio] == anio) & v.fecha.notna()
    if "duplicado_de" in v.columns:
        sel &= v.duplicado_de.fillna("") == ""
    out = v[sel].reset_index(drop=True)
    faltan = out.nombre.isna().sum()
    if faltan:
        print("AVISO:", faltan, "victimas sin nombre en victimas_nombres_LOCAL.csv", flush=True)
    return out


def cobertura(mapas, dias, DIAS, corte=None):
    cubre, filas, largo = {}, [], []
    for m in ins.MEDIOS:
        ok, hueco, cnt, fila = ins.cobertura_medio(m, mapas[m], dias[m], DIAS)
        if corte is not None:
            ok = ok & (ok.index < pd.Timestamp(corte))
            fila["dias_cubiertos"] = int(ok.sum())
            fila["ultimo_dia_cubierto"] = str(ok[ok].index.max().date()) if ok.any() else ""
        cubre[m] = ok
        filas.append(fila)
        dd = None
        if dias[m] is not None:
            dd = dias[m].drop_duplicates("dia", keep="last").assign(dia=lambda x: pd.to_datetime(x.dia)).set_index("dia")
        for x in DIAS:
            largo.append({"medio": m, "dia": str(x.date()), "url_mapa": int(cnt[x]),
                          "http_mapa_diario": (str(dd.loc[x, "code"]) if (dd is not None and x in dd.index) else ""),
                          "url_mapa_diario": (int(dd.loc[x, "n"]) if (dd is not None and x in dd.index) else ""),
                          "hueco_volumen": int(hueco[x]), "cubierto": int(ok[x]),
                          "fecha_mapa": "ultima modificacion" if m in FECHA_MODIFICACION else "publicacion"})
    return cubre, pd.DataFrame(filas), pd.DataFrame(largo)


def comparar(nuevo, viejo, nombre):
    a, b = pd.read_csv(nuevo), pd.read_csv(viejo)
    igual = a.shape == b.shape and a.equals(b)
    bytes_iguales = pathlib.Path(nuevo).read_bytes().replace(b"\r\n", b"\n") == pathlib.Path(viejo).read_bytes().replace(b"\r\n", b"\n")
    print(f"{nombre}: filas {len(a)} frente a {len(b)}; tabla igual: {igual}; bytes iguales: {bytes_iguales}", flush=True)
    if not igual and a.shape == b.shape:
        dif = (a.fillna("NA").astype(str) != b.fillna("NA").astype(str)).any(axis=1)
        print("  filas distintas:", int(dif.sum())); print(a[dif].head(5).to_string()); print(b[dif].head(5).to_string())
    return igual


def prueba(anio):
    out = INTER / "prueba_v9"; out.mkdir(parents=True, exist_ok=True)
    ini, fin = PERIODOS[anio]
    casos = casos_piloto(anio)
    carpeta = EXT24 / "datos" / "sitemaps" if anio == 2024 else PIL / "datos" / "sitemaps"
    mapas, dias = leer_mapas(carpeta)
    cp = ins.preparar_casos(casos)
    cel, ev, res = ins.emparejar(cp, mapas, dias, ini, fin)
    suf = "2024" if anio == 2024 else "2025_v2"
    cel.to_csv(out / f"celdas_{suf}.csv", index=False); ev.to_csv(out / f"evidencia_urls_{suf}.csv", index=False)
    viejo = EXT24 / "resultados" if anio == 2024 else PIL / "resultados"
    ok = [comparar(out / f"celdas_{suf}.csv", viejo / f"celdas_{suf}.csv", f"celdas_{suf}"),
          comparar(out / f"evidencia_urls_{suf}.csv", viejo / f"evidencia_urls_{suf}.csv", f"evidencia_urls_{suf}")]
    if anio == 2024:
        # tres estados: a03 lee casos_2024.csv y celdas_2024.csv de disco; aqui se usa la tabla recien escrita
        cel = pd.read_csv(out / "celdas_2024.csv")
        DIAS = pd.date_range(str(ini), str(fin))
        cubre, tm, largo = cobertura(mapas, dias, DIAS)
        tres = ins.estados(cel, cp.set_index("id_caso").fecha, cubre)
        tres.to_csv(out / "celdas_tres_estados_2024.csv", index=False)
        tm = tm.merge(tres.groupby("medio").agg(celdas_no_observadas=("estado", lambda s: int(s.isin(["ventana no observada", "nota en ventana incompleta"]).sum())),
                                                notas_localizadas=("y", "sum"), ambiguas=("estado", lambda s: int((s == "lectura ambigua").sum()))).reset_index(), on="medio")
        tm.to_csv(out / "cobertura_medios_2024.csv", index=False)
        ok += [comparar(out / "celdas_tres_estados_2024.csv", viejo / "celdas_tres_estados_2024.csv", "celdas_tres_estados_2024"),
               comparar(out / "cobertura_medios_2024.csv", viejo / "cobertura_medios_2024.csv", "cobertura_medios_2024")]
    print("REPRODUCE LA V9" if all(ok) else "NO REPRODUCE LA V9", anio, flush=True)


def anio_nuevo(anio, final):
    ini, fin = PERIODOS[anio]
    suf = "" if final else "_provisional"
    casos = casos_nuevos(anio)
    mapas, dias = leer_mapas(MAPAS / str(anio))
    cp = ins.preparar_casos(casos)
    cel, ev, res = ins.emparejar(cp, mapas, dias, ini, fin)
    DIAS = pd.date_range(str(ini), str(fin))
    corte = HOY if fin >= HOY else None
    cubre, tm, largo = cobertura(mapas, dias, DIAS, corte)
    tres = ins.estados(cel, cp.set_index("id_caso").fecha, cubre)
    # evidencia primero y celdas despues, cada una con reemplazo atomico: las cadenas de cuerpos esperan al archivo de celdas
    for tabla, nombre in ((ev, f"evidencia_urls_{anio}{suf}.csv"), (tres, f"celdas_{anio}{suf}.csv")):
        tmp = INTER / (nombre + ".tmp")
        tabla.to_csv(tmp, index=False)
        os.replace(tmp, INTER / nombre)
    tm = tm.merge(tres.groupby("medio").agg(celdas_no_observadas=("estado", lambda s: int(s.isin(["ventana no observada", "nota en ventana incompleta"]).sum())),
                                            notas_localizadas=("y", "sum"), ambiguas=("estado", lambda s: int((s == "lectura ambigua").sum()))).reset_index(), on="medio")
    tm.to_csv(INTER / f"cobertura_medios_{anio}.csv", index=False)
    largo.to_csv(INTER / f"cobertura_{anio}.csv", index=False)
    out = {"anio": anio, "instrumento": ins.VERSION, "provisional": not final, "periodo": [str(ini), str(fin)],
           "corte_ultimo_mapa": str(corte) if corte else "", "victimas": int(tres.id_caso.nunique()), "celdas": len(tres),
           "estados": tres.estado.value_counts().to_dict(), "usables": int(tres.usable.sum()),
           "positivos_usables_por_regla": tres[(tres.usable == 1) & (tres.y == 1)].regla.value_counts().to_dict(),
           "notas_violencia_por_medio": res.set_index("medio").notas_violencia.to_dict()}
    json.dump(out, open(INTER / f"resumen_{anio}{suf}.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(tm.to_string()); print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    if sys.argv[1] == "prueba":
        prueba(int(sys.argv[2]))
    else:
        anio_nuevo(int(sys.argv[1]), "--final" in sys.argv)
