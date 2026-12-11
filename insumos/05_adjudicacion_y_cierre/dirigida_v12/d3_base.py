# d3_base.py: envoltorio de 02_datos\scripts\cierre_v10\f5_base.py que escribe la base en OTRA carpeta.
# f5_base.py tiene fija la carpeta de salida (base_v10_cerrada). Este envoltorio no lo edita: lee su código, cambia en memoria la
# única línea que fija la salida y lo ejecuta tal cual (mismo c07b, mismo base_comun, misma verdad.py). Se niega a escribir en
# base_v10_cerrada. Sirve para la reproducción previa (paso 0) y para construir la base nueva (d9_base_v12.py lo llama).
# Uso: python -I d3_base.py --salida <carpeta> [--sin-c07b]
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import dv_comun as dv

F5 = dv.CIERRE / "f5_base.py"
LINEA = 'OUT = bc.RAIZ / "02_datos" / "base_v10_cerrada"; OUT.mkdir(exist_ok=True)'


def correr(salida, sin_c07b=False):
    salida = pathlib.Path(salida).resolve()
    if salida == dv.CERRADA.resolve() or dv.CERRADA.resolve() in salida.parents:
        sys.exit("la salida no puede ser base_v10_cerrada")
    salida.mkdir(parents=True, exist_ok=True)
    codigo = F5.read_text(encoding="utf-8")
    assert codigo.count(LINEA) == 1, "f5_base.py cambió: no encuentro la línea de salida"
    codigo = codigo.replace(LINEA, f"OUT = pathlib.Path(r'{salida}')")
    argv = sys.argv
    sys.argv = [str(F5)] + (["--sin-c07b"] if sin_c07b else [])
    sys.path.insert(0, str(dv.CIERRE))
    try:
        exec(compile(codigo, str(F5), "exec"), {"__name__": "__main__", "__file__": str(F5)})
    finally:
        sys.argv = argv
    return salida


if __name__ == "__main__":
    correr(sys.argv[sys.argv.index("--salida") + 1], sin_c07b="--sin-c07b" in sys.argv)
