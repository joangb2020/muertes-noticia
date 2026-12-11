# r09_pendientes.py: cuantas candidatas de prioridad 1 a 5, dentro del alcance, no tienen cuerpo bajado (y cuantas de 1 a 4).
import sys, glob, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
from comun_reg import INTER, ANIOS
c = pd.concat([pd.read_csv(INTER / f"candidatas_{a}.csv").assign(anio=a) for a in ANIOS])
c = c[c.victimas_dentro_alcance > 0]
have = set()
for f in glob.glob(str(INTER / "cuerpos_*_*.csv")):
    have |= set(pd.read_csv(f).url)
u5 = c[c.prioridad <= 5].drop_duplicates("url"); u4 = c[c.prioridad <= 4].drop_duplicates("url")
print(int((~u5.url.isin(have)).sum()), "de", len(u5), "(prioridad 1 a 4:", int((~u4.url.isin(have)).sum()), "de", len(u4), ")")
