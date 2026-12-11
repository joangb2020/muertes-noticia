# n02b_comparar_referencia.py <anio> [...]: compara el emparejamiento provisional de un anio nuevo (instrumento.py, reglas v9)
# con el modulo de referencia de la revision (00_revision/construccion/instrumento/scripts/emparejador.py, opciones por defecto),
# corrido sobre los mismos mapas (crudos/mapas/<anio>) y las mismas victimas. Solo lectura sobre 00_revision.
# Compara celdas (y, incierta, regla, n_notas, demora_min) y evidencia (fila por fila, mismo orden).
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
from comun_nac import MAPAS, INTER, PERIODOS, RAIZ
import instrumento as ins
import n02_emparejar as w

REF = RAIZ / "00_revision" / "construccion" / "instrumento" / "scripts"
sys.path.insert(0, str(REF))
import comun_ins, emparejador   # noqa: E402

for anio in [int(a) for a in sys.argv[1:]]:
    ini, fin = PERIODOS[anio]
    comun_ins.SM[anio] = MAPAS / str(anio); comun_ins.RANGO[anio] = (str(ini), str(fin))
    cp = ins.preparar_casos(w.casos_nuevos(anio))
    # el modulo de referencia no acepta un mapa vacio (El Heraldo en 2022 y 2023): esos medios quedan fuera de la comparacion
    medios = [m for m in ins.MEDIOS if (MAPAS / str(anio) / f"{m}.csv").exists() and len(pd.read_csv(MAPAS / str(anio) / f"{m}.csv"))]
    rc, re_ = emparejador.emparejar(anio, casos=cp, medios=medios)
    mapas, dias = w.leer_mapas(MAPAS / str(anio))
    mc, me, _ = ins.emparejar(cp, mapas, dias, ini, fin, medios={m: ins.MEDIOS[m] for m in medios})
    cols = ["id_caso", "medio", "tipo_medio", "y", "incierta", "regla", "n_notas", "demora_min"]
    a = mc[cols].to_csv(index=False); b = rc[cols].to_csv(index=False)
    c = me.to_csv(index=False); d = re_.to_csv(index=False)
    print(anio, "medios:", len(medios), "| celdas", len(mc), "frente a", len(rc), "iguales:", a == b,
          "| evidencia", len(me), "frente a", len(re_), "iguales:", c == d, flush=True)
    if a != b:
        x = mc[cols].astype(str).merge(rc[cols].astype(str), on=["id_caso", "medio"], suffixes=("", "_ref"))
        dif = x[(x.y != x.y_ref) | (x.incierta != x.incierta_ref) | (x.regla != x.regla_ref)]
        print(dif.head(10).to_string())
