# v3_04a_escenarios.py: V3, punto 4 (parte 1). Escenarios explícitos de error sobre la matriz del núcleo (418 víctimas por
# once medios) y su efecto en tres conclusiones: víctimas sin nota localizada, brecha PDET, densidad y grados. La cuarta
# (cercanía regional y contrastes del nulo) la calcula v3_04b_cercania_nulo.R sobre las mismas matrices.
# Reglas de conversión (no es un modelo; rangos, no probabilidades). Un par «cuenta» si está dentro de la ventana
# (fuera_ventana distinto de 1), como en 07_direccion_error.py de F9:
#   E0  base.
#   E1  + las 22 celdas de la revisión de ceros (F3, f9_celdas_LOCAL.csv) pasan a 1.
#   E2  sin los unos adjudicados: una celda en 1 pasa a 0 si todos sus pares con 1 se decidieron por adjudicación.
#   E3  X a 1: una celda que no está en 1 y tiene un par X pasa a 1.          (X a 0 es la base: X nunca cuenta como nota)
#   E4  M a 1: una celda que no está en 1 y tiene un par M pasa a 1.          (M a 0 es la base)
#   E5  solo titular, 1 a 0: una celda en 1 pasa a 0 si todos sus pares con 1 son de solo titular.
#   E6  solo titular, 0 a 1 con indicio: una celda que no está en 1 y tiene un par de solo titular leído como no 1 con el
#       nombre detectado (A o B en M o X, o nombre en el cuerpo) pasa a 1.
#   E7  solo titular, 0 a 1 sin indicio (tope sin sentido sustantivo): todo par de solo titular leído como no 1 pasa a 1.
#   EA  todo hacia arriba (más víctimas sin nota): E2 y E5, sin las 22.
#   EB  todo hacia abajo (menos víctimas sin nota): E1, E3, E4 y E6.
#   EB7 EB y además E7.
#   E1a las 22 celdas, sin las que dependen solo de adjudicación (F3).
# Salidas: v3_escenarios_celdas_LOCAL.csv (para el guion de R) y v3_04a_conclusiones.csv (agregados).
import pathlib, sys
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
AQUI = pathlib.Path(__file__).resolve().parent
MN = pathlib.Path(r"<raiz_de_trabajo>")
B = MN / "02_datos" / "base_v12_ampliada"
rd = lambda p: pd.read_csv(p, dtype=str, keep_default_na=False)
M11 = ["espectador", "caracol", "infobae", "blu", "cambio", "heraldo", "vanguardia", "lasilla", "las2orillas", "colombiainforma", "verdadabierta"]
V = rd(B / "victimas_v10.csv"); V = V[V.anio.isin(["2024", "2025"])]
T = rd(MN / "articulo_2026-12" / "datos_nuevos" / "B_territorio_2026-12-11" / "victimas_territorio_LOCAL.csv")[["id_victima", "pdet"]]
V = V.merge(T, on="id_victima", how="left"); assert len(V) == 418 and V.pdet.isin(["0", "1"]).all()
C = rd(B / "celdas_v10.csv"); C = C[C.anio.isin(["2024", "2025"]) & (C.capa == "nacional") & C.medio.isin(M11)].copy()
assert len(C) == 4598
P = rd(B / "pares_v10.csv"); P = P[P.anio.isin(["2024", "2025"]) & (P.capa == "nacional") & P.medio.isin(M11)]
Pw = P[P.fuera_ventana != "1"]
key = lambda D: set(zip(D.id_victima, D.medio))
U = Pw[Pw.codigo_final == "1"]
cel_con_1 = key(C[C.codigo_celda == "1"])
print("celdas en 1 sin ningún par con 1 en ventana:", len(cel_con_1 - key(U)))
no_adj = key(U[U.fuente_codigo != "adjudicado"])
no_tit = key(U[U.fuente_texto != "solo_titular"])
solo_adj = cel_con_1 & key(U) - no_adj
solo_tit = cel_con_1 & key(U) - no_tit
Xc = key(Pw[Pw.codigo_final == "X"]) - cel_con_1
Mc = key(Pw[Pw.codigo_final == "M"]) - cel_con_1
tit0 = Pw[(Pw.leida == "1") & (Pw.fuente_texto == "solo_titular") & (Pw.codigo_final != "1")]
titn = tit0[tit0.codigo_A.isin(["M", "X"]) | tit0.codigo_B.isin(["M", "X"]) | (tit0.nombre_en_cuerpo == "1")]
Tn = key(titn) - cel_con_1
Ta = key(tit0) - cel_con_1
c22 = rd(AQUI.parent.parent / "revision_de_ceros" / "f9_celdas_LOCAL.csv")
F22 = key(c22)
assert not (F22 & cel_con_1)
f3 = rd(AQUI / "v3_celdas_F3_LOCAL.csv")
F22a = key(f3[f3.algun_acuerdo == "1"])
print("conjuntos de celdas:", {k: len(v) for k, v in dict(solo_adj=solo_adj, solo_tit=solo_tit, X=Xc, M=Mc, tit_indicio=Tn, tit_todos=Ta, F22=F22, F22_sin_adj=F22a).items()})
base = dict(zip(zip(C.id_victima, C.medio), C.codigo_celda))


def aplica(a1=(), a0=()):
    d = dict(base)
    for k in a0:
        d[k] = "0_escenario"
    for k in a1:
        d[k] = "1"
    return d


ESC = {"E0 base": aplica(),
       "E1 + 22 celdas de la revisión de ceros": aplica(a1=F22),
       "E1a + 22 celdas, sin las que solo sostiene la adjudicación": aplica(a1=F22a),
       "E2 sin unos adjudicados": aplica(a0=solo_adj),
       "E3 X a 1": aplica(a1=Xc),
       "E4 M a 1": aplica(a1=Mc),
       "E5 solo titular 1 a 0": aplica(a0=solo_tit),
       "E6 solo titular 0 a 1 con indicio": aplica(a1=Tn),
       "E7 solo titular 0 a 1 sin indicio (tope)": aplica(a1=Ta),
       "EA todo hacia arriba (E2 y E5)": aplica(a0=solo_adj | solo_tit),
       "EB todo hacia abajo (E1, E3, E4, E6)": aplica(a1=F22 | Xc | Mc | Tn),
       "EB7 todo hacia abajo con el tope (EB y E7)": aplica(a1=F22 | Xc | Mc | Tn | Ta)}
ids = list(V.id_victima)
pdet = V.set_index("id_victima").pdet
filas, W = [], pd.DataFrame({"id_victima": [k[0] for k in base], "medio": [k[1] for k in base]})
deg0 = None
for nom, d in ESC.items():
    s = pd.Series(d)
    W[nom.split(" ")[0]] = [d[k] for k in zip(W.id_victima, W.medio)]
    uno = s == "1"
    obs = ~s.str.startswith("NA")
    gv = uno.groupby(level=0).sum().reindex(ids)
    na = (~obs).groupby(level=0).sum().reindex(ids)
    sin = gv == 0
    gm = uno.groupby(level=1).sum().reindex(M11)
    if deg0 is None:
        deg0 = gm
    pa, pb = sin[pdet == "1"].mean(), sin[pdet == "0"].mean()
    filas.append({"escenario": nom, "celdas_que_cambian": int(sum(d[k] != base[k] for k in base)),
                  "sin_nota": int(sin.sum()), "pct_sin_nota": round(100 * sin.mean(), 1), "cota_inferior": int((sin & (na == 0)).sum()),
                  "sin_nota_pdet": int(sin[pdet == "1"].sum()), "pct_pdet": round(100 * pa, 1),
                  "sin_nota_no_pdet": int(sin[pdet == "0"].sum()), "pct_no_pdet": round(100 * pb, 1), "brecha_pdet_puntos": round(100 * (pa - pb), 1),
                  "celdas_con_nota": int(uno.sum()), "observadas": int(obs.sum()), "densidad": round(uno.sum() / obs.sum(), 4),
                  "grado_medio_victima": round(gv.mean(), 3), "victimas_grado_1": int((gv == 1).sum()),
                  "grado_max_medio": int(gm.max()), "grado_min_medio": int(gm.min()),
                  "spearman_grados_medios_vs_base": round(spearmanr(gm, deg0).statistic, 3),
                  "max_cambio_grado_medio": int((gm - deg0).abs().max())})
R = pd.DataFrame(filas)
R.to_csv(AQUI / "v3_04a_conclusiones.csv", index=False)
W.to_csv(AQUI / "v3_escenarios_celdas_LOCAL.csv", index=False)
pd.set_option("display.width", 300, "display.max_columns", 40)
print(R.to_string(index=False))
