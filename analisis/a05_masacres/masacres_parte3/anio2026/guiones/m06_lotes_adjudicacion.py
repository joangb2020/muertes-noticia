# m06_lotes_adjudicacion.py: lotes a ciegas para adjudicar los desacuerdos entre el lector A y el lector B (como la base:
# instrucción del adjudicador, texto limpio numerado, ficha de la masacre y los dos códigos rotulados P y Q al azar con
# semilla fija; la clave va en otra carpeta). Sin red.
# Uso: python -I m06_lotes_adjudicacion.py lotes      -> datos_LOCAL/adjudicacion/lote_NN.md (+ clave en datos_LOCAL/adj_clave/)
#      python -I m06_lotes_adjudicacion.py unir       -> lee datos_LOCAL/adjudicacion/respuesta_NN.csv y escribe
#                                                       datos_LOCAL/adjudicacion_LOCAL.csv (código final por par)
import sys, pathlib, json
import numpy as np, pandas as pd
MN = pathlib.Path("<raiz_de_trabajo>")
AQUI = MN / "<carpeta_de_estudios_2>/masacres_parte3/anio2026"
sys.path.insert(0, str(AQUI / "guiones"))
import m_texto as T
DIR = AQUI / "datos_LOCAL/adjudicacion"; CLAVE = AQUI / "datos_LOCAL/adj_clave"
DIR.mkdir(parents=True, exist_ok=True); CLAVE.mkdir(parents=True, exist_ok=True)
POR_LOTE = 15
INSTR = (AQUI / "prompts/adjudicador_masacre_v1.md").read_text(encoding="utf-8")


def lotes():
    D = pd.read_csv(AQUI / "datos_LOCAL/desacuerdos_LOCAL.csv", keep_default_na=False)
    D = D[D.binario == 1]                     # solo los desacuerdos binarios (uno de los lectores da 1)
    P = pd.read_csv(AQUI / "datos_LOCAL/masacres_LOCAL.csv", parse_dates=["fecha"]).set_index("id_masacre")
    E = pd.read_csv(AQUI / "datos_LOCAL/candidatas_LOCAL.csv", keep_default_na=False, dtype={"wb_timestamp": str})
    info = E.drop_duplicates(["url_c", "fuente"]).set_index(["url_c", "fuente"])
    # incremental: los pares ya puestos en un lote no se repiten; los lotes nuevos siguen la numeración
    previa = pd.read_csv(CLAVE / "clave.csv", dtype=str) if (CLAVE / "clave.csv").exists() else pd.DataFrame(columns=["par", "id_masacre", "id_nota"])
    ya = set(zip(previa.id_masacre, previa.id_nota))
    D = D[[(a, b) not in ya for a, b in zip(D.id_masacre, D.id_nota)]]
    n_prev = len(list(DIR.glob("lote_*.md")))
    rng = np.random.default_rng(20261218 + n_prev)
    D = D.sample(frac=1, random_state=20261218 + n_prev).reset_index(drop=True)
    clave = previa.to_dict("records")
    nl = n_prev
    for nl, ini in enumerate(range(0, len(D), POR_LOTE), start=n_prev + 1):
        lin = [INSTR, "", f"# Lote {nl:02d}", ""]
        for j, r in D.iloc[ini:ini + POR_LOTE].iterrows():
            par = f"L{nl:02d}_{j - ini + 1:02d}"
            u = info.loc[(r.url_c, r.fuente)]
            t = T.texto(u.url, r.id_nota, r.medio, r.fuente, u.wb_timestamp)
            c = P.loc[r.id_masacre]
            otras = P[(P.dep_n == c.dep_n) & (P.index != r.id_masacre) & ((P.fecha - c.fecha).dt.days.abs() <= 30)]
            p_es_A = bool(rng.random() < 0.5)
            cp, cq = (r.codigo_A, r.codigo_B) if p_es_A else (r.codigo_B, r.codigo_A)
            cp = "X" if cp == "pendiente" else cp; cq = "X" if cq == "pendiente" else cq
            lin += [f"## Par {par}", "", f"Masacre a codificar: {c.mun} ({c.dep}), {c.fecha.date()}, "
                    f"{int(c.n_victimas) if pd.notna(c.n_victimas) else 'sin dato'} víctimas según la lista."]
            if len(otras):
                lin.append("Otras masacres de la lista en el departamento a 30 días o menos: " +
                           "; ".join(f"{o.mun}, {o.fecha.date()}, {int(o.n_victimas) if pd.notna(o.n_victimas) else 'sin dato'}" for o in otras.itertuples()))
            lin += [f"Fecha de publicación de la nota: {t['fecha_pagina'] or r.fecha_lectura}", f"[0] Titular: {t['titulo']}"]
            if t["descripcion"]: lin.append(f"    Entradilla: {t['descripcion']}")
            for i, p in enumerate(t["parrafos"], start=1):
                lin.append(f"[{i}] {p['t']}")
            if t["de_pago"]: lin.append("(Nota de pago: solo titular y entradilla.)")
            lin += ["", f"Código P: {cp}   Código Q: {cq}", ""]
            clave.append({"par": par, "id_masacre": r.id_masacre, "id_nota": r.id_nota, "P": "A" if p_es_A else "B",
                          "codigo_A": r.codigo_A, "codigo_B": r.codigo_B})
        (DIR / f"lote_{nl:02d}.md").write_text("\n".join(lin), encoding="utf-8")
    pd.DataFrame(clave).to_csv(CLAVE / "clave.csv", index=False)
    print("desacuerdos nuevos:", len(D), "| lotes en total:", nl)


def unir():
    K = pd.read_csv(CLAVE / "clave.csv", dtype=str)
    R = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False) for f in sorted(DIR.glob("respuesta_*.csv"))])
    R["par"] = R.par.str.strip(); R["codigo_final"] = R.codigo_final.str.strip().str.upper().replace({"0": "0"})
    X = K.merge(R, on="par", how="left")
    X["eleccion_lector"] = np.where(X.eleccion == "P", X.P, np.where(X.eleccion == "Q", np.where(X.P == "A", "B", "A"), "otro"))
    X = X.rename(columns={"codigo_final": "codigo_adjudicado"})
    X["eleccion"] = X.eleccion_lector
    X[["id_masacre", "id_nota", "codigo_adjudicado", "eleccion", "parrafo", "motivo"]].to_csv(AQUI / "datos_LOCAL/adjudicacion_LOCAL.csv", index=False)
    print("respuestas:", int(X.codigo_adjudicado.notna().sum()), "de", len(X), "| elección:", X.eleccion.value_counts().to_dict(),
          "| código:", X.codigo_adjudicado.value_counts().to_dict())


if __name__ == "__main__":
    lotes() if sys.argv[1] == "lotes" else unir()
