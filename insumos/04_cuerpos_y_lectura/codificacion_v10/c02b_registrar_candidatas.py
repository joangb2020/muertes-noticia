# c02b_registrar_candidatas.py: registra en urls_corpus.csv las candidatas del instrumento v10 (prioridad 1 a 5) de los anios
# dados, sin red, para que la extraccion (c02) procese las que ya estan en la cache de la libreria (bajadas por este frente
# o por el de medios nacionales) y las plantillas por medio se calculen sobre el corpus mas amplio disponible.
# Uso: python -I c02b_registrar_candidatas.py 2024 2025 2026
import sys
sys.path.insert(0, __import__("pathlib").Path(__file__).resolve().parent.as_posix())
import pandas as pd
from cv_comun import INST
import c01_corpus_bajar as c01

for anio in sys.argv[1:]:
    f = INST / f"candidatas_a_leer_{anio}.csv"
    if not f.exists():
        print("no existe", f); continue
    C = pd.read_csv(f, dtype=str)
    C = C[C.prioridad.astype(int) <= 5]
    L = c01.registrar_urls(C[["url", "medio"]].assign(prioridad=C.prioridad.astype(int), origen=f"cand_{anio}"))
    print(anio, "candidatas registradas", len(L), "en cache de la libreria", int(L.url.map(c01.en_cache).sum()))
