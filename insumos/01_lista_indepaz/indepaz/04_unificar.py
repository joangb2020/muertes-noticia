# 04_unificar.py: arma la tabla de victimas de 2016 a 2026 con el esquema de la v9 (entrega/data/victimas.csv) y las mismas
# reglas de derivacion (reglas_v9.py), a partir de las filas crudas de 02_parsear_html.py y 03_parsear_pdf.py.
# Que lista entra por anio (la version publicada mas reciente que cubre el anio completo):
#   2016 lideres: "Todos los nombres, todos los rostros" (jun-2018), lista de 2016.
#   2017 a 2019 lideres: "Listado de homicidios ... desde la firma del Acuerdo" (ago-2020).
#   2016 a 2018 firmantes: "Todos los nombres", lista de excombatientes (24-nov-2016 a 17-abr-2018). 2018 y 2019 quedan incompletos.
#   2020 a 2023: paginas anuales en HTML. 2024 a 2026: pagina ?p=18125 (la misma de la v9).
# Salidas: crudos/indepaz/_trabajo/victimas_todas_filas.csv (todas las filas con su marca de duplicado y nombre; local),
#          crudos/indepaz/_trabajo/duplicados.csv, crudos/indepaz/_trabajo/geo_sin_match.csv
import re, sys, csv, pathlib
import numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from comun_indepaz import CRUDOS, TRABAJO, GEONAMES
from reglas_v9 import norm, REGION, grp, sector, sexo, inic, hav, ventana_electoral, Geo

H = pd.read_csv(TRABAJO / "html_filas.csv", dtype=str).fillna("")
P = pd.read_csv(TRABAJO / "pdf_filas.csv", dtype=str).fillna("")
man = {r["archivo"]: r for r in csv.DictReader(open(CRUDOS / "MANIFIESTO.csv", encoding="utf-8"))}

MESES = {m: i + 1 for i, m in enumerate("enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split())}


def formato_lista(fechas):
    """dmy o mdy segun los valores numericos de la lista (en la lista de 2016 de "Todos los nombres" el mes va primero)."""
    a = [tuple(map(int, m.groups()[:2])) for m in (re.match(r"\s*(\d{1,2})/(\d{1,2})/(\d{2,4})", s) for s in fechas) if m]
    pri, seg = sum(x > 12 for x, _ in a), sum(y > 12 for _, y in a)
    return ("mdy" if seg > 0 and pri == 0 else "dmy"), pri, seg


def fecha(s, anio_tabla, fmt):
    """Regla de la v6/v9 (01_casos.py) para dd/mm/aaaa, con anio de dos digitos y anio corregido al de la tabla en las listas
    anuales; ademas (NUEVO) mm/dd/aaaa y '1 de enero' (firmantes de 2020, sin anio)."""
    s = str(s)
    m = re.match(r"\s*(\d{1,2})/(\d{1,2})/(\d{2,4})", s)
    nota = ""
    if m:
        a, b, y = map(int, m.groups())
        d, mo = (b, a) if fmt == "mdy" else (a, b)
    else:
        m = re.match(r"\s*(\d{1,2})\s+de\s+([a-záéíóú]+)(?:\s+de\s+(\d{4}))?", s, re.I)
        if not m or norm(m.group(2)) not in MESES:
            return pd.NaT, "sin_formato"
        d, mo, y = int(m.group(1)), MESES[norm(m.group(2))], int(m.group(3)) if m.group(3) else (anio_tabla or 0)
        if not m.group(3): nota = "sin_anio_en_lista"
    if y < 100: nota = "anio_2_digitos"; y += 2000
    if anio_tabla and y != anio_tabla: nota = f"anio_corregido_{y}"; y = anio_tabla
    try: return pd.Timestamp(y, mo, d), nota
    except Exception: return pd.NaT, "fecha_invalida"


# ---------- 1. filas que entran, por lista
PRIM_HTML = [f for f in H.fuente_lista.unique() if f not in ("html2020_familiares", "html_desde2020")]
h = H[H.fuente_lista.isin(PRIM_HTML)].copy()
h["anio_tabla"] = h.anio_lista.astype(int)
p = P[P.fuente_lista.isin(["tn2018_lideres2016", "ls2020_lideres", "tn2018_excombatientes"])].copy()
p["tipo"] = np.where(p.fuente_lista == "tn2018_excombatientes", "firmante", "lider")
p["anio_tabla"] = np.where(p.fuente_lista == "tn2018_lideres2016", 2016, 0)
filas = pd.concat([h, p], ignore_index=True)
FMT = {}
for f, g in filas.groupby("fuente_lista"):
    FMT[f] = formato_lista(g.fecha_txt)
fx = [fecha(s, a, FMT[f][0]) for s, a, f in zip(filas.fecha_txt, filas.anio_tabla, filas.fuente_lista)]
filas["fecha"] = [x for x, _ in fx]; filas["nota_fecha"] = [y for _, y in fx]
# NUEVO: listas con formato mezclado (la de 2016 de "Todos los nombres": casi todo mm/dd y unas pocas dd/mm). Fila por fila:
# si un numero pasa de 12 el formato queda fijado; si los dos son 12 o menos, se toma la lectura que respeta el orden
# cronologico de la lista entre la fecha anterior y la siguiente ya resueltas; si ninguna o las dos lo hacen, la de la mayoria.
for f, (fmt, pri, seg) in FMT.items():
    if not (pri > 0 and seg > 0):
        continue
    g = filas[filas.fuente_lista == f].sort_values("orden", key=lambda s: s.astype(int))
    mayoria = "mdy" if seg >= pri else "dmy"
    lect = {}
    for i, s, a in zip(g.index, g.fecha_txt, g.anio_tabla):
        m = re.match(r"\s*(\d{1,2})/(\d{1,2})/(\d{2,4})", str(s))
        if not m:
            continue
        x, y_ = int(m.group(1)), int(m.group(2))
        if x > 12: lect[i] = [fecha(s, a, "dmy")[0]]
        elif y_ > 12: lect[i] = [fecha(s, a, "mdy")[0]]
        else: lect[i] = [fecha(s, a, "mdy")[0], fecha(s, a, "dmy")[0]]
    orden = list(lect)
    for pos, i in enumerate(orden):
        op = lect[i]
        if len(op) == 1:
            filas.at[i, "fecha"], filas.at[i, "nota_fecha"] = op[0], "formato_" + ("dmy" if int(str(filas.at[i, "fecha_txt"]).split("/")[0]) > 12 else "mdy")
            continue
        ant = next((lect[j][0] for j in reversed(orden[:pos]) if len(lect[j]) == 1), None)
        sig = next((lect[j][0] for j in orden[pos + 1:] if len(lect[j]) == 1), None)
        vale = [o for o in op if (ant is None or o >= ant) and (sig is None or o <= sig)]
        elegido = vale[0] if len(vale) == 1 else (op[0] if mayoria == "mdy" else op[1])
        filas.at[i, "fecha"] = elegido
        filas.at[i, "nota_fecha"] = "formato_ambiguo_por_orden" if len(vale) == 1 else "formato_ambiguo_mayoria"
filas["anio_tabla"] = filas.anio_tabla.astype(int)
filas["anio"] = filas.anio_tabla.where(filas.anio_tabla > 0, filas.fecha.dt.year).astype("Int64")
# del listado de 2020 solo entran 2017, 2018 y 2019 (2016 y 2020 vienen de listas que cubren el anio completo)
filas = filas[~((filas.fuente_lista == "ls2020_lideres") & ~filas.anio.isin([2017, 2018, 2019]))].copy()
# limpieza cosmetica de palabras partidas por el ancho de columna en el listado de 2020
for a, b in [("AFRODESCEN DIENTE", "AFRODESCENDIENTE"), ("AMBIENTALI STA", "AMBIENTALISTA"), ("FUNCIONARI O", "FUNCIONARIO")]:
    filas["sector_raw"] = filas.sector_raw.str.replace(a, b, regex=False)
# sector: en 2016 (lista de "Todos los nombres") no hay sector; se deriva con la misma regla de palabras del texto de pertenencia
sin_sector = filas.fuente_lista == "tn2018_lideres2016"
filas["sector_fuente"] = np.where(sin_sector, "texto de pertenencia organizativa", np.where(filas.tipo == "firmante", "rol", "columna de sector"))
filas.loc[filas.tipo == "firmante", "sector_raw"] = "FIRMANTE"
filas["sector_base"] = np.where(sin_sector, filas.organizacion, filas.sector_raw)
filas["sector_v6"] = filas.sector_base.map(sector)
filas.loc[filas.tipo == "firmante", "sector_v6"] = "firmante"
filas["sector_indepaz"] = np.where(sin_sector, "", filas.sector_raw)
# orden de las listas como en la v6 (por anio: lideres y luego firmantes, cada una en su orden)
filas["orden_i"] = filas.orden.astype(int)
filas["tipo_i"] = (filas.tipo == "firmante").astype(int)
filas = filas.sort_values(["anio", "tipo_i", "fuente_lista", "orden_i"]).reset_index(drop=True)
filas["k"] = filas.groupby(["anio", "tipo"]).cumcount() + 1
filas["id"] = [("F" if t == "firmante" else "L") + f"{a}_{k:03d}" for t, a, k in zip(filas.tipo, filas.anio, filas.k)]

# ---------- 2. lugar: departamento y municipio canonicos, coordenadas (regla de la v9 y, si falla, segundo paso con alias)
geo = Geo(GEONAMES)
filas["a1"] = filas.departamento.map(geo.dep_code)
res = []
for mun, a1 in zip(filas.municipio, filas.a1):
    la, lo, fu, hh = geo.coord(mun, a1)
    if fu == "sin_match":
        la, lo, fu, hh = geo.coord2(mun, a1)
    res.append((la, lo, fu, None if hh is None else hh.a2, None if hh is None else hh["name"]))
filas["lat_v9"] = [r[0] for r in res]; filas["lon_v9"] = [r[1] for r in res]; filas["geo_fuente"] = [r[2] for r in res]
filas["divipola"] = [r[3] if isinstance(r[3], str) and len(r[3]) == 5 else "" for r in res]
filas["municipio_norm"] = [geo.mpio.get(r[3], r[4]) if r[3] else "" for r in res]
filas["departamento_norm"] = filas.a1.map(geo.DEP).fillna("")
# reglas de la v9 (se conservan solo para el archivo de diferencias): punto ADM2, Bogota en (4,711; -74,0721), capital a < 5 km
filas["dist_bogota_km_v9"] = [hav(la, lo, 4.711, -74.0721) if la == la else np.nan for la, lo in zip(filas.lat_v9, filas.lon_v9)]
filas["capital_dep_v9"] = [int(hav(la, lo, geo.cap.loc[a].lat, geo.cap.loc[a].lon) < 5) if (la == la and a in geo.cap.index) else 0
                           for la, lo, a in zip(filas.lat_v9, filas.lon_v9, filas.a1)]
# CORRECCION (auditoria G1 y M8): coordenadas de la cabecera municipal por codigo DIVIPOLA; capital por codigo DIVIPOLA;
# distancia a Bogota desde el PPLC de GeoNames y distancia a la capital del departamento entre cabeceras
cab = [geo.cabecera.get(d) if d else None for d in filas.divipola]
filas["lat"] = [c[0] if c else la for c, la in zip(cab, filas.lat_v9)]
filas["lon"] = [c[1] if c else lo for c, lo in zip(cab, filas.lon_v9)]
filas["coord_fuente"] = [c[2] if c else ("lugar_poblado_sin_codigo" if g_.startswith("ppl") else "sin_coordenadas")
                         for c, g_ in zip(cab, filas.geo_fuente)]
filas["dist_bogota_km"] = [hav(la, lo, *geo.bogota) if la == la else np.nan for la, lo in zip(filas.lat, filas.lon)]
filas["capital_dep"] = filas.divipola.map(geo.es_capital).astype(int)
def dcap(la, lo, d):
    c = geo.cabecera.get(geo.capital_del_dep(d)) if d else None
    return hav(la, lo, c[0], c[1]) if (c and la == la) else np.nan
filas["dist_capital_km"] = [dcap(la, lo, d) for la, lo, d in zip(filas.lat, filas.lon, filas.divipola)]
# region: regla de la v9 sobre el nombre del departamento; con el nombre canonico cuando la lista lo abrevia (Valle, Guajira)
dep_n = filas.departamento.map(norm)
dep_n = dep_n.where(~dep_n.str.startswith("bogota"), "bogota")
filas["region"] = [REGION.get(d, REGION.get(norm(c), "Centro, sur y oriente")) for d, c in zip(dep_n, filas.departamento_norm)]
# un excombatiente asesinado en Ecuador (lista de "Todos los nombres"): sin departamento colombiano ni coordenadas
ext = filas.municipio.str.contains("Ecuador", case=False) | filas.departamento.str.contains("Ecuador|Cant[oó]n", case=False, regex=True)
filas.loc[ext, ["lat", "lon", "dist_bogota_km", "dist_capital_km", "lat_v9", "lon_v9", "dist_bogota_km_v9"]] = np.nan
filas.loc[ext, ["departamento_norm", "divipola", "municipio_norm"]] = ""
filas.loc[ext, ["geo_fuente", "coord_fuente"]] = "fuera_de_colombia"; filas.loc[ext, "region"] = "Fuera de Colombia"
filas.loc[ext, ["capital_dep", "capital_dep_v9"]] = 0
filas["mun_n"] = filas.municipio.map(norm)

# ---------- 3. atributos de la persona y del momento
# sexo inferido del primer nombre con la regla de la v9; CORRECCION (auditoria M9): el faltante queda como "ND" explicito
filas["sexo_inferido"] = filas.nombre.map(sexo).fillna("ND")
filas["sexo_lista"] = filas.sexo_lista.map({"H": "M", "M": "F", "h": "M", "m": "F"}).fillna("")
filas["iniciales"] = filas.nombre.map(inic)
filas["ventana_electoral"] = ventana_electoral(filas.fecha).astype(int)
filas["figura_publica"] = filas.nombre.str.contains("Uribe Turbay").astype(int)

# ---------- 4. duplicados
filas["duplicado_de"] = ""; filas["tambien_lider"] = 0; filas["motivo_dup"] = ""
tok = {i: set(t for t in norm(n).split() if len(t) > 2 and t not in ("del", "las", "los")) for i, n in zip(filas.index, filas.nombre)}
# (a) regla de la v6/v9: mismo anio y municipio, fechas a 3 dias o menos, dos o mas palabras del nombre en comun; queda la de firmante
fir = filas[filas.tipo == "firmante"]; lid = filas[filas.tipo == "lider"]
for f in fir.itertuples():
    cand = lid[(lid.anio == f.anio) & (lid.mun_n == f.mun_n)]
    for l in cand.itertuples():
        if pd.notna(f.fecha) and pd.notna(l.fecha) and abs((f.fecha - l.fecha).days) <= 3 and \
                len(set(norm(f.nombre).split()) & set(norm(l.nombre).split())) >= 2:
            filas.loc[l.Index, "duplicado_de"] = f.id; filas.loc[l.Index, "motivo_dup"] = "lider repetido como firmante (regla v9)"
            filas.loc[f.Index, "tambien_lider"] = 1
# (a2) NUEVO (auditoria M3): mismo anio y municipio, nombre completo identico (normalizado), uno como lider y otro como
#      firmante, a cualquier distancia de fechas. Queda la fila de firmante, como en (a); la fecha del lider queda por revisar.
#      Caso hallado: L2024_030 (27-feb-2024) y F2024_017 (25-jul-2024), Corinto; la evidencia esta en el informe.
fir = filas[(filas.tipo == "firmante") & (filas.duplicado_de == "")]; lid = filas[(filas.tipo == "lider") & (filas.duplicado_de == "")]
for f in fir.itertuples():
    cand = lid[(lid.anio == f.anio) & (lid.mun_n == f.mun_n) & (lid.nombre.map(norm) == norm(f.nombre)) & (norm(f.nombre) != "")]
    for l in cand.itertuples():
        filas.loc[l.Index, "duplicado_de"] = f.id
        filas.loc[l.Index, "motivo_dup"] = f"lider repetido como firmante con otra fecha ({(l.fecha - f.fecha).days} dias)"
        filas.loc[f.Index, "tambien_lider"] = 1
# (b) NUEVO: la misma persona dos veces en la misma lista o en listas de anios contiguos (fecha a 7 dias o menos, mismo
#     municipio, mismo primer nombre y dos o mas palabras del nombre en comun); queda la primera aparicion. Exigir el
#     primer nombre evita juntar hermanos asesinados juntos (comparten los dos apellidos).
primer = {i: (norm(n).split() or [""])[0] for i, n in zip(filas.index, filas.nombre)}
vivas = filas[filas.duplicado_de == ""]
por_mun = vivas.groupby("mun_n").groups
for mun, idx in por_mun.items():
    idx = sorted(idx)
    for x in range(len(idx)):
        for y in range(x + 1, len(idx)):
            i, j = idx[x], idx[y]
            if filas.at[j, "duplicado_de"] or filas.at[i, "duplicado_de"] or filas.at[i, "tipo"] != filas.at[j, "tipo"]:
                continue
            fi, fj = filas.at[i, "fecha"], filas.at[j, "fecha"]
            if pd.isna(fi) or pd.isna(fj) or abs((fi - fj).days) > 7 or len(tok[i] & tok[j]) < 2 or primer[i] != primer[j]:
                continue
            filas.at[j, "duplicado_de"] = filas.at[i, "id"]
            filas.at[j, "motivo_dup"] = "misma persona, misma lista" if filas.at[i, "fuente_lista"] == filas.at[j, "fuente_lista"] else "misma persona en otra lista"
# (b2) NUEVO: la misma persona en dos anios (mismo municipio, mismo primer nombre y tres o mas palabras del nombre en comun,
#      con las letras dobles reducidas: ENRRIQUE = ENRIQUE). Queda la primera aparicion; la fecha queda por revisar.
def clave_tok(n):
    return set(re.sub(r"(.)\1+", r"\1", t) for t in norm(n).split() if len(t) > 2 and t not in ("del", "las", "los"))
ktok = {i: clave_tok(n) for i, n in zip(filas.index, filas.nombre)}
for mun, idx in filas[filas.duplicado_de == ""].groupby("mun_n").groups.items():
    idx = sorted(idx, key=lambda i: (filas.at[i, "anio"], i))
    for x in range(len(idx)):
        for y in range(x + 1, len(idx)):
            i, j = idx[x], idx[y]
            if filas.at[i, "anio"] == filas.at[j, "anio"] or filas.at[j, "duplicado_de"] or filas.at[i, "duplicado_de"]:
                continue
            if primer[i] == primer[j] and len(ktok[i] & ktok[j]) >= 3:
                filas.at[j, "duplicado_de"] = filas.at[i, "id"]
                filas.at[j, "motivo_dup"] = "misma persona en dos anios (fecha por revisar)"
# (c) solo para revisar: mismo nombre (tres o mas palabras en comun) en anios distintos, cualquier municipio o fecha
rev = []
v2 = filas[filas.duplicado_de == ""]
idx = list(v2.index)
for x in range(len(idx)):
    for y in range(x + 1, len(idx)):
        i, j = idx[x], idx[y]
        if filas.at[i, "anio"] != filas.at[j, "anio"] and len(tok[i] & tok[j]) >= 3 and len(tok[i]) >= 3 and len(tok[j]) >= 3:
            rev.append({"id_1": filas.at[i, "id"], "id_2": filas.at[j, "id"], "nombre_1": filas.at[i, "nombre"], "nombre_2": filas.at[j, "nombre"],
                        "fecha_1": filas.at[i, "fecha"], "fecha_2": filas.at[j, "fecha"], "mun_1": filas.at[i, "municipio"], "mun_2": filas.at[j, "municipio"]})
pd.DataFrame(rev).to_csv(TRABAJO / "revisar_homonimos_entre_anios.csv", index=False, encoding="utf-8")

# ---------- 5. hechos (regla de la v9: misma fecha y mismo municipio normalizado, entre las victimas que quedan)
filas["id_hecho"] = pd.NA; filas["victimas_hecho"] = pd.NA
ok = (filas.duplicado_de == "") & filas.fecha.notna()
for a, g in filas[ok].groupby("anio"):
    clave = g.fecha.dt.strftime("%Y-%m-%d") + "|" + g.mun_n
    filas.loc[g.index, "id_hecho"] = int(a) * 1000 + pd.factorize(clave)[0] + 1
    filas.loc[g.index, "victimas_hecho"] = clave.map(clave.value_counts()).values

# ---------- 6. fecha de consulta y salida de trabajo
filas["fecha_consulta"] = filas.fuente_archivo.map(lambda a: man.get(a, {}).get("fecha_consulta", "")[:10])
filas["rol"] = np.where(filas.tipo == "firmante", "Firmante", "Líder")
filas["sector"] = filas.sector_v6.map(grp)
filas.to_csv(TRABAJO / "victimas_todas_filas.csv", index=False, encoding="utf-8")
filas[filas.duplicado_de != ""][["id", "duplicado_de", "motivo_dup", "anio", "fuente_lista", "nombre", "fecha", "municipio"]].to_csv(
    TRABAJO / "duplicados.csv", index=False, encoding="utf-8")
filas[filas.geo_fuente.isin(["sin_match"])][["id", "departamento", "municipio", "a1"]].to_csv(TRABAJO / "geo_sin_match.csv", index=False, encoding="utf-8")
print("formatos de fecha por lista:", FMT)
print(filas.groupby(["anio", "tipo"]).size().unstack(fill_value=0))
print("duplicados:", filas[filas.duplicado_de != ""].groupby(["anio", "motivo_dup"]).size().to_string())
print("geo:", filas.geo_fuente.value_counts().to_dict(), "sin a1:", filas.a1.isna().sum())
print("notas de fecha:", filas.nota_fecha.value_counts().to_dict(), "sin fecha:", filas.fecha.isna().sum())
print("homonimos entre anios para revisar:", len(rev))
