# G1, paso 04: tabla comparativa de las dos máscaras a partir de las tablas de 01_modelos_mascara.R (solo agregados).
# Salidas: tablas/04_comparacion_mascaras.csv y salidas/04_comparacion_mascaras.md (coma decimal).
# Uso: python -I -X utf8 04_tabla_comparativa.py
import csv, pathlib

G1 = pathlib.Path("<raiz_de_trabajo>/<carpeta_de_estudios_2>/modelos_dos_mascaras")
T = G1 / "tablas"
M = ["actual", "simetrica"]


def lee(m, n):
    with open(T / f"01_{m}_{n}.csv", encoding="utf-8") as h:
        return list(csv.DictReader(h))


def f(x, d=1):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return ""
    s = f"{v:,.{d}f}".replace(",", " ").replace(".", ",")
    return s.replace("-", "−")


filas = []
def agrega(seccion, nombre, vals):
    filas.append({"seccion": seccion, "medida": nombre, **{m: vals.get(m, "") for m in M}})


aj = {m: {r["modelo"]: r for r in lee(m, "ajuste")} for m in M}
a4h = {m: lee(m, "ajuste_M4h")[0] for m in M}
for mod in ["M0", "M1", "M2", "M3", "M4", "M2c", "M2ch"]:
    agrega("Ajuste (AIC)", mod, {m: f(aj[m][mod]["AIC"]) for m in M})
agrega("Ajuste (AIC)", "M4h (red hecho por medio, no comparable)", {m: f(a4h[m]["AIC"]) for m in M})
for mod in ["M2", "M2c", "M2ch"]:
    agrega("Varianzas", f"{mod}: varianza de víctima", {m: f(aj[m][mod]["var_victima"], 2) for m in M})
agrega("Varianzas", "M2ch: varianza de hecho", {m: f(aj[m]["M2ch"]["var_hecho"], 2) for m in M})
agrega("Varianzas", "M4: varianza de hecho", {m: f(aj[m]["M4"]["var_hecho"], 2) for m in M})
for mod in ["M2c", "M2ch"]:
    agrega("Cercanía regional", f"{mod}: razón de odds (Wald 95 %)",
           {m: f"{f(aj[m][mod]['OR_cerc'], 2)} ({f(aj[m][mod]['OR_cerc_li'], 2)} a {f(aj[m][mod]['OR_cerc_ls'], 2)})" for m in M})
gof = {m: lee(m, "bondad_ajuste") for m in M}
ETQ = {"sin_nota": ("Sin nota", 0), "seis_o_mas": ("Seis medios o más", 0), "nodf_proy": ("NODF", 1),
       "coincidencia_hecho": ("Coincidencia en el hecho", 2), "suma_z2": ("Asociación entre pares", 0), "cercania": ("Cercanía (aristas)", 0)}
for est, (nom, d) in ETQ.items():
    agrega("Bondad de ajuste", f"Observado: {nom}", {m: f(next(r for r in gof[m] if r["estadistico"] == est)["observado"], d) for m in M})
    for mod in ["M0", "M1", "M2", "M3", "M4", "M4h", "M2c", "M2ch"]:
        v = {}
        for m in M:
            r = next(r for r in gof[m] if r["estadistico"] == est and r["modelo"] == mod)
            v[m] = f(r["media_sim"], d) + ("*" if float(r["p_dos_colas"]) <= 0.05 else "")
        agrega("Bondad de ajuste", f"{nom}: {mod}", v)
auc = {m: {r["modelo"]: r for r in lee(m, "auc")} for m in M}
for mod in ["M0", "M1", "M2", "M3", "M4", "M4h", "M2c", "M2ch"]:
    agrega("AUC media de pliegues", mod, {m: f(auc[m][mod]["auc_media_pliegues"], 3) for m in M})
ad = {m: {r["comparacion"]: r for r in lee(m, "auc_diferencias")} for m in M}
for c in ["M2 - M1", "M4h - M2", "M2c - M2", "M2ch - M2c"]:
    agrega("AUC agrupado, diferencia pareada", c, {m: f"{f(ad[m][c]['dif_auc'], 4)} ({f(ad[m][c]['li'], 4)} a {f(ad[m][c]['ls'], 4)})" for m in M})
lv = {m: {r["comparacion"]: r for r in lee(m, "logver_diferencias")} for m in M}
for c in ["M1 - M0", "M2 - M1", "M3 - M2", "M4s - M2", "M2c - M2", "M2ch - M2c", "M2ch - M2"]:
    agrega("Log-verosimilitud predictiva, fila", c,
           {m: f"{f(lv[m][c]['fila_dif'])} ({f(lv[m][c]['fila_li'])} a {f(lv[m][c]['fila_ls'])}); mejor en {lv[m][c]['fila_victimas_mejor']}" for m in M})
    agrega("Log-verosimilitud predictiva, bloque del hecho", c,
           {m: f"{f(lv[m][c]['bloque_dif'])} ({f(lv[m][c]['bloque_li'])} a {f(lv[m][c]['bloque_ls'])}); mejor en {lv[m][c]['bloque_hechos_mejor']}" for m in M})
with open(T / "04_comparacion_mascaras.csv", "w", encoding="utf-8", newline="") as h:
    w = csv.DictWriter(h, fieldnames=["seccion", "medida"] + M); w.writeheader(); w.writerows(filas)
L = ["| Sección | Medida | Máscara actual (255 sin observar) | Máscara simétrica (288 sin observar) |", "|---|---|---|---|"]
for r in filas:
    L.append(f"| {r['seccion']} | {r['medida']} | {r['actual']} | {r['simetrica']} |")
(G1 / "salidas" / "04_comparacion_mascaras.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
