# g07: acuerdo entre el lector A (reglas, g05) y el lector B (modelo local, g06), kappa con intervalo por remuestreo de
# hechos, lote ciego de desacuerdos para adjudicar y union del codigo final.
# Uso:
#   python -I -X utf8 g07_acuerdo_y_adjudicacion.py preparar   -> tablas\g07_acuerdo.json, LOCAL\adjudicacion\lote_LOCAL.md
#                                                                 (P y Q al azar) y LOCAL\adjudicacion\clave_LOCAL.csv
#   python -I -X utf8 g07_acuerdo_y_adjudicacion.py unir       -> une LOCAL\adjudicacion\respuestas_parte*_LOCAL.csv
#                                                                 (adjudicador: un segundo modelo de lenguaje, en
#                                                                 dos lotes) en respuestas_LOCAL.csv
#                                                                 (id_unidad, eleccion P|Q|otro, codigo, motivo) y escribe
#                                                                 LOCAL\atribucion_final_LOCAL.csv y tablas\g07_*.csv
# El adjudicador ve el texto enmascarado (personas xpersona, lugares xlugar) alrededor de las menciones, el grupo y los dos
# codigos rotulados P y Q; no sabe cual es de que lector. La clave vive en otro archivo.
import os, sys, re, json, unicodedata
import numpy as np
import pandas as pd
from sklearn.metrics import cohen_kappa_score

MN = r"<raiz_de_trabajo>"
AQUI = os.path.dirname(os.path.abspath(__file__))
TAB = os.path.join(AQUI, "tablas")
ADJ = os.path.join(AQUI, "LOCAL", "adjudicacion")
os.makedirs(ADJ, exist_ok=True)
SEMILLA = 20261211
MIN = 5
sys.path.insert(0, AQUI)
from g05_unidades_atribucion import GRUPOS  # noqa: E402  (solo el diccionario; g05 no se vuelve a escribir)

CODS = ["atribuye", "contexto", "descarta"]


def casilla(k):
    return "<5" if 0 < k < MIN else int(k)


def cargar():
    UN = pd.read_csv(os.path.join(AQUI, "LOCAL", "unidades_atribucion_LOCAL.csv"))
    b = []
    for u in UN.id_unidad:
        f = os.path.join(AQUI, "LOCAL", "b_crudo", f"{u}.json")
        if os.path.exists(f):
            js = json.load(open(f, encoding="utf-8"))
            b.append(dict(id_unidad=u, codigo_B=js.get("relacion"), quien_B=js.get("quien_atribuye"), error_B=js.get("error", "")))
        else:
            b.append(dict(id_unidad=u, codigo_B=None, quien_B=None, error_B="sin salida"))
    UN = UN.merge(pd.DataFrame(b), on="id_unidad")
    UN["hecho1"] = UN.hechos_pos.astype(str).str.split(";").str[0]
    return UN


def kappa_ic(a, b, grupos, binario=False, B=2000):
    if binario:
        a = (np.asarray(a) == "atribuye").astype(int); b = (np.asarray(b) == "atribuye").astype(int)
    a = np.asarray(a); b = np.asarray(b)
    k = cohen_kappa_score(a, b)
    g = pd.factorize(grupos)[0]; idx = [np.flatnonzero(g == j) for j in range(g.max() + 1)]
    rng = np.random.default_rng(SEMILLA)
    ks = []
    for _ in range(B):
        ii = np.concatenate([idx[j] for j in rng.integers(0, len(idx), len(idx))])
        if len(set(a[ii]) | set(b[ii])) > 1:
            ks.append(cohen_kappa_score(a[ii], b[ii]))
    return round(float(k), 3), [round(float(np.quantile(ks, .025)), 3), round(float(np.quantile(ks, .975)), 3)]


def nchar(s):
    """normalizacion caracter a caracter (misma longitud): minusculas sin tildes."""
    out = []
    for ch in s:
        d = unicodedata.normalize("NFKD", ch)
        base = "".join(c for c in d if not unicodedata.combining(c)) or ch
        out.append(base[0].lower() if base else ch)
    return "".join(out)


def ventanas(texto, grupo, ancho=260, maximo=3):
    rx = dict(GRUPOS)[grupo]
    t = texto.replace("\n", " ¶ ")
    tn = nchar(t)
    ms = list(re.finditer(rx, tn))
    tramos = []
    for m in ms:
        a, b = max(0, m.start() - ancho), min(len(t), m.end() + ancho)
        if tramos and a <= tramos[-1][1]:
            tramos[-1] = (tramos[-1][0], b)
        else:
            tramos.append((a, b))
    return ["…" + t[a:b] + "…" for a, b in tramos[:maximo]], len(ms)


def preparar():
    UN = cargar()
    ok = UN[UN.codigo_B.isin(CODS)].copy()
    print("unidades:", len(UN), "| con codigo B valido:", len(ok), "| errores B:", int((~UN.codigo_B.isin(CODS)).sum()))
    tab = pd.crosstab(ok.codigo_A, ok.codigo_B)
    print(tab)
    k3 = kappa_ic(ok.codigo_A, ok.codigo_B, ok.hecho1)
    k2 = kappa_ic(ok.codigo_A, ok.codigo_B, ok.hecho1, binario=True)
    acuerdo = float((ok.codigo_A == ok.codigo_B).mean())
    print("kappa tres codigos", k3, "| kappa atribuye frente al resto", k2, "| acuerdo", round(acuerdo, 3))
    json.dump(dict(unidades=len(UN), con_codigo_B=len(ok), acuerdo_bruto=round(acuerdo, 3), kappa_tres_codigos=k3[0],
                   kappa_tres_codigos_ic95=k3[1], kappa_atribuye=k2[0], kappa_atribuye_ic95=k2[1],
                   tabla_A_por_B={a: {b: int(tab.loc[a, b]) if (a in tab.index and b in tab.columns) else 0 for b in CODS} for a in CODS},
                   B_por_codigo=ok.codigo_B.value_counts().to_dict(), A_por_codigo=ok.codigo_A.value_counts().to_dict()),
              open(os.path.join(TAB, "g07_acuerdo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # lote ciego
    sys.path.insert(0, os.path.join(MN, "exposicion_2026-12", "texto_nuevo"))
    from comun_texto import cargar_notas
    N = cargar_notas().set_index("id_nota")
    des = UN[(UN.codigo_A != UN.codigo_B)].copy()
    rng = np.random.default_rng(SEMILLA + 5)
    lin, clave = ["# Lote de adjudicación (F15). Texto enmascarado; P y Q al azar.", ""], []
    for r in des.itertuples():
        nota = N.loc[r.id_nota]
        ven, nm = ventanas(nota.texto_m, r.grupo_armado)
        cb = r.codigo_B if r.codigo_B in CODS else "sin código"
        if rng.random() < .5:
            P, Q, quien = r.codigo_A, cb, "A=P"
        else:
            P, Q, quien = cb, r.codigo_A, "A=Q"
        clave.append(dict(id_unidad=r.id_unidad, asignacion=quien))
        lin += [f"## {r.id_unidad} | grupo: {r.grupo_armado} | menciones: {nm} | P = {P} | Q = {Q}",
                f"Titular: {nota.texto_m.split(chr(10))[0][:200]}"] + [f"- {v}" for v in ven] + [""]
    open(os.path.join(ADJ, "lote_LOCAL.md"), "w", encoding="utf-8").write("\n".join(lin))
    pd.DataFrame(clave).to_csv(os.path.join(ADJ, "clave_LOCAL.csv"), index=False)
    print("desacuerdos al lote:", len(des))


def unir():
    UN = cargar()
    import glob
    R = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(os.path.join(ADJ, "respuestas_parte*_LOCAL.csv")))])
    R["codigo"] = R.codigo.str.strip(); R["eleccion"] = R.eleccion.str.strip()
    R.to_csv(os.path.join(ADJ, "respuestas_LOCAL.csv"), index=False)
    K = pd.read_csv(os.path.join(ADJ, "clave_LOCAL.csv"))
    R = R.merge(K, on="id_unidad")
    UN = UN.merge(R[["id_unidad", "codigo", "eleccion", "asignacion"]], on="id_unidad", how="left")
    UN["codigo_final"] = np.where(UN.codigo_A == UN.codigo_B, UN.codigo_A, UN.codigo)
    assert UN.codigo_final.isin(CODS).all(), UN[~UN.codigo_final.isin(CODS)][["id_unidad", "codigo_A", "codigo_B"]]
    # a quien dio la razon el adjudicador
    d = UN[UN.codigo_A != UN.codigo_B]
    gana_A = int((d.codigo_final == d.codigo_A).sum()); gana_B = int((d.codigo_final == d.codigo_B).sum())
    UN.to_csv(os.path.join(AQUI, "LOCAL", "atribucion_final_LOCAL.csv"), index=False)
    ka = kappa_ic(UN.codigo_A, UN.codigo_final, UN.hecho1); kb = kappa_ic(UN.codigo_B.fillna("sin"), UN.codigo_final, UN.hecho1)
    print("desacuerdos:", len(d), "| final = A:", gana_A, "| final = B:", gana_B, "| ninguno:", len(d) - gana_A - gana_B)
    print("kappa A frente al final", ka, "| B frente al final", kb)
    # tabla por grupo
    t = UN.groupby("grupo_armado").agg(unidades=("id_unidad", "size"), notas=("id_nota", "nunique"),
                                       atribuye=("codigo_final", lambda x: (x == "atribuye").sum()),
                                       contexto=("codigo_final", lambda x: (x == "contexto").sum()),
                                       descarta=("codigo_final", lambda x: (x == "descarta").sum())).sort_values("unidades", ascending=False)
    t["pct_atribuye"] = (100 * t.atribuye / t.unidades).round(1)
    print(t.to_string())
    pub = t.copy()
    for c in ["unidades", "notas", "atribuye", "contexto", "descarta"]:
        pub[c] = pub[c].map(casilla)
    pub.loc[(t.unidades < MIN) | ((t.atribuye > 0) & (t.atribuye < MIN)) | ((t.contexto > 0) & (t.contexto < MIN)), "pct_atribuye"] = np.nan
    pub.to_csv(os.path.join(TAB, "g07_codigo_final_por_grupo.csv"))
    # por medio
    sys.path.insert(0, os.path.join(MN, "exposicion_2026-12", "texto_nuevo"))
    from comun_texto import NOMBRE_MEDIO
    m = UN.groupby("medio").agg(unidades=("id_unidad", "size"), atribuye=("codigo_final", lambda x: (x == "atribuye").sum()))
    m["pct_atribuye"] = (100 * m.atribuye / m.unidades).round(1)
    m.index = m.index.map(NOMBRE_MEDIO)
    pm = m.copy(); pm["unidades"] = pm.unidades.map(casilla); pm["atribuye"] = pm.atribuye.map(casilla)
    pm.loc[(m.unidades < MIN) | ((m.atribuye > 0) & (m.atribuye < MIN)) | (m.unidades - m.atribuye < MIN), "pct_atribuye"] = np.nan
    pm.to_csv(os.path.join(TAB, "g07_codigo_final_por_medio.csv"))
    print(m.to_string())
    # quien atribuye (segun B, en las unidades cuyo final es atribuye y B dijo atribuye)
    q = UN[(UN.codigo_final == "atribuye") & (UN.codigo_B == "atribuye")].quien_B.value_counts()
    # victimas con atribucion
    vs = UN[UN.codigo_final == "atribuye"].victimas_pos.str.split(";").explode().nunique()
    vm = UN.victimas_pos.str.split(";").explode().nunique()
    json.dump(dict(desacuerdos=len(d), final_igual_A=gana_A, final_igual_B=gana_B, final_otro=len(d) - gana_A - gana_B,
                   kappa_A_final=ka, kappa_B_final=kb, final_por_codigo=UN.codigo_final.value_counts().to_dict(),
                   quien_atribuye_segun_B=q.to_dict(), victimas_con_mencion=int(vm), victimas_con_atribucion=int(vs),
                   notas_con_atribucion=int(UN[UN.codigo_final == "atribuye"].id_nota.nunique())),
              open(os.path.join(TAB, "g07_final.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    {"preparar": preparar, "unir": unir}[sys.argv[1]]()
