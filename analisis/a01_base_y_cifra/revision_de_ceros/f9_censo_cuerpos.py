# f9_censo_cuerpos.py: une la adjudicación ciega del censo de cuerpos (f8, tanda f3b) y cuenta, sobre las 3 268 celdas en
# cero, cuántas pasan a 1 por una nota ya bajada que nombra a la víctima en el cuerpo (fecha de página de -3 a +21 días).
# Efecto en la cifra de víctimas sin nota y en la densidad. Separa este punto ciego (censo, sin muestreo) del resto de la
# búsqueda generosa (muestra, f7), para no contarlo dos veces: la estimación del resto excluye la regla G0.
# Escribe f9_censo.csv (agregados), f9_celdas_LOCAL.csv y añade filas a estimacion.csv. Imprime solo conteos.
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy.stats import beta

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
MN = pathlib.Path(r"<raiz_de_trabajo>")
AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(MN / "articulo_2026-12" / "fuentes_externas" / "cruce" / "marco_ampliado_2026-12-11"))
import d3_adjudicar as D3  # noqa: E402

D3.DIR = AQUI / "adjudicacion_LOCAL"
D3.CLAVE = AQUI / "adjudicacion_clave"
CON_NOTA, OBSERVADAS, SIN_NOTA, N_CEROS = 1075, 4343, 64, 3268

R = pd.read_csv(AQUI / "f8_pares.csv", dtype=str, keep_default_na=False)
if (D3.DIR / "f3b" / "respuestas_lote_1.csv").exists():
    D3.unir("f3b")
J = pd.read_csv(D3.CLAVE / "f3b_adjudicado.csv", dtype=str, keep_default_na=False)[["id_nota", "id_victima", "codigo_adjudicado"]]
P6 = pd.read_csv(AQUI / "f6_codigos_finales.csv", dtype=str, keep_default_na=False)[["id_nota", "id_victima", "codigo_final"]]
R = R.merge(J, on=["id_nota", "id_victima"], how="left").merge(P6.rename(columns={"codigo_final": "cf6"}), on=["id_nota", "id_victima"], how="left").fillna("")
igual = (R.codigo_A == R.codigo_B) & (R.codigo_A != "")
R["codigo_final"] = np.where(R.ya_en_f6 == "1", R.cf6, np.where(igual, R.codigo_A, R.codigo_adjudicado))
R["dem"] = pd.to_numeric(R.demora_pagina, errors="coerce")
R["en_vent"] = R.dem.between(-3, 21)
print("pares:", len(R), "| código final:", R.codigo_final.value_counts().to_dict(), "| sin código:", int((R.codigo_final == "").sum()))
print(pd.crosstab(R.codigo_final, R.en_vent).to_string())
U = R[(R.codigo_final == "1") & R.en_vent]
cel = U.drop_duplicates(["id_victima", "medio"])
print("celdas en cero que pasan a 1 (ventana del protocolo):", len(cel), "| víctimas:", cel.id_victima.nunique())
fuera = R[(R.codigo_final == "1") & ~R.en_vent].drop_duplicates(["id_victima", "medio"])
print("celdas con un 1 solo fuera de la ventana (de -7 a +60):", len(fuera))
Z = pd.read_csv(AQUI / "ceros_LOCAL.csv", dtype={"id_victima": str})
c = cel.merge(Z[["id_victima", "medio", "evidencia", "rol"]], on=["id_victima", "medio"])
c["grado"] = c.grado.astype(int)
c["grado_c"] = pd.cut(c.grado, [-1, 0, 1, 2, 4, 11], labels=["0", "1", "2", "3-4", "5+"]).astype(str)
print("por medio:", c.medio.value_counts().to_dict())
print("por grado de la víctima:", c.grado_c.value_counts().to_dict(), "| por tipo de cero:", c.evidencia.value_counts().to_dict(),
      "| por rol:", c.rol.value_counts().to_dict())
X = R[(R.codigo_final == "X") & R.en_vent].drop_duplicates(["id_victima", "medio"])
print("celdas con X en la ventana (identidad dudosa):", len(X))
c[["id_victima", "medio", "anio", "grado", "evidencia"]].to_csv(AQUI / "f9_celdas_LOCAL.csv", index=False)
g0 = c[c.grado == 0].id_victima.nunique()
k = len(cel)
lo, hi = beta.ppf(0.025, k, N_CEROS - k + 1) if k else 0.0, beta.ppf(0.975, k + 1, N_CEROS - k)
filas = [{"dominio": "censo_cuerpos_bajados", "medida": "celdas_que_pasan_a_1", "celdas_muestra": N_CEROS, "celdas_marco": N_CEROS,
          "con_1_en_ventana": k, "proporcion": round(k / N_CEROS, 4), "ic95_inf": "", "ic95_sup": "",
          "celdas_que_cambian": k, "densidad": round((CON_NOTA + k) / OBSERVADAS, 4), "victimas_sin_nota_que_ganan": g0,
          "sin_nota_resultante": SIN_NOTA - g0}]
pd.DataFrame(filas).to_csv(AQUI / "f9_censo.csv", index=False)
E = pd.read_csv(AQUI / "estimacion.csv")
E = pd.concat([E[E.dominio != "censo_cuerpos_bajados"], pd.DataFrame(filas)], ignore_index=True)
E.to_csv(AQUI / "estimacion.csv", index=False, encoding="utf-8")
# Resto de la búsqueda generosa (sin G0): en la muestra ningún 1 vino de otra regla. Cota con el tamaño efectivo de Kish.
Mu = pd.read_csv(AQUI / "muestra_LOCAL.csv")
w = Mu.peso
neff = w.sum() ** 2 / (w ** 2).sum()
hi0 = beta.ppf(0.975, 1, neff)
print(f"resto de la búsqueda (sin G0): 0 de {len(Mu)} celdas; n efectivo de Kish {neff:.1f}; IC 95 % superior {hi0:.4f}"
      f" = {hi0 * N_CEROS:.0f} celdas del núcleo")
E = pd.read_csv(AQUI / "estimacion.csv")
E = pd.concat([E[E.dominio != "muestra_sin_G0"], pd.DataFrame([{"dominio": "muestra_sin_G0", "medida": "y", "celdas_muestra": len(Mu),
              "celdas_marco": N_CEROS, "con_1_en_ventana": 0, "proporcion": 0.0, "ic95_inf": 0.0, "ic95_sup": round(hi0, 4),
              "n_efectivo": round(neff, 1), "celdas_que_cambian": 0}])], ignore_index=True)
E.to_csv(AQUI / "estimacion.csv", index=False, encoding="utf-8")
print(f"densidad: {CON_NOTA / OBSERVADAS:.4f} -> {(CON_NOTA + k) / OBSERVADAS:.4f} | sin nota: {SIN_NOTA} -> {SIN_NOTA - g0}")
