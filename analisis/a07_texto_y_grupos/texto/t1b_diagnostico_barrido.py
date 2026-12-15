# t1b_diagnostico_barrido.py: cuanto se puede fiar el barrido de la lista (victimas nombradas por nota) del analisis 1.
# Para cada victima extra que el barrido halla en una nota (no asignada a esa nota por la base), mira la distancia entre el
# anio de la victima y el de la nota, y si la ficha la pone en el mismo departamento que alguna victima asignada. Un acierto
# falso por homonimia se repartiria por todos los anios de la lista (2016 a 2026); uno verdadero se concentra cerca de la nota.
# Solo conteos. Uso: python -I t1b_diagnostico_barrido.py --base <carpeta> [--universo ...]
import collections, os, sys, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t_comun import argumentos, carpeta_salida, cargar, nombres_lista, norm, escribir_json, leer_csv, INTER
import t1_nombre as T


def main():
    args = argumentos(None)
    D = cargar(args)
    out = carpeta_salida(args)
    NM = nombres_lista()
    L = {r["id"]: r for r in leer_csv(os.path.join(INTER, "victimas_2016_2026.csv"))}
    idx = collections.defaultdict(set)
    for vid, (nom, seud) in NM.items():
        f, d = T.patrones(nom, seud)
        for b in f:
            idx[b].add(vid)
    dif = collections.Counter(); mismo_dpto = collections.Counter(); extras = 0
    for n, x in D["notas"].items():
        texto = " ".join([norm(x["titulo"]), norm(x["entradilla"])] + [norm(p) for p in x["parrafos"]])
        b, _ = T.bigramas(texto)
        hall = set().union(*[idx[k] for k in b if k in idx]) if b else set()
        asign = x["victimas"]
        dptos = {L[v]["departamento"] for v in asign if v in L}
        for v in hall - asign:
            extras += 1
            if v not in L:
                dif["sin ficha"] += 1; continue
            try:
                d = int(x["anio"]) - int(L[v]["anio"])
            except ValueError:
                dif["sin anio"] += 1; continue
            dif["0" if d == 0 else "1" if d == 1 else "2 a 3" if 2 <= d <= 3 else "4 o mas" if d >= 4 else "negativa"] += 1
            mismo_dpto["mismo departamento que una asignada" if L[v]["departamento"] in dptos else "otro departamento"] += 1
    anios_lista = collections.Counter(r["anio"] for r in L.values())
    res = {"info": D["info"], "victimas_extra_halladas": extras, "diferencia_de_anio_nota_menos_victima": dict(dif),
           "departamento": dict(mismo_dpto), "victimas_de_la_lista_por_anio": dict(sorted(anios_lista.items()))}
    escribir_json(os.path.join(out, "t1b_diagnostico_barrido.json"), res)
    print(res)


if __name__ == "__main__":
    main()
