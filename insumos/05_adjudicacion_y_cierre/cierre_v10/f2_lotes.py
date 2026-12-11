# f2_lotes.py: lotes de adjudicación del cierre de la v10, ordenados por lo que pueden cambiar (1 de diciembre de 2026).
# Protocolo del proyecto sin cambios: c06_adjudicar.py preparar (rótulos P y Q al azar con semilla fija, clave aparte), instrucción
# prompts\adjudicador_v1.md, respuestas par,codigo_final,eleccion,parrafo,motivo, c06_adjudicar.py unir. Lo único nuevo es el orden:
#   1. Clasifica los desacuerdos A frente a B sin adjudicar de cada grupo (base_comun.clase_desacuerdos): c1 un 1 en juego en una
#      celda que hoy no es 1; c1m un 1 en juego en la muestra de prioridades 4 y 5; c2 resuelve una celda NA; c3 no cambia ninguna.
#   2. Los pares que no tienen clave (no estaban en los 27 lotes preparados) van a una tanda nueva con c06 preparar:
#      t<anio>[_regional]_cierre_<etiqueta>. Los que ya tenían clave conservan su par, su rótulo P y Q y su lote original.
#   3. Arma sublotes por clase en adjudicacion_LOCAL\cierre\<etiqueta>_<clase>_<nn>.md copiando cada sección "## Par" tal como la
#      escribió c06 (mismo texto, misma ficha, mismos rótulos). Manifiesto: adjudicacion_LOCAL\cierre\sublotes.csv.
# Uso: python -I f2_lotes.py <etiqueta> <grupo> [<grupo> ...] [--reabrir]   (grupo: 2024, 2025r, ...; r = regional)
import sys, re, pathlib, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "codificacion_v10"))
import numpy as np, pandas as pd
import base_comun as bc
import c06_adjudicar as c06

DIRL = bc.COD / "adjudicacion_LOCAL"; CLAVE = bc.COD / "adjudicacion_clave"; CIERRE = DIRL / "cierre"
CIERRE.mkdir(exist_ok=True)
POR_LOTE = 30


def claves():
    K = []
    for f in CLAVE.glob("*.csv"):
        if f.stem.endswith("_adjudicado") or f.stem.startswith("cierre"):
            continue
        k = pd.read_csv(f, dtype=str); k["tanda"] = f.stem; K.append(k)
    return pd.concat(K, ignore_index=True)


def adjudicados():
    J = [pd.read_csv(f, dtype=str) for f in CLAVE.glob("*_adjudicado.csv")]
    J = pd.concat(J) if J else pd.DataFrame(columns=["id_nota", "id_victima", "codigo_adjudicado"])
    J = J[J.codigo_adjudicado.isin(["1", "M", "0", "X"])]
    return set(zip(J.id_nota, J.id_victima))


def secciones(tanda):
    """par -> (lote original, texto de la sección '## Par' tal como lo escribió c06)."""
    out = {}
    for f in sorted((DIRL / tanda).glob("lote_*.md")):
        t = f.read_text(encoding="utf-8")
        for s in t.split("\n## Par ")[1:]:
            par = s.split("\n", 1)[0].strip()
            s = s.rstrip()
            if s.endswith("---"):
                s = s[:-3].rstrip()
            out[par] = (f.stem, "## Par " + s + "\n")
    return out


if __name__ == "__main__":
    etiqueta = sys.argv[1]
    grupos = [(g.rstrip("r"), g.endswith("r")) for g in sys.argv[2:] if not g.startswith("--")]
    fm = CIERRE / "sublotes.csv"
    M0 = pd.read_csv(fm, dtype=str) if fm.exists() else pd.DataFrame(columns=["id_nota", "id_victima"])
    # --reabrir: los pares c3 sin adjudicar se vuelven a clasificar (B del resto o una adjudicación pudo dejar su celda resoluble);
    # los que ahora son c1 o c2 pasan a un sublote nuevo y salen de su sublote c3 en el manifiesto; los que siguen c3 se quedan.
    viejos_c3 = set()
    if "--reabrir" in sys.argv and len(M0):
        resp = {f.stem.replace("respuestas_", "") for f in CIERRE.glob("respuestas_*.csv")}
        c3 = M0[(M0.clase == "c3") & ~M0.sublote.isin(resp)]
        viejos_c3 = set(zip(c3.id_nota, c3.id_victima))
    ya = (set(zip(M0.id_nota, M0.id_victima)) - viejos_c3) | adjudicados()
    K = claves()
    D = []
    for anio, reg in grupos:
        P = bc.cargar_pares(anio, reg); C = bc.cargar_celdas(anio, reg)
        d = bc.clase_desacuerdos(P, C, anio, reg)
        d = d[[(a, b) not in ya for a, b in zip(d.id_nota, d.id_victima)]]
        sigue_c3 = np.array([(a, b) in viejos_c3 for a, b in zip(d.id_nota, d.id_victima)]) & (d.clase == "c3").to_numpy()
        d = d[~sigue_c3]
        # clave vigente: la misma pareja de códigos A y B que hoy (si cambió, la clave vieja no sirve)
        k = K.rename(columns={"codigo_A": "kA", "codigo_B": "kB"})[["id_nota", "id_victima", "par", "tanda", "kA", "kB"]]
        d = d.merge(k, on=["id_nota", "id_victima"], how="left")
        d = d.sort_values("tanda", na_position="last").drop_duplicates(["id_nota", "id_victima"])
        vieja = d.par.notna() & ((d.kA != d.codigo_A) | (d.kB != d.codigo_B))
        if vieja.any():
            print(anio, reg, "claves con códigos distintos de los actuales (se preparan de nuevo):", int(vieja.sum()))
            d.loc[vieja, ["par", "tanda"]] = None
        nueva = d[d.par.isna()]
        if len(nueva):
            tanda = f"t{anio}{bc.suf(reg)}_cierre_{etiqueta}"
            if (CLAVE / f"{tanda}.csv").exists():
                sys.exit(f"la tanda {tanda} ya existe: cambiar la etiqueta")
            f = CIERRE / f"_ab_{tanda}.csv"
            nueva[["id_nota", "id_victima", "codigo_A", "codigo_B"]].to_csv(f, index=False)
            c06.preparar(f, tanda, POR_LOTE)
            kn = pd.read_csv(CLAVE / f"{tanda}.csv", dtype=str)[["id_nota", "id_victima", "par"]].rename(columns={"par": "par_n"})
            d = d.merge(kn, on=["id_nota", "id_victima"], how="left")
            nuevo = d.par.isna() & d.par_n.notna()
            d.loc[nuevo, "tanda"] = tanda
            d["par"] = d.par.fillna(d.par_n)
            d = d.drop(columns=["par_n"])
        print(anio, "regional" if reg else "nacional", "desacuerdos sin adjudicar:", len(d), d.clase.value_counts().to_dict(),
              "con clave previa:", int((~d.tanda.str.contains("_cierre_")).sum()))
        D.append(d)
    D = pd.concat(D, ignore_index=True)
    sec = {}
    for t in D.tanda.unique():
        sec.update({p: (t, *v) for p, v in secciones(t).items()})
    falta = [p for p in D.par if p not in sec]
    if falta:
        sys.exit(f"pares sin sección en sus lotes: {falta[:5]}")
    filas = []
    for cl in ("c1", "c1m", "c2", "c3"):
        g = D[D.clase == cl].sort_values(["anio", "capa", "par"])
        for n, k0 in enumerate(range(0, len(g), POR_LOTE), start=1):
            gg = g.iloc[k0:k0 + POR_LOTE]
            nombre = f"{etiqueta}_{cl}_{n:02d}"
            lin = [f"# Sublote {nombre} del cierre de la v10: {len(gg)} pares para adjudicar", "",
                   "Instrucción: `02_datos\\scripts\\codificacion_v10\\prompts\\adjudicador_v1.md`. Libro de códigos: `03_documentacion\\libro_de_codigos_v10.md`.",
                   f"Respuestas: `respuestas_{nombre}.csv` en esta carpeta, columnas `par,codigo_final,eleccion,parrafo,motivo` (una fila por par, en el orden de abajo).",
                   "Cada sección es copia exacta de la que escribió `c06_adjudicar.py preparar` en su lote original (rótulos P y Q sin cambios).", ""]
            for r in gg.itertuples():
                t, lote, texto = sec[r.par]
                lin += [texto, "---", ""]
                filas.append({"par": r.par, "tanda": t, "lote_original": lote, "sublote": nombre, "clase": cl, "anio": r.anio, "capa": r.capa,
                              "medio": r.medio, "id_nota": r.id_nota, "id_victima": r.id_victima, "codigo_A": r.codigo_A, "codigo_B": r.codigo_B,
                              "celda_hoy": r.celda_hoy, "preparado": dt.datetime.now().isoformat(timespec="seconds")})
            (CIERRE / f"{nombre}.md").write_text("\n".join(lin), encoding="utf-8")
    M = pd.DataFrame(filas)
    if len(M) and viejos_c3:               # pares reabiertos: salen de su sublote c3 viejo
        nuevos = set(zip(M.id_nota, M.id_victima))
        sale = [(a, b) in nuevos for a, b in zip(M0.id_nota, M0.id_victima)]
        print("pares c3 reabiertos como c1 o c2:", sum(sale))
        M0 = M0[[not s for s in sale]]
    pd.concat([M0, M], ignore_index=True).to_csv(fm, index=False)
    if len(M):
        print(M.groupby(["clase", "anio", "capa"]).size().to_string())
        print("sublotes:", M.groupby("clase").sublote.nunique().to_dict())
    else:
        print("ningún sublote nuevo")
