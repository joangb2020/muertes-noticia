# g00_explorar.py: marcos de las tres tandas, texto disponible y largo de los textos. Solo conteos. Sin red.
# Salida: g00_salida.txt (conteos) y g00_marcos_LOCAL.csv (pares candidatos con su marco, palabras y fuente de texto).
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import f10_comun as K

out = []
def p(*a):
    s = " ".join(str(x) for x in a); print(s); out.append(s)

C, P = K.nucleo()
p("celdas núcleo", len(C), "víctimas", C.id_victima.nunique(), C.codigo_celda.value_counts().to_dict())
uno = C[C.codigo_celda == "1"]
n1 = uno.groupby("id_victima").size()
solo1 = set(n1[n1 == 1].index)
p("víctimas con nota", len(n1), "con nota en un solo medio", len(solo1))
celdas1 = set(zip(uno.id_victima, uno.medio))
pos = P[(P.codigo_final == "1") & (P.fuera_ventana != "1")]
pos = pos[[(a, b) in celdas1 for a, b in zip(pos.id_victima, pos.medio)]].copy()
pos["un_lector"] = (pos.codigo_B == "") | (pos.codigo_A == "")
pos["fragil_par"] = (pos.fuente_texto == "solo_titular") | pos.un_lector | (pos.fuente_codigo == "adjudicado")
p("pares positivos en celdas con nota", len(pos))
p("  solo titular", int((pos.fuente_texto == "solo_titular").sum()), "un solo lector", int(pos.un_lector.sum()),
  "fuente_codigo", pos.fuente_codigo.value_counts().to_dict())
# víctimas cuya nota (en todos sus medios) se sostiene solo por pares frágiles
g = pos.groupby("id_victima").fragil_par.all()
frag_v = set(g[g].index)
p("víctimas cuya nota se sostiene solo con pares frágiles", len(frag_v), "de ellas con un solo medio", len(frag_v & solo1))
# pares por celda en las 91
s = pos[pos.id_victima.isin(solo1)]
p("pares positivos en las celdas de las 91", len(s), "por celda", s.groupby("id_victima").size().value_counts().sort_index().to_dict())

# texto de las notas
def info(df):
    w, fu, st = [], [], []
    for idn in df.id_nota:
        t = K.texto_nota(idn)
        w.append(K.palabras(t)); fu.append(t["fuente"] if t else "sin_texto"); st.append(t["solo_titular"] if t else -1)
    df = df.copy(); df["palabras"] = w; df["fuente_txt"] = fu; df["st"] = st
    return df

s = info(s)
p("A: fuente de texto", s.fuente_txt.value_counts().to_dict(), "palabras: mediana", s.palabras.median(),
  "p90", s.palabras.quantile(.9), "suma", s.palabras.sum())
fr = info(pos[pos.id_victima.isin(frag_v - solo1)])
p("A extra (frágiles con 2 o más medios): pares", len(fr), "palabras suma", fr.palabras.sum(), fr.fuente_txt.value_counts().to_dict())

# ceros con candidatas leídas
ceros = C[C.codigo_celda.isin(["0_leido", "0_corte"])]
cz = set(zip(ceros.id_victima, ceros.medio))
lz = P[(P.leida == "1").to_numpy() & pd.Series([(a, b) in cz for a, b in zip(P.id_victima, P.medio)]).to_numpy()]
p("B: celdas en cero con lectura", len(ceros), ceros.codigo_celda.value_counts().to_dict(), "pares leídos en ellas", len(lz))
p("   códigos", lz.codigo_final.value_counts().to_dict(), "nombre en cuerpo", lz.nombre_en_cuerpo.value_counts().to_dict(),
  "solo titular", int((lz.fuente_texto == "solo_titular").sum()), "fuera ventana", lz.fuera_ventana.value_counts().to_dict())
p("   A×B", pd.crosstab(lz.codigo_A, lz.codigo_B).to_dict())
# todos los pares leídos del núcleo
L = P[P.leida == "1"]
p("C: pares leídos del núcleo", len(L), "códigos", L.codigo_final.value_counts().to_dict(),
  "fuente_codigo", L.fuente_codigo.value_counts().to_dict())
p("   por medio", L.medio.value_counts().to_dict())
p("   unos por medio", L[L.codigo_final == "1"].medio.value_counts().to_dict())
# muestra de largo en una submuestra aleatoria de los ceros leídos
sm = info(L[L.codigo_final == "0"].sample(300, random_state=1))
p("C: ceros (300 al azar) palabras mediana", sm.palabras.median(), "p90", sm.palabras.quantile(.9), sm.fuente_txt.value_counts().to_dict())
# revisión de ceros
f3 = K.leer_csv(K.DIR_CEROS / "f6_codigos_finales.csv")
p("revisión de ceros: pares", len(f3), "con texto", f3.con_texto.value_counts().to_dict(), "código final", f3.iloc[:, -1].value_counts().to_dict())
p("revisión de ceros, columnas finales", list(f3.columns[-8:]))
pathlib.Path(K.AQUI / "g00_salida.txt").write_text("\n".join(out), encoding="utf-8")
