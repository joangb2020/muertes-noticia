"""Conteos para frases concretas del documento (núcleo 2024 y 2025, once medios).

1. Colombia Informa: víctimas con nota en ese medio y cuántas sin nota en los cinco comerciales nacionales; víctimas
   con nota solo en independientes y su contraste con el nulo (de ``v2_03_contrastes.csv``, nulo de lazos); aristas
   exactas de Verdad Abierta y Las2orillas (son medios: el número exacto se publica).
2. Tamaños de efecto: observado, media del nulo y razón para cercanía y homofilia por hecho y por región.
3. Hechos colectivos: cuántos, víctimas, pares, composición por tamaño, pares del mayor, coincidencia de filas con y
   sin el mayor (pares con patrón idéntico en las celdas observadas en los dos), por año.
4. PDET: conteos, diferencia en puntos y su intervalo con las cotas de identificación (dos convenciones de 0_corte).
5. Lista: filas de la lista de origen en 2024 y 2025 y duplicados retirados (lee la tabla de trabajo de la lista,
   ``MN_LISTA_TRABAJO``, que no se distribuye; solo cuenta filas); fecha de consulta registrada en la base.
6. Red: NODF entre víctimas con las 418 víctimas (incluidas las de grado cero) con ``analisis/comun/nodf.py``;
   modularidad y asortatividad observadas, media del nulo, p y z; departamentos de cada macrorregión.
7. Ventana de búsqueda: cifra central con ventanas más cortas que [t - 3, t + 21], desde los días de cada par con
   código final 1.

Máscara de la red (El Heraldo de 2024 antes del 6 de septiembre sin observar) en 3 y 6; la cifra central y PDET usan
la de la base, como el documento. Casillas de víctimas de 1 a 4 como «<5».
Salida: ``resultados/sensibilidad/k6_conteos_frases.csv`` (medida, valor, descripción).
Uso: python -I -X utf8 analisis/a10_sensibilidad/06_conteos_frases.py
"""

from __future__ import annotations

import itertools
import os
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "comun"))
from nodf import _aportes, nodf  # noqa: E402
from rutas import ANALISIS, BASE, RESULTADOS  # noqa: E402

M11 = ["espectador", "caracol", "infobae", "blu", "cambio", "heraldo", "vanguardia", "lasilla", "las2orillas",
       "colombiainforma", "verdadabierta"]
COMERCIALES = ["espectador", "caracol", "infobae", "blu", "cambio"]
INDEPENDIENTES = ["lasilla", "las2orillas", "colombiainforma", "verdadabierta"]
FECHA_HERALDO = "2024-09-06"
FILAS: list[tuple[str, str, str]] = []


def pon(medida: str, valor, descripcion: str, victimas: bool = True) -> None:
    """Agrega una fila; si cuenta víctimas, 1 a 4 se escribe «<5»."""
    if victimas and isinstance(valor, int) and 1 <= valor <= 4:
        valor = "<5"
    FILAS.append((medida, str(valor), descripcion))


def main() -> None:
    """Calcula y escribe."""
    V = pd.read_csv(BASE / "victimas_v10.csv", dtype=str, keep_default_na=False)
    V = V[V.anio.isin(["2024", "2025"])].reset_index(drop=True)
    C = pd.read_csv(BASE / "celdas_v10.csv", dtype=str, keep_default_na=False)
    C = C[(C.anio.isin(["2024", "2025"])) & (C.capa == "nacional") & (C.medio.isin(M11))]
    cod = C.pivot(index="id_victima", columns="medio", values="codigo_celda").reindex(index=V.id_victima, columns=M11)
    Yb = cod.apply(lambda s: s.map(lambda c: 1.0 if c == "1" else (0.0 if c.startswith("0") else float("nan"))))
    Yr = Yb.copy()
    k = ((V.anio == "2024") & (V.fecha < FECHA_HERALDO)).values
    Yr.loc[k, "heraldo"] = float("nan")
    assert int((Yb == 1).sum().sum()) == 1075 and int((Yr == 1).sum().sum()) == 1042
    con = pd.read_csv(ANALISIS / "a02_red" / "nulo_lazos" / "tablas" / "v2_03_contrastes.csv")
    lz = con[con.nulo == "lz_emp"].set_index("id")

    # 1. Colombia Informa e independientes
    ci = Yb["colombiainforma"] == 1
    pon("ci_victimas_con_nota", int(ci.sum()), "víctimas con nota en Colombia Informa")
    sin_com = (Yb[COMERCIALES] == 1).sum(axis=1) == 0
    pon("ci_sin_comerciales", int((ci & sin_com).sum()), "de ellas, sin nota en ninguno de los cinco comerciales nacionales")
    sin_otro = (Yb[[m for m in M11 if m != "colombiainforma"]] == 1).sum(axis=1) == 0
    pon("ci_solo_ci", int((ci & sin_otro).sum()), "de ellas, con nota solo en Colombia Informa")
    solo_ind = ((Yr[INDEPENDIENTES] == 1).sum(axis=1) > 0) & ((Yr[[m for m in M11 if m not in INDEPENDIENTES]] == 1).sum(axis=1) == 0)
    pon("solo_independientes_obs", int(solo_ind.sum()), "víctimas con nota solo en independientes (máscara de la red)")
    pon("solo_independientes_nulo_media", f"{lz.loc['alt_v', 'nulo_media']:.2f}", "media del nulo de lazos", False)
    pon("solo_independientes_p", f"{lz.loc['alt_v', 'p']:.4f}", "p de dos colas, nulo de lazos", False)
    for m in ("verdadabierta", "las2orillas", "lasilla", "colombiainforma"):
        pon(f"aristas_{m}", int((Yb[m] == 1).sum()), f"aristas de {m} en el núcleo (medio; número exacto)", False)

    # 2. tamaños de efecto
    for i, nom in (("cercania", "cercanía regional"), ("hom_hecho", "homofilia por hecho"), ("hom_region", "homofilia por región")):
        o, mu = lz.loc[i, "observado"], lz.loc[i, "nulo_media"]
        pon(f"efecto_{i}", f"{o:.6g} frente a {mu:.6g}; razón {o / mu:.3f}; z {lz.loc[i, 'z']:.2f}", f"{nom}: observado, media del nulo de lazos, razón, z", False)

    # 3. hechos colectivos (máscara de la red)
    O = ~Yr.isna()
    tam = V.groupby("id_hecho").size()
    col = tam[tam > 1]
    pon("hechos_colectivos", int(len(col)), "hechos con dos o más víctimas", False)
    pon("victimas_en_colectivos", int(col.sum()), "víctimas en esos hechos")
    pon("pares_en_colectivos", int((col * (col - 1) // 2).sum()), "pares de víctimas del mismo hecho", False)
    for t, n in col.value_counts().sort_index().items():
        pon(f"colectivos_de_{t}", int(n), f"hechos colectivos de {t} víctimas", False)
    mayor = col.idxmax()
    pon("pares_del_mayor", int(col.max() * (col.max() - 1) // 2), f"pares que aporta el mayor ({int(col.max())} víctimas)", False)

    def coincidencias(hechos) -> tuple[int, int]:
        tot = igual = 0
        for h in hechos:
            idx = list(V.index[V.id_hecho == h])
            for a, b in itertools.combinations(idx, 2):
                ok = O.iloc[a] & O.iloc[b]
                tot += 1
                igual += bool((Yr.iloc[a][ok] == Yr.iloc[b][ok]).all())
        return igual, tot

    i1, t1 = coincidencias(col.index)
    i2, t2 = coincidencias([h for h in col.index if h != mayor])
    pon("coincidencia_todos", f"{i1} de {t1}", "pares con patrón observado idéntico, todos los hechos colectivos", False)
    pon("coincidencia_sin_mayor", f"{i2} de {t2}", "lo mismo sin el hecho más grande", False)
    for an in ("2024", "2025"):
        hs = [h for h in col.index if (V[V.id_hecho == h].anio == an).all()]
        ia, ta = coincidencias(hs)
        pon(f"colectivos_{an}", f"{len(hs)} hechos, {ta} pares, {ia} idénticos", f"hechos colectivos de {an}", False)

    # 4. PDET (máscara de la base; cotas con 0_corte observada y sin observar)
    t = pd.read_csv(BASE.parent / "territorio" / "covariables_municipio.csv", dtype=str, keep_default_na=False)
    t["clave"] = t.divipola_mpio.str.replace(r"\.0$", "", regex=True).str.zfill(5)
    pdet = V.divipola_mpio.str.replace(r"\.0$", "", regex=True).str.zfill(5).map(t.set_index("clave").pdet)
    pdet = pdet.fillna("").str.replace(r"\.0$", "", regex=True)
    pon("pdet_sin_dato", int((~pdet.isin(["0", "1"])).sum()), "víctimas sin dato PDET")
    unos = (Yb == 1).sum(axis=1).values
    na = Yb.isna().sum(axis=1).values
    corte = (cod == "0_corte").sum(axis=1).values
    if pdet is not None:
        for g, nom in (("1", "PDET"), ("0", "no PDET")):
            s = (pdet == g).values
            n, sn = int(s.sum()), int((s & (unos == 0)).sum())
            c28, c24 = int((s & (unos == 0) & (na == 0)).sum()), int((s & (unos == 0) & (na == 0) & (corte == 0)).sum())
            pon(f"pdet_{g}", f"{sn} de {n}; cota {c28} (con 0_corte sin observar: {c24})", f"{nom}: sin nota, víctimas, cota inferior", False)
            if g == "1":
                a = (sn, n, c28, c24)
            else:
                b = (sn, n, c28, c24)
        dif = 100 * (a[0] / a[1] - b[0] / b[1])
        lo, hi = 100 * (a[2] / a[1] - b[0] / b[1]), 100 * (a[0] / a[1] - b[2] / b[1])
        lo2, hi2 = 100 * (a[3] / a[1] - b[0] / b[1]), 100 * (a[0] / a[1] - b[3] / b[1])
        pon("pdet_diferencia", f"{dif:.1f} puntos; con las cotas {lo:.1f} a {hi:.1f}; con 0_corte sin observar {lo2:.1f} a {hi2:.1f}",
            "diferencia de porcentajes sin nota (PDET menos no PDET) y su intervalo de identificación", False)

    # 5. lista de origen
    ruta = os.environ.get("MN_LISTA_TRABAJO", "")
    if ruta and Path(ruta).exists():
        L = pd.read_csv(Path(ruta) / "victimas_todas_filas.csv", dtype=str, keep_default_na=False)
        L = L[L.anio.isin(["2024", "2025"])]
        pon("lista_filas_2024_2025", int(len(L)), "filas de la lista de origen (líderes y firmantes) en 2024 y 2025", False)
        pon("lista_por_tipo", "; ".join(f"{k} {v}" for k, v in L.tipo.value_counts().items()), "filas por tipo", False)
        pon("lista_duplicados", int((L.duplicado_de != "").sum()), "filas retiradas por duplicado (líder repetido como firmante)", False)
        pon("lista_quedan", int((L.duplicado_de == "").sum()), "personas tras unir duplicados", False)
    pon("fecha_consulta", "; ".join(f"{k}: {v}" for k, v in V.fecha_consulta.value_counts().items()), "fecha de consulta registrada en la base (víctimas)", False)

    # 6. red
    Z = Yr.fillna(0).values.T.astype(int)  # medios por víctimas
    r2 = nodf(Z.tolist())                       # nodf.py quita las columnas vacías: es el NODF de las víctimas con nota
    pon("nodf_con_nota", f"entre víctimas {r2['nodf_col']:.2f}; total {r2['nodf']:.2f}; entre medios {r2['nodf_fil']:.2f}",
        "NODF de la convención del repositorio (sin víctimas de grado cero)", False)
    # con las 418 en el denominador: las de grado cero no aportan, pero sus pares cuentan
    s_col, _ = _aportes([list(c) for c in Z.T])
    s_fil, n_fil = _aportes([list(f) for f in Z])
    n418 = Z.shape[1] * (Z.shape[1] - 1) // 2
    pon("nodf_418", f"entre víctimas {s_col / n418 * 100 / 100:.2f}; total {(s_col + s_fil) / (n418 + n_fil):.2f}",
        "NODF si entraran las 418 víctimas (las de grado cero cuentan en el denominador)", False)
    for i, nom in (("modularidad", "modularidad de Barber (Louvain, mejor de cinco)"), ("asort_v", "asortatividad de grado, víctima")):
        x = lz.loc[i]
        pon(f"red_{i}", f"observado {x.observado:.4f}; nulo {x.nulo_media:.4f} (DE {x.nulo_de:.4f}); z {x.z:.2f}; p {x.p:.4f}", nom, False)
    for reg, g in V.groupby("region"):
        pon(f"macrorregion_{reg}", ", ".join(sorted(g.departamento.unique())), f"departamentos con víctimas en {reg} ({len(g)} víctimas)", False)

    # 7. ventana
    P = pd.read_csv(BASE / "pares_v10.csv", dtype=str, keep_default_na=False)
    N = P[(P.anio.isin(["2024", "2025"])) & (P.capa == "nacional") & (P.medio.isin(M11)) & (P.codigo_final == "1")].copy()
    N["d"] = pd.to_numeric(N.dias_desde_hecho, errors="coerce")
    N = N[N.fuera_ventana != "1"]
    for a, b in ((-3, 21), (0, 21), (-3, 14), (-3, 7), (0, 7)):
        u = N[((N.d >= a) & (N.d <= b)) | N.d.isna()].groupby("id_victima").size()   # sin días: se conservan
        sn = int((~V.id_victima.isin(u.index)).sum())
        pon(f"ventana_{a}_{b}", sn, f"víctimas sin nota con la ventana [t{a:+d}, t{b:+d}]", False)
    pon("ventana_pares_sin_dias", int(N.d.isna().sum()), "pares con código 1 sin días desde el hecho", False)

    T = pd.DataFrame(FILAS, columns=["medida", "valor", "descripcion"])
    out = RESULTADOS / "sensibilidad"
    out.mkdir(parents=True, exist_ok=True)
    T.to_csv(out / "k6_conteos_frases.csv", index=False, encoding="utf-8")
    print(T.to_string(index=False))


if __name__ == "__main__":
    main()
