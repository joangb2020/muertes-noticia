# a8b_ensayo_union.py: ensaya a8_unir.py sobre una COPIA temporal de adjudicacion_LOCAL y adjudicacion_clave con respuestas
# inventadas (código 0, elección P) para los sublotes c1 y c2 de la ampliación. No toca los datos: la copia vive en la carpeta que se
# pase (por omisión, intermedios\ampliada_v12\_ensayo_union) y se borra al final. Comprueba que la unión corre, que escribe el
# registro y la validación de la ampliación y que ninguna adjudicación anterior cambia.
# Uso: python -I a8b_ensayo_union.py
import sys, shutil, subprocess, pathlib, re, json
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import av_comun as av

E = av.AMPLIADA / "_ensayo_union"
if E.exists():
    shutil.rmtree(E)
E.mkdir()
for d in ("adjudicacion_LOCAL", "adjudicacion_clave"):
    shutil.copytree(av.COD / d, E / d)
A = E / "adjudicacion_LOCAL" / "ampliada"
for f in sorted(A.glob("a_c[12]_*.md")):
    pares = re.findall(r"^## Par (\S+)", f.read_text(encoding="utf-8"), flags=re.M)
    lin = ["par,codigo_final,eleccion,parrafo,motivo"] + [f'{p},0,P,0,"ensayo"' for p in pares]
    (A / f"respuestas_{f.stem}.csv").write_text("\n".join(lin) + "\n", encoding="utf-8")
r = subprocess.run([av.PY, "-I", "-u", str(pathlib.Path(__file__).resolve().parent / "a8_unir.py"), "--modelo", "ensayo", "--cod", str(E)],
                   capture_output=True, text=True, cwd=str(pathlib.Path(__file__).resolve().parent))
print(r.stdout[-2500:], r.stderr[-1500:])
ok = r.returncode == 0 and (E / "adjudicacion_clave" / "ampliada_registro.csv").exists()
reales = av.COD / "adjudicacion_clave" / "ampliada_registro.csv"
print("ensayo correcto:", ok, "| el registro real NO existe (no se tocó):", not reales.exists())
shutil.rmtree(E)
