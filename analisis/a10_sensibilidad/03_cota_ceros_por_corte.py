"""Cota inferior de identificación con los ceros por corte tratados como celdas sin observar.

La cota publicada (28) cuenta las víctimas sin nota del núcleo con sus once celdas observadas; una celda ``0_corte``
(candidatas de la búsqueda ampliada de prioridad 1 a 3 sin resolver, cero por regla declarada) cuenta como observada.
Este guion recalcula, con las dos máscaras (base y red):

1. cuántas celdas ``0_corte`` hay en el núcleo y cuántas de las víctimas sin nota tienen alguna;
2. la cota si esas celdas se tratan como sin observar (sin nota y once celdas observadas y resueltas);
3. el extremo inferior de los escenarios combinados de ``analisis/a01_base_y_cifra/07_direccion_error.py`` (escenario
   7: el 6 más toda celda sin observar como nota; escenario 10 más celdas sin observar) con esa convención;
4. las celdas sin observar de las víctimas sin nota: cuántas, en cuántas víctimas, por tipo y cuántas de El Heraldo.

Solo conteos; casillas de 1 a 4 se escriben «<5». Sin aleatoriedad.
Salida: ``resultados/sensibilidad/k3_cota_ceros_por_corte.csv``.
Uso: python -I -X utf8 analisis/a10_sensibilidad/03_cota_ceros_por_corte.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "comun"))
from rutas import BASE, RESULTADOS  # noqa: E402

M11 = ["espectador", "caracol", "infobae", "blu", "cambio", "heraldo", "vanguardia", "lasilla", "las2orillas",
       "colombiainforma", "verdadabierta"]
FECHA_HERALDO = "2024-09-06"
SAL = RESULTADOS / "sensibilidad"
SAL.mkdir(parents=True, exist_ok=True)


def menor5(x: int) -> str:
    """Casillas de 1 a 4 como «<5»."""
    return "<5" if 1 <= x <= 4 else str(x)


def main() -> None:
    """Calcula y escribe la tabla."""
    P = pd.read_csv(BASE / "pares_v10.csv", dtype=str, keep_default_na=False)
    N = P[(P.anio.isin(["2024", "2025"])) & (P.capa == "nacional") & (P.medio.isin(M11))]
    C = pd.read_csv(BASE / "celdas_v10.csv", dtype=str, keep_default_na=False)
    C = C[(C.anio.isin(["2024", "2025"])) & (C.capa == "nacional") & (C.medio.isin(M11))].copy()
    V = pd.read_csv(BASE / "victimas_v10.csv", dtype=str, keep_default_na=False)
    V = V[V.anio.isin(["2024", "2025"])]
    assert len(V) == 418 and len(C) == 4598
    C = C.merge(V[["id_victima", "fecha"]], on="id_victima")
    unos = C.assign(u=C.codigo_celda == "1").groupby("id_victima").u.sum()
    sin = set(unos[unos == 0].index)
    assert len(sin) == 64

    # conjuntos de los escenarios de 07_direccion_error.py (misma definición)
    L = N[N.leida == "1"]
    pend = L[(L.codigo_final == "") & ((L.codigo_A == "1") | (L.codigo_B == "1"))]
    xm = N[N.codigo_final.isin(["X", "M"])]
    nuevos = set(pend[pend.fuera_ventana != "1"].id_victima)
    nuevos_x = nuevos | set(xm[(xm.codigo_final == "X") & (xm.fuera_ventana != "1")].id_victima)
    tit0 = N[(N.leida == "1") & (N.fuente_texto == "solo_titular") & (N.codigo_final != "1") & (N.fuera_ventana != "1")]
    titn = set(tit0[tit0.codigo_A.isin(["M", "X"]) | tit0.codigo_B.isin(["M", "X"]) | (tit0.nombre_en_cuerpo == "1")].id_victima)
    mm = set(xm[(xm.codigo_final == "M") & (xm.fuera_ventana != "1")].id_victima)

    filas = []

    def fila(clave: str, valor: int, descripcion: str, mascara: str) -> None:
        filas.append({"mascara": mascara, "medida": clave, "valor": menor5(int(valor)), "descripcion": descripcion})

    corte = C[C.codigo_celda == "0_corte"]
    fila("celdas_0_corte_nucleo", len(corte), "celdas 0_corte en el núcleo (418 × 11)", "ambas")
    fila("victimas_con_0_corte", corte.id_victima.nunique(), "víctimas del núcleo con alguna celda 0_corte", "ambas")
    fila("sin_nota_con_0_corte", corte[corte.id_victima.isin(sin)].id_victima.nunique(),
         "víctimas sin nota con alguna celda 0_corte", "ambas")
    fila("celdas_0_corte_en_sin_nota", corte.id_victima.isin(sin).sum(), "celdas 0_corte de las víctimas sin nota", "ambas")
    for mascara in ("base", "red"):
        D = C.copy()
        if mascara == "red":
            k = (D.medio == "heraldo") & (D.anio == "2024") & (D.fecha < FECHA_HERALDO)
            D.loc[k & ~D.codigo_celda.str.startswith("NA"), "codigo_celda"] = "NA_mascara_red"
        Ds = D[D.id_victima.isin(sin)]
        na_v = set(Ds[Ds.codigo_celda.str.startswith("NA")].id_victima)
        corte_v = set(Ds[Ds.codigo_celda == "0_corte"].id_victima)
        fila("cota_publicada", len(sin - na_v), "sin nota con once celdas observadas (0_corte como observada)", mascara)
        fila("cota_0_corte_sin_observar", len(sin - na_v - corte_v),
             "sin nota con once celdas observadas y resueltas (0_corte como sin observar)", mascara)
        fila("escenario7_publicado", len(sin - nuevos_x - na_v), "escenario 7 de 07_direccion_error (extremo inferior combinado)", mascara)
        fila("escenario7_0_corte", len(sin - nuevos_x - na_v - corte_v), "escenario 7 con 0_corte como sin observar", mascara)
        fila("escenario10_mas_sin_observar", len(sin - nuevos_x - titn - mm - na_v),
             "escenario 10 y además toda celda sin observar es nota", mascara)
        fila("escenario10_mas_sin_observar_y_0_corte", len(sin - nuevos_x - titn - mm - na_v - corte_v),
             "escenario 10, toda celda sin observar y todo 0_corte son nota", mascara)
        na = Ds[Ds.codigo_celda.str.startswith("NA")]
        fila("celdas_sin_observar_sin_nota", len(na), "celdas sin observar de las 64 víctimas sin nota", mascara)
        fila("victimas_sin_nota_con_sin_observar", na.id_victima.nunique(), "víctimas sin nota con alguna celda sin observar", mascara)
        for tipo, n in na.codigo_celda.value_counts().items():
            fila(f"tipo_{tipo}", n, f"celdas sin observar de las sin nota con código {tipo}", mascara)
        fila("sin_observar_heraldo", (na.medio == "heraldo").sum(), "de ellas, de El Heraldo", mascara)
        fila("sin_observar_heraldo_victimas", na[na.medio == "heraldo"].id_victima.nunique(), "víctimas sin nota con El Heraldo sin observar", mascara)
        fila("sin_observar_otros_medios", (na.medio != "heraldo").sum(), "de ellas, de los otros diez medios", mascara)
    T = pd.DataFrame(filas)
    T.to_csv(SAL / "k3_cota_ceros_por_corte.csv", index=False, encoding="utf-8")
    print(T.to_string(index=False))
    # por medio (son medios; el número exacto se publica)
    for mascara in ("base", "red"):
        D = C.copy()
        if mascara == "red":
            k = (D.medio == "heraldo") & (D.anio == "2024") & (D.fecha < FECHA_HERALDO)
            D.loc[k & ~D.codigo_celda.str.startswith("NA"), "codigo_celda"] = "NA_mascara_red"
        Ds = D[D.id_victima.isin(sin)]
        print(mascara, "sin observar por medio:", Ds[Ds.codigo_celda.str.startswith("NA")].groupby(["medio", "codigo_celda"]).size().to_dict())
        print(mascara, "0_corte por medio (64):", Ds[Ds.codigo_celda == "0_corte"].medio.value_counts().to_dict())


if __name__ == "__main__":
    main()
