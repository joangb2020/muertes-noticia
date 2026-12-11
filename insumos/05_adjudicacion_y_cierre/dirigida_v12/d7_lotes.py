# d7_lotes.py: lotes de adjudicación de la lectura dirigida de la v12. Copia parametrizada de cierre_v10\f2_lotes.py (que no se edita):
# mismo protocolo (c06_adjudicar.py preparar: rótulos P y Q al azar con semilla fija, clave aparte; instrucción
# prompts\adjudicador_v1.md; respuestas par,codigo_final,eleccion,parrafo,motivo), misma clasificación (base_comun.clase_desacuerdos)
# y mismo formato de sublote. Lo que cambia:
#   - carpeta de esta tanda: adjudicacion_LOCAL\dirigida\ (sublotes, manifiesto sublotes.csv y respuestas); la del cierre no se toca;
#   - tandas nuevas con nombre t<anio>[_regional]_dirigida_<etiqueta> (c07b las lee después de las del cierre);
#   - siempre vuelve a clasificar los pares c3 que el cierre dejó sin adjudicar (como --reabrir): los que ahora son c1 o c2 entran
#     en un sublote de esta tanda con su par y sus rótulos de origen; los que siguen c3 se quedan donde estaban;
#   - La Opinión: las notas cambiaron de texto (ahora tienen titular). Sus pares se preparan siempre de nuevo (la sección vieja
#     mostraba un texto vacío) y los que tenían una adjudicación del cierre hecha sobre el texto vacío se vuelven a adjudicar aunque
#     su clase sea c3 (clase "cr"), para que el veredicto viejo no cuente: la tanda nueva lo reemplaza en c07b.
# Clases: c1 un 1 en juego en una celda que hoy no es 1; c1m un 1 en juego en la muestra de prioridades 4 y 5; c2 puede resolver
# una celda NA; c3 no cambia ninguna celda; cr readjudicación de La Opinión que no cambia la celda.
# Uso: python -I d7_lotes.py <etiqueta> <grupo> [<grupo> ...]      (grupo: 2024, 2025r, ...; r = regional)
import sys, pathlib, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import dv_comun as dv
sys.path.insert(0, str(dv.CIERRE)); sys.path.insert(0, str(dv.CV))
import numpy as np, pandas as pd
import base_comun as bc
import c06_adjudicar as c06

DIRL = bc.COD / "adjudicacion_LOCAL"; CLAVE = bc.COD / "adjudicacion_clave"; CIERRE = DIRL / "cierre"; DIRI = DIRL / "dirigida"
DIRI.mkdir(exist_ok=True)
POR_LOTE = 30


def claves():
    K = []
    for f in CLAVE.glob("*.csv"):
        if f.stem.endswith("_adjudicado") or f.stem.startswith("cierre") or f.stem.startswith("dirigida"):
            continue
        k = pd.read_csv(f, dtype=str); k["tanda"] = f.stem; K.append(k)
    return pd.concat(K, ignore_index=True)


def adjudicados():
    J = [pd.read_csv(f, dtype=str) for f in CLAVE.glob("*_adjudicado.csv")]
    J = pd.concat(J) if J else pd.DataFrame(columns=["id_nota", "id_victima", "codigo_adjudicado"])
    J = J[J.codigo_adjudicado.isin(["1", "M", "0", "X"])]
    return set(zip(J.id_nota, J.id_victima))


def adjudicados_dirigida():
    J = [pd.read_csv(f, dtype=str) for f in CLAVE.glob("*_dirigida_*_adjudicado.csv")]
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
    fm = DIRI / "sublotes.csv"
    M0 = pd.read_csv(fm, dtype=str) if fm.exists() else pd.DataFrame(columns=["id_nota", "id_victima"])
    # pares c3 que el cierre dejó sin adjudicar: se vuelven a clasificar
    MC = pd.read_csv(CIERRE / "sublotes.csv", dtype=str)
    resp = {f.stem.replace("respuestas_", "") for f in CIERRE.glob("respuestas_*.csv")}
    c3c = MC[(MC.clase == "c3") & ~MC.sublote.isin(resp)]
    viejos_c3 = set(zip(c3c.id_nota, c3c.id_victima))
    # La Opinión: pares cuyo texto cambió; sus adjudicaciones anteriores a esta tanda no valen
    flo = dv.DIRIGIDA / "pares_laopinion.csv"
    LO = pd.read_csv(flo, dtype=str) if flo.exists() else pd.DataFrame(columns=["id_nota", "id_victima"])
    lo = set(zip(LO.id_nota, LO.id_victima))
    rancias = (adjudicados() - adjudicados_dirigida()) & lo
    ya = set(zip(M0.id_nota, M0.id_victima)) | (adjudicados() - rancias)
    K = claves()
    D = []
    for anio, reg in grupos:
        P = bc.cargar_pares(anio, reg); C = bc.cargar_celdas(anio, reg)
        r = pd.Series([(a, b) in rancias for a, b in zip(P.id_nota, P.id_victima)], index=P.index)
        r &= (P.codigo_A != "") & (P.codigo_B != "") & (P.codigo_A != P.codigo_B) & (P.leida == "1")
        P.loc[r, "fuente_codigo"] = "pendiente_adjudicacion"; P.loc[r, "codigo_final"] = ""   # en memoria: como si no estuvieran adjudicados
        d = bc.clase_desacuerdos(P, C, anio, reg)
        if d.empty:
            print(anio, "regional" if reg else "nacional", "ningún desacuerdo sin adjudicar"); continue
        d = d[np.array([(a, b) not in ya for a, b in zip(d.id_nota, d.id_victima)], dtype=bool)]
        es_lo = np.array([(a, b) in lo for a, b in zip(d.id_nota, d.id_victima)])
        es_rancia = np.array([(a, b) in rancias for a, b in zip(d.id_nota, d.id_victima)])
        d.loc[es_rancia & (d.clase == "c3").to_numpy(), "clase"] = "cr"
        sigue_c3 = np.array([(a, b) in viejos_c3 for a, b in zip(d.id_nota, d.id_victima)]) & (d.clase == "c3").to_numpy()
        d = d[~sigue_c3]
        es_lo = np.array([(a, b) in lo for a, b in zip(d.id_nota, d.id_victima)])
        # clave vigente: la misma pareja de códigos A y B que hoy y el mismo texto (si cambió, la clave vieja no sirve)
        k = K.rename(columns={"codigo_A": "kA", "codigo_B": "kB"})[["id_nota", "id_victima", "par", "tanda", "kA", "kB"]]
        d = d.merge(k, on=["id_nota", "id_victima"], how="left")
        d = d.sort_values("tanda", na_position="last").drop_duplicates(["id_nota", "id_victima"])
        es_lo = np.array([(a, b) in lo for a, b in zip(d.id_nota, d.id_victima)])
        vieja = d.par.notna() & ((d.kA != d.codigo_A) | (d.kB != d.codigo_B) | es_lo)
        if vieja.any():
            print(anio, reg, "claves con códigos o texto distintos de los actuales (se preparan de nuevo):", int(vieja.sum()))
            d.loc[vieja, ["par", "tanda"]] = None
        nueva = d[d.par.isna()]
        if len(nueva):
            tanda = f"t{anio}{bc.suf(reg)}_dirigida_{etiqueta}"
            if (CLAVE / f"{tanda}.csv").exists():
                sys.exit(f"la tanda {tanda} ya existe: cambiar la etiqueta")
            f = DIRI / f"_ab_{tanda}.csv"
            nueva[["id_nota", "id_victima", "codigo_A", "codigo_B"]].to_csv(f, index=False)
            c06.preparar(f, tanda, POR_LOTE)
            kn = pd.read_csv(CLAVE / f"{tanda}.csv", dtype=str)[["id_nota", "id_victima", "par"]].rename(columns={"par": "par_n"})
            d = d.merge(kn, on=["id_nota", "id_victima"], how="left")
            nuevo = d.par.isna() & d.par_n.notna()
            d.loc[nuevo, "tanda"] = tanda
            d["par"] = d.par.fillna(d.par_n)
            d = d.drop(columns=["par_n"])
        if len(d):
            print(anio, "regional" if reg else "nacional", "desacuerdos para esta tanda:", len(d), d.clase.value_counts().to_dict(),
                  "con clave previa (c3 del cierre reabiertos):", int((~d.tanda.str.contains("_dirigida_")).sum()))
            D.append(d)
        else:
            print(anio, "regional" if reg else "nacional", "ningún desacuerdo nuevo")
    if not D:
        print("ningún sublote nuevo"); sys.exit(0)
    D = pd.concat(D, ignore_index=True)
    sec = {}
    for t in D.tanda.unique():
        sec.update({p: (t, *v) for p, v in secciones(t).items()})
    falta = [p for p in D.par if p not in sec]
    if falta:
        sys.exit(f"pares sin sección en sus lotes: {falta[:5]}")
    filas = []
    for cl in ("c1", "c1m", "c2", "cr", "c3"):
        g = D[D.clase == cl].sort_values(["anio", "capa", "par"])
        for n, k0 in enumerate(range(0, len(g), POR_LOTE), start=1):
            gg = g.iloc[k0:k0 + POR_LOTE]
            nombre = f"{etiqueta}_{cl}_{n:02d}"
            lin = [f"# Sublote {nombre} de la lectura dirigida de la v12: {len(gg)} pares para adjudicar", "",
                   "Instrucción: `02_datos\\scripts\\codificacion_v10\\prompts\\adjudicador_v1.md`. Libro de códigos: `03_documentacion\\libro_de_codigos_v10.md`.",
                   f"Respuestas: `respuestas_{nombre}.csv` en esta carpeta, columnas `par,codigo_final,eleccion,parrafo,motivo` (una fila por par, en el orden de abajo).",
                   "Cada sección es copia exacta de la que escribió `c06_adjudicar.py preparar` en su lote original (rótulos P y Q sin cambios).", ""]
            for r in gg.itertuples():
                t, lote, texto = sec[r.par]
                lin += [texto, "---", ""]
                filas.append({"par": r.par, "tanda": t, "lote_original": lote, "sublote": nombre, "clase": cl, "anio": r.anio, "capa": r.capa,
                              "medio": r.medio, "id_nota": r.id_nota, "id_victima": r.id_victima, "codigo_A": r.codigo_A, "codigo_B": r.codigo_B,
                              "celda_hoy": r.celda_hoy, "preparado": dt.datetime.now().isoformat(timespec="seconds")})
            (DIRI / f"{nombre}.md").write_text("\n".join(lin), encoding="utf-8")
    M = pd.DataFrame(filas)
    pd.concat([M0, M], ignore_index=True).to_csv(fm, index=False)
    print(M.groupby(["clase", "anio", "capa"]).size().to_string())
    print("sublotes:", M.groupby("clase").sublote.nunique().to_dict())
    print(pd.crosstab([M.clase, M.codigo_A], M.codigo_B).to_string())
