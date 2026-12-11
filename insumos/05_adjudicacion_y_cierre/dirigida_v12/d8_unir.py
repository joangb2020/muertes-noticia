# d8_unir.py: une las respuestas de los adjudicadores de la lectura dirigida con sus claves.
# Envoltorio de cierre_v10\f4_unir.py (que no se edita): lee su código, cambia en memoria la carpeta de sublotes
# (adjudicacion_LOCAL\cierre -> adjudicacion_LOCAL\dirigida) y los nombres del registro y de la validación
# (cierre_registro.csv -> dirigida_registro.csv; cierre_validacion.csv -> dirigida_validacion.csv), y lo ejecuta tal cual.
# Así el registro de las 847 adjudicaciones del cierre (adjudicacion_clave\cierre_registro.csv) queda intacto.
# Entradas: adjudicacion_LOCAL\dirigida\sublotes.csv y respuestas_<sublote>.csv (una por sublote adjudicado).
# Después comprueba que ninguna adjudicación válida anterior cambió de código (las del cierre y las previas), salvo las de
# La Opinión hechas sobre texto vacío, que la tanda nueva reemplaza.
# Uso: python -I d8_unir.py [--modelo <modelo del adjudicador>]
#      (--cod <carpeta> solo para ensayar sobre una copia de adjudicacion_LOCAL y adjudicacion_clave; no toca los datos)
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import dv_comun as dv

F4 = dv.CIERRE / "f4_unir.py"
codigo = F4.read_text(encoding="utf-8")
CAMBIOS = [('CIERRE = DIRL / "cierre"', 'CIERRE = DIRL / "dirigida"'), ('"cierre_registro.csv"', '"dirigida_registro.csv"'),
           ('"cierre_validacion.csv"', '"dirigida_validacion.csv"'), ('respuestas_lote_cierre_{s}.csv', 'respuestas_lote_dirigida_{s}.csv')]
for a, b in CAMBIOS:
    assert codigo.count(a) == 1, f"f4_unir.py cambió: no encuentro {a}"
    codigo = codigo.replace(a, b)
sys.path.insert(0, str(dv.CIERRE)); sys.path.insert(0, str(dv.CV))
COD = dv.COD
if "--cod" in sys.argv:      # solo para ensayar: otra carpeta con copia de adjudicacion_LOCAL y adjudicacion_clave
    i = sys.argv.index("--cod"); COD = pathlib.Path(sys.argv[i + 1]); del sys.argv[i:i + 2]
    import base_comun as bc, c06_adjudicar as c06
    bc.COD = COD; c06.DIR = COD / "adjudicacion_LOCAL"; c06.CLAVE = COD / "adjudicacion_clave"
    print("ENSAYO en", COD)
sys.argv = [str(F4)] + sys.argv[1:]
exec(compile(codigo, str(F4), "exec"), {"__name__": "__main__", "__file__": str(F4)})

# control: adjudicaciones válidas del respaldo frente a las de ahora
CL = COD / "adjudicacion_clave"; RS = dv.RESPALDO / "codificacion_v10" / "adjudicacion_clave"
val = lambda J: J[J.codigo_adjudicado.isin(["1", "M", "0", "X"])]
antes = val(pd.concat([pd.read_csv(f, dtype=str).assign(archivo=f.name) for f in sorted(RS.glob("*_adjudicado.csv"))]))
ahora = val(pd.concat([pd.read_csv(f, dtype=str).assign(archivo=f.name) for f in sorted(CL.glob("*_adjudicado.csv")) if "_dirigida_" not in f.name]))
x = antes.merge(ahora, on=["archivo", "id_nota", "id_victima"], how="left", suffixes=("_antes", "_ahora"))
ctl = {"adjudicaciones_validas_en_el_respaldo": len(antes), "siguen_iguales_en_su_archivo": int((x.codigo_adjudicado_antes == x.codigo_adjudicado_ahora).sum()),
       "cambiadas_o_perdidas": int((x.codigo_adjudicado_antes != x.codigo_adjudicado_ahora).sum())}
nuevas = [pd.read_csv(f, dtype=str) for f in sorted(CL.glob("*_dirigida_*_adjudicado.csv"))]
if nuevas:
    nv = val(pd.concat(nuevas)); k = set(zip(nv.id_nota, nv.id_victima))
    ctl["adjudicaciones_de_esta_tanda"] = len(nv)
    ctl["pares_con_adjudicacion_anterior_reemplazada (La Opinión, texto vacío)"] = int(sum((a, b) in k for a, b in zip(antes.id_nota, antes.id_victima)))
(dv.DIRIGIDA / ("union_adjudicacion.json" if COD == dv.COD else "union_adjudicacion_ENSAYO.json")).write_text(json.dumps(ctl, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(ctl, indent=1, ensure_ascii=False))
if ctl["cambiadas_o_perdidas"]:
    sys.exit("ATENCIÓN: cambió alguna adjudicación anterior; revisar antes de construir la base")
