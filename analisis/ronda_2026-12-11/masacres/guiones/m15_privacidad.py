# m15_privacidad.py: comprobación automática de privacidad de todo lo que NO es LOCAL en esta carpeta. Sin red.
# 1. Casillas de 1 a 4 en las columnas de conteo de las tablas públicas (registro abajo) y casillas que se despejan por resta
#    (una fila o columna con exactamente una casilla «<5» cuando su total se conoce).
# 2. Identificadores internos (M<año>_<nnn>, ordenados por fecha) fuera de LOCAL, en tablas, textos, guiones y prompts.
# 3. Identificadores públicos: que no sigan el orden de fecha (Spearman por año entre el número del id y la fecha) y que cada
#    combinación publicada de año, región y tamaño tenga al menos cinco masacres.
# 4. Municipios de las masacres (forma normalizada, de seis letras o más, que no sean también nombre de departamento ni de
#    persona común) en textos y tablas fuera de LOCAL.
# Salidas: tablas/m15_privacidad.txt (solo conteos y nombres de archivo) y datos_LOCAL/m15_privacidad_detalle_LOCAL.csv.
import sys, pathlib, re
import numpy as np, pandas as pd
from scipy.stats import spearmanr
MN = pathlib.Path("<raiz_de_trabajo>")
AQUI = MN / "<carpeta_de_estudios>/masacres"
sys.path.insert(0, str(MN / "02_datos/scripts/instrumento_v10"))
import instrumento as I

lin, det = [], []
def pon(s): lin.append(s); print(s)

# ---- 1. casillas pequeñas
REG = {  # tabla: (columnas de conteo, ¿totales por fila conocidos?, ¿totales por columna conocidos?)
    "m01_por_anio.csv": (["masacres", "con_3", "con_4_o_mas_o_sin_dato"], True, True),
    "m01_por_region.csv": (["2022", "2023", "2024", "2025"], True, True),
    "m08_estados.csv": (["simetrica", "actual"], False, True),
    "m08_sin_nota.csv": (None, False, False),
    "m11_atributos.csv": (["masacres", "sin_nota"], False, False),
    "m11_por_medio.csv": (["sum"], False, False),
    "m11_dos_listas.csv": (None, False, False),
    "m16_escenarios.csv": (None, False, False),
    "m12_fuera_de_lista.csv": (None, False, False),
    "m05b_titulares.csv": (["pares"], False, True),
    "m10_cercania_unidad.csv": (None, False, False),
    "m10_cercania_descriptivo.csv": (["regionales_celdas_su_region", "regionales_celdas_fuera"], False, False),
}
TOL = {"anio", "redes", "R_boot", "convergencia", "rhat", "periodo", "medios", "departamentos_sin_variacion_quitados"}   # el último cuenta departamentos, no hechos ni personas
for f in sorted((AQUI / "tablas").glob("*.csv")) + sorted((AQUI / "parte3/tablas").glob("*.csv")) + sorted((AQUI / "parte3/anio2026/tablas").glob("*.csv")):
    T = pd.read_csv(f, dtype=str, keep_default_na=False)
    cols, ft, ct = REG.get(f.name, (None, False, False))
    if cols is None:      # sin registro: toda columna con enteros se trata como conteo, salvo las tolerantes
        cols = [c for c in T.columns if c not in TOL and T[c].str.fullmatch(r"-?\d+").fillna(False).mean() > 0.5]
    malas = 0
    for c in cols:
        if c not in T.columns: continue
        v = pd.to_numeric(T[c], errors="coerce")
        m = v.between(1, 4) & v.eq(v.round())
        if f.name in ("base_masacres.csv", "base_celdas_masacres.csv", "m09b_resolucion.csv", "m07_flujo.csv", "m07_kappa.csv", "m07_kappa_extra.csv",
                      "m14_cifras.csv", "m10_cercania_modelos.csv", "m10_cercania_perfil.csv") or c.startswith(("p", "ic", "odds", "kappa", "or")):
            m = m & False
        malas += int(m.sum())
        for i in np.flatnonzero(m): det.append({"archivo": f.name, "columna": c, "fila": int(i), "valor": T[c].iloc[i], "problema": "casilla de 1 a 4"})
    resta = 0
    if ft or ct:
        M = T[[c for c in cols if c in T.columns]].eq("<5").values
        if ft: resta += int((M.sum(axis=1) == 1).sum())
        if ct: resta += int((M.sum(axis=0) == 1).sum())
    pon(f"{f.name}: casillas de 1 a 4 en columnas de conteo = {malas}; filas o columnas con una sola «<5» y total conocido = {resta}")

# ---- 2 y 4. ids internos y municipios en textos fuera de LOCAL
P = pd.read_csv(AQUI / "datos_LOCAL/masacres_LOCAL.csv")
deps = {I.canon_dep(d) for d in P.dep.dropna()} | {I.norm_v10(d) for d in P.dep.dropna()}
muns = sorted({m for m in P.mun_n if isinstance(m, str) and len(m) >= 6 and m not in deps})
RX_ID = re.compile(r"\bM20(2[2-5])_\d{3}\b")
archivos = [p for p in AQUI.rglob("*") if p.is_file() and "LOCAL" not in str(p.relative_to(AQUI)) and p.suffix in (".csv", ".tex", ".md", ".py", ".R", ".sh", ".txt", ".json")
            and "compilacion" not in str(p.relative_to(AQUI))]
for p in archivos:
    if p.name == "m15_privacidad.txt": continue
    tx = p.read_text(encoding="utf-8", errors="ignore")
    n_id = len(RX_ID.findall(tx))
    nt = " " + I.norm_v10(tx) + " "
    hall = [m for m in muns if f" {m} " in nt]
    if n_id or hall:
        det.append({"archivo": str(p.relative_to(AQUI)), "columna": "", "fila": -1, "valor": "; ".join(hall), "problema": f"ids internos {n_id}; municipios {len(hall)}"})
    if n_id or hall:
        pon(f"{p.relative_to(AQUI)}: ids internos {n_id}; nombres de municipios de masacres {len(hall)}")
pon(f"archivos de texto revisados fuera de LOCAL: {len(archivos)}")

# ---- 3. ids públicos
C = pd.read_csv(AQUI / "datos_LOCAL/correspondencia_ids_LOCAL.csv").merge(P[["id_masacre", "anio", "fecha"]], on="id_masacre")
C["n"] = C.id_publico.str[2:].astype(int); C["f"] = pd.to_datetime(C.fecha)
for a, g in C.groupby("anio"):
    pon(f"ids públicos {a}: Spearman entre número del id y fecha = {spearmanr(g.n, g.f.rank()).statistic:.3f} (orden de fecha = 1)")
B = pd.read_csv(AQUI / "tablas/base_masacres.csv")
k = B.groupby(["anio", "region", "tamano"]).size()
pon(f"base_masacres.csv: combinaciones año, región y tamaño = {len(k)}; con menos de cinco masacres = {int((k < 5).sum())}")
pon(f"base_masacres.csv: columnas = {', '.join(B.columns)}")
pon(f"base_celdas_masacres.csv: columnas = {', '.join(pd.read_csv(AQUI / 'tablas/base_celdas_masacres.csv', nrows=1).columns)}")
pd.DataFrame(det).to_csv(AQUI / "datos_LOCAL/m15_privacidad_detalle_LOCAL.csv", index=False)
pon(f"problemas en total: {len(det)} (detalle en datos_LOCAL/m15_privacidad_detalle_LOCAL.csv)")
(AQUI / "tablas/m15_privacidad.txt").write_text("\n".join(lin) + "\n", encoding="utf-8")
