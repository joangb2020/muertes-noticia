# g13: comprobacion automatica de privacidad sobre todo lo que NO lleva "LOCAL" en la ruta (tablas, JSON, macros).
# Busca, sin imprimir valores:
#  R1. conteos de victimas de 1 a 4 sin enmascarar (columnas o claves con "victima", "sin_nota", "observado", "P_",
#      "ambas", "ninguna", "si_primera", "si_segunda" o "cota").
#  R2. filas con un total y sus partes en las que una sola parte va como "<5" y el resto la deja despejar por resta
#      (pares total-partes declarados abajo y, en general, total igual a la suma de las demas columnas de conteo).
#  R3. particiones del nucleo por categoria (medida, categoria, sin_nota): si el total de victimas sin nota del nucleo (64,
#      publico) menos las categorias publicadas deja de 1 a 4 en una categoria ausente o enmascarada.
#  R4. tablas por departamento o territorio con dos columnas de victimas cuya resta pueda ser el sin nota.
#  R5. macros: diferencias de 1 a 4 entre macros de victimas sin nota (y frente al total 64).
#  R6. JSON: enteros de 1 a 4 bajo claves de victimas.
# Salida: COMPROBACION_PRIVACIDAD.txt en esta carpeta (solo rutas, columnas y reglas; ningun dato).
import os, re, json, itertools
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
SENS = re.compile(r"victima|sin_nota|observado|^P_|ambas|ninguna|si_primera|si_segunda|cota|firmantes", re.I)
# columnas que cuentan departamentos, no victimas, llevan el prefijo "dep_" y no se miran en R1
NOSENS = re.compile(r"pct|ic_|razon|esperado|^p$|^p_|q_|ee_|kappa|spearman|media|acuerdo|z$|escala|estimacion", re.I)
TOTAL_SIN_NOTA_NUCLEO = 64
hallazgos, revisados = [], []


def es_chico(v):
    try:
        x = float(v)
        return x == int(x) and 1 <= x <= 4
    except (TypeError, ValueError):
        return False


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


for raiz, dirs, archivos in os.walk(AQUI):
    if "LOCAL" in raiz.upper() or "fuentes_indepaz" in raiz or "revision_ojo" in raiz or "compilacion" in raiz:
        continue
    for a in archivos:
        ruta = os.path.join(raiz, a)
        rel = os.path.relpath(ruta, AQUI)
        if "LOCAL" in a.upper():
            continue
        if a.endswith(".csv") and not a.startswith("presencia_indepaz") and a not in ("extraccion_paginas.csv", "control_I4.csv", "no_emparejados.csv"):
            try:
                d = pd.read_csv(ruta, dtype=str)
            except Exception:
                continue
            revisados.append(rel)
            cols = [c for c in d.columns if SENS.search(c) and not NOSENS.search(c) and not c.startswith("dep_")]
            for c in cols:
                n = int(d[c].map(es_chico).sum())
                if n:
                    hallazgos.append(f"R1 {rel}: columna {c}: {n} valores de 1 a 4 sin enmascarar")
            # R2: total = suma de partes con una sola parte enmascarada
            conteos = [c for c in d.columns if not NOSENS.search(c) and (d[c].map(num).notna() | d[c].eq("<5")).all()
                       and not c.lower().startswith(("cod", "anio", "divipola", "municipios", "i5_", "i_", "u_", "departamentos", "semillas", "casillas", "redes", "pasos"))]
            for i, fila in d.iterrows():
                vals = {c: fila[c] for c in conteos}
                for t in vals:
                    partes = [c for c in vals if c != t]
                    for k in range(2, min(4, len(partes)) + 1):
                        for comb in itertools.combinations(partes, k):
                            mas = [c for c in comb if vals[c] == "<5"]
                            if len(mas) != 1 or vals[t] == "<5" or num(vals[t]) is None:
                                continue
                            vis = sum(num(vals[c]) for c in comb if c not in mas)
                            resto = num(vals[t]) - vis
                            # solo cuenta si la identidad parece real: la suma cuadra con otras filas
                            if 1 <= resto <= 4:
                                ok_otras = 0
                                for j, f2 in d.iterrows():
                                    if j == i or any(f2[c] == "<5" for c in comb) or f2[t] == "<5":
                                        continue
                                    try:
                                        ok_otras += int(abs(num(f2[t]) - sum(num(f2[c]) for c in comb)) < 1e-9)
                                    except TypeError:
                                        pass
                                if ok_otras >= 2:
                                    hallazgos.append(f"R2 {rel}: fila {i}: {t} = suma de {list(comb)} deja despejar {mas[0]}")
            # R3
            if {"medida", "categoria", "sin_nota"} <= set(d.columns):
                for m_, g in d.groupby("medida"):
                    vis = g.sin_nota.map(num)
                    if (g.sin_nota == "<5").sum() == 1 and vis.notna().sum() == len(g) - 1:
                        resto = TOTAL_SIN_NOTA_NUCLEO - vis.sum()
                        if 1 <= resto <= 4:
                            hallazgos.append(f"R3 {rel}: medida {m_}: la categoria enmascarada se despeja con el total 64")
            # R4
            vcols = [c for c in d.columns if re.search(r"victimas|con_cuerpo|con_nota", c, re.I) and not NOSENS.search(c)]
            if any(c.lower() in ("dpto", "departamento", "cod_dpto", "region", "dp") for c in d.columns) and len(vcols) >= 2:
                hallazgos.append(f"R4 {rel}: tabla territorial con dos columnas de victimas {vcols}")
        elif a.endswith(".json"):
            revisados.append(rel)
            def rec(o, camino):
                if isinstance(o, dict):
                    for k, v in o.items():
                        rec(v, camino + [str(k)])
                elif isinstance(o, list):
                    for k, v in enumerate(o):
                        rec(v, camino + [str(k)])
                elif isinstance(o, int) and not isinstance(o, bool) and 1 <= o <= 4:
                    cam = "/".join(camino)
                    if re.search(r"victima|sin_nota|proyeccion|por_familia|ambas|eventos_cota", cam, re.I):
                        hallazgos.append(f"R6 {rel}: {cam} es un conteo de victimas de 1 a 4")
            try:
                rec(json.load(open(ruta, encoding="utf-8")), [])
            except Exception:
                pass

# R5 macros
mac = pd.read_csv(os.path.join(AQUI, "cifras_grupos.csv"), dtype=str)
revisados.append("cifras_grupos.csv (macros)")
sin = {r.clave: num(r.valor.replace(" ", "")) for r in mac.itertuples() if re.search(r"Sincat|SinNota|Sinnota", r.clave) and num(r.valor.replace(" ", "")) is not None}
sin["total_nucleo"] = TOTAL_SIN_NOTA_NUCLEO
for (a, x), (b, y) in itertools.combinations(sin.items(), 2):
    if 1 <= abs(x - y) <= 4:
        hallazgos.append(f"R5 macros: {a} y {b} difieren en 1 a 4")
    for (c_, z) in sin.items():
        if c_ not in (a, b) and 1 <= abs(x - y - z) <= 4 and x > y:
            hallazgos.append(f"R5 macros: {a} menos {b} menos {c_} deja 1 a 4")
for r in mac.itertuples():
    if re.search(r"Sincat|Vic|Victimas|Sin", r.clave) and not re.search(r"Pct|Psi|Pno|Kappa|Rho", r.clave) and es_chico(str(r.valor).replace(" ", "")):
        hallazgos.append(f"R1 macros: {r.clave} vale de 1 a 4")

with open(os.path.join(AQUI, "COMPROBACION_PRIVACIDAD.txt"), "w", encoding="utf-8") as f:
    f.write("Comprobacion automatica de privacidad (g13) sobre lo que no lleva LOCAL en la ruta.\n")
    f.write(f"Archivos revisados: {len(revisados)}\n")
    for r in revisados:
        f.write(f"  {r}\n")
    f.write(f"Hallazgos: {len(hallazgos)}\n")
    for h in hallazgos:
        f.write(f"  {h}\n")
print(len(revisados), "archivos;", len(hallazgos), "hallazgos")
for h in hallazgos:
    print(" ", h)
