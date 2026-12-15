"""Embudo de lectura del núcleo: destino de los desacuerdos entre lectores y cómo se eligieron los pares con dos lectores.

Sobre ``datos/base/pares_v10.csv`` (núcleo: 2024 y 2025, capa nacional, once medios) cuenta:

1. los pares con los dos códigos (A y B) y, entre ellos, los desacuerdos (A distinto de B), por ``fuente_codigo``
   (adjudicado, sin adjudicar, archivo de Internet con o sin código) y por el estado de la celda en que caen;
2. los pares con lector B por tipo de candidata (columna de origen de la candidata, si existe);
3. el acuerdo crudo y el esperado por azar del kappa binario (1 frente al resto).

Solo conteos; casillas de 1 a 4 como «<5». Salida: ``resultados/sensibilidad/k8_embudo_lectura.csv``.
Uso: python -I -X utf8 analisis/a10_sensibilidad/04_embudo_lectura.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "comun"))
from rutas import BASE, RESULTADOS  # noqa: E402

M11 = ["espectador", "caracol", "infobae", "blu", "cambio", "heraldo", "vanguardia", "lasilla", "las2orillas",
       "colombiainforma", "verdadabierta"]


def menor5(x: int) -> str:
    """Casillas de 1 a 4 como «<5»."""
    return "<5" if 1 <= x <= 4 else str(x)


def main() -> None:
    """Cuenta y escribe."""
    P = pd.read_csv(BASE / "pares_v10.csv", dtype=str, keep_default_na=False)
    N = P[(P.anio.isin(["2024", "2025"])) & (P.capa == "nacional") & (P.medio.isin(M11))].copy()
    C = pd.read_csv(BASE / "celdas_v10.csv", dtype=str, keep_default_na=False)
    C = C[(C.anio.isin(["2024", "2025"])) & (C.capa == "nacional") & (C.medio.isin(M11))]
    print("columnas de pares:", list(N.columns))
    AB = N[(N.codigo_A != "") & (N.codigo_B != "")]
    D = AB[AB.codigo_A != AB.codigo_B].merge(C[["id_victima", "medio", "codigo_celda"]], on=["id_victima", "medio"], how="left")
    filas = [("pares_con_A_y_B", len(AB)), ("desacuerdos", len(D))]
    for k, n in D.fuente_codigo.value_counts().items():
        filas.append((f"desacuerdos_fuente_{k or 'vacio'}", n))
    for (f, c), n in D.groupby(["fuente_codigo", "codigo_celda"]).size().items():
        filas.append((f"desacuerdos_{f or 'vacio'}_en_celda_{c}", n))
    sin_adj = D[D.fuente_codigo != "adjudicado"]
    filas.append(("desacuerdos_no_adjudicados", len(sin_adj)))
    filas.append(("no_adjudicados_en_celdas_con_1", int((sin_adj.codigo_celda == "1").sum())))
    filas.append(("celdas_distintas_de_no_adjudicados", sin_adj[["id_victima", "medio"]].drop_duplicates().shape[0]))
    for col in ("tipo", "prioridad"):
        if col in N.columns:
            for k, n in AB[col].value_counts().items():
                filas.append((f"con_B_por_{col}_{k or 'vacio'}", n))
    a1, b1 = AB.codigo_A == "1", AB.codigo_B == "1"
    po = float((a1 == b1).mean()); pe = float(a1.mean() * b1.mean() + (1 - a1.mean()) * (1 - b1.mean()))
    T = pd.DataFrame([(k, menor5(int(v))) for k, v in filas], columns=["medida", "valor"])
    T = pd.concat([T, pd.DataFrame([("acuerdo_crudo_binario", f"{po:.4f}"), ("acuerdo_esperado_binario", f"{pe:.4f}"),
                                    ("kappa_binario", f"{(po - pe) / (1 - pe):.4f}")], columns=["medida", "valor"])])
    out = RESULTADOS / "sensibilidad"
    out.mkdir(parents=True, exist_ok=True)
    T.to_csv(out / "k8_embudo_lectura.csv", index=False, encoding="utf-8")
    print(T.to_string(index=False))


if __name__ == "__main__":
    main()
