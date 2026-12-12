"""Comprueba la base, las cifras ancla del núcleo y las tablas de los estudios complementarios. Sale con código 1 si algo
no coincide.

Uso: python comprobar.py
     python comprobar.py --actualizar-tablas   (reescribe el manifiesto de las tablas complementarias y comprueba)

1. Huellas: cada archivo de datos/base debe tener los bytes y la huella SHA-256 de datos/base/MANIFIESTO.json, y no
   debe haber archivos de datos que el manifiesto no liste.
2. Cifras ancla del núcleo (2024 y 2025, once medios), calculadas desde datos/base con analisis/cifras_ancla.py.
3. Huellas de las tablas públicas de masacres, grupos armados y verificaciones
   (analisis/ronda_2026-12-11/MANIFIESTO_TABLAS.json), sin archivos de más ni de menos.
4. Cifras ancla de masacres, calculadas desde las dos tablas públicas de la base de masacres.
5. Cifras ancla de grupos armados: las dos categorías de presencia suman las víctimas, las víctimas sin nota, la cota
   inferior y los firmantes del núcleo (la misma partición, calculada aparte, debe dar las cifras del paso 2).
"""
import csv
import hashlib
import json
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "analisis"))
import cifras_ancla  # noqa: E402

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


COMPLEMENTO = RAIZ / "analisis" / "ronda_2026-12-11"
MAN_TABLAS = COMPLEMENTO / "MANIFIESTO_TABLAS.json"
PATRONES_TABLAS = ["masacres/tablas/*.csv", "masacres/tablas/*.txt", "grupos_armados/tablas/*.csv",
                   "grupos_armados/tablas/*.json", "grupos_armados/cifras_grupos.csv",
                   "grupos_armados/FUENTES_INDEPAZ.csv", "verificaciones/**/*.csv", "verificaciones/**/*.json"]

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


def tablas_complementarias():
    vistos = set()
    for pat in PATRONES_TABLAS:
        for p in COMPLEMENTO.glob(pat):
            if p.is_file() and "LOCAL" not in p.name:
                vistos.add(p.relative_to(COMPLEMENTO).as_posix())
    return sorted(vistos)


def cifras_masacres():
    b = leer_csv(COMPLEMENTO / "masacres" / "tablas" / "base_masacres.csv")
    c = leer_csv(COMPLEMENTO / "masacres" / "tablas" / "base_celdas_masacres.csv")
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
    d = {r["medida"]: r for r in leer_csv(COMPLEMENTO / "grupos_armados" / "tablas" / "g08_descriptivo.csv")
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
    print("== Huellas de las tablas de los estudios complementarios ==")
    actuales = tablas_complementarias()
    if "--actualizar-tablas" in sys.argv:
        MAN_TABLAS.write_text(json.dumps(
            {"descripcion": "Huellas SHA-256 de las tablas públicas de analisis/ronda_2026-12-11 (masacres, grupos "
                            "armados y verificaciones); las escribe comprobar.py --actualizar-tablas",
             "archivos": [{"archivo": a, "bytes": (COMPLEMENTO / a).stat().st_size, "sha256": sha256(COMPLEMENTO / a)}
                          for a in actuales]}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"manifiesto reescrito: {len(actuales)} archivos")
    mt = json.loads(MAN_TABLAS.read_text(encoding="utf-8"))
    listados = {e["archivo"] for e in mt["archivos"]}
    n_ok = 0
    for e in mt["archivos"]:
        p = COMPLEMENTO / e["archivo"]
        if not p.exists():
            print(f"FALTA     {e['archivo']}")
            fallas += 1
        elif p.stat().st_size != e["bytes"] or sha256(p) != e["sha256"]:
            print(f"DISTINTO  {e['archivo']}")
            fallas += 1
        else:
            n_ok += 1
    for a in sorted(set(actuales) - listados):
        print(f"SOBRA     {a}")
        fallas += 1
    print(f"{n_ok} de {len(listados)} huellas ok")
    for titulo, esperadas, obtenidas in (("Cifras ancla de masacres", ESPERADAS_MASACRES, cifras_masacres()),
                                         ("Cifras ancla de grupos armados", ESPERADAS_GRUPOS, cifras_grupos())):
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
    print("resultado:", "todo coincide" if not fallas else f"{fallas} diferencias")
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(main())
