# f00_explorar.py: exploración de solo conteos de las lecturas previas (d6 y e5) para las 64 víctimas sin nota del núcleo.
# No escribe nada. Imprime solo conteos e identificadores internos de medio.
import pathlib
import sys

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
MN = pathlib.Path(r"<raiz_de_trabajo>")
CR = MN / "articulo_2026-12" / "fuentes_externas" / "cruce"
BASE = MN / "02_datos" / "base_v12_ampliada"
v = pd.read_csv(BASE / "victimas_v10.csv", dtype=str, keep_default_na=False)
print("columnas victimas:", list(v.columns))
nuc = v[v.anio.isin(["2024", "2025"])]
print("núcleo:", len(nuc), "| sin nota:", int((nuc.sin_nota_nac == "1").sum()))
sn = set(nuc[nuc.sin_nota_nac == "1"].id_victima)
d6 = pd.read_csv(CR / "marco_ampliado_2026-12-11" / "d6_codigos_finales.csv", dtype=str, keep_default_na=False)
e5 = pd.read_csv(CR / "lectura_mediacloud_2026-12-11" / "e5_codigos_finales.csv", dtype=str, keep_default_na=False)
print("d6:", len(d6), d6.grupo.value_counts().to_dict(), d6.codigo_final.value_counts().to_dict())
print("d6 fuente_codigo:", d6.fuente_codigo.value_counts().to_dict(), "| texto_fuente:", d6.texto_fuente.value_counts().to_dict())
a = d6[d6.id_victima.isin(sn)]
print("d6 sobre las 64:", len(a), "pares,", a.id_victima.nunique(), "víctimas; con 1:", a[a.codigo_final == "1"].id_victima.nunique())
print(pd.crosstab(a.medio, a.codigo_final).to_string())
print("d6 regla x código (64):", pd.crosstab(a.regla, a.codigo_final).to_dict())
b = e5[e5.id_victima.isin(sn)]
print("e5 sobre las 64:", len(b), "pares,", b.id_victima.nunique(), "víctimas; con 1:", b[b.codigo_final == "1"].id_victima.nunique())
print(pd.crosstab(b.medio, b.codigo_final).to_string())
print("e5 fuente x código:", pd.crosstab(b.fuente, b.codigo_final).to_dict())
print("e5 X o M (64):", b[b.codigo_final.isin(["X", "M"])][["id_victima", "medio", "regla", "texto_fuente", "palabras_cuerpo"]].to_string())
print("d6 X (64):", a[a.codigo_final == "X"][["id_victima", "medio", "regla", "texto_fuente", "palabras_cuerpo"]].to_string())
L = pd.read_csv(CR / "lectura_mediacloud_2026-12-11" / "e2_bajadas_LOCAL.csv", dtype=str, keep_default_na=False)
Ln = L[L.id_caso.isin(sn) & (L.ya_codificado == "0")]
print("e2 lista sobre las 64 por http:", Ln.http.value_counts().to_dict(), "| víctimas:", Ln.id_caso.nunique())
print("e2 no bajados (64) por medio:", Ln[Ln.http != "200"].groupby(["medio", "http"]).size().to_dict())
sincu = b[b.palabras_cuerpo.astype(int) == 0]
print("e5 sin cuerpo (64):", len(sincu), sincu.medio.value_counts().to_dict(), sincu.codigo_final.value_counts().to_dict())
