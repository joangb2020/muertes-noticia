# a8_unir.py: une las respuestas de los adjudicadores de la ampliación con sus claves.
# Envoltorio de cierre_v10\f4_unir.py (que no se edita; copia de dirigida_v12\d8_unir.py): lee su código, cambia en memoria la
# carpeta de sublotes (adjudicacion_LOCAL\cierre -> adjudicacion_LOCAL\ampliada) y los nombres del registro y de la validación
# (cierre_registro.csv -> ampliada_registro.csv; cierre_validacion.csv -> ampliada_validacion.csv), y lo ejecuta tal cual.
# Así los registros del cierre (847) y de la dirigida (51) quedan intactos.
# Entradas: adjudicacion_LOCAL\ampliada\sublotes.csv y respuestas_<sublote>.csv (una por sublote adjudicado).
# Después comprueba que ninguna adjudicación válida anterior cambió de código.
# OJO (lección de la dirigida): este guion NO tiene ayuda: cualquier llamada une. Pasar SIEMPRE --modelo <el que corrió de verdad>.
# Uso: python -I a8_unir.py --modelo claude-opus-5-5
#      (--cod <carpeta> solo para ensayar sobre una copia de adjudicacion_LOCAL y adjudicacion_clave; no toca los datos)
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import av_comun as av

if "--modelo" not in sys.argv:
    sys.exit("falta --modelo <modelo que corrió el adjudicador> (por ejemplo, claude-opus-5-5)")
F4 = av.CIERRE / "f4_unir.py"
codigo = F4.read_text(encoding="utf-8")
CAMBIOS = [('CIERRE = DIRL / "cierre"', 'CIERRE = DIRL / "ampliada"'), ('"cierre_registro.csv"', '"ampliada_registro.csv"'),
           ('"cierre_validacion.csv"', '"ampliada_validacion.csv"'), ('respuestas_lote_cierre_{s}.csv', 'respuestas_lote_ampliada_{s}.csv')]
for a, b in CAMBIOS:
    assert codigo.count(a) == 1, f"f4_unir.py cambió: no encuentro {a}"
    codigo = codigo.replace(a, b)
sys.path.insert(0, str(av.CIERRE)); sys.path.insert(0, str(av.CV))
COD = av.COD
if "--cod" in sys.argv:
    i = sys.argv.index("--cod"); COD = pathlib.Path(sys.argv[i + 1]); del sys.argv[i:i + 2]
    import base_comun as bc, c06_adjudicar as c06
    bc.COD = COD; c06.DIR = COD / "adjudicacion_LOCAL"; c06.CLAVE = COD / "adjudicacion_clave"
    print("ENSAYO en", COD)
sys.argv = [str(F4)] + sys.argv[1:]
exec(compile(codigo, str(F4), "exec"), {"__name__": "__main__", "__file__": str(F4)})

# control: adjudicaciones válidas del respaldo frente a las de ahora
CL = COD / "adjudicacion_clave"; RS = av.RESPALDO / "codificacion_v10" / "adjudicacion_clave"
val = lambda J: J[J.codigo_adjudicado.isin(["1", "M", "0", "X"])]
antes = val(pd.concat([pd.read_csv(f, dtype=str).assign(archivo=f.name) for f in sorted(RS.glob("*_adjudicado.csv"))]))
ahora = val(pd.concat([pd.read_csv(f, dtype=str).assign(archivo=f.name) for f in sorted(CL.glob("*_adjudicado.csv")) if "_ampliada_" not in f.name]))
x = antes.merge(ahora, on=["archivo", "id_nota", "id_victima"], how="left", suffixes=("_antes", "_ahora"))
ctl = {"adjudicaciones_validas_en_el_respaldo": len(antes), "siguen_iguales_en_su_archivo": int((x.codigo_adjudicado_antes == x.codigo_adjudicado_ahora).sum()),
       "cambiadas_o_perdidas": int((x.codigo_adjudicado_antes != x.codigo_adjudicado_ahora).sum())}
nuevas = [pd.read_csv(f, dtype=str) for f in sorted(CL.glob("*_ampliada_*_adjudicado.csv"))]
if nuevas:
    nv = val(pd.concat(nuevas)); k = set(zip(nv.id_nota, nv.id_victima))
    ctl["adjudicaciones_de_esta_ronda"] = len(nv)
    ctl["pares_con_adjudicacion_anterior"] = int(sum((a, b) in k for a, b in zip(antes.id_nota, antes.id_victima)))
(av.AMPLIADA / ("union_adjudicacion.json" if COD == av.COD else "union_adjudicacion_ENSAYO.json")).write_text(json.dumps(ctl, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(ctl, indent=1, ensure_ascii=False))
if ctl["cambiadas_o_perdidas"]:
    sys.exit("ATENCIÓN: cambió alguna adjudicación anterior; revisar antes de construir la base")
