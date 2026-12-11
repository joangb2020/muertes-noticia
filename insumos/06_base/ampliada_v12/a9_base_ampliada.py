# a9_base_ampliada.py: construye la base ampliada de la v12 en carpeta propia, la marca y la compara con la cerrada y con la
# dirigida. Sin red. Parte de lo que dejaron la lectura dirigida y esta ampliación en intermedios (pares_base, B, confirmación,
# adjudicaciones, instrumento con el mapa recuperado).
#   1. c07b de los diez grupos y f5_base.py tal cual (misma verdad.py, mismo corte, misma regla de pago), ejecutado en memoria como
#      en dirigida_v12\d3_base.py, con dos cambios de texto declarados: la carpeta de salida y, si la regla de festivos está activa,
#      el control "verdad igual a la de c07b" deja fuera las celdas que la regla vuelve observadas (c07b las calcula sin la regla).
#   2. Regla de festivos (interruptor --festivos): una celda NA_sin_archivo de 2024 o 2025 de La Silla Vacía, Vanguardia o Blu pasa a
#      observada si TODOS sus días sin cubrir en la ventana [t-3, t+21] son huecos de la regla de volumen del instrumento con el mapa
#      bien bajado (mapa diario con 200 y filas en Vanguardia; mapa completo en La Silla Vacía y Blu) y, además:
#        festivo  (por omisión) cada uno de esos días es festivo oficial en Colombia o cae en la temporada del 24 de diciembre al
#                 12 de enero (vacaciones de fin de año);
#        volumen  basta con que sea hueco de la regla de volumen con el mapa bien bajado (variante amplia, para sensibilidad);
#        no       sin la regla.
#      Cambio queda fuera (sigue sin archivo). No se edita verdad.py ni el instrumento: se cambia en memoria obs_estricta de esas
#      celdas al leerlas (base_comun.cargar_celdas envuelto) y se codifican con la regla de verdad habitual. Marca tipo_hueco =
#      regla_volumen.
#   3. Pares de El Heraldo de 2024 hallados en el archivo de Internet, opcional (--heraldo <csv>): un par con código
#      final 1 dentro de ventana vuelve 1 una celda de El Heraldo NA_sin_archivo (fuente_codigo = wayback); sin hallazgo la celda
#      SIGUE NA_sin_archivo, con cobertura_segundo (--cobertura-heraldo, 0,62 por omisión) para la sensibilidad. Nunca da un cero.
#      Código final de cada par: columna codigo_final si existe; si no, el común si codigo_A y codigo_B coinciden; si no, ninguno.
#      (E4) El cambio a 1 se hace dentro de f5 (gancho _HERALDO, tercer cambio de texto declarado): z_estricta = z_corte = 1,
#      estado_verdad = leida_con_nota, fuente_codigo = wayback; así víctimas, hechos, medios y cifras salen de la matriz final.
#      Las celdas del conjunto de E2 que siguen sin archivo llevan tipo_hueco = migracion y cobertura_segundo.
#   4. Marca de procedencia: lectura_dirigida conserva los valores de la dirigida y se amplía con colateral, mapa_recuperado,
#      nucleo_completo, regla_volumen y wayback_heraldo; una celda con dos procedencias conserva la primera (en ese orden) y cuenta
#      las demás en lectura_otras.
#   5. Comparación celda a celda con la cerrada y con la dirigida, controles, resumen del núcleo, LEEME y MANIFIESTO.
# Uso: python -I a9_base_ampliada.py [--salida <carpeta>] [--festivos festivo|volumen|no] [--heraldo <csv>] [--cobertura-heraldo 0.62]
#                                     [--prueba]
import sys, json, hashlib, pathlib, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import av_comun as av

arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
salida = pathlib.Path(arg("--salida", str(av.DATOS / "base_v12_ampliada"))).resolve()
festivos = arg("--festivos", "festivo")
assert festivos in ("festivo", "volumen", "no")
f_heraldo = arg("--heraldo")
cob_heraldo = float(arg("--cobertura-heraldo", "0.62"))
prueba = "--prueba" in sys.argv
for b in (av.CERRADA, av.BASE_DIRIGIDA):
    if salida == b.resolve() or b.resolve() in salida.parents:
        sys.exit("la salida no puede ser una de las bases anteriores")
if not prueba and (salida / "MANIFIESTO.json").exists():
    sys.exit(f"{salida} ya tiene manifiesto: no se pisa (bórrela o use otra carpeta)")
salida.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(av.CIERRE)); sys.path.insert(0, str(av.IV)); sys.path.insert(0, str(av.CV))
import base_comun as bc
import datos as D
from cv_comun import cargar_victimas

# ------------------------------------------------------------------------------------------------ 2. regla de festivos
import festivos as FE
FEST, FEST_T = FE.activar(bc, festivos)

# ------------------------------------------------------------------------------------------------ 3a. El Heraldo: pares y celdas a 1
# (E4, 3-dic 20:30) Las celdas que El Heraldo por el archivo de Internet vuelve 1 se cambian DENTRO de f5_base (gancho _HERALDO, justo
# antes de escribir celdas_v10.csv), para que víctimas, hechos, medios, cifras y la comparación con la provisional salgan de la matriz
# final. Sin --heraldo el gancho no hace nada (la base es la misma que antes de este cambio).
lee = lambda f: pd.read_csv(f, dtype=str, keep_default_na=False)
H, uno, HZ = None, set(), {}
if f_heraldo:
    H = lee(f_heraldo)
    if "id_victima" not in H.columns and "id_caso" in H.columns:
        H = H.rename(columns={"id_caso": "id_victima"})
    if "codigo_final" not in H.columns:
        a, b = H.get("codigo_A", pd.Series("", index=H.index)), H.get("codigo_B", pd.Series("", index=H.index))
        H["codigo_final"] = np.where((a != "") & (a == b), a, "")
    fv = H.get("fuera_ventana", pd.Series("", index=H.index)).astype(str)
    H["anio"] = H.get("anio", pd.Series("2024", index=H.index)).replace("", "2024")
    H["medio"] = "heraldo"; H["capa"] = "nacional"
    uno = set(zip(H[(H.codigo_final == "1") & (fv != "1")].id_victima, H[(H.codigo_final == "1") & (fv != "1")].anio))


def _HERALDO(Z):
    if not uno:
        return Z
    hz = (Z.medio == "heraldo") & (Z.capa == "nacional")
    en_uno = pd.Series([(v, a) in uno for v, a in zip(Z.id_victima, Z.anio)], index=Z.index)
    m1 = hz & en_uno & (Z.codigo_celda == "NA_sin_archivo")
    HZ["celdas_a_1"] = int(m1.sum())
    HZ["celdas_con_1_que_ya_eran_1"] = int((hz & en_uno & (Z.codigo_celda == "1")).sum())
    HZ["celdas_con_1_en_otro_estado (revisar)"] = {f"{k}": int(n) for k, n in Z[hz & en_uno & ~Z.codigo_celda.isin(["NA_sin_archivo", "1"])].codigo_celda.value_counts().items()}
    Z.loc[m1, "codigo_celda"] = "1"; Z.loc[m1, "z"] = 1.0; Z.loc[m1, "z_corte"] = 1.0
    Z.loc[m1, "fuente_codigo"] = "wayback"; Z.loc[m1, "estado_verdad"] = "leida_con_nota"
    return Z


# ------------------------------------------------------------------------------------------------ 1. f5_base en memoria
F5 = av.CIERRE / "f5_base.py"
codigo = F5.read_text(encoding="utf-8")
CAMBIOS = [('OUT = bc.RAIZ / "02_datos" / "base_v10_cerrada"; OUT.mkdir(exist_ok=True)', f"OUT = pathlib.Path(r'{salida}')"),
           ('    assert len(chk) == len(Z) and (chk[~chk.vacia].estado_verdad == chk[~chk.vacia].estado_verdad_c07b).all(), f"verdad distinta de c07b en {anio} {reg}"',
            '    chk["fest"] = [(a, b) in _FEST.get((str(anio), bool(reg)), set()) for a, b in zip(chk.id_caso, chk.medio)]\n'
            '    assert len(chk) == len(Z) and (chk[~chk.vacia & ~chk.fest].estado_verdad == chk[~chk.vacia & ~chk.fest].estado_verdad_c07b).all(), f"verdad distinta de c07b en {anio} {reg}"'),
           ('Z["z_estricta"] = Z.z\n', 'Z = _HERALDO(Z)\nZ["z_estricta"] = Z.z\n')]
for a, b in CAMBIOS:
    assert codigo.count(a) == 1, f"f5_base.py cambió: no encuentro {a[:60]}"
    codigo = codigo.replace(a, b)
argv = sys.argv
sys.argv = [str(F5)]
try:
    exec(compile(codigo, str(F5), "exec"), {"__name__": "__main__", "__file__": str(F5), "_FEST": FEST, "_HERALDO": _HERALDO})
finally:
    sys.argv = argv

K = ["id_victima", "medio", "anio", "capa"]
Z = lee(salida / "celdas_v10.csv"); Z0 = lee(av.CERRADA / "celdas_v10.csv"); Zd = lee(av.BASE_DIRIGIDA / "celdas_v10.csv")
P = lee(salida / "pares_v10.csv"); P0 = lee(av.CERRADA / "pares_v10.csv"); Pd = lee(av.BASE_DIRIGIDA / "pares_v10.csv")

# ------------------------------------------------------------------------------------------------ 3. El Heraldo por el archivo de Internet
Z["cobertura_segundo"] = ""
res_h = {"activo": bool(f_heraldo)}
if f_heraldo:
    # las celdas a 1 ya las cambió el gancho _HERALDO dentro de f5; aquí solo la cobertura de las que siguen sin archivo y los pares
    m_sa = (Z.medio == "heraldo") & (Z.capa == "nacional") & (Z.anio == "2024") & (Z.codigo_celda == "NA_sin_archivo") & Z.id_victima.isin(set(H.id_victima))
    Z.loc[m_sa, "cobertura_segundo"] = str(cob_heraldo)
    Hp = H.copy(); Hp["tipo"] = "wayback"; Hp["fuente_codigo"] = np.where(Hp.codigo_final != "", "wayback", "pendiente_wayback")
    P = pd.concat([P, Hp.reindex(columns=P.columns)], ignore_index=True)
    res_h.update(pares=len(H), pares_con_1=int((H.codigo_final == "1").sum()), victimas_con_un_1_en_ventana=len(uno),
                 celdas_sin_archivo_2024_que_siguen=int(m_sa.sum()), **HZ, pares_sin_codigo_final=int((H.codigo_final == "").sum()))

# ------------------------------------------------------------------------------------------------ 4. marca de procedencia
ORDEN_MARCA = ["bloque_B", "bloque_D", "titular_laopinion", "colateral", "mapa_recuperado", "nucleo_completo", "regla_volumen", "wayback_heraldo"]
LA = lee(av.AMPLIADA / "pares_leidos_ampliada.csv")
freg = av.COD / "adjudicacion_clave" / "ampliada_registro.csv"
REG = lee(freg) if freg.exists() else pd.DataFrame(columns=["par"])
kp = ["id_nota", "id_victima", "anio", "capa"]
P = P.merge(Pd[kp + ["lectura_dirigida", "adj_dirigida"]], on=kp, how="left")
P["lectura_dirigida"] = P.lectura_dirigida.fillna("")
P["adj_dirigida"] = P.adj_dirigida.fillna("False")
proc = {(a, b, c): p for a, b, c, p in zip(LA.id_nota, LA.id_victima, LA.anio, LA.procedencia)}
nueva = [proc.get((a, b, c), "") if cp == "nacional" else "" for a, b, c, cp in zip(P.id_nota, P.id_victima, P.anio, P.capa)]
P["lectura_ampliada"] = nueva
P.loc[(P.lectura_dirigida == "") & (P.lectura_ampliada != ""), "lectura_dirigida"] = P.lectura_ampliada
if f_heraldo:
    P.loc[P.tipo == "wayback", "lectura_dirigida"] = "wayback_heraldo"
P["adj_ampliada"] = P.adj_par.isin(set(REG.par)) & (P.adj_par != "")
P.to_csv(salida / "pares_v10.csv", index=False, encoding="utf-8")

marcas = {}
def poner(k, m):
    marcas.setdefault(k, set()).add(m)
for a, b, c, cp, m in zip(Zd.id_victima, Zd.medio, Zd.anio, Zd.capa, Zd.lectura_dirigida):
    if m: poner((a, b, c, cp), m)
for (a, b, c, cp), g in P[P.lectura_ampliada != ""].groupby(K):
    for m in set(g.lectura_ampliada): poner((a, b, c, cp), m)
MC = lee(av.AMPLIADA / "mapas_celdas_cambian.csv") if (av.AMPLIADA / "mapas_celdas_cambian.csv").exists() else pd.DataFrame(columns=["id_caso", "medio", "anio"])
for a, b, c in zip(MC.id_caso, MC.medio, MC.anio):
    poner((a, b, c, "nacional"), "mapa_recuperado")
for (anio, reg), s in FEST.items():
    for a, b in s: poner((a, b, anio, "regional" if reg else "nacional"), "regla_volumen")
if f_heraldo:
    for a, b, c in zip(H.id_victima, H.medio, H.anio): poner((a, b, c, "nacional"), "wayback_heraldo")
kz = list(zip(Z.id_victima, Z.medio, Z.anio, Z.capa))
ord_ = lambda s: sorted(s, key=ORDEN_MARCA.index)
Z["lectura_dirigida"] = [ord_(marcas[k])[0] if k in marcas else "" for k in kz]
Z["lectura_otras"] = [";".join(ord_(marcas[k])[1:]) if k in marcas else "" for k in kz]
Z["tipo_hueco"] = ["regla_volumen" if (k[0], k[1]) in FEST.get((k[2], k[3] == "regional"), set()) else "" for k in kz]
Z.loc[Z.cobertura_segundo != "", "tipo_hueco"] = "migracion"       # El Heraldo sin hallazgo en el archivo de Internet
g = P[P.lectura_ampliada != ""].groupby(K)
Z = Z.merge(g.size().rename("n_leidos_ampliada").reset_index(), on=K, how="left")
Z = Z.merge(P[P.adj_ampliada].groupby(K).size().rename("n_adjudicados_ampliada").reset_index(), on=K, how="left")
for c in ("n_leidos_ampliada", "n_adjudicados_ampliada"):
    Z[c] = Z[c].fillna(0).astype(int)
Z = Z.merge(Zd[K + ["n_leidos_dirigida", "n_adjudicados_dirigida", "codigo_celda", "z_corte"]].rename(
    columns={"codigo_celda": "codigo_celda_dirigida", "z_corte": "z_corte_dirigida"}), on=K, how="left")
Z = Z.merge(Z0[K + ["codigo_celda", "z_corte"]].rename(columns={"codigo_celda": "codigo_celda_cerrada", "z_corte": "z_corte_cerrada"}), on=K, how="left")
assert len(Z) == len(Z0) and Z.codigo_celda_cerrada.notna().all() and Z.codigo_celda_dirigida.notna().all(), "las celdas no son las de la cerrada"
Z.to_csv(salida / "celdas_v10.csv", index=False, encoding="utf-8")

# víctimas: marca y estado anterior (los conteos de f5 ya salen de la matriz final: El Heraldo entra por el gancho _HERALDO)
V = lee(salida / "victimas_v10.csv"); V0 = lee(av.CERRADA / "victimas_v10.csv"); Vd = lee(av.BASE_DIRIGIDA / "victimas_v10.csv")
V = V.merge(Vd[["id_victima", "victima_lectura_dirigida", "sin_nota_nac"]].rename(columns={"sin_nota_nac": "sin_nota_nac_dirigida"}), on="id_victima", how="left")
V = V.merge(V0[["id_victima", "sin_nota_nac"]].rename(columns={"sin_nota_nac": "sin_nota_nac_cerrada"}), on="id_victima", how="left")
V.to_csv(salida / "victimas_v10.csv", index=False, encoding="utf-8")

# ------------------------------------------------------------------------------------------------ 5. comparación y controles
def comparar(col_c, col_z, nombre):
    Dd = Z[(Z.codigo_celda != Z[col_c]) | (Z.z_corte != Z[col_z])]
    Dd = Dd[K + ["marco", col_c, "codigo_celda", col_z, "z_corte", "lectura_dirigida", "lectura_otras", "tipo_hueco", "n_leidos_ampliada",
                 "n_adjudicados_ampliada", "n_sin_leer", "n_x", "n_desacuerdo"]]
    Dd.to_csv(salida / f"comparacion_{nombre}.csv", index=False, encoding="utf-8")
    return Dd


Dc = comparar("codigo_celda_cerrada", "z_corte_cerrada", "cerrada")
Dd = comparar("codigo_celda_dirigida", "z_corte_dirigida", "dirigida")


def capas(z, col):
    """Cifras del núcleo (once medios, 2024 y 2025) con el código de celda de la columna col."""
    n = z[z.anio.isin(av.ANIOS) & (z.marco == "once medios")]
    g = n.groupby("id_victima")
    con1 = g[col].apply(lambda s: (s == "1").any())
    obs11 = g[col].apply(lambda s: not s.str.startswith("NA").any())
    sin_corte = g[col].apply(lambda s: not (s == "0_corte").any())
    unos = g[col].apply(lambda s: int((s == "1").sum()))
    sin = ~con1
    sa = n[n.id_victima.isin(set(con1[sin].index)) & n[col].str.startswith("NA")]
    return {"victimas": len(con1), "sin_nota": int(sin.sum()), "sin_nota_once_observados": int((sin & obs11).sum()),
            "de_esas_sin_ningun_cero_por_corte": int((sin & obs11 & sin_corte).sum()),
            "celdas_que_deciden_la_cota (NA de victimas sin nota)": len(sa), "por_clase": sa[col].value_counts().to_dict(),
            "por_clase_y_medio": {f"{a} | {b}": int(c) for (a, b), c in sa.groupby([col, "medio"]).size().items()},
            "celdas_con_nota": int((n[col] == "1").sum()), "cero_por_corte": int((n[col] == "0_corte").sum()),
            "sin_archivo": int((n[col] == "NA_sin_archivo").sum()), "pendiente": int((n[col] == "NA_pendiente").sum()),
            "victimas_con_una_sola_celda_con_nota": int((unos == 1).sum())}


kp4 = ["id_nota", "id_victima", "anio", "capa"]
Pk = P.merge(P0[kp4 + ["leida", "codigo_final", "fuente_codigo"]], on=kp4, how="outer", suffixes=("", "_cerrada"), indicator=True)
leidos0 = Pk[(Pk._merge == "both") & (Pk.leida_cerrada == "1") & (Pk.lectura_dirigida != "titular_laopinion")]
Pkd = P.merge(Pd[kp4 + ["leida", "codigo_final"]], on=kp4, how="outer", suffixes=("", "_dirigida"), indicator=True)
leidosd = Pkd[(Pkd._merge == "both") & (Pkd.leida_dirigida == "1")]
NR = lee(av.AMPLIADA / "pares_registrados_ampliada.csv")
nuevos_reg = set(zip(NR.id_nota, NR.id_victima))
solo_amp = Pkd[Pkd._merge == "left_only"]
solo_amp_sin_razon = solo_amp[pd.Series([(a, b) not in nuevos_reg for a, b in zip(solo_amp.id_nota, solo_amp.id_victima)], index=solo_amp.index)
                              & (solo_amp.tipo != "wayback")]
lo_p = P[P.lectura_dirigida == "titular_laopinion"]
res = {
    "fecha": dt.datetime.now().isoformat(timespec="seconds"), "antes_de_adjudicar": prueba, "regla_de_festivos": festivos,
    "festivos_celdas_que_vuelve_observadas": {f"{a} {'regional' if r else 'nacional'}": len(s) for (a, r), s in FEST.items()},
    "heraldo_wayback": res_h,
    "celdas": len(Z), "celdas_que_cambian_frente_a_la_cerrada": len(Dc), "celdas_que_cambian_frente_a_la_dirigida": len(Dd),
    "cambios_frente_a_la_dirigida_por_marca": {m: {f"{a} a {b}": int(n) for (a, b), n in g.groupby(["codigo_celda_dirigida", "codigo_celda"]).size().items()}
                                              for m, g in Dd.assign(lectura_dirigida=Dd.lectura_dirigida.replace("", "SIN MARCA (revisar)")).groupby("lectura_dirigida")},
    "control_celdas_que_cambian_sin_marca_frente_a_la_cerrada": int((Dc.lectura_dirigida == "").sum()),
    "control_celdas_que_cambian_sin_marca_frente_a_la_dirigida": int((Dd.lectura_dirigida == "").sum()),
    "control_pares_solo_en_la_dirigida": int((Pkd._merge == "right_only").sum()),
    "pares_solo_en_la_ampliada (registrados en esta ampliación)": int(len(solo_amp)),
    "control_pares_solo_en_la_ampliada_sin_registro_de_esta_ronda": int(len(solo_amp_sin_razon)),
    "control_pares_leidos_en_el_cierre_que_cambian_de_codigo_final": int((leidos0.codigo_final != leidos0.codigo_final_cerrada).sum()),
    "control_pares_leidos_en_la_dirigida_que_cambian_de_codigo_final": int((leidosd[leidosd.lectura_dirigida != "titular_laopinion"].codigo_final
                                                                            != leidosd[leidosd.lectura_dirigida != "titular_laopinion"].codigo_final_dirigida).sum()),
    "control_laopinion_con_adjudicacion_sobre_texto_vacio": int(((lo_p.fuente_codigo == "adjudicado") & ~lo_p.adj_par.str.contains("_dirigida_")).sum()),
    "pares_leidos_en_esta_ronda": {m: {"pares": len(g), "codigo_final": g.codigo_final.replace("", "(sin código)").value_counts().to_dict(),
                                       "fuente_codigo": g.fuente_codigo.replace("", "(sin leer)").value_counts().to_dict()}
                                   for m, g in P[P.lectura_ampliada != ""].groupby("lectura_ampliada")},
    "desacuerdos_pendientes_en_pares_de_esta_ronda": int((P[P.lectura_ampliada != ""].fuente_codigo == "pendiente_adjudicacion").sum()),
    "nucleo": {"cerrada": capas(Z, "codigo_celda_cerrada"), "dirigida": capas(Z, "codigo_celda_dirigida"), "ampliada": capas(Z, "codigo_celda")},
}
if len(FEST_T):                                  # detalle de la regla (fuera de la base, en los intermedios de la ampliación)
    FEST_T.to_csv(av.AMPLIADA / f"festivos_aplicados_{festivos}.csv", index=False)
(salida / "comparacion_resumen.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str), encoding="utf-8")

# ------------------------------------------------------------------------------------------------ LEEME y manifiesto
nc, nd, na = res["nucleo"]["cerrada"], res["nucleo"]["dirigida"], res["nucleo"]["ampliada"]
fila = lambda t, k: f"| {t} | {nc[k]} | {nd[k]} | {na[k]} |"
txt = f"""# Base v12 ampliada, 2022 a 2026

Proyecto "¿Qué muertes son noticia?" (Redes, 2026-II). {'PRUEBA ANTES DE ADJUDICAR: no usar para cifras. ' if prueba else ''}Construida el {dt.date.today().isoformat()} con `02_datos\\scripts\\ampliada_v12\\a9_base_ampliada.py` (regla de festivos: {festivos}; El Heraldo por el archivo de Internet: {'sí' if f_heraldo else 'no'}). Bitácora: `02_datos\\bitacoras\\ampliada_v12_2026-12-03.md`.

**No publicar ni empaquetar** (identificadores y atributos de la lista de Indepaz). Sin nombres, URL ni texto de notas.

Es la base con lectura dirigida (`02_datos\\base_v12_dirigida\\`, que queda intacta, igual que `02_datos\\base_v10_cerrada\\`) más esta ampliación, con el mismo instrumento (reglas, modelo de lenguaje local `qwen3:8b` con la instrucción `b_v3` y adjudicador), la misma `verdad.py`, el mismo corte y la misma regla de pago: pares colaterales de las notas que bajó la lectura dirigida, un mapa diario recuperado, la lectura de todas las candidatas pendientes del núcleo hasta el tope de red y la regla de festivos. Los archivos conservan sus nombres.

## Marca de procedencia

- `celdas_v10.csv`: `lectura_dirigida` (`bloque_B`, `bloque_D`, `titular_laopinion`, `colateral`, `mapa_recuperado`, `nucleo_completo`, `regla_volumen`, `wayback_heraldo` o vacío; la primera procedencia), `lectura_otras` (las demás), `tipo_hueco`, `cobertura_segundo`, `n_leidos_ampliada`, `n_adjudicados_ampliada`, y el código de la celda en la dirigida y en la cerrada.
- `pares_v10.csv`: `lectura_dirigida`, `lectura_ampliada`, `adj_dirigida` y `adj_ampliada`.
- `victimas_v10.csv`: `victima_lectura_dirigida`, `sin_nota_nac_dirigida` y `sin_nota_nac_cerrada`.
- `comparacion_cerrada.csv`, `comparacion_dirigida.csv` y `comparacion_resumen.json`.

## Núcleo (once medios, 2024 y 2025)

| | Cerrada | Dirigida | Ampliada |
|---|---|---|---|
{fila('Víctimas sin nota', 'sin_nota')}
{fila('Sin nota, once medios observados', 'sin_nota_once_observados')}
{fila('De esas, sin ningún cero por corte', 'de_esas_sin_ningun_cero_por_corte')}
{fila('Celdas que deciden la cota', 'celdas_que_deciden_la_cota (NA de victimas sin nota)')}
{fila('Celdas con nota', 'celdas_con_nota')}
{fila('Ceros por corte', 'cero_por_corte')}
{fila('Víctimas con una sola celda con nota', 'victimas_con_una_sola_celda_con_nota')}

Celdas que cambian frente a la dirigida: {len(Dd)}; sin marca, {res['control_celdas_que_cambian_sin_marca_frente_a_la_dirigida']}. Pares leídos antes que cambian de código final: {res['control_pares_leidos_en_el_cierre_que_cambian_de_codigo_final']} (cierre) y {res['control_pares_leidos_en_la_dirigida_que_cambian_de_codigo_final']} (dirigida).
"""
(salida / "LEEME.md").write_text(txt, encoding="utf-8")
archivos = []
for f in sorted(salida.iterdir()):
    if not f.is_file() or f.name == "MANIFIESTO.json":
        continue
    b = f.read_bytes()
    d = {"archivo": f.name, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}
    if f.suffix == ".csv":
        d["filas"] = max(b.count(b"\n") - 1, 0)
    archivos.append(d)
m = {"base": "v12 ampliada, 2022 a 2026" + (" (PRUEBA antes de adjudicar)" if prueba else ""), "regla_de_festivos": festivos,
     "heraldo_wayback": bool(f_heraldo), "proyecto": "¿Qué muertes son noticia? (Redes, 2026-II)", "fecha": dt.datetime.now().isoformat(timespec="seconds"),
     "parte_de": {"base": "02_datos/base_v12_dirigida", "sha256_de_su_manifiesto": av.sha256(av.BASE_DIRIGIDA / "MANIFIESTO.json")},
     "construida_con": ["02_datos/scripts/ampliada_v12/ (a1 a a9; envoltorios de c07, c07d, c12, c04, c06, c07b, f2, f4 y f5 sin editarlos)",
                        "02_datos/scripts/cierre_v10/base_comun.py y f5_base.py", "02_datos/scripts/instrumento_v10/verdad.py"],
     "codificacion": "automática: reglas (A), qwen3:8b local por Ollama con instrucción b_v3 huella 297fab8f1f y modelo 500a1f067a9f (B), "
                     "un modelo de lenguaje como adjudicador (identificador en METODO.md); ninguna lectura humana",
     "distribucion": "NO publicar ni empaquetar: identificadores y atributos derivados de la lista de Indepaz, que no se redistribuye",
     "archivos": archivos}
(salida / "MANIFIESTO.json").write_text(json.dumps(m, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps({k: v for k, v in res.items() if k != "nucleo"}, indent=1, ensure_ascii=False, default=str))
print(json.dumps(res["nucleo"], indent=1, ensure_ascii=False))
