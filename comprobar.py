"""Comprueba la base, las cifras ancla del núcleo y las tablas de los estudios complementarios. Sale con código 1 si algo
no coincide.

Uso: python comprobar.py
     python comprobar.py --actualizar-tablas   (reescribe el manifiesto de las tablas complementarias y comprueba)

1. Huellas: cada archivo de datos/base debe tener los bytes y la huella SHA-256 de datos/base/MANIFIESTO.json, y no
   debe haber archivos de datos que el manifiesto no liste.
2. Cifras ancla del núcleo (2024 y 2025, once medios), calculadas desde datos/base con
   analisis/a01_base_y_cifra/cifras_ancla.py.
3. Huellas, sin archivos de más ni de menos, de las tablas públicas de los estudios (analisis/MANIFIESTO_TABLAS.json)
   y de los documentos anteriores en PDF (articulo/anteriores/MANIFIESTO_PDF.json). El comprimido de la entrega no
   lleva articulo/anteriores/ ni casi nada de analisis/historico/: sin .git, sus huellas ausentes no se exigen.
4. Cifras ancla de masacres, calculadas desde las dos tablas públicas de la base de masacres.
5. Cifras ancla de grupos armados: las dos categorías de presencia suman las víctimas, las víctimas sin nota, la cota
   inferior y los firmantes del núcleo (la misma partición, calculada aparte, debe dar las cifras del paso 2).
6. Cifras ancla de todos los años: paneles de cinco y ocho medios, 2022 a 2026, y masacres por año; los años del
   núcleo deben dar las 418 víctimas del paso 2 y los cuatro años de masacres las 340 del paso 4.
7. Huellas de las cachés del nulo que usa el modo rápido (cifras/HUELLAS_CACHE.json). Una caché ausente es un aviso
   (el modo completo la regenera); una caché distinta es una falla.
8. Identidad de cifras: cada macro de la referencia congelada sale con el mismo texto en cifras/cifras.tex
   (cifras/comparar_cifras.py).
9. Figuras: cada número de figuras/salida/*_datos.csv coincide con su clave en cifras/cifras.csv (si ya existen).

Uso adicional: python comprobar.py --actualizar-cache   (reescribe cifras/HUELLAS_CACHE.json y comprueba)
"""
import csv
import hashlib
import json
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "analisis" / "a01_base_y_cifra"))
sys.path.insert(0, str(RAIZ / "cifras"))
sys.path.insert(0, str(RAIZ / "pruebas"))
import cifras_ancla  # noqa: E402
import comparar_cifras  # noqa: E402

ESPERADAS = {
    "victimas": 418,
    "lideres": 348,
    "firmantes": 70,
    "hechos": 398,
    "medios": 11,
    "celdas": 4598,
    "celdas_con_nota": 1075,
    "celdas_en_cero": 3268,
    "celdas_sin_observar": 255,
    "sin_nota": 64,
    "pct_sin_nota": 15.3,
    "cota_inferior": 28,
    "pct_cota_inferior": 6.7,
    "un_solo_medio": 91,
    "seis_o_mas": 43,
    "celdas_fuera_de_victimas": 0,
}


A = RAIZ / "analisis"
MASACRES = A / "a05_masacres" / "masacres"
GRUPOS = A / "a07_texto_y_grupos" / "grupos_armados"
ANIOS = A / "a06_anios" / "todos_los_anios"
MASACRES_P3 = A / "a05_masacres" / "masacres_parte3"
PATRONES_TABLAS = [
    "a05_masacres/masacres/tablas/*.csv", "a05_masacres/masacres/tablas/*.txt",
    "a07_texto_y_grupos/grupos_armados/tablas/*.csv", "a07_texto_y_grupos/grupos_armados/tablas/*.json",
    "a07_texto_y_grupos/grupos_armados/cifras_grupos.csv", "a07_texto_y_grupos/grupos_armados/FUENTES_INDEPAZ.csv",
    "a01_base_y_cifra/conciliacion/*.csv", "a02_red/nulo_lazos/tablas/*.csv",
    "a07_texto_y_grupos/texto_tiempo/tablas/*.csv", "a07_texto_y_grupos/texto_tiempo/tablas/*.json",
    "historico/integracion/*.csv", "historico/integracion/*.json", "historico/contradicciones/*.json",
    "a03_modelos/modelos_dos_mascaras/tablas/*.csv", "a06_anios/todos_los_anios/tablas/*.csv",
    "a05_masacres/masacres_parte3/tablas/*.csv", "a05_masacres/masacres_parte3/anio2026/tablas/*.csv",
]
GRUPOS_HUELLAS = [
    (A, PATRONES_TABLAS, A / "MANIFIESTO_TABLAS.json", "tablas públicas de los estudios (analisis/)"),
    (RAIZ / "articulo" / "anteriores", ["*.pdf", "informe_15/informe_15.pdf"],
     RAIZ / "articulo" / "anteriores" / "MANIFIESTO_PDF.json", "documentos anteriores en PDF"),
]
# Carpetas que el comprimido de la entrega no lleva o lleva en parte (export-ignore en .gitattributes). En el
# comprimido (sin .git), un archivo ausente de estas carpetas no es falla; en el repositorio se exige todo.
FUERA_DEL_COMPRIMIDO = (RAIZ / "analisis" / "historico", RAIZ / "articulo" / "anteriores")
EN_COMPRIMIDO = not (RAIZ / ".git").exists()


def fuera_del_comprimido(p: pathlib.Path) -> bool:
    """True si estamos en el comprimido, p no está en disco y cae en una carpeta que el comprimido no lleva entera."""
    return EN_COMPRIMIDO and not p.exists() and any(p == c or c in p.parents for c in FUERA_DEL_COMPRIMIDO)


HUELLAS_CACHE = RAIZ / "cifras" / "HUELLAS_CACHE.json"
CACHE_NULO = RAIZ / "resultados" / "cache" / "nulo"
# Cifras ancla de todos los años (tablas g01_por_anio.csv y p12_por_anio.csv)
ESPERADAS_ANIOS = {
    "victimas_panel_cinco_2022_a_2026": 1008,
    "sin_nota_panel_cinco": 503,
    "suma_por_anio_panel_cinco": 1008,
    "victimas_panel_cinco_2024_y_2025": 418,
    "victimas_panel_ocho": 598,
    "sin_nota_panel_ocho": 122,
    "masacres_por_anio_2022_a_2025": 340,
    "masacres_2026_hasta_2_de_octubre": 96,
    "masacres_2026_sin_nota": 14,
}

# Cifras ancla de masacres (sección de masacres del suplemento; macros de articulo/fuente/cifras_masacres.tex)
ESPERADAS_MASACRES = {
    "masacres_2022_a_2025": 340,
    "masacres_nucleo": 154,
    "celdas_nucleo": 1694,
    "celdas_observadas_nucleo": 1514,
    "celdas_con_nota_nucleo": 571,
    "densidad_nucleo": 0.377,
    "densidad_mascara_de_la_base_nucleo": 0.394,
    "sin_nota_nucleo": 14,
    "seis_o_mas_medios_nucleo": 30,
}
# Cifras ancla de grupos armados (núcleo; tabla g08_descriptivo.csv, filas cat y cat01)
ESPERADAS_GRUPOS = {
    "victimas_disputa": 205,
    "victimas_resto": 213,
    "sin_nota_disputa": 40,
    "sin_nota_resto": 24,
    "victimas_suma": 418,
    "sin_nota_suma": 64,
    "cota_inferior_suma": 28,
    "firmantes_suma": 70,
}


def leer_csv(p):
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def archivos_de(base, patrones):
    vistos = set()
    for pat in patrones:
        for p in base.glob(pat):
            if p.is_file() and "LOCAL" not in p.name:
                vistos.add(p.relative_to(base).as_posix())
    return sorted(vistos)


def cifras_anios():
    g = leer_csv(ANIOS / "tablas" / "g01_por_anio.csv")
    d = {(r["marco"], r["periodo"]): r for r in g}
    p5_anios = [int(d[("P5", a)]["victimas"]) for a in ("2022", "2023", "2024", "2025", "2026")]
    m = {r["anio"]: r for r in leer_csv(MASACRES_P3 / "tablas" / "p12_por_anio.csv")}
    return {
        "victimas_panel_cinco_2022_a_2026": int(d[("P5", "todo")]["victimas"]),
        "sin_nota_panel_cinco": int(d[("P5", "todo")]["sin_nota"]),
        "suma_por_anio_panel_cinco": sum(p5_anios),
        "victimas_panel_cinco_2024_y_2025": p5_anios[2] + p5_anios[3],
        "victimas_panel_ocho": int(d[("P8", "todo")]["victimas"]),
        "sin_nota_panel_ocho": int(d[("P8", "todo")]["sin_nota"]),
        "masacres_por_anio_2022_a_2025": sum(int(m[a]["masacres"]) for a in ("2022", "2023", "2024", "2025")),
        "masacres_2026_hasta_2_de_octubre": int(m["2026"]["masacres"]),
        "masacres_2026_sin_nota": int(m["2026"]["sin_nota"]),
    }


def cifras_masacres():
    b = leer_csv(MASACRES / "tablas" / "base_masacres.csv")
    c = leer_csv(MASACRES / "tablas" / "base_celdas_masacres.csv")
    anio = {r["id_publico"]: r["anio"] for r in b}
    bn = [r for r in b if r["anio"] in ("2024", "2025")]
    nuc = [r for r in c if anio[r["id_publico"]] in ("2024", "2025")]
    obs = [r for r in nuc if r["y_sim"] != ""]
    unos = sum(float(r["y_sim"]) == 1 for r in obs)
    obs_act = [r for r in nuc if r["y_act"] != ""]
    unos_act = sum(float(r["y_act"]) == 1 for r in obs_act)
    return {
        "masacres_2022_a_2025": len(b),
        "masacres_nucleo": len(bn),
        "celdas_nucleo": len(nuc),
        "celdas_observadas_nucleo": len(obs),
        "celdas_con_nota_nucleo": unos,
        "densidad_nucleo": round(unos / len(obs), 3),
        "densidad_mascara_de_la_base_nucleo": round(unos_act / len(obs_act), 3),
        "sin_nota_nucleo": sum(r["sin_nota_sim"] == "1" for r in bn),
        "seis_o_mas_medios_nucleo": sum(int(r["grado_sim"]) >= 6 for r in bn),
    }


def cifras_grupos():
    d = {r["medida"]: r for r in leer_csv(GRUPOS / "tablas" / "g08_descriptivo.csv")
         if r["medida"] in ("cat", "cat01")}
    a, b = d["cat"], d["cat01"]
    return {
        "victimas_disputa": int(a["victimas"]),
        "victimas_resto": int(b["victimas"]),
        "sin_nota_disputa": int(a["sin_nota"]),
        "sin_nota_resto": int(b["sin_nota"]),
        "victimas_suma": int(a["victimas"]) + int(b["victimas"]),
        "sin_nota_suma": int(a["sin_nota"]) + int(b["sin_nota"]),
        "cota_inferior_suma": int(a["sin_nota_cota_inferior"]) + int(b["sin_nota_cota_inferior"]),
        "firmantes_suma": int(a["firmantes"]) + int(b["firmantes"]),
    }


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def huella_texto(p):
    """Bytes y SHA-256 de una tabla de texto con fines de línea LF (git las guarda así; R en Windows escribe CRLF)."""
    datos = p.read_bytes()
    if p.suffix.lower() in (".csv", ".json", ".txt", ".tex", ".md"):
        datos = datos.replace(b"\r\n", b"\n")
    return len(datos), hashlib.sha256(datos).hexdigest()


def comprobar_cache():
    """Huellas de las cachés del nulo (paso 7). Devuelve el número de fallas."""
    archivos = sorted(p for p in CACHE_NULO.rglob("*.rds"))
    if "--actualizar-cache" in sys.argv:
        HUELLAS_CACHE.write_text(json.dumps(
            {"descripcion": "Huellas SHA-256 de las cachés del nulo que usa el modo rápido (resultados/cache/nulo); "
                            "las escribe comprobar.py --actualizar-cache",
             "archivos": [{"archivo": p.relative_to(CACHE_NULO).as_posix(), "bytes": p.stat().st_size,
                           "sha256": sha256(p)} for p in archivos]}, ensure_ascii=False, indent=1) + "\n",
            encoding="utf-8")
    print("== Huellas de las cachés del nulo (cifras/HUELLAS_CACHE.json) ==")
    fallas = 0
    for e in json.loads(HUELLAS_CACHE.read_text(encoding="utf-8"))["archivos"]:
        p = CACHE_NULO / e["archivo"]
        if not p.exists():
            print(f"AVISO     {e['archivo']} no está (la regenera el modo completo)")
        elif p.stat().st_size != e["bytes"] or sha256(p) != e["sha256"]:
            print(f"DISTINTO  {e['archivo']}")
            fallas += 1
        else:
            print(f"ok        {e['archivo']}")
    return fallas


def main():
    fallas = 0
    base = RAIZ / "datos" / "base"
    man = json.loads((base / "MANIFIESTO.json").read_text(encoding="utf-8"))
    listados = set()
    print("== Huellas de datos/base ==")
    for e in man["archivos"]:
        p = base / e["archivo"]
        listados.add(e["archivo"])
        if not p.exists():
            print(f"FALTA     {e['archivo']}")
            fallas += 1
            continue
        ok = p.stat().st_size == e["bytes"] and sha256(p) == e["sha256"]
        print(f"{'ok' if ok else 'DISTINTO':9s} {e['archivo']}")
        fallas += not ok
    for p in base.iterdir():
        if p.is_file() and p.name != "MANIFIESTO.json" and p.name not in listados:
            print(f"SOBRA     {p.name}")
            fallas += 1
    print("== Cifras ancla del núcleo ==")
    r = cifras_ancla.calcular()
    for k, v in ESPERADAS.items():
        ok = r.get(k) == v
        print(f"{'ok' if ok else 'NO':3s} {k:26s} esperada {v:>8}  obtenida {r.get(k)!s:>8}")
        fallas += not ok
    for base_m, pats_m, man_m, desc_m in GRUPOS_HUELLAS:
        print(f"== Huellas: {desc_m} ({man_m.relative_to(RAIZ).as_posix()}) ==")
        # el comprimido puede traer la carpeta vacía: lo que decide es que falte su manifiesto
        if fuera_del_comprimido(base_m) or fuera_del_comprimido(man_m):
            print(f"AVISO     {base_m.relative_to(RAIZ).as_posix()} no está (no viene en el comprimido): no se comprueba")
            continue
        actuales = archivos_de(base_m, pats_m)
        if "--actualizar-tablas" in sys.argv:
            man_m.write_text(json.dumps(
                {"descripcion": f"Huellas SHA-256: {desc_m}; las escribe comprobar.py --actualizar-tablas",
                 "archivos": [{"archivo": a, "bytes": huella_texto(base_m / a)[0], "sha256": huella_texto(base_m / a)[1]}
                              for a in actuales]}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print(f"manifiesto reescrito: {len(actuales)} archivos")
        mt = json.loads(man_m.read_text(encoding="utf-8"))
        listados = {e["archivo"] for e in mt["archivos"]}
        n_ok = n_fuera = 0
        for e in mt["archivos"]:
            p = base_m / e["archivo"]
            if not p.exists() and fuera_del_comprimido(p):
                n_fuera += 1
            elif not p.exists():
                print(f"FALTA     {e['archivo']}")
                fallas += 1
            elif (e["bytes"], e["sha256"]) not in ((p.stat().st_size, sha256(p)), huella_texto(p)):
                print(f"DISTINTO  {e['archivo']}")
                fallas += 1
            else:
                n_ok += 1
        for a in sorted(set(actuales) - listados):
            print(f"SOBRA     {a}")
            fallas += 1
        print(f"{n_ok} de {len(listados)} huellas ok"
              + (f"; {n_fuera} en carpetas que no vienen en el comprimido" if n_fuera else ""))
    for titulo, esperadas, obtenidas in (("Cifras ancla de masacres", ESPERADAS_MASACRES, cifras_masacres()),
                                         ("Cifras ancla de grupos armados", ESPERADAS_GRUPOS, cifras_grupos()),
                                         ("Cifras ancla de todos los años", ESPERADAS_ANIOS, cifras_anios())):
        print(f"== {titulo} ==")
        for k, v in esperadas.items():
            ok = obtenidas.get(k) == v
            print(f"{'ok' if ok else 'NO':3s} {k:36s} esperada {v:>8}  obtenida {obtenidas.get(k)!s:>8}")
            fallas += not ok
    g = cifras_grupos()
    for k_g, k_n in (("victimas_suma", "victimas"), ("sin_nota_suma", "sin_nota"), ("cota_inferior_suma", "cota_inferior"),
                     ("firmantes_suma", "firmantes")):
        ok = g[k_g] == r.get(k_n)
        print(f"{'ok' if ok else 'NO':3s} {k_g} igual a {k_n} del núcleo ({r.get(k_n)})")
        fallas += not ok
    a = cifras_anios()
    for k_a, v in (("victimas_panel_cinco_2024_y_2025", r.get("victimas")),
                   ("masacres_por_anio_2022_a_2025", cifras_masacres()["masacres_2022_a_2025"])):
        ok = a[k_a] == v
        print(f"{'ok' if ok else 'NO':3s} {k_a} igual a la cifra de su base ({v})")
        fallas += not ok
    fallas += comprobar_cache()
    print("== Identidad de cifras (cifras/cifras.tex frente a cifras/referencia_punto_cero.csv) ==")
    res = comparar_cifras.comparar()
    print(f"macros {res['macros']}, canónicas {res['canonicas']}, diferencias {len(res['diferencias'])}")
    for x in res["diferencias"][:20]:
        print(f"NO  {x['clave']}: esperado {x['esperado']}, obtenido {x['obtenido']}")
    fallas += len(res["diferencias"])
    print("== Figuras (figuras/salida/*_datos.csv frente a cifras/cifras.csv) ==")
    import test_figuras_csv  # noqa: E402
    malos, revisadas = test_figuras_csv.revisar()
    print(f"archivos revisados {revisadas}, números que no coinciden {len(malos)}")
    for x in malos[:20]:
        print("NO ", x)
    fallas += len(malos)
    print("resultado:", "todo coincide" if not fallas else f"{fallas} diferencias")
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(main())
