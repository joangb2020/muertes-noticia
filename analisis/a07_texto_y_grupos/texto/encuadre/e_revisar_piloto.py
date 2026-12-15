# e_revisar_piloto.py: revision de formato del piloto (o de los primeros k pares de la corrida): respuestas vacias,
# cortadas, fuera de esquema, tokens de salida frente a num_predict, parrafos fuera de rango, distribucion de valores
# y acuerdo bruto A/B. Solo conteos; escribe piloto_revision.json.
# Uso: python -I e_revisar_piloto.py --base <carpeta> [--k 30]
import argparse, collections, json, os, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e_comun import AQUI, BASE_POR_OMISION, OPCIONES, cargar_congelado, universo, leer_crudo
import e_libro


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--base", default=BASE_POR_OMISION)
    a.add_argument("--k", type=int, default=30)
    args = a.parse_args()
    ver, H = cargar_congelado()
    pares, _ = universo(args.base)
    pares = pares[:args.k]
    rev = {"k": len(pares), "huellas": H["huellas"], "num_predict": OPCIONES["num_predict"]}
    cods = {}
    for pas in ("A", "B"):
        c = collections.Counter(); sal, pro, seg = [], [], []
        dist = collections.defaultdict(collections.Counter)
        for p in pares:
            r = leer_crudo(ver[pas], p)
            if r is None:
                c["sin_respuesta"] += 1; continue
            res = r["resultado"]
            c["done_" + str(res.get("done_reason"))] += 1
            if "t" in res:
                sal.append(res["t"]["salida_tokens"] or 0); pro.append(res["t"]["prompt_tokens"] or 0); seg.append(res["t"]["segundos"])
            if "error" in res:
                c["error_" + res["error"]] += 1; continue
            c["ok"] += 1
            js = res["codigos"]
            cods[(pas, p["id_nota"], p["id_victima"])] = js
            for k, v in js.items():
                if k.endswith("_parrafo"):
                    if v < -1 or v > r["info"]["parrafos"]:
                        c["parrafo_fuera_de_rango"] += 1
                else:
                    dist[k][str(v)] += 1
            c["recortadas"] += int(r["info"]["omitidos"] > 0)
        rev[pas] = {"conteos": dict(c), "salida_tokens_max": max(sal) if sal else None,
                    "salida_tokens_mediana": statistics.median(sal) if sal else None,
                    "prompt_tokens_max": max(pro) if pro else None, "segundos_mediana": statistics.median(seg) if seg else None,
                    "segundos_media": round(statistics.mean(seg), 2) if seg else None,
                    "distribucion": {k: dict(v) for k, v in dist.items()}}
    ac = {}
    for clave, _ in e_libro.campos_analisis():
        x = [(cods[("A",) + k][clave], cods[("B",) + k][clave]) for k in {(p["id_nota"], p["id_victima"]) for p in pares}
             if ("A",) + k in cods and ("B",) + k in cods]
        ac[clave] = f"{sum(a == b for a, b in x)}/{len(x)}"
    rev["acuerdo_bruto"] = ac
    json.dump(rev, open(os.path.join(AQUI, "piloto_revision.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(rev, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
