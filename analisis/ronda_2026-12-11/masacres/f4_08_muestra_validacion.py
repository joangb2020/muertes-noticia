# f4_08_muestra_validacion.py: muestras a ciegas para un segundo lector (un modelo de lenguaje que hace de
# segundo lector: es lectura automática, no humana). Sin red.
# Muestra estratificada por el código del lector de reglas entre los pares leídos con cuerpo (no solo titular), sin los
# «fuera de ventana» (los decide el código): 12 con 1, 8 con 0, 6 con M y 6 con X; orden barajado.
#   muestra 1: semilla 20261211, sobre la lectura con el lector v1 (la v2 se ajustó mirando esta muestra);
#   muestra 2: semilla 20261212, sobre la lectura con el lector v2, sin los pares de la muestra 1 (medición limpia de la v2).
# Uso: python -I f4_08_muestra_validacion.py imprimir <muestra>  -> imprime los pares SIN el código y guarda la clave aparte
#      python -I f4_08_muestra_validacion.py comparar <muestra>  -> compara validacion<r>_segundo_lector_LOCAL.csv con la clave
#      (en la muestra 1 compara también con el código actual de lectura_LOCAL.csv, es decir, con la v2)
import sys, pathlib
import numpy as np, pandas as pd
MN = pathlib.Path("<raiz_de_trabajo>")
AQUI = MN / "<carpeta_de_estudios>/masacres"
sys.path.insert(0, str(AQUI))
import f4_03_lectura as R
from limpieza import etiquetar

modo = sys.argv[1] if len(sys.argv) > 1 else "imprimir"
muestra = sys.argv[2] if len(sys.argv) > 2 else "1"
suf = "" if muestra == "1" else muestra
CLAVE, SEGUNDO = AQUI / f"validacion{suf}_clave_LOCAL.csv", AQUI / f"validacion{suf}_segundo_lector_LOCAL.csv"
if modo == "imprimir":
    Lc = pd.read_csv(AQUI / "lectura_LOCAL.csv", keep_default_na=False)
    Lc = Lc[Lc.fuente_texto.isin(["extraccion_base", "cache_web"]) & (Lc.motivo != "fuera_de_ventana")]
    if muestra != "1":
        K1 = pd.read_csv(AQUI / "validacion_clave_LOCAL.csv", dtype=str)
        ya = set(zip(K1.id_masacre, K1.id_nota))
        Lc = Lc[[(a, b) not in ya for a, b in zip(Lc.id_masacre, Lc.id_nota)]]
    semilla = 20261210 + int(muestra)
    rng = np.random.default_rng(semilla)
    partes = []
    for cod, n in (("1", 12), ("0", 8), ("M", 6), ("X", 6)):
        g = Lc[Lc.codigo == cod]
        partes.append(g.iloc[sorted(rng.choice(len(g), size=min(n, len(g)), replace=False))])
    S = pd.concat(partes).sample(frac=1, random_state=semilla).reset_index(drop=True)
    S["par"] = [f"V{suf}{i + 1:02d}" for i in range(len(S))]
    S[["par", "id_masacre", "id_nota", "medio", "codigo", "motivo"]].to_csv(CLAVE, index=False)
    P = pd.read_csv(AQUI / "masacres_piloto_LOCAL.csv").set_index("id_masacre")
    E = pd.read_csv(AQUI / "candidatas_LOCAL.csv", keep_default_na=False).drop_duplicates("id_nota").set_index("id_nota")
    for r in S.itertuples():
        m = P.loc[r.id_masacre]
        t = R.texto(E.loc[r.id_nota, "url"], r.id_nota, r.medio)
        fuente, tit, pars, fp, pago, autor, pie, desc = t
        et = etiquetar(pars, autor, pie, R.PLANT.get(r.medio, frozenset()))
        cuerpo = [x["t"] for x in et if x["papel"] in ("cuerpo", "pie")]
        if pago: cuerpo = [desc] if desc else []
        print(f"\n=== {r.par} | masacre: {m.mun}, {m.dep}, {m.fecha}, {m.n_victimas} víctimas | nota {fp} ({r.medio})")
        print("TIT:", tit)
        print("CUERPO:", " | ".join(cuerpo)[:1400])
else:
    from sklearn.metrics import cohen_kappa_score
    K = pd.read_csv(CLAVE, dtype=str)
    A = pd.read_csv(SEGUNDO, dtype=str)
    J = K.merge(A, on="par")
    versiones = [("codigo", "lector en la muestra")]
    if muestra == "1":
        Lc = pd.read_csv(AQUI / "lectura_LOCAL.csv", dtype=str, keep_default_na=False)
        J = J.merge(Lc[["id_masacre", "id_nota", "codigo"]].rename(columns={"codigo": "codigo_v2"}), on=["id_masacre", "id_nota"], how="left")
        versiones.append(("codigo_v2", "lector v2 (ajustado con esta muestra)"))
    filas = []
    for col, nombre in versiones:
        print(f"\n{nombre}:\n", pd.crosstab(J[col], J.codigo_segundo_lector).to_string())
        a4 = int((J[col] == J.codigo_segundo_lector).sum()); ab = int(((J[col] == "1") == (J.codigo_segundo_lector == "1")).sum())
        kb = cohen_kappa_score(J[col] == "1", J.codigo_segundo_lector == "1"); k4 = cohen_kappa_score(J[col], J.codigo_segundo_lector)
        # sensibilidad y valor predictivo del 1 del lector frente al segundo lector
        tp = int(((J[col] == "1") & (J.codigo_segundo_lector == "1")).sum())
        sens = tp / max(int((J.codigo_segundo_lector == "1").sum()), 1); vpp = tp / max(int((J[col] == "1").sum()), 1)
        print(f"acuerdo 4 códigos {a4} de {len(J)}; binario {ab} de {len(J)}; kappa binario {kb:.2f}; kappa 4 códigos {k4:.2f}; "
              f"1 del lector confirmados {tp} de {int((J[col] == '1').sum())}; unos del segundo lector hallados {tp} de {int((J.codigo_segundo_lector == '1').sum())}")
        filas.append({"muestra": muestra, "version": nombre, "pares": len(J), "acuerdo_4": a4, "acuerdo_binario": ab, "kappa_binario": kb,
                      "kappa_4": k4, "unos_lector": int((J[col] == "1").sum()), "unos_segundo_lector": int((J.codigo_segundo_lector == "1").sum()), "unos_ambos": tp})
        pd.crosstab(J[col], J.codigo_segundo_lector).to_csv(AQUI / f"validacion{suf}_tabla_{col}.csv")
    pd.DataFrame(filas).to_csv(AQUI / f"validacion{suf}_resumen.csv", index=False)
