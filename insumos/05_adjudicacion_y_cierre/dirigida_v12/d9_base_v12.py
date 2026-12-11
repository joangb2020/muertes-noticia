# d9_base_v12.py: construye la base con la lectura dirigida en carpeta propia, la marca y la compara con la cerrada. Sin red.
#   1. d3_base.correr(salida): c07b de los diez grupos y f5_base.py tal cual (misma verdad.py, mismo corte, misma regla de pago),
#      escribiendo en <salida> (por defecto 02_datos\base_v12_dirigida\). Los archivos conservan sus nombres (celdas_v10.csv, ...).
#   2. Marca de procedencia (las celdas de la lectura dirigida se eligieron por su resultado: víctimas sin ninguna nota; sus tasas
#      por medio NO se comparan con las del resto):
#        celdas_v10.csv   lectura_dirigida = "bloque_B" (cero del corte de una víctima sin ninguna nota: se bajaron sus ampliadas),
#                         "bloque_D" (celda pendiente de una de esas víctimas), "titular_laopinion" (celda regional de La Opinión
#                         leída ahora con el titular recuperado de la caché; esta NO se eligió por su resultado) o vacío;
#                         n_leidos_dirigida, n_adjudicados_dirigida, codigo_celda_cerrada y z_corte_cerrada.
#        pares_v10.csv    lectura_dirigida (mismo valor, solo en los pares leídos o releídos en esta tanda) y adj_dirigida.
#        victimas_v10.csv victima_lectura_dirigida = 1 en las 77 víctimas del conjunto; sin_nota_nac_cerrada.
#   3. comparacion_cerrada.csv (una fila por celda que cambia de código o de z_corte) y comparacion_cerrada_resumen.json; controles:
#      ninguna celda cambia fuera de las marcadas, ningún par leído en el cierre cambia de código final (salvo La Opinión) y
#      ninguna adjudicación sobre texto vacío sigue contando.
#   4. LEEME.md corto y MANIFIESTO.json (SHA-256, bytes y filas).
# Uso: python -I d9_base_v12.py [--salida <carpeta>] [--prueba]     (--prueba: antes de adjudicar; lo dice en el LEEME y el manifiesto)
import sys, json, hashlib, pathlib, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import dv_comun as dv
import d3_base

salida = pathlib.Path(sys.argv[sys.argv.index("--salida") + 1]) if "--salida" in sys.argv else dv.DATOS / "base_v12_dirigida"
prueba = "--prueba" in sys.argv
if not prueba and (salida / "MANIFIESTO.json").exists():
    sys.exit(f"{salida} ya tiene manifiesto: no se pisa (bórrela o use otra carpeta)")
d3_base.correr(salida)

lee = lambda f: pd.read_csv(f, dtype=str, keep_default_na=False)
K = ["id_victima", "medio", "anio", "capa"]
Z = lee(salida / "celdas_v10.csv"); Z0 = lee(dv.CERRADA / "celdas_v10.csv")
P = lee(salida / "pares_v10.csv"); P0 = lee(dv.CERRADA / "pares_v10.csv")
CD = lee(dv.DIRIGIDA / "celdas_dirigida.csv")
LD = lee(dv.DIRIGIDA / "pares_leidos_dirigida.csv")
LO = lee(dv.DIRIGIDA / "pares_laopinion.csv")
freg = dv.COD / "adjudicacion_clave" / "dirigida_registro.csv"
REG = lee(freg) if freg.exists() else pd.DataFrame(columns=["par"])

# ---------------------------------------------------------------------------------- marca en pares
marca_par = {(a, b): "bloque_" + c for a, b, c in zip(LD.id_nota, LD.id_victima, LD.bloque)}
marca_par.update({(a, b): "titular_laopinion" for a, b in zip(LO.id_nota, LO.id_victima)})
P["lectura_dirigida"] = [marca_par.get((a, b), "") for a, b in zip(P.id_nota, P.id_victima)]
P["adj_dirigida"] = P.adj_par.isin(set(REG.par)) & (P.adj_par != "")
P.to_csv(salida / "pares_v10.csv", index=False, encoding="utf-8")

# ---------------------------------------------------------------------------------- marca en celdas
marca_cel = {(a, b, c, "nacional"): "bloque_" + d for a, b, c, d in zip(CD.id_victima, CD.medio, CD.anio, CD.bloque)}
marca_cel.update({(a, b, c, "regional"): "titular_laopinion" for a, b, c in zip(LO.id_victima, LO.medio, LO.anio)})
Z["lectura_dirigida"] = [marca_cel.get(k, "") for k in zip(Z.id_victima, Z.medio, Z.anio, Z.capa)]
g = P[P.lectura_dirigida != ""].groupby(K)
Z = Z.merge(g.size().rename("n_leidos_dirigida").reset_index(), on=K, how="left")
Z = Z.merge(P[P.adj_dirigida].groupby(K).size().rename("n_adjudicados_dirigida").reset_index(), on=K, how="left")
for c in ("n_leidos_dirigida", "n_adjudicados_dirigida"):
    Z[c] = Z[c].fillna(0).astype(int)
Z = Z.merge(Z0[K + ["codigo_celda", "z_corte"]].rename(columns={"codigo_celda": "codigo_celda_cerrada", "z_corte": "z_corte_cerrada"}), on=K, how="left")
assert len(Z) == len(Z0) and Z.codigo_celda_cerrada.notna().all(), "las celdas de la base nueva no son las de la cerrada"
Z.to_csv(salida / "celdas_v10.csv", index=False, encoding="utf-8")

V = lee(salida / "victimas_v10.csv"); V0 = lee(dv.CERRADA / "victimas_v10.csv")
V["victima_lectura_dirigida"] = V.id_victima.isin(set(CD.id_victima)).astype(int)
V = V.merge(V0[["id_victima", "sin_nota_nac"]].rename(columns={"sin_nota_nac": "sin_nota_nac_cerrada"}), on="id_victima", how="left")
V.to_csv(salida / "victimas_v10.csv", index=False, encoding="utf-8")

# ---------------------------------------------------------------------------------- comparación celda a celda con la cerrada
Z["cambia"] = (Z.codigo_celda != Z.codigo_celda_cerrada) | (Z.z_corte != Z.z_corte_cerrada)
D = Z[Z.cambia][K + ["marco", "codigo_celda_cerrada", "codigo_celda", "z_corte_cerrada", "z_corte", "lectura_dirigida", "n_leidos_dirigida",
                     "n_adjudicados_dirigida", "n_sin_leer", "n_x", "n_desacuerdo"]]
D.to_csv(salida / "comparacion_cerrada.csv", index=False, encoding="utf-8")


def cifras(z, col):
    out = {}
    for (a, m), g in z.groupby(["anio", "marco"]):
        vv = g.groupby("id_victima")[col].apply(lambda s: (s == "1").any())
        out[f"{a} {m}"] = {"celdas": len(g), "unos": int((g[col] == "1").sum()), "ceros": int(g[col].str.startswith("0").sum()),
                           "NA": int(g[col].str.startswith("NA").sum()), "victimas": len(vv), "victimas_sin_ningun_1": int((~vv).sum()),
                           "pct_sin_ningun_1": round(100 * float((~vv).mean()), 1)}
    return out


nuc = Z[Z.anio.isin(dv.ANIOS) & (Z.marco == "once medios")]
v1 = nuc.groupby("id_victima").apply(lambda g: pd.Series({"antes": (g.codigo_celda_cerrada == "1").any(), "ahora": (g.codigo_celda == "1").any(),
                                                           "anio": g.anio.iloc[0]}), include_groups=False)
Pk = P.merge(P0[["id_nota", "id_victima", "anio", "capa", "leida", "codigo_final", "fuente_codigo"]], on=["id_nota", "id_victima", "anio", "capa"],
             how="outer", suffixes=("", "_cerrada"), indicator=True)
leidos0 = Pk[(Pk._merge == "both") & (Pk.leida_cerrada == "1") & (Pk.lectura_dirigida != "titular_laopinion")]
lo_p = P[P.lectura_dirigida == "titular_laopinion"]
marc = P[P.lectura_dirigida != ""]
res = {
    "fecha": dt.datetime.now().isoformat(timespec="seconds"), "antes_de_adjudicar": prueba,
    "celdas": len(Z), "celdas_marcadas": Z[Z.lectura_dirigida != ""].lectura_dirigida.value_counts().to_dict(),
    "celdas_que_cambian": len(D),
    "cambios_por_marca": {m: {f"{a} a {b}": int(n) for (a, b), n in g.groupby(["codigo_celda_cerrada", "codigo_celda"]).size().items()}
                          for m, g in D.assign(lectura_dirigida=D.lectura_dirigida.replace("", "SIN MARCA (revisar)")).groupby("lectura_dirigida")},
    "cambios_a_1_por_medio": D[(D.codigo_celda == "1")].groupby(["lectura_dirigida", "medio"]).size().rename("n").reset_index().to_dict(orient="records"),
    "celdas_marcadas_por_codigo": {m: g.codigo_celda.value_counts().to_dict() for m, g in Z[Z.lectura_dirigida != ""].groupby("lectura_dirigida")},
    "control_celdas_que_cambian_sin_marca": int((D.lectura_dirigida == "").sum()),
    "control_pares_solo_en_una_base": int((Pk._merge != "both").sum()),
    "control_pares_leidos_en_el_cierre_que_cambian_de_codigo_final": int((leidos0.codigo_final != leidos0.codigo_final_cerrada).sum()),
    "control_laopinion_con_adjudicacion_sobre_texto_vacio": int(((lo_p.fuente_codigo == "adjudicado") & ~lo_p.adj_par.str.contains("_dirigida_")).sum()),
    "pares_marcados": {m: {"pares": len(g), "codigo_final": g.codigo_final.replace("", "(sin código)").value_counts().to_dict(),
                           "fuente_codigo": g.fuente_codigo.replace("", "(sin leer)").value_counts().to_dict()} for m, g in marc.groupby("lectura_dirigida")},
    "desacuerdos_pendientes_en_pares_marcados": int((marc.fuente_codigo == "pendiente_adjudicacion").sum()),
    "victimas_2024_2025_once_medios": {a: {"victimas": len(g), "sin_ninguna_nota_cerrada": int((~g.antes).sum()), "sin_ninguna_nota_ahora": int((~g.ahora).sum()),
                                           "pasan_a_tener_nota": int((~g.antes & g.ahora).sum()), "pierden_la_nota": int((g.antes & ~g.ahora).sum())}
                                       for a, g in v1.groupby("anio")},
    "cerrada": cifras(Z, "codigo_celda_cerrada"), "nueva": cifras(Z, "codigo_celda"),
}
(salida / "comparacion_cerrada_resumen.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")

# ---------------------------------------------------------------------------------- LEEME y manifiesto
c = res["cerrada"]; n = res["nueva"]
fila = lambda a: (f"| {a} | {c[a + ' once medios']['unos']} | {n[a + ' once medios']['unos']} | {c[a + ' once medios']['victimas_sin_ningun_1']} "
                  f"({c[a + ' once medios']['pct_sin_ningun_1']} %) | {n[a + ' once medios']['victimas_sin_ningun_1']} ({n[a + ' once medios']['pct_sin_ningun_1']} %) |")
txt = f"""# Base v12 con lectura dirigida, 2022 a 2026

Proyecto "¿Qué muertes son noticia?" (Redes, 2026-II). {'PRUEBA ANTES DE ADJUDICAR: no usar para cifras. ' if prueba else ''}Construida el {dt.date.today().isoformat()} con `02_datos\\scripts\\dirigida_v12\\d9_base_v12.py`. Bitácora: `02_datos\\bitacoras\\dirigida_v12_2026-12-03.md`.

**No publicar ni empaquetar** (identificadores y atributos de la lista de Indepaz). Sin nombres, URL ni texto de notas.

Es la base cerrada de la v10 (`02_datos\\base_v10_cerrada\\`, que queda intacta) más dos lecturas, con el mismo instrumento (reglas, modelo de lenguaje local `qwen3:8b` con la instrucción `b_v3` y adjudicador), la misma `verdad.py`, el mismo corte y la misma regla de pago. Los archivos conservan sus nombres.

1. **Lectura dirigida** (autorizada por Joan el 3 de diciembre de 2026). De las 77 víctimas de 2024 y 2025 sin ninguna nota en los once medios se bajaron las candidatas ya identificadas que nunca se habían descargado: las ampliadas sin leer de sus 380 ceros del corte (bloque B) y las candidatas de sus 10 celdas pendientes (bloque D).
2. **Titular de La Opinión.** Las 121 notas de pago de La Opinión (capa regional) tenían titular y entradilla vacíos; se recuperaron del HTML guardado y sus pares se volvieron a codificar con la regla de pago (solo titular y entradilla).

## Marca de procedencia

Las celdas de la lectura dirigida **se eligieron por su resultado** (víctimas sin ninguna nota). Sirven para la cota; sus tasas por medio no se comparan con las del resto de celdas, que no recibieron esa lectura.

- `celdas_v10.csv`: `lectura_dirigida` vale `bloque_B`, `bloque_D`, `titular_laopinion` o vacío; `n_leidos_dirigida`, `n_adjudicados_dirigida`, `codigo_celda_cerrada` y `z_corte_cerrada` (lo que la celda era en la base cerrada).
- `pares_v10.csv`: `lectura_dirigida` (en los pares leídos o releídos en esta tanda) y `adj_dirigida`.
- `victimas_v10.csv`: `victima_lectura_dirigida` (las 77) y `sin_nota_nac_cerrada`.
- `comparacion_cerrada.csv`: una fila por celda que cambia; `comparacion_cerrada_resumen.json`: conteos y controles.

## Qué cambia frente a la cerrada (once medios)

| Año | Unos, cerrada | Unos, nueva | Sin ninguna nota, cerrada | Sin ninguna nota, nueva |
|---|---|---|---|---|
{fila('2024')}
{fila('2025')}

Celdas que cambian: {len(D)} de {len(Z)}; fuera de las marcadas, {res['control_celdas_que_cambian_sin_marca']}. Pares leídos en el cierre que cambian de código final (sin contar La Opinión): {res['control_pares_leidos_en_el_cierre_que_cambian_de_codigo_final']}. Los años 2022, 2023 y 2026 del marco nacional no cambian.
"""
(salida / "LEEME.md").write_text(txt, encoding="utf-8")
archivos = []
for f in sorted(salida.iterdir()):
    if not f.is_file() or f.name == "MANIFIESTO.json":
        continue
    b = f.read_bytes()
    d = {"archivo": f.name, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}
    if f.suffix == ".csv":
        d["filas"] = max(b.count(b"\n") - 1, 0)
    archivos.append(d)
m = {"base": "v12 con lectura dirigida, 2022 a 2026" + (" (PRUEBA antes de adjudicar)" if prueba else ""),
     "proyecto": "¿Qué muertes son noticia? (Redes, 2026-II)", "fecha": dt.datetime.now().isoformat(timespec="seconds"),
     "parte_de": {"base": "02_datos/base_v10_cerrada", "sha256_de_su_manifiesto": dv.sha256(dv.CERRADA / "MANIFIESTO.json")},
     "construida_con": ["02_datos/scripts/dirigida_v12/ (d1 a d9; envoltorios de c07, c07d, c12, c04, c06, c07b, f2, f4 y f5 sin editarlos)",
                        "02_datos/scripts/cierre_v10/base_comun.py y f5_base.py", "02_datos/scripts/instrumento_v10/verdad.py"],
     "codificacion": "automática: reglas (A), qwen3:8b local por Ollama con instrucción b_v3 huella 297fab8f1f y modelo 500a1f067a9f (B), "
                     "un modelo de lenguaje como adjudicador (identificador en METODO.md); ninguna lectura humana",
     "marca_de_procedencia": "celdas_v10.csv, columna lectura_dirigida (bloque_B, bloque_D, titular_laopinion)",
     "distribucion": "NO publicar ni empaquetar: identificadores y atributos derivados de la lista de Indepaz, que no se redistribuye",
     "archivos": archivos}
(salida / "MANIFIESTO.json").write_text(json.dumps(m, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps({k: v for k, v in res.items() if k not in ("cerrada", "nueva")}, indent=1, ensure_ascii=False))
