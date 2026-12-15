# v3_00_explorar.py: conteos de partida para V3 (solo lectura de insumos; imprime solo conteos).
import pathlib, sys
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
MN = pathlib.Path(r"<raiz_de_trabajo>")
R = MN / "<carpeta_de_estudios>"
CR = MN / "articulo_2026-12" / "fuentes_externas" / "cruce"
B = MN / "02_datos" / "base_v12_ampliada"
rd = lambda p: pd.read_csv(p, dtype=str, keep_default_na=False)
d6 = rd(CR / "marco_ampliado_2026-12-11" / "d6_codigos_finales.csv")
pp = rd(CR / "marco_ampliado_2026-12-11" / "propuesta_pares_LOCAL.csv")
e5 = rd(CR / "lectura_mediacloud_2026-12-11" / "e5_codigos_finales.csv")
f8 = rd(R / "marco_ampliado" / "f08_codigos_finales.csv")
for n, D in (("d6", d6), ("pp", pp), ("e5", e5), ("f8", f8)):
    print("==", n, len(D))
    for c in ("codigo_final", "fuente_codigo", "texto_fuente", "grupo", "tanda", "origen", "fuente", "catalogo", "primera_lectura"):
        if c in D:
            print("  ", c, D[c].value_counts().to_dict())
print("d6 y pp mismas claves:", set(zip(d6.id_nota, d6.id_victima)) == set(zip(pp.id_nota, pp.id_victima)))
cel = rd(B / "celdas_v10.csv")
c = cel[cel.anio.isin(["2024", "2025"])]
print(pd.crosstab(c.marco, c.codigo_celda))
print("regional alcance:", c[c.marco == "regional"].alcance.value_counts().to_dict())
print("regional n_amp>0:", (pd.to_numeric(c[c.marco == "regional"].n_amp, errors="coerce") > 0).sum(),
      "| once n_amp>0:", (pd.to_numeric(c[c.marco == "once medios"].n_amp, errors="coerce") > 0).sum())
print("regional lectura_dirigida:", c[c.marco == "regional"].lectura_dirigida.value_counts().to_dict())
print("once lectura_dirigida:", c[c.marco == "once medios"].lectura_dirigida.value_counts().to_dict())
print("regional fuente_codigo:", c[c.marco == "regional"].fuente_codigo.value_counts().to_dict())
print("once fuente_codigo:", c[c.marco == "once medios"].fuente_codigo.value_counts().to_dict())
print("medios por marco:", c.groupby("marco").medio.unique().to_dict())
P = rd(B / "pares_v10.csv")
p = P[P.anio.isin(["2024", "2025"])]
for capa in ("nacional", "regional"):
    q = p[p.capa == capa]
    print("== pares capa", capa, len(q))
    for col in ("regla", "prioridad", "prioridad_ampliada", "leida", "fuente_texto", "fuente_fecha", "fuera_ventana", "confirmacion",
                "fuente_codigo", "codigo_final", "lectura_dirigida", "lectura_ampliada", "tipo"):
        print("  ", col, q[col].value_counts().head(15).to_dict())
    print("   B leído:", (q.codigo_B != "").sum(), "| adjudicado:", (q.codigo_adjudicado != "").sum())
med = rd(B / "medios_v10.csv")
print(med[["medio", "capa", "tipo", "marco", "alcance", "criterio_alcance"]].to_string())
