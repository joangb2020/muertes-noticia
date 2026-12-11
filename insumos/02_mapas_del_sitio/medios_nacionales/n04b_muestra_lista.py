# n04b_muestra_lista.py <anio>: sale con 0 si muestra_ampliadas_p45_<anio>.csv (frente del instrumento v10) ya es la del
# diseno decidido en el protocolo (unas 300 URL por anio, se acepta hasta 400); si no existe o
# todavia es la del diseno anterior (15 % de las celdas, mas de 1 000 URL), sale con 1. Lo usa cadena_v10b.sh para no bajar
# la muestra vieja.
import sys, pathlib
import pandas as pd
f = pathlib.Path(r"D:\Maestria2024\Clases\Redes\Proyecto\MuertesNoticia\02_datos\intermedios\instrumento_v10") / f"muestra_ampliadas_p45_{sys.argv[1]}.csv"
if not f.exists():
    sys.exit(1)
n = pd.read_csv(f, usecols=["url"]).url.nunique()
if n <= 400:
    print(f.name, "lista para bajar:", n, "URL distintas")
sys.exit(0 if n <= 400 else 1)
