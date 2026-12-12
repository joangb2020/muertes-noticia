# v3_03_escalera.py: V3, punto 3. Conteos por paso de la escalera para la tabla «escenarios acumulados de fuentes y
# búsqueda»: medios con algún par leído de las 64, pares leídos, pares con 1, de ellos de solo titular, en ventana por
# fecha de página, y víctimas que ganan nota. La parte descriptiva (estrategia, observabilidad, cota) va en RESULTADOS.md.
# Solo agregados con «<5». Uso: python -I -X utf8 v3_03_escalera.py
import pathlib, sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
AQUI = pathlib.Path(__file__).resolve().parent
MN = pathlib.Path(r"<raiz_de_trabajo>")
R = MN / "<carpeta_de_estudios>"
CR = MN / "articulo_2026-12" / "fuentes_externas" / "cruce"
B = MN / "02_datos" / "base_v12_ampliada"
rd = lambda p: pd.read_csv(p, dtype=str, keep_default_na=False)
pub = lambda n: "<5" if 1 <= int(n) <= 4 else str(int(n))
T = rd(R / "marco_ampliado" / "tipo_medio.csv").set_index("medio").tipo
V = rd(B / "victimas_v10.csv"); V = V[V.anio.isin(["2024", "2025"])]
S64 = set(V[V.sin_nota_nac == "1"].id_victima)
E = rd(AQUI / "v3_evidencia_LOCAL.csv")
VL = rd(AQUI / "v3_victimas_LOCAL.csv")
d6 = rd(CR / "marco_ampliado_2026-12-11" / "d6_codigos_finales.csv"); d6 = d6[d6.id_victima.isin(S64)]
e5 = rd(CR / "lectura_mediacloud_2026-12-11" / "e5_codigos_finales.csv"); e5 = e5[e5.id_victima.isin(S64)]
f8 = rd(R / "marco_ampliado" / "f08_codigos_finales.csv"); f8 = f8[f8.id_victima.isin(S64)]
P = rd(B / "pares_v10.csv"); preg = P[(P.capa == "regional") & P.id_victima.isin(S64)]
d6["dentro"] = d6.medio.map(T).eq("dentro del marco")
leidos = {"1": d6[d6.dentro], "2": d6[~d6.dentro], "3": e5, "4": preg, "5": f8}
fuente = {"1": "lectura GDELT (10 dic)", "2": "lectura GDELT (10 dic)", "3": "lectura Media Cloud (11 dic)", "4": "capa regional de la base",
          "5": "lectura del marco ampliado"}
filas = [{"paso": "0", "sin_nota": 64}]
sin = 64
for k in "12345":
    L = leidos[k]
    u = E[(E.fuente == fuente[k]) & (E.codigo == "1")]
    u = u[u.tipo_medio.eq("dentro del marco")] if k == "1" else (u[~u.tipo_medio.eq("dentro del marco")] if k == "2" else u)
    g = int((VL.paso_escalera == k).sum()); sin -= g
    filas.append({"paso": k, "medios_con_par_leido": L.medio.nunique(), "pares_leidos": len(L),
                  "pares_con_1": len(u), "con_1_solo_titular": pub((u.material == "solo titular").sum()),
                  "con_1_en_ventana_fecha_pagina": f"{(u.en_ventana == 'sí').sum()} de {len(u)}", "ganan": pub(g), "sin_nota": sin})
F = pd.DataFrame(filas)
F.to_csv(AQUI / "v3_03_escalera.csv", index=False)
print(F.to_string(index=False))
