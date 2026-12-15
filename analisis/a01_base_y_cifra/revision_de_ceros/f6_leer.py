# f6_leer.py: lectura de las candidatas nuevas con el protocolo del proyecto, sin red y sin escribir fuera de esta carpeta.
# Texto: el texto limpio del corpus v10 o de la caché de la v9 (como lo ve el lector B de la base) y, si no lo hay, el HTML
# de la caché web armado con el puente de ..\..\articulo_2026-12\fuentes_externas\cruce\marco_ampliado_2026-12-11\ma_comun.py
# (misma limpieza y regla de pago). Lector A de reglas (c03) en todos los pares; lector B (qwen3:8b, instrucción b_v3, tal
# cual) solo en los pares con el nombre en el cuerpo (al menos un apellido), como en la búsqueda ampliada de la base: los
# demás quedan con el código de A. La salida cruda de B va a b_crudo_LOCAL de esta carpeta.
# Grupos: S = candidatas de la muestra (f4); E = direcciones de catálogos externos sobre ceros que no eran candidatas (f2).
# Escribe f6_pares.csv (identificadores y códigos) y f6_mapa_LOCAL.csv (id_nota -> dirección). Imprime solo conteos.
import pathlib
import sys
import time

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
MN = pathlib.Path(r"<raiz_de_trabajo>")
AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(MN / "02_datos" / "scripts" / "codificacion_v10"))
import c04_codificador_B as c04  # noqa: E402

TEXTO_ORIGINAL = c04.texto_nota          # corpus v10 y caché v9, antes de que el puente lo redirija
sys.path.insert(0, str(MN / "articulo_2026-12" / "fuentes_externas" / "cruce" / "marco_ampliado_2026-12-11"))
import ma_comun as M  # noqa: E402

M.CRUDO_B = AQUI / "b_crudo_LOCAL"
V = M.cargar_victimas()
O = M.c03.Otras(V)

S = pd.read_csv(AQUI / "candidatas_LOCAL.csv", dtype=str, keep_default_na=False)
S["grupo"] = "S"
E = pd.read_csv(AQUI / "f2_nuevas_LOCAL.csv", dtype=str, keep_default_na=False)
E = E.rename(columns={"regla": "reglas_g"}).assign(grupo="E", caso="", fuente="catalogo_externo")
L = pd.concat([S, E[["caso", "id_victima", "medio", "anio", "id_nota", "url", "fuente", "reglas_g", "grupo"]]], ignore_index=True)
print("pares por leer:", len(L), "| por grupo:", L.grupo.value_counts().to_dict(), "| notas distintas:", L.id_nota.nunique())

fuente_txt, mapa = {}, []
for x in L.drop_duplicates("id_nota").itertuples():
    nota = TEXTO_ORIGINAL(x.id_nota)
    origen = "corpus"
    if nota is None:
        nota = M.nota_de_html(x.url, x.medio)
        origen = "cache_web"
    if nota is None:
        fuente_txt[x.id_nota] = "sin_texto"
        continue
    nota = dict(nota, id_nota=x.id_nota, medio=nota.get("medio") or x.medio)
    M.registrar(nota)
    fuente_txt[x.id_nota] = origen
    mapa.append({"id_nota": x.id_nota, "url": x.url, "medio": x.medio})
pd.DataFrame(mapa).to_csv(AQUI / "f6_mapa_LOCAL.csv", index=False)
L["origen_texto"] = L.id_nota.map(fuente_txt)
print("origen del texto:", L.drop_duplicates("id_nota").origen_texto.value_counts().to_dict())

filas = []
for r in L.itertuples():
    nota = M._TEXTOS.get(r.id_nota)
    if nota is None:
        filas.append({"id_nota": r.id_nota, "id_victima": r.id_victima, "codigo_A": "", "A_sin_texto": 1})
        continue
    vic = V.loc[r.id_victima]
    fp = pd.to_datetime(str(nota.get("fecha_publicacion") or "")[:10], errors="coerce")
    dem = int((fp - vic["fecha"]).days) if pd.notna(fp) else None
    filas.append({"id_nota": r.id_nota, "id_victima": r.id_victima, **M.c03.codificar_A(nota, vic, O), "A_sin_texto": 0,
                  "fecha_publicacion": str(fp.date()) if pd.notna(fp) else "", "demora_pagina": dem,
                  "texto_fuente": nota.get("fuente_texto", ""),
                  "palabras_cuerpo": sum(len(p["t"].split()) for p in nota.get("parrafos", []) if p.get("papel") == "cuerpo")})
A = pd.DataFrame(filas).drop_duplicates(["id_nota", "id_victima"])
A.to_csv(AQUI / "f6_A.csv", index=False)
A["nombre_en_cuerpo"] = (pd.to_numeric(A.A_tokens_fuertes, errors="coerce").fillna(0) >= 1).astype(int)
print("lector A:", A.codigo_A.value_counts().to_dict(), "| con el nombre (un apellido o más) en el texto:", int(A.nombre_en_cuerpo.sum()))

paraB = A[(A.nombre_en_cuerpo == 1) & (A.A_sin_texto == 0)][["id_nota", "id_victima"]]
t0 = time.time()
Bo = c04.correr(paraB.copy(), AQUI / "f6_B.csv", modelo="qwen3:8b", version="b_v3") if len(paraB) else pd.DataFrame(
    columns=["id_nota", "id_victima", "codigo_B"])
print(f"lector B: {len(paraB)} pares en {time.time() - t0:.0f} s")
R = L.merge(A, on=["id_nota", "id_victima"], how="left").merge(Bo, on=["id_nota", "id_victima"], how="left", suffixes=("", "_B"))
R["codigo_B"] = R.codigo_B.fillna("")
R.to_csv(AQUI / "f6_pares.csv", index=False)
print(pd.crosstab(R.codigo_A.fillna(""), R.codigo_B))
