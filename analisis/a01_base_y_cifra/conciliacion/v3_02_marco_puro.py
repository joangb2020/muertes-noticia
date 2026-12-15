# v3_02_marco_puro.py: V3, punto 2. Contraste puro de marco: once medios frente a once más la capa regional de la base.
# (a) En qué difiere el protocolo de la capa regional del de los once (medido en pares_v10 y celdas_v10 del núcleo).
# (b) Tres versiones del contraste:
#     M  mixto: once con el protocolo completo de la base + capa regional con el suyo (lo que hoy hace el paso 4 de la escalera);
#     C  protocolo común (el de la capa regional, que es el más estrecho): en los once solo cuentan las candidatas de primera
#        pasada y extra (tipo instrumento o extra), leídas con A, B y adjudicación, ventana -3/+21 por fecha de página;
#        sin búsqueda ampliada, sin confirmación por el cuerpo, sin archivo de Internet (las celdas de El Heraldo que solo se
#        observaron por el archivo vuelven a «sin archivo»); en la capa regional, sus celdas dentro del alcance tal cual;
#     F  cota: las celdas regionales fuera del alcance no entran en ningún caso (no son ceros).
#     Para cada una: víctimas sin nota localizada, cota por lo no observado (toda celda sin observar es nota), densidad
#     (celdas con nota / celdas observadas), y recuperación por tipo de medio. Aparte, lo que aportan después los catálogos
#     externos y los mapas locales (desde v3_victimas_LOCAL.csv).
# Solo agregados con «<5». Uso: python -I -X utf8 v3_02_marco_puro.py
import pathlib, sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
AQUI = pathlib.Path(__file__).resolve().parent
MN = pathlib.Path(r"<raiz_de_trabajo>")
B = MN / "02_datos" / "base_v12_ampliada"
F2 = MN / "<carpeta_de_estudios>" / "marco_ampliado"
rd = lambda p: pd.read_csv(p, dtype=str, keep_default_na=False)
pub = lambda n: "<5" if 1 <= int(n) <= 4 else str(int(n))
pct = lambda a, b: f"{100 * a / b:.1f}".replace(".", ",")
T = rd(F2 / "tipo_medio.csv").set_index("medio").tipo
OUT = []


def o(sec, med, val, nota=""):
    OUT.append({"seccion": sec, "medida": med, "valor": val, "nota": nota})


V = rd(B / "victimas_v10.csv"); V = V[V.anio.isin(["2024", "2025"])]
ids = list(V.id_victima)
C = rd(B / "celdas_v10.csv"); C = C[C.anio.isin(["2024", "2025"])]
P = rd(B / "pares_v10.csv"); P = P[P.anio.isin(["2024", "2025"])]
once = C[C.marco == "once medios"].copy()
regi = C[(C.marco == "regional")].copy()
assert len(once) == 4598

# ------------------------------------------------------------------ (a) diferencias de protocolo, medidas
pn, pr = P[(P.capa == "nacional") & P.medio.isin(once.medio.unique())], P[P.capa == "regional"]
dif = [
    ("pares candidatos en el núcleo", len(pn), len(pr)),
    ("  de búsqueda ampliada (tipo ampliada)", (pn.tipo == "ampliada").sum(), (pr.tipo == "ampliada").sum()),
    ("  del archivo de Internet (tipo wayback)", (pn.tipo == "wayback").sum(), (pr.tipo == "wayback").sum()),
    ("  primera pasada (instrumento)", (pn.tipo == "instrumento").sum(), (pr.tipo == "instrumento").sum()),
    ("  extra", (pn.tipo == "extra").sum(), (pr.tipo == "extra").sum()),
    ("pares decididos por la confirmación del cuerpo", pn.fuente_codigo.eq("cuerpo").sum(), pr.fuente_codigo.eq("cuerpo").sum()),
    ("pares con lector B", (pn.codigo_B != "").sum(), (pr.codigo_B != "").sum()),
    ("pares adjudicados", (pn.codigo_adjudicado != "").sum(), (pr.codigo_adjudicado != "").sum()),
    ("pares leídos sin código final (pendientes)", ((pn.leida == "1") & (pn.codigo_final == "")).sum(), ((pr.leida == "1") & (pr.codigo_final == "")).sum()),
    ("pares de solo titular", (pn.fuente_texto == "solo_titular").sum(), (pr.fuente_texto == "solo_titular").sum()),
    ("pares tocados por la lectura dirigida, colateral o núcleo completo", pn.lectura_dirigida.isin(["colateral", "nucleo_completo", "bloque_B", "bloque_D", "mapa_recuperado"]).sum(),
     pr.lectura_dirigida.isin(["colateral", "nucleo_completo", "bloque_B", "bloque_D", "mapa_recuperado"]).sum()),
    ("celdas", len(once), len(regi)),
    ("  fuera del alcance del medio (NA estructural)", (once.codigo_celda == "NA_estructural").sum(), (regi.codigo_celda == "NA_estructural").sum()),
    ("  cero por corte", (once.codigo_celda == "0_corte").sum(), (regi.codigo_celda == "0_corte").sum()),
    ("  sin observar (sin archivo o pendiente)", once.codigo_celda.str.startswith(("NA_sin", "NA_pend")).sum(), regi.codigo_celda.str.startswith(("NA_sin", "NA_pend")).sum()),
    ("  con nota", (once.codigo_celda == "1").sum(), (regi.codigo_celda == "1").sum()),
]
for k, a, b in dif:
    o("a protocolo", k, f"once: {int(a)} | regional: {int(b)}")

# ------------------------------------------------------------------ (b) celdas de los once bajo el protocolo común
pc = pn[pn.tipo.isin(["instrumento", "extra"])]
uno_c = set(zip(*pc[(pc.codigo_final == "1") & (pc.fuera_ventana != "1")][["id_victima", "medio"]].values.T))
pend_c = set(zip(*pc[(pc.codigo_final == "") & (pc.fuera_ventana != "1")][["id_victima", "medio"]].values.T))
sin_arch_heraldo = set(zip(*once[(once.medio == "heraldo") & once.codigo_celda_cerrada.str.startswith("NA_sin")][["id_victima", "medio"]].values.T))
cod_c = []
for x in once.itertuples():
    k = (x.id_victima, x.medio)
    if k in uno_c and k not in sin_arch_heraldo:
        cod_c.append("1")
    elif x.codigo_celda.startswith("NA_sin") or k in sin_arch_heraldo:
        cod_c.append("NA_sin_archivo")
    elif k in pend_c:
        cod_c.append("NA_pendiente")
    else:
        cod_c.append("0")
once["cod_comun"] = cod_c
o("b once bajo protocolo común", "celdas con nota (base -> común)", f"{(once.codigo_celda == '1').sum()} -> {(once.cod_comun == '1').sum()}")
o("b once bajo protocolo común", "celdas de El Heraldo observadas solo por el archivo de Internet (pasan a sin archivo)", len(sin_arch_heraldo - set(zip(once[once.codigo_celda.str.startswith('NA')].id_victima, once[once.codigo_celda.str.startswith('NA')].medio))))
o("b once bajo protocolo común", "celdas 1 de la base que no sostiene ninguna candidata de primera pasada o extra", int(((once.codigo_celda == "1") & (once.cod_comun != "1")).sum()))
o("b once bajo protocolo común", "celdas 1 de la base que lo sostienen además (en común)", int(((once.codigo_celda == "1") & (once.cod_comun == "1")).sum()))
o("b once bajo protocolo común", "celdas 1 en común que la base no tiene en 1", int(((once.codigo_celda != "1") & (once.cod_comun == "1")).sum()))
regi_in = regi[regi.alcance == "dentro"].copy()
regi_in["cod_comun"] = regi_in.codigo_celda


def resumen(nombre, partes):
    """partes: lista de DataFrames con id_victima, medio, columna 'c' (código)."""
    D = pd.concat(partes, ignore_index=True)
    uno = D.c == "1"
    na = D.c.str.startswith("NA")
    obs = ~na
    g = D.assign(u=uno, n=na).groupby("id_victima").agg(u=("u", "sum"), n=("n", "sum")).reindex(ids).fillna(0)
    sin = g.u == 0
    cota = sin & (g.n == 0)
    dens = uno.sum() / obs.sum()
    return dict(marco=nombre, sin_nota=int(sin.sum()), pct=pct(sin.sum(), 418), cota_inferior=int(cota.sum()), pct_cota=pct(cota.sum(), 418),
                celdas=len(D), observadas=int(obs.sum()), con_nota=int(uno.sum()), densidad=f"{dens:.3f}".replace(".", ","),
                grado_medio=f"{uno.sum() / 418:.2f}".replace(".", ","), sin_set=set(g[sin].index))


oB = once.rename(columns={"codigo_celda": "c"})[["id_victima", "medio", "c"]]
oC = once.rename(columns={"cod_comun": "c"})[["id_victima", "medio", "c"]]
rI = regi_in.rename(columns={"codigo_celda": "c"})[["id_victima", "medio", "c"]]
filas = [resumen("once medios, protocolo de la base", [oB]),
         resumen("once medios + capa regional (mixto: cada capa con su protocolo)", [oB, rI]),
         resumen("once medios, protocolo común (sin ampliada, sin archivo, sin confirmación por cuerpo)", [oC]),
         resumen("once medios + capa regional, protocolo común", [oC, rI])]
S = {f["marco"]: f.pop("sin_set") for f in filas}
TAB = pd.DataFrame(filas)
k = list(S)
o("c contraste", "efecto puro de marco con protocolo común (víctimas que dejan de estar sin nota)", len(S[k[2]] - S[k[3]]))
o("c contraste", "efecto de marco en la versión mixta", len(S[k[0]] - S[k[1]]))
o("c contraste", "efecto del protocolo completo frente al común en los once (víctimas)", len(S[k[2]] - S[k[0]]))
o("c contraste", "víctimas sin nota con el protocolo común que la base sí rescata y la capa regional también", len((S[k[2]] - S[k[0]]) - S[k[3]]))
# alcance: cuántas de las sin nota tienen al menos una celda regional dentro del alcance observada, fuera de Radio Nacional
ri_obs = regi_in[~regi_in.codigo_celda.str.startswith("NA")]
for nm, sset in (("base", S[k[0]]), ("común", S[k[2]])):
    a = ri_obs[ri_obs.id_victima.isin(sset)]
    o("d alcance", f"sin nota en los once ({nm}): con alguna celda regional observada", a.id_victima.nunique(), f"de {len(sset)}")
    o("d alcance", f"sin nota en los once ({nm}): con celda observada de un regional distinto de Radio Nacional", a[a.medio != "radionacional"].id_victima.nunique(), f"de {len(sset)}")
# recuperación por medio y tipo de medio (versión con protocolo común; las mismas 11 en la mixta)
for nm, sset in (("base", S[k[0]]), ("común", S[k[2]])):
    r1 = regi_in[(regi_in.codigo_celda == "1") & regi_in.id_victima.isin(sset)]
    o("e recuperación por tipo", f"({nm}) víctimas que ganan nota con la capa regional", r1.id_victima.nunique())
    r1 = r1.assign(tipo=r1.medio.map(T))
    for t, g in r1.groupby("tipo"):
        o("e recuperación por tipo", f"({nm}) con nota en un medio de tipo «{t}»", pub(g.id_victima.nunique()))
    o("e recuperación por tipo", f"({nm}) con nota solo en Radio Nacional", pub(len(set(r1[r1.medio == "radionacional"].id_victima) - set(r1[r1.medio != "radionacional"].id_victima))))
    ri = ri_obs[ri_obs.id_victima.isin(sset)].assign(tipo=lambda d: d.medio.map(T))
    for t, g in ri.groupby("tipo"):
        o("e recuperación por tipo", f"({nm}) celdas regionales observadas de esas víctimas, tipo «{t}»: con nota / observadas",
          f"{pub((g.codigo_celda == '1').sum())} / {len(g)}")
# lo que aportan después los catálogos externos y los mapas locales (independiente del orden)
VL = rd(AQUI / "v3_victimas_LOCAL.csv")
g26 = VL[VL.paso_escalera.isin(["1", "2", "3", "4", "5"])]
con_reg = set(regi_in[(regi_in.codigo_celda == "1")].id_victima) & set(g26.id_victima)
o("f separación", "de las 26 que ganan nota en la escalera, con nota en la capa regional", len(con_reg))
o("f separación", "de esas, también con nota en catálogos externos o mapas locales", int(VL[VL.id_victima.isin(con_reg) & (VL.paso_escalera != "4")].shape[0]))
o("f separación", "de las 26, sin nota en la capa regional (solo catálogos externos, mapas locales o archivo)", 26 - len(con_reg))
o("f separación", "sin nota tras once + capa regional (mixto) y luego catálogos y mapas", f"{TAB.sin_nota[1]} -> {TAB.sin_nota[1] - (26 - len(con_reg))}")
TAB.to_csv(AQUI / "v3_02_marco_puro.csv", index=False)
A = pd.DataFrame(OUT)
A["valor"] = [pub(v) if isinstance(v, (int,)) or (hasattr(v, "dtype")) else v for v in A.valor]
A.to_csv(AQUI / "v3_02_agregados.csv", index=False)
pd.set_option("display.width", 250, "display.max_colwidth", 110)
print(TAB.to_string(index=False))
print(A.to_string(index=False))
