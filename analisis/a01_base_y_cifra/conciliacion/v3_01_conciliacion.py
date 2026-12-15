# v3_01_conciliacion.py: V3, punto 1. Tabla de conciliación por víctima y por celda (LOCAL) y sus agregados.
# Sin red. Solo lee: base_v12_ampliada, marco_ampliado (f08, f02a, f06, f07b, tipo_medio), las lecturas d6 y e5 del
# cruce, revision_de_ceros (f9_celdas_LOCAL, f8_pares + f3b_adjudicado, con la misma lógica de f9_censo_cuerpos.py) y la
# caché web local (solo para la fecha de la página de cada positivo, con prensa_web.extraer/fecha_publicacion).
# Reproduce la escalera de f09_escalera.py (mismas reglas, mismo orden) y comprueba que da 64, 63, 47, 43, 40, 38.
# Salidas LOCAL (por víctima o por nota): v3_evidencia_LOCAL.csv, v3_victimas_LOCAL.csv, v3_celdas_LOCAL.csv.
# Salidas agregadas (con «<5»): v3_01_agregados.csv; imprime solo conteos.
import gzip, hashlib, json, pathlib, sys
import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
AQUI = pathlib.Path(__file__).resolve().parent
MN = pathlib.Path(r"<raiz_de_trabajo>")
R = MN / "<carpeta_de_estudios>"
F2 = R / "marco_ampliado"
F3 = R / "revision_de_ceros"
CR = MN / "articulo_2026-12" / "fuentes_externas" / "cruce"
B = MN / "02_datos" / "base_v12_ampliada"
sys.path.insert(0, str(MN / "herramientas"))
sys.path.insert(0, str(MN / "02_datos" / "scripts" / "codificacion_v10"))
from prensa_web import extraer, fecha_publicacion  # noqa: E402
from cv_comun import id_nota as idn  # noqa: E402

rd = lambda p: pd.read_csv(p, dtype=str, keep_default_na=False)
pub = lambda n: "<5" if 1 <= int(n) <= 4 else str(int(n))
M11 = ["espectador", "caracol", "infobae", "blu", "cambio", "heraldo", "vanguardia", "lasilla", "las2orillas", "colombiainforma", "verdadabierta"]
AGG = []


def agg(seccion, medida, valor, nota=""):
    AGG.append({"seccion": seccion, "medida": medida, "valor": valor if isinstance(valor, str) else pub(valor) if float(valor).is_integer() else valor, "nota": nota})


# ------------------------------------------------------------------ base
V = rd(B / "victimas_v10.csv")
nuc = V[V.anio.isin(["2024", "2025"])].copy()
nuc["fecha"] = pd.to_datetime(nuc.fecha)
FECHA = dict(zip(nuc.id_victima, nuc.fecha))
S64 = set(nuc[nuc.sin_nota_nac == "1"].id_victima)
assert len(nuc) == 418 and len(S64) == 64
cel = rd(B / "celdas_v10.csv")
celn = cel[cel.anio.isin(["2024", "2025"])]
T = rd(F2 / "tipo_medio.csv").set_index("medio").tipo
ORDEN = ["dentro del marco", "nacional fuera del marco", "regional", "local pequeño"]
P = rd(B / "pares_v10.csv")
Pn = P[P.anio.isin(["2024", "2025"])]

# ------------------------------------------------------------------ fechas de página desde la caché (sin red)
_cache = {}


def fecha_pagina(*urls):
    for u in urls:
        if not u:
            continue
        if u in _cache:
            return _cache[u]
        c = hashlib.sha1(u.encode("utf-8")).hexdigest()
        f = MN / "02_datos" / "cache_web" / c[:2] / f"{c}.json.gz"
        if not f.exists():
            continue
        with gzip.open(f, "rt", encoding="utf-8") as g:
            d = json.load(g)
        if int(d.get("http") or 0) != 200 or not d.get("html"):
            continue
        try:
            fp, fu = fecha_publicacion(extraer(d["html"], d.get("url_final") or u))
        except Exception:
            fp, fu = "", ""
        _cache[u] = (fp or "")[:10], fu or ""
        return _cache[u]
    return "", ""


# ------------------------------------------------------------------ evidencia de las 64 (misma construcción que f09)
ev = []
reg = celn[celn.id_victima.isin(S64) & (celn.marco == "regional")]
preg = Pn[(Pn.capa == "regional") & Pn.id_victima.isin(S64)]
for x in reg[reg.codigo_celda == "1"].itertuples():
    q = preg[(preg.id_victima == x.id_victima) & (preg.medio == x.medio) & (preg.codigo_final == "1")]
    for y in q.itertuples():
        ev.append(dict(id_victima=x.id_victima, medio=x.medio, id_nota=y.id_nota, codigo="1", fuente="capa regional de la base",
                       catalogo="mapa del sitio (base)", regla=y.regla or "extra", decidio=y.fuente_codigo,
                       material="solo titular" if y.fuente_texto == "solo_titular" else "cuerpo",
                       fecha_pagina=y.fecha_publicacion[:10], fuente_fecha=y.fuente_fecha, dias_catalogo="",
                       fuera_ventana_base=y.fuera_ventana))
d6 = rd(CR / "marco_ampliado_2026-12-11" / "propuesta_pares_LOCAL.csv")
e5 = rd(CR / "lectura_mediacloud_2026-12-11" / "e5_codigos_finales.csv")
e5 = e5.merge(rd(CR / "lectura_mediacloud_2026-12-11" / "e4_mapa_LOCAL.csv").drop_duplicates("id_nota")[["id_nota", "url"]], on="id_nota", how="left")
f8 = rd(F2 / "f08_codigos_finales.csv")
# direcciones leídas (archivo de Internet) y demoras de catálogo
d2 = rd(CR / "marco_ampliado_2026-12-11" / "d2_bajadas_LOCAL.csv")
d2["id_nota"] = d2.url.map(idn)
leida_d2 = d2[d2.url_leida != ""].drop_duplicates("id_nota").set_index("id_nota").url_leida.to_dict()
dem = {}
for f, cid in ((CR / "lectura" / "lista_LOCAL.csv", "id_caso"), (CR / "marco_ampliado_2026-12-11" / "d2_lista_pr_LOCAL.csv", "id_caso"),
               (CR / "lectura_mediacloud_2026-12-11" / "e1_lista_LOCAL.csv", "id_caso"), (F2 / "f06_bajadas_LOCAL.csv", "id_victima")):
    Z = rd(f)
    if "id_nota" not in Z or (Z.id_nota == "").any():
        Z["id_nota"] = Z.url.map(idn)
    for z in Z.itertuples():
        k = (z.id_nota, getattr(z, cid))
        try:
            dem.setdefault(k, int(float(z.demora)))
        except ValueError:
            pass
f2a = rd(F2 / "f02a_recuperadas_LOCAL.csv")
f2a["id_nota"] = f2a.url.map(idn)
leida_f2a = f2a.drop_duplicates("id_nota").set_index("id_nota")[["url", "url_leida"]].to_dict("index")
f06 = rd(F2 / "f06_bajadas_LOCAL.csv").drop_duplicates("id_nota").set_index("id_nota")[["url", "url_leida"]].to_dict("index")
releidos = set(zip(f8.id_nota, f8.id_victima))
for D, fuente in ((d6, "lectura GDELT (10 dic)"), (e5, "lectura Media Cloud (11 dic)"), (f8, "lectura del marco ampliado")):
    D = D[D.id_victima.isin(S64)]
    for x in D.itertuples():
        if fuente != "lectura del marco ampliado" and (x.id_nota, x.id_victima) in releidos:
            continue
        if x.codigo_final not in ("1", "X", "M"):
            continue
        if fuente == "lectura del marco ampliado":
            fp = x.fecha_publicacion[:10]
            ff = "f08"
            if not fp:
                u = leida_f2a.get(x.id_nota) or f06.get(x.id_nota) or {}
                fp, ff = fecha_pagina(u.get("url_leida", ""), u.get("url", ""))
            cat = x.catalogo
        else:
            u = getattr(x, "url", "")
            fp, ff = fecha_pagina(leida_d2.get(x.id_nota, ""), u)
            cat = "GDELT" if fuente.startswith("lectura GDELT") else x.fuente
        ev.append(dict(id_victima=x.id_victima, medio=x.medio, id_nota=x.id_nota, codigo=x.codigo_final, fuente=fuente, catalogo=cat,
                       regla=x.regla, decidio=x.fuente_codigo, material="solo titular" if x.texto_fuente == "solo_titular" else "cuerpo",
                       fecha_pagina=fp, fuente_fecha=ff, dias_catalogo=dem.get((x.id_nota, x.id_victima), ""), fuera_ventana_base=""))
E = pd.DataFrame(ev)
E["tipo_medio"] = E.medio.map(T).fillna("sin clasificar")
assert (E.tipo_medio != "sin clasificar").all()
E["recuperacion"] = np.where(E.tipo_medio == "dentro del marco", "dentro de los once medios", "medio fuera de los once")
E["dias_pagina"] = [(pd.Timestamp(f) - FECHA[i]).days if f else np.nan for f, i in zip(E.fecha_pagina, E.id_victima)]
E["dias_catalogo"] = pd.to_numeric(E.dias_catalogo, errors="coerce")
E["dias_usados"] = E.dias_pagina.fillna(E.dias_catalogo)
E["origen_dias"] = np.where(E.dias_pagina.notna(), "página", np.where(E.dias_catalogo.notna(), "catálogo", "sin fecha"))
E["en_ventana"] = np.where(E.dias_usados.isna(), "sin fecha", np.where(E.dias_usados.between(-3, 21), "sí", "no"))
U = E[E.codigo == "1"]

# ------------------------------------------------------------------ escalera (orden y reglas de f09)
pasos = [("0", "Once medios, base vigente", lambda u: u.iloc[0:0]),
         ("1", "+ celdas de El Heraldo sin archivo (GDELT)", lambda u: u[(u.fuente == "lectura GDELT (10 dic)") & (u.tipo_medio == "dentro del marco")]),
         ("2", "+ medios nacionales y regionales del catálogo GDELT", lambda u: u[u.fuente == "lectura GDELT (10 dic)"]),
         ("3", "+ Media Cloud y GDELT locales", lambda u: u[u.fuente == "lectura Media Cloud (11 dic)"]),
         ("4", "+ capa regional de la base", lambda u: u[u.fuente == "capa regional de la base"]),
         ("5", "+ marco ampliado (archivo, mapas locales, corpus de violencia)", lambda u: u[u.fuente == "lectura del marco ampliado"])]
ganan, paso_de = set(), {}
esc = []
for k, et, f in pasos:
    nuevas = set(f(U).id_victima) - ganan
    for i in nuevas:
        paso_de[i] = k
    ganan |= nuevas
    esc.append(64 - len(ganan))
print("escalera reproducida:", esc)
assert esc == [64, 63, 47, 43, 40, 38], esc
quedan = S64 - ganan
X_ = set(E[(E.codigo == "X") & E.id_victima.isin(quedan)].id_victima)
ST = set(E[(E.codigo == "0") & E.id_victima.isin(quedan)].id_victima)  # E no guarda ceros: se rehace abajo
# ceros de solo titular y candidatas no leídas, como en f09
ceros = []
for D in (d6, e5, f8):
    D = D[D.id_victima.isin(quedan)]
    ceros += list(D[(D.codigo_final == "0") & (D.texto_fuente == "solo_titular")].id_victima)
ST = set(ceros)
nl = set()
for f in ("f02a_recuperadas_LOCAL.csv", "f06_bajadas_LOCAL.csv"):
    Z = rd(F2 / f)
    nl |= set(Z[Z.id_victima.isin(quedan) & (Z.http != "200")].id_victima)
esc35_X = quedan - X_
esc24 = quedan - X_ - ST - nl
print("cotas:", len(esc35_X), len(esc24), "| X:", len(X_), "| ST:", len(ST), "| nl:", len(nl))
assert len(esc35_X) == 35 and len(esc24) == 24
# sensibilidad de pago (f07b): acuerdo de A y B en 1
f7b = rd(F2 / "f07b_pares.csv")
pago1 = set(f7b[(f7b.codigo_A == "1") & (f7b.codigo_B == "1")].id_victima) & quedan
esc35_pago = quedan - pago1
print("sensibilidad de pago: víctimas que ganan:", len(pago1), "| resultado:", len(esc35_pago))

# ------------------------------------------------------------------ revisión de ceros (F3): las 22 celdas
c22 = rd(F3 / "f9_celdas_LOCAL.csv")
assert len(c22) == 22
v22 = set(c22.id_victima)
r64 = v22 & S64
print("revisión de ceros: celdas", len(c22), "| víctimas", len(v22), "| de las 64:", len(r64), "| de esas, entre las 26 que ganan en F2:", len(r64 & ganan))
# pares que sostienen las 22 (lógica de f9_censo_cuerpos.py)
f8p = rd(F3 / "f8_pares.csv")
J = rd(F3 / "adjudicacion_clave" / "f3b_adjudicado.csv")[["id_nota", "id_victima", "codigo_adjudicado"]]
F6 = rd(F3 / "f6_codigos_finales.csv")[["id_nota", "id_victima", "codigo_final"]].rename(columns={"codigo_final": "cf6"})
f8p = f8p.merge(J, on=["id_nota", "id_victima"], how="left").merge(F6, on=["id_nota", "id_victima"], how="left").fillna("")
igual = (f8p.codigo_A == f8p.codigo_B) & (f8p.codigo_A != "")
f8p["codigo_final"] = np.where(f8p.ya_en_f6 == "1", f8p.cf6, np.where(igual, f8p.codigo_A, f8p.codigo_adjudicado))
f8p["decidio"] = np.where(f8p.ya_en_f6 == "1", "lectura f6", np.where(igual, "acuerdo", "adjudicado"))
f8p["dem"] = pd.to_numeric(f8p.demora_pagina, errors="coerce")
u22 = f8p[(f8p.codigo_final == "1") & f8p.dem.between(-3, 21)]
cel22 = u22.groupby(["id_victima", "medio"]).agg(pares=("id_nota", "size"), algun_acuerdo=("decidio", lambda s: int((s != "adjudicado").any())),
                                                  dias_min=("dem", "min"), dias_max=("dem", "max")).reset_index()
assert len(cel22) == 22
print("revisión de ceros: celdas cuyo 1 depende solo de pares adjudicados:", int((cel22.algun_acuerdo == 0).sum()))

# ------------------------------------------------------------------ unión de las dos correcciones
union38 = quedan - r64
agg("1 union", "victimas de las 64 que rescata F3", len(r64))
agg("1 union", "de esas, ya entre las 26 que ganan nota en el marco ampliado", len(r64 & ganan))
agg("1 union", "de esas, entre las 38 que siguen sin nota", len(r64 & quedan))
agg("1 union", "sin nota con las 22 celdas y el marco de once (61)", 64 - len(r64))
agg("1 union", "sin nota con las 22 celdas y el marco ampliado (union)", len(union38))
agg("1 union", "union con el escenario X (35)", len(esc35_X - r64))
agg("1 union", "union con el escenario amplio (24)", len(esc24 - r64))
agg("1 union", "union con la sensibilidad de pago (35)", len(esc35_pago - r64))
# los dos caminos que dan 35
agg("1 dos caminos a 35", "victimas que ganan si los X fueran nota", len(X_))
agg("1 dos caminos a 35", "victimas que ganan con la sensibilidad de pago", len(pago1))
agg("1 dos caminos a 35", "en los dos caminos", len(X_ & pago1))
agg("1 dos caminos a 35", "solo por X", len(X_ - pago1))
agg("1 dos caminos a 35", "solo por pago", len(pago1 - X_))
agg("1 dos caminos a 35", "sin nota si se aceptan los dos", len(quedan - X_ - pago1))
# partición exacta de las 26: por paso, tipo principal, recuperación, material, decisión
PV = []
for i in sorted(ganan):
    u = U[U.id_victima == i]
    tipos = set(u.tipo_medio)
    PV.append(dict(id_victima=i, paso=paso_de[i], tipo_principal=next(t for t in ORDEN if t in tipos),
                   solo_dentro=int(tipos == {"dentro del marco"}), algun_dentro=int("dentro del marco" in tipos),
                   algun_fuera=int(bool(tipos - {"dentro del marco"})),
                   algun_1_con_cuerpo=int((u.material == "cuerpo").any()), solo_titular=int((u.material == "solo titular").all()),
                   algun_1_acuerdo=int((~u.decidio.isin(["adjudicado"])).any()),
                   solo_adjudicado=int(u.decidio.isin(["adjudicado"]).all()),
                   algun_1_en_ventana=int((u.en_ventana == "sí").any()), todos_en_ventana=int((u.en_ventana == "sí").all()),
                   algun_1_en_ventana_con_cuerpo=int(((u.en_ventana == "sí") & (u.material == "cuerpo")).any()),
                   n_medios=u.medio.nunique(), en_F3=int(i in v22)))
PV = pd.DataFrame(PV)
for col in ("paso", "tipo_principal"):
    for k, n in PV[col].value_counts().sort_index().items():
        agg("1 particion de las 26", f"{col} = {k}", n)
for col in ("solo_dentro", "algun_fuera", "algun_1_con_cuerpo", "solo_titular", "solo_adjudicado", "algun_1_en_ventana", "todos_en_ventana",
            "algun_1_en_ventana_con_cuerpo", "en_F3"):
    agg("1 particion de las 26", f"{col} = 1", int(PV[col].sum()))
tp = PV.tipo_principal.value_counts()
agg("1 particion de las 26", "resto dentro del marco (26 menos nacionales, regionales y locales)",
    26 - int(tp.get("nacional fuera del marco", 0)) - int(tp.get("regional", 0)) - int(tp.get("local pequeño", 0)))

# ------------------------------------------------------------------ ventana de los positivos
Uw = U.copy()
for k, n in Uw.en_ventana.value_counts().items():
    agg("1 ventana", f"pares positivos de la escalera: en ventana = {k}", n)
for k, n in Uw.origen_dias.value_counts().items():
    agg("1 ventana", f"pares positivos: fecha de {k}", n)
for f, g in Uw.groupby("fuente"):
    agg("1 ventana", f"{f}: pares positivos / en ventana / fuera / sin fecha",
        f"{pub(len(g))} / {pub((g.en_ventana == 'sí').sum())} / {pub((g.en_ventana == 'no').sum())} / {pub((g.en_ventana == 'sin fecha').sum())}")
# por víctima: ¿la víctima seguiría ganando si solo cuentan positivos en ventana?
gana_vent = set(Uw[Uw.en_ventana == "sí"].id_victima)
gana_vent_o_sf = set(Uw[Uw.en_ventana != "no"].id_victima)
agg("1 ventana", "de las 26, con al menos un positivo en ventana", len(ganan & gana_vent))
agg("1 ventana", "de las 26, con todos sus positivos fuera de ventana", len(ganan - gana_vent_o_sf))
agg("1 ventana", "de las 26, sin positivo fechado en ventana pero con alguno sin fecha", len((ganan & gana_vent_o_sf) - gana_vent))
# escalera solo con positivos en ventana (mismo orden)
gv, escv = set(), []
for k, et, f in pasos:
    gv |= set(f(Uw[Uw.en_ventana == "sí"]).id_victima)
    escv.append(64 - len(gv))
agg("1 ventana", "escalera solo con positivos en ventana (fecha de página o, sin ella, de catálogo)", " | ".join(map(str, escv)))
gv2, escv2 = set(), []
for k, et, f in pasos:
    gv2 |= set(f(Uw[(Uw.en_ventana == "sí") & (Uw.origen_dias == "página")]).id_victima)
    escv2.append(64 - len(gv2))
agg("1 ventana", "escalera solo con positivos en ventana por fecha de página", " | ".join(map(str, escv2)))
d_out = Uw[Uw.en_ventana == "no"].dias_usados
if len(d_out):
    agg("1 ventana", "días de los positivos fuera de ventana (mín y máx)", f"{int(d_out.min())} a {int(d_out.max())}")
# F3: por construcción, fecha de página en -3 a +21
agg("1 ventana", "revisión de ceros: celdas con su 1 en ventana por fecha de página", int(len(cel22)), "por construcción de f9_censo_cuerpos.py")

# ------------------------------------------------------------------ tablas LOCAL
E.to_csv(AQUI / "v3_evidencia_LOCAL.csv", index=False)
nv = nuc[["id_victima", "anio", "rol", "region", "departamento", "victimas_hecho"]].copy()
nv["sin_nota_base_64"] = nv.id_victima.isin(S64).astype(int)
nv["celdas_F3"] = nv.id_victima.map(c22.id_victima.value_counts()).fillna(0).astype(int)
nv["gana_por_F3"] = (nv.id_victima.isin(r64)).astype(int)
nv["paso_escalera"] = nv.id_victima.map(paso_de).fillna("")
nv = nv.merge(PV.drop(columns=["paso"]), on="id_victima", how="left")
nv["sigue_sin_nota_38"] = nv.id_victima.isin(quedan).astype(int)
nv["escenario_X_35"] = nv.id_victima.isin(esc35_X).astype(int)
nv["escenario_pago_35"] = nv.id_victima.isin(esc35_pago).astype(int)
nv["escenario_24"] = nv.id_victima.isin(esc24).astype(int)
nv["con_X"] = nv.id_victima.isin(X_).astype(int)
nv["con_0_solo_titular"] = nv.id_victima.isin(ST).astype(int)
nv["con_candidata_no_leida"] = nv.id_victima.isin(nl).astype(int)
nv["union_F3_y_marco_ampliado"] = nv.id_victima.isin(union38).astype(int)
nv.to_csv(AQUI / "v3_victimas_LOCAL.csv", index=False)
cel22.to_csv(AQUI / "v3_celdas_F3_LOCAL.csv", index=False)
A = pd.DataFrame(AGG)
A.to_csv(AQUI / "v3_01_agregados.csv", index=False)
pd.set_option("display.width", 250, "display.max_colwidth", 120, "display.max_rows", 200)
print(A.to_string(index=False))
