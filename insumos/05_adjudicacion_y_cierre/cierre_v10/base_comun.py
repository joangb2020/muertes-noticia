# base_comun.py: funciones del cierre de la v10 (1 de diciembre de 2026). Sin red; solo lee las salidas de c07b_pares.py.
# Verdad por celda: verdad.py del instrumento v10 (estricta: cero solo si se leyeron todas las candidatas, ampliadas hasta la
# prioridad 3) y z_corte del comité de la v10 (04_analisis\red\comite\pruebas_datos\04_corte_e_imputacion.py, regla (a)):
#   z_corte = 1 si la celda es "leida_con_nota"; NA si la ventana no está observada, si es un regional fuera de su alcance (cero
#   estructural) o si es Pulzo (fuera del marco; sus 1 se conservan); 0 si todas las candidatas que no son ampliadas están resueltas
#   (código final 1, 0 o M; X no resuelve); NA si no. Las ampliadas sin leer o con X no impiden el cero del corte.
# Código de celda (columna codigo_celda), una sola tipología para todos los años:
#   1                  alguna candidata leída es nota de la víctima (código final 1 dentro de ventana)
#   0_leido            todas las candidatas (ampliadas hasta la 3 incluidas) leídas y ninguna es 1: cero estricto de verdad.py
#   0_sin_candidatas   ventana observada sin ninguna candidata (verdad.py deja z vacío: "falla de la búsqueda"; el corte lo cuenta 0)
#   0_corte            cero solo con el corte declarado: candidatas del instrumento y extra resueltas, pero quedan ampliadas sin leer
#                      (2024 y 2025) o ampliadas leídas con X o en desacuerdo
#   NA_sin_archivo     ventana no observada en el archivo del medio
#   NA_estructural     regional fuera de su alcance (cero estructural del diseño: no es una decisión del medio)
#   NA_pendiente       candidatas sin resolver aun con el corte (X, desacuerdo sin adjudicar, sin leer o sin B)
#   NA_fuera_marco     Pulzo (nacional, fuera del marco de once medios) sin 1
import importlib.util, pathlib
import numpy as np, pandas as pd

RAIZ = pathlib.Path(r"D:\Maestria2024\Clases\Redes\Proyecto\MuertesNoticia")
INT = RAIZ / "02_datos" / "intermedios"
COD = INT / "codificacion_v10"; INST = INT / "instrumento_v10"; REGD = INT / "medios_regionales"
MED11 = ["espectador", "caracol", "infobae", "blu", "cambio", "heraldo", "vanguardia", "lasilla", "las2orillas", "colombiainforma", "verdadabierta"]
GRUPOS = [(a, False) for a in ("2022", "2023", "2024", "2025", "2026")] + [(a, True) for a in ("2022", "2023", "2024", "2025", "2026")]

_spec = importlib.util.spec_from_file_location("verdad", RAIZ / "02_datos" / "scripts" / "instrumento_v10" / "verdad.py")
vd = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(vd)


def suf(regional):
    return "_regional" if regional else ""


def cargar_pares(anio, regional):
    P = pd.read_csv(COD / f"pares_{anio}{suf(regional)}.csv", dtype=str).fillna("")
    return P.replace(r"^(-?\d+)\.0$", r"\1", regex=True)


def cargar_celdas(anio, regional):
    C = pd.read_csv((REGD if regional else INST) / f"celdas_{anio}.csv", dtype=str)
    C["obs_estricta"] = C.obs_estricta.isin(["1", "True", "true", "1.0"])
    return C


_SIN_TEXTO = None


def notas_sin_texto_visible():
    """id_nota de las notas de pago sin nada visible (sin titular ni entradilla en el texto limpio). Son las 121 de La Opinión:
    su titular no se extrajo y la regla de pago no deja leer el cuerpo, así que A y B codificaron un texto vacío. Un código sobre un
    texto vacío no es una lectura: el par cuenta como candidata sin leer (regla del cierre, 1-dic-2026)."""
    global _SIN_TEXTO
    if _SIN_TEXTO is None:
        import gzip, json
        N = pd.read_csv(INT / "corpus_v10" / "notas.csv", dtype=str, usecols=["id_nota", "fuente_texto"]).fillna("")
        s = set()
        for idn in N[N.fuente_texto == "solo_titular"].id_nota:
            f = INT / "corpus_v10" / "texto_LOCAL" / idn[:2] / f"{idn}.json.gz"
            t = json.load(gzip.open(f, "rt", encoding="utf-8")) if f.exists() else {}
            if not (t.get("titulo") or "").strip() and not (t.get("descripcion") or "").strip():
                s.add(idn)
        _SIN_TEXTO = s
    return _SIN_TEXTO


def verdad_desde_pares(P, C, override=None):
    """Repite el último paso de c07b_pares.py (contrato de verdad.py) a partir de pares_<anio>.csv. override: dict
    (id_nota, id_victima) -> código final que reemplaza al de la tabla (para simular la adjudicación).
    Única diferencia con c07b: los pares de notas sin texto visible (notas_sin_texto_visible) no tienen código final y cuentan como
    candidatas sin leer (fuente_codigo = sin_texto_visible)."""
    P = P.copy()
    vacia = P.id_nota.isin(notas_sin_texto_visible()) & (P.leida == "1")
    P.loc[vacia, ["codigo_final", "leida"]] = ["", "0"]
    P.loc[vacia, "fuente_codigo"] = "sin_texto_visible"
    if override:
        k = list(zip(P.id_nota, P.id_victima))
        nuevo = [override.get(x) for x in k]
        m = np.array([c is not None for c in nuevo])
        P.loc[m, "codigo_final"] = [c for c in nuevo if c is not None]
        P.loc[m, "fuente_codigo"] = "adjudicado"
    K = P[P.codigo_final != ""].copy()
    K["codigo"] = np.where((K.codigo_final == "1") & (K.fuera_ventana.astype(str) == "1"), "F", K.codigo_final)
    K = K.rename(columns={"id_victima": "id_caso", "fuente_codigo": "fuente"})
    cand = P.rename(columns={"id_victima": "id_caso"})[["id_caso", "medio", "url_canonica", "tipo", "prioridad_ampliada"]].copy()
    cand["prioridad_ampliada"] = pd.to_numeric(cand.prioridad_ampliada, errors="coerce")
    pm = 3 if (cand.tipo == "ampliada").any() else None
    Z = vd.verdad_celdas(C, cand, K[["id_caso", "url_canonica", "codigo", "fuente", "nombre_en_cuerpo"]], prioridad_max_ampliada=pm)
    return Z, P


def celdas_completas(P, C, anio, regional, override=None):
    """Una fila por celda con estado de verdad.py, z (estricta), z_corte, codigo_celda y conteos por celda."""
    Z, P = verdad_desde_pares(P, C, override)
    cols = ["id_caso", "medio", "estado_instrumento", "obs_estricta"] + (["alcance"] if regional else [])
    Z = Z.drop(columns=["estado_instrumento"], errors="ignore").merge(C[cols], on=["id_caso", "medio"], how="left")
    Pk = P.rename(columns={"id_victima": "id_caso"}).copy()
    Pk["amp"] = Pk.tipo == "ampliada"
    Pk["pa"] = pd.to_numeric(Pk.prioridad_ampliada, errors="coerce")
    Pk = Pk[~Pk.amp | (Pk.pa <= 3)]
    Pk["resuelto"] = Pk.codigo_final.isin(["1", "0", "M"])
    Pk["noamp_sin_resolver"] = ~Pk.amp & ~Pk.resuelto
    Pk["des"] = Pk.fuente_codigo == "pendiente_adjudicacion"
    g = Pk.groupby(["id_caso", "medio"])
    agg = pd.DataFrame({"n_no_amp": g.amp.apply(lambda s: int((~s).sum())), "n_amp": g.amp.sum().astype(int),
                        "n_amp_leidas": g.apply(lambda x: int((x.amp & (x.leida == "1")).sum()), include_groups=False),
                        "n_noamp_sin_resolver": g.noamp_sin_resolver.sum().astype(int),
                        "n_desacuerdo": g.des.sum().astype(int),
                        "n_sin_leer": g.apply(lambda x: int((x.leida != "1").sum()), include_groups=False),
                        "n_pendiente_B": g.apply(lambda x: int((x.fuente_codigo == "pendiente_B").sum()), include_groups=False)}).reset_index()
    Z = Z.merge(agg, on=["id_caso", "medio"], how="left")
    # Ampliadas hasta la 3 que el instrumento propuso para la celda y que c07 no registró: c07 no lee las ampliadas de una celda que
    # ya tenía un 1 provisional (A o B). Si la adjudicación quita ese 1, la celda no puede ser cero estricto (quedan candidatas sin
    # leer): pasa a cero del corte. Solo capa nacional (la regional no usa la búsqueda ampliada; dictamen de la v11, D12).
    Z["n_amp_no_registradas"] = 0
    if not regional and (INST / f"candidatas_ampliadas_{anio}.csv").exists():
        A = pd.read_csv(INST / f"candidatas_ampliadas_{anio}.csv", dtype=str, usecols=["url_canonica", "medio", "prioridad", "ids"])
        A = A[pd.to_numeric(A.prioridad, errors="coerce") <= 3].assign(id_caso=lambda d: d.ids.str.split(";")).explode("id_caso")
        regs = set(zip(P.id_victima, P.url_canonica))
        A = A[[(i, u) not in regs for i, u in zip(A.id_caso, A.url_canonica)]]
        na = A.groupby(["id_caso", "medio"]).size().rename("n_amp_no_registradas").reset_index()
        Z = Z.drop(columns=["n_amp_no_registradas"]).merge(na, on=["id_caso", "medio"], how="left")
    for c in ("n_no_amp", "n_amp", "n_amp_leidas", "n_noamp_sin_resolver", "n_desacuerdo", "n_sin_leer", "n_pendiente_B", "n_amp_no_registradas"):
        Z[c] = Z[c].fillna(0).astype(int)
    uno = Z.estado_verdad == "leida_con_nota"
    obs = Z.obs_estricta.astype(bool)
    fuera = (Z.alcance == "fuera") & ~uno if regional else pd.Series(False, index=Z.index)
    pul = (Z.medio == "pulzo") & (not regional)
    resueltas = Z.n_noamp_sin_resolver == 0
    completas = Z.n_amp_no_registradas == 0
    Z["z"] = np.where(uno, 1.0, np.where((Z.estado_verdad == "leida_sin_nota") & completas, 0.0, np.nan))
    Z["z_corte"] = np.where(uno, 1.0, np.where(~obs | fuera | pul, np.nan, np.where(resueltas, 0.0, np.nan)))
    Z["codigo_celda"] = np.select(
        [uno, pul, fuera, ~obs, Z.z_corte.isna(), Z.z == 0, (Z.estado_verdad == "sin_candidatas") & completas],
        ["1", "NA_fuera_marco", "NA_estructural", "NA_sin_archivo", "NA_pendiente", "0_leido", "0_sin_candidatas"], "0_corte")
    # de dónde viene el código de la celda
    Z["fuente_codigo"] = np.select(
        [Z.codigo_celda.isin(["1", "0_leido"]), Z.codigo_celda == "0_sin_candidatas", Z.codigo_celda == "0_corte",
         Z.codigo_celda == "NA_sin_archivo", Z.codigo_celda == "NA_estructural", Z.codigo_celda == "NA_fuera_marco"],
        [Z.fuente_z.fillna(""), "instrumento sin candidatas", "corte declarado", "archivo del medio", "alcance del regional", "marco"], "")
    Z["anio"] = str(anio); Z["capa"] = "regional" if regional else "nacional"
    return Z, P


def clase_desacuerdos(P, C, anio, regional):
    """Clasifica los desacuerdos A frente a B sin adjudicar de un grupo por lo que puede cambiar su adjudicación.
       c1  un 1 en juego (A o B dan 1) en una celda que hoy no es 1: puede volverla 1 (cuenta para la celda: no es de la muestra p45)
       c1m un 1 en juego en un par de la muestra de prioridades 4 y 5 de la ampliada (no cuenta para la celda; mide la omisión q)
       c2  sin un 1 en juego, en una celda NA (estricta o con corte) que dejaría de serlo si sus desacuerdos se resolvieran sin 1
       c3  el resto: no cambia ninguna celda (celda que ya es 1, o con otros pendientes que la dejan NA de todos modos)"""
    Z0, _ = celdas_completas(P, C, anio, regional)
    D = P[P.fuente_codigo == "pendiente_adjudicacion"].copy()
    if D.empty:
        return D.assign(clase=[])
    D["pa"] = pd.to_numeric(D.prioridad_ampliada, errors="coerce")
    D["cuenta"] = (D.tipo != "ampliada") | (D.pa <= 3)
    D["uno"] = (D.codigo_A == "1") | (D.codigo_B == "1")
    # simulación: todos los desacuerdos de la celda resueltos sin 1 (el código que no es 1; si ninguno es 1, el de A)
    ov = {(a, b): ("0" if "1" in (ca, cb) else (ca if ca in ("0", "M") else (cb if cb in ("0", "M") else "0")))
          for a, b, ca, cb in zip(D.id_nota, D.id_victima, D.codigo_A, D.codigo_B)}
    Z1, _ = celdas_completas(P, C, anio, regional, override=ov)
    k0 = Z0.set_index(["id_caso", "medio"]); k1 = Z1.set_index(["id_caso", "medio"])
    cel = list(zip(D.id_victima, D.medio))
    es1 = k0.codigo_celda.reindex(cel).to_numpy() == "1"
    cambia = [(pd.isna(k0.z[c]) and not pd.isna(k1.z[c])) or (pd.isna(k0.z_corte[c]) and not pd.isna(k1.z_corte[c])) for c in cel]
    D["celda_hoy"] = k0.codigo_celda.reindex(cel).to_numpy()
    fuera_marco = (D.medio == "pulzo").to_numpy() & (not regional)       # Pulzo: fuera del marco nacional, no cambia el marco
    D["clase"] = np.select([fuera_marco, D.uno & D.cuenta & ~es1, D.uno & ~D.cuenta, ~D.uno & np.array(cambia)], ["c3", "c1", "c1m", "c2"], "c3")
    D["anio"] = str(anio); D["capa"] = "regional" if regional else "nacional"
    return D
