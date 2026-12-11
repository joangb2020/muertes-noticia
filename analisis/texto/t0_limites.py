# t0_limites.py: cuantas notas localizadas del universo no tienen cuerpo legible (muro de pago, solo titular, menos de 80
# palabras), por medio; y el tamano del trabajo del encuadre (pares y notas con cuerpo). Solo conteos.
# Uso: python -I t0_limites.py --base <carpeta> [--universo nucleo|todo]
import collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t_comun import argumentos, carpeta_salida, cargar, escribir_json, MIN_CASILLA


def main():
    args = argumentos(None)
    D = cargar(args)
    out = carpeta_salida(args)
    N = D["notas"]
    por = collections.defaultdict(collections.Counter)
    for n, x in N.items():
        c = por[x["medio"]]
        c["notas"] += 1
        c["de_pago"] += int(str(x.get("de_pago_meta")) == "1" or x.get("de_pago") == 1)
        c["solo_titular"] += int(str(x.get("solo_titular_meta")) == "1" or x.get("solo_titular") == 1)
        c["sin_cuerpo_80"] += int(not x["con_cuerpo"])
        c["con_cuerpo_80"] += int(x["con_cuerpo"])
    tab = {m: {k: (v if (v == 0 or v >= MIN_CASILLA) else "<5") for k, v in c.items()} for m, c in sorted(por.items())}
    pares_cuerpo = sum(1 for r in D["pares"] if N[r["id_nota"]]["con_cuerpo"])
    nh = {(r["id_nota"], r["id_hecho"]) for r in D["pares"] if N[r["id_nota"]]["con_cuerpo"]}
    res = {"info": D["info"], "por_medio": tab,
           "total": {k: sum(c[k] for c in por.values()) for k in ("notas", "de_pago", "solo_titular", "sin_cuerpo_80", "con_cuerpo_80")},
           "encuadre": {"pares_con_cuerpo": pares_cuerpo, "notas_con_cuerpo": sum(1 for x in N.values() if x["con_cuerpo"]),
                        "combinaciones_nota_hecho_con_cuerpo": len(nh)}}
    escribir_json(os.path.join(out, "t0_limites.json"), res)
    print(res["total"], res["encuadre"])


if __name__ == "__main__":
    main()
