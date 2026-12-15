"""Agregados que dibujan las escenas del video v6, leídos del repositorio (solo lectura) y comprobados contra el registro
de cifras. Escribe ..\\datos\\agregados_v6.json.

Fuentes (todas dentro de repositorio_pipeline):
- cifras/cifras.csv y resultados/cifras_generadas/cifras_sensibilidad.csv: toda cifra que se dice o se escribe;
- figuras/salida/fig04_datos.csv, fig05b_datos.csv, fig06a_datos.csv, fig06b_datos.csv: lo que dibujan las Figuras 4, 5b y 6;
- resultados/para_figuras/juguete_matriz.csv, juguete_enumeracion.csv: el ejemplo del NODF (Figura 2 del corto);
- resultados/para_figuras/nulo_lazos_estadisticos.csv y escalera_peldanos.csv: nulo de márgenes fijos y escalera.
Cada número que entra al JSON lleva su clave; los que se recalculan aquí (NODF del ejemplo, umbrales de Holm) se
comprueban con assert contra la cifra registrada.
Uso: python -I -X utf8 datos_v6.py
"""
import csv, itertools, json, os
import numpy as np

A = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(A, "..", ".."))
PF = os.path.join(REPO, "resultados", "para_figuras")
SAL = os.path.join(REPO, "figuras", "salida")


def leer(p):
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


# ------------------------------------------------------------------ registro de cifras
CIF, TXT = {}, {}
for p in [os.path.join(REPO, "cifras", "cifras.csv"), os.path.join(REPO, "resultados", "cifras_generadas", "cifras_sensibilidad.csv")]:
    for r in leer(p):
        k = r["clave"]
        if k in CIF:
            continue
        try:
            CIF[k] = float(r["valor"])
            TXT[k] = r["texto"].replace("{,}", ",").replace("\\,", " ")
        except (ValueError, TypeError):
            pass


def c(k):
    return CIF[k]


# ------------------------------------------------------------------ ejemplo del NODF
jm = leer(os.path.join(PF, "juguete_matriz.csv"))
vict = sorted({int(r["victima"]) for r in jm})
med = sorted({r["medio"] for r in jm})
J = np.zeros((len(med), len(vict)), int)
for r in jm:
    J[med.index(r["medio"]), int(r["victima"]) - 1] = int(r["valor"])


def aportes(M):
    """aportes del NODF en un modo (filas de M): pares de nodos con grado positivo"""
    g = M.sum(1)
    out = []
    for a, b in itertools.combinations([i for i in range(len(M)) if g[i] > 0], 2):
        if g[a] == g[b]:
            out.append(0.0)
        else:
            out.append((M[a] & M[b]).sum() / min(g[a], g[b]))
    return out


am, av = aportes(J), aportes(J.T)
nodf_total = 100 * (sum(am) + sum(av)) / (len(am) + len(av))
assert len(am) == 6 and len(av) == 21 and abs(sum(am) - 3.75) < 1e-9 and abs(sum(av) - 12.5) < 1e-9
assert abs(nodf_total - c("jugNodfObs")) < 1e-6, nodf_total
en = leer(os.path.join(PF, "juguete_enumeracion.csv"))
nodfs = [float(r["nodf"]) for r in en]
assert len(nodfs) == int(c("jugMatrices")) and abs(np.mean(nodfs) - c("jugNodfMedia")) < 1e-4
assert sum(x >= nodf_total - 1e-6 for x in nodfs) == int(c("jugLlegan"))
vals, cnt = np.unique(np.round(nodfs, 4), return_counts=True)
jug = {"medios": med, "M": J.tolist(), "aporte_medios": sum(am), "aporte_victimas": sum(av), "pares_medios": len(am),
       "pares_victimas": len(av), "nodf_total": nodf_total, "matrices": int(c("jugMatrices")), "llegan": int(c("jugLlegan")),
       "media": c("jugNodfMedia"), "hist": [[float(v), int(n)] for v, n in zip(vals, cnt)]}

# ------------------------------------------------------------------ nulo de márgenes fijos: NODF total y escalera
ne = leer(os.path.join(PF, "nulo_lazos_estadisticos.csv"))
vn = np.array([float(r["v_nodf"]) for r in ne])
assert len(vn) == int(c("nulB")) and abs(vn.mean() - c("redNodfNulo")) < 1e-6
h, bordes = np.histogram(vn, bins=48)
nulo = {"hist": h.tolist(), "bordes": bordes.tolist(), "media": float(vn.mean()), "q025": float(np.quantile(vn, 0.025)),
        "q975": float(np.quantile(vn, 0.975)), "obs": c("redNodfObs"), "B": int(c("nulB"))}
esc = {}
for r in leer(os.path.join(PF, "escalera_peldanos.csv")):
    if r["estadistico"] == "v_nodf_col" and int(r["peldano"]) <= 3:
        esc[int(r["peldano"])] = {k: float(r[k]) for k in ("media", "q025", "q975", "observado")}
    if int(r["peldano"]) == 3 and r["estadistico"] in ("hom_hecho", "hom_region", "cercania"):
        esc["s_" + r["estadistico"]] = {k: float(r[k]) for k in ("media", "q025", "q975", "observado", "z")}
assert abs(esc[0]["observado"] - c("anioNucleoNodfVic")) < 1e-9
assert abs(esc["s_cercania"]["media"] - c("anioNucleoCercaniaMedia")) < 1e-6
assert abs(esc["s_hom_hecho"]["media"] - c("anioNucleoHomHechoMedia")) < 1e-9
assert abs(esc["s_hom_region"]["media"] - c("anioNucleoHomRegionMedia")) < 1e-9

# ------------------------------------------------------------------ familia de contrastes (Figura 5b)
f5 = {r["clave"]: (float(r["valor_dibujado"]), r["nota"]) for r in leer(os.path.join(SAL, "fig05b_datos.csv"))}
fam = []
for k, (v, nota) in f5.items():
    if k.endswith(":p"):
        base = k.split(":")[3]
        fam.append({"id": base, "p": v, "rango": int(nota.split(";")[0].replace("rango", "").strip()),
                    "nombre": nota.split(";", 1)[1].strip(),
                    "inf": f5[f"v2_03_contrastes:lz_emp:{base}:bigote_inf"][0], "sup": f5[f"v2_03_contrastes:lz_emp:{base}:bigote_sup"][0],
                    "pasa": int(f5[f"v2_03_correcciones:F25:lz_emp:{base}:pasa_holm"][0])})
fam.sort(key=lambda d: d["rango"])
m = int(c("famN"))
assert len(fam) == m
for d in fam:
    d["umbral"] = 0.05 / (m - d["rango"] + 1)
assert abs(fam[3]["umbral"] - c("famHolmCuarto")) < 1e-12 and abs(0.05 / m - c("famBonf")) < 1e-12
assert [d["pasa"] for d in fam[:4]] == [1, 1, 1, 0]
# cifras.csv guarda estas cotas redondeadas a dos cifras significativas: se comparan a esa precisión
assert round(fam[0]["sup"], 5) == c("senCotaPCercania") and round(fam[1]["sup"], 5) == c("senCotaPHomHecho")
assert round(fam[2]["sup"], 5) == c("senCotaPHomRegion")
# p de Holm del NODF total (nodf_v): máximo acumulado de (m - j + 1) p_(j) hasta su rango (dictamen: «p de Holm ≈ 0,264»)
_run = 0.0
for d in fam:
    _run = max(_run, min(1.0, (m - d["rango"] + 1) * d["p"]))
    d["p_holm"] = _run
nodf_v = next(d for d in fam if d["id"] == "nodf_v")
assert abs(nodf_v["p"] - c("redNodfP")) < 1e-12

# ------------------------------------------------------------------ bondad de ajuste (Figura 6a) y captura (Figura 6b)
f6 = {r["clave"]: float(r["valor_dibujado"]) for r in leer(os.path.join(SAL, "fig06a_datos.csv"))}
gof = {}
for est in ("sin_nota", "seis_o_mas", "coincidencia_hecho", "cercania"):
    gof[est] = {"obs": f6[f"01_simetrica_bondad_ajuste:{est}:observado"]}
    for mod in ("M1", "M2", "M2c", "M4h"):
        gof[est][mod] = [f6[f"01_simetrica_bondad_ajuste:{mod}:{est}:{q}"] for q in ("q025", "media_sim", "q975")]
assert abs(gof["sin_nota"]["M1"][1] - c("gofMunoSinNota")) < 1e-9 and abs(gof["sin_nota"]["M2"][1] - c("gofMdosSinNota")) < 1e-9
f6b = leer(os.path.join(SAL, "fig06b_datos.csv"))
cap, cur = [], None
for r in f6b:
    nota, v = r["nota"], float(r["valor_dibujado"])
    if nota.endswith(": estimación"):
        cur = {"nombre": nota.split(":")[0], "est": v}; cap.append(cur)
    elif "extremo inferior" in nota:
        cur["lo"] = v
    elif "extremo superior" in nota:
        cur["hi"] = v
assert len(cap) == 7 and abs(cap[0]["est"] - c("capMt")) < 1e-9 and abs(cap[-1]["est"] - c("capRasch")) < 1e-9
contienen = sum(d["lo"] <= c("nSinNota") <= d["hi"] for d in cap)
assert contienen == 4, contienen

# ------------------------------------------------------------------ la cifra y su sensibilidad (Figura 4)
f4 = {r["clave"]: float(r["valor_dibujado"]) for r in leer(os.path.join(SAL, "fig04_datos.csv"))}
assert f4["cifSinNota"] == c("nSinNota") and f4["senEscenarioMinimo"] == c("senEscenarioMinimo") == 23
assert f4["cifEscenarioArribaMax"] == 68 and f4["cifEscenarioAbajoMin"] == 53 and f4["cifEscenarioCensoSinNota"] == 61

# ------------------------------------------------------------------ todo lo que se escribe o se dice
CLAVES = ["nVic", "cifLideres", "cifFirmantes", "cifMedios", "nCeldas", "nUnos", "nCeros", "nNA", "nSinNota", "pSinNota",
          "nCotaInf", "cifSinNotaConSinObservar", "cifEscenarioAbajoMin", "cifEscenarioArribaMax", "senEscenarioMinimo",
          "senCotaCorteSinObservar", "cifEscenarioCensoSinNota", "exMarcoMixSin", "exMarcoMixCota", "mTodo",
          "jugMatrices", "jugNodfMedia", "jugNodfObs", "jugLlegan", "jugP", "redNodfObs", "redNodfNulo", "nulB",
          "vdZHecho", "vdZRegion", "vdZCercania", "anioNucleoCercania", "anioNucleoCercaniaMedia", "anioNucleoHomHecho",
          "anioNucleoHomHechoMedia", "anioNucleoHomRegion", "anioNucleoHomRegionMedia", "cifHechosVariasVictimas",
          "famN", "famBonf", "famHolmDenom", "famHolmCuarto", "vdPSinRegMin", "vdPSinRegMax", "nulPMin",
          "senCotaPCercania", "senCotaPHomHecho", "senCotaPHomRegion",
          "cifCercAristasSuRegion", "cifCercAristas", "cifCercPctAristas", "cifCercPctAristasNulo", "cifCercOR",
          "cercORInfHechos", "cifCercORsupHechos", "gofMunoSinNota", "gofMdosSinNota", "gofMdosSinNotaLo",
          "gofMdosSinNotaHi", "gofB", "cifCoincidenciaFilaIgual", "cifParesVictimasMismoHecho", "senGananciaMdos",
          "senGananciaMdosLi", "senGananciaMdosLs", "nConNota", "capMt", "capLC", "capChao", "capRasch", "gSeisSim",
          "redNodfP", "cercBoot", "aristasMascaraRed", "celdasSinObservarMascaraRed", "cifCercORinfHechos"]
falta = [k for k in CLAVES if k not in CIF]
assert not falta, falta
out = {"cif": {k: CIF[k] for k in CLAVES}, "txt": {k: TXT[k] for k in CLAVES}, "juguete": jug, "nulo_nodf_total": nulo,
       "escalera": esc, "familia": fam, "nodf_total_holm": {"p": nodf_v["p"], "p_holm": nodf_v["p_holm"], "rango": nodf_v["rango"]}, "gof": gof, "captura": cap, "captura_contienen": contienen, "fig04": f4,
       "fuentes": {"cifras": "cifras/cifras.csv y resultados/cifras_generadas/cifras_sensibilidad.csv",
                   "figuras": "figuras/salida/fig04, fig05b, fig06a, fig06b (_datos.csv)",
                   "tablas": "resultados/para_figuras/juguete_*.csv, nulo_lazos_estadisticos.csv, escalera_peldanos.csv"}}
os.makedirs(os.path.join(A, "..", "datos"), exist_ok=True)
json.dump(out, open(os.path.join(A, "..", "datos", "agregados_v6.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"agregados_v6.json: {len(CLAVES)} cifras; NODF del ejemplo {nodf_total:.2f} (medios {sum(am)} en {len(am)} pares, "
      f"víctimas {sum(av)} en {len(av)} pares); nulo {vn.mean():.2f} ({nulo['q025']:.2f} a {nulo['q975']:.2f}); "
      f"Holm cuarto {fam[3]['p']:.4f} frente a {fam[3]['umbral']:.5f}; captura: {contienen} de 7 intervalos contienen 64")
