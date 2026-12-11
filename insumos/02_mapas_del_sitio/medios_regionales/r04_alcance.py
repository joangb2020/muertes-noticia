# r04_alcance.py: alcance de cada medio regional (region de cobertura y si replica notas de fuera de ella), medido en su mapa.
# Para cada medio toma las URL del mapa completo con fecha de 2022 a 2026, el texto emparejable del instrumento v10 (solo slug y
# titular: instrumento.texto_emparejable) y, entre las que pasan el filtro de violencia del v10 (VIOL10), busca el lugar:
# departamentos con instrumento.deps_en y municipios de nombre unico en el pais (sin homonimos, de dos o mas palabras o de una
# palabra de 6 letras o mas que no sea palabra comun), cada uno con su departamento. Sin peticiones de red.
# Region declarada: la del medio (sede y area que dice cubrir) mas todo departamento que concentre el 10 % o mas de sus notas de
# violencia con lugar. Radio Nacional es la radio publica nacional: su region es todo el pais.
# Salidas en intermedios/medios_regionales/: alcance_medios.csv (una fila por medio: region, criterio, notas de violencia, con lugar,
# en la region, fuera de ella, Bogota, replica) y alcance_departamentos.csv (medio, departamento, notas, proporcion).
import sys, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
from comun_reg import MEDIOS, MAPAS, INTER, INSTR
sys.path.insert(0, str(INSTR))
import instrumento as I

SEDE = {"choco7dias": ["choco"], "proclama": ["cauca"], "laultima": ["cauca"], "radionacional": ["*"], "minuto30": ["antioquia"],
        "laopinion": ["norte de santander"], "periodicodelmeta": ["meta"], "lanacion": ["huila"]}
UMBRAL = 0.10        # departamento que concentra el 10 % o mas de las notas de violencia con lugar: entra a la region
UMBRAL_REPLICA = 0.20
NOMBRES = {d: d for d in I.DEPS}

unicos = {m: next(iter(d)) for m, d in I.MUN_DEPS.items() if len(d) == 1 and (" " in m or (len(m) >= 6 and m not in I.COMUNES))}
unicos.pop("bogota", None)
RX = {m: f" {m} " for m in unicos}


def lugares(tx):
    deps = set(I.deps_en(tx))
    for m, d in unicos.items():
        if RX[m] in tx:
            deps.add(d)
    if " bogota " in tx:
        deps.add("bogota")
    return deps


filas, por_dep = [], []
for medio in MEDIOS:
    f = MAPAS / medio / "completo.csv"
    if not f.exists():
        print("falta el mapa de", medio); continue
    m = pd.read_csv(f, dtype=str, keep_default_na=False).drop_duplicates("url")
    m = m[(m.fecha >= "2022-01-01") & (m.fecha <= "2026-12-31")]
    m["tx"] = [I.texto_emparejable(u, t) for u, t in zip(m.url, m.titulo)]
    v = m[m.tx.str.contains(I.VIOL10)]
    cnt, con_lugar = collections.Counter(), 0
    deps_nota = []
    for tx in v.tx:
        ds = lugares(tx)
        deps_nota.append(ds)
        if ds:
            con_lugar += 1
            cnt.update(ds)
    region = set(SEDE[medio])
    if "*" not in region:
        region |= {d for d, k in cnt.items() if con_lugar and k / con_lugar >= UMBRAL and d != "bogota"}
    if "*" in region:
        dentro = fuera = None
    else:
        dentro = sum(1 for ds in deps_nota if ds and ds & region)
        fuera = sum(1 for ds in deps_nota if ds and not ds & region)
    bog = sum(1 for ds in deps_nota if "bogota" in ds)
    filas.append({"medio": medio, "nombre": MEDIOS[medio]["nombre"],
                  "region": "todo el pais" if "*" in region else "; ".join(sorted(region)),
                  "criterio": "radio publica nacional" if "*" in region else f"sede ({', '.join(SEDE[medio])}) y departamentos con 10 % o mas de las notas de violencia con lugar",
                  "url_2022_2026": len(m), "notas_violencia": len(v), "con_lugar": con_lugar,
                  "en_region": dentro, "fuera_region": fuera,
                  "prop_fuera": round(fuera / con_lugar, 3) if (fuera is not None and con_lugar) else None,
                  "con_bogota": bog,
                  "replica_fuera_de_region": ("no aplica" if "*" in region else ("si" if con_lugar and fuera / con_lugar >= UMBRAL_REPLICA else "poco"))})
    for d, k in cnt.most_common():
        por_dep.append({"medio": medio, "departamento": d, "notas": k, "prop": round(k / con_lugar, 4) if con_lugar else 0})
    print(filas[-1], flush=True)
    print("   ", cnt.most_common(8), flush=True)
pd.DataFrame(filas).to_csv(INTER / "alcance_medios.csv", index=False)
pd.DataFrame(por_dep).to_csv(INTER / "alcance_departamentos.csv", index=False)
