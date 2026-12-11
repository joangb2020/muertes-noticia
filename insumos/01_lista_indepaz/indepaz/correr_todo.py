# correr_todo.py: corre la cadena completa de la fuente de casos (Indepaz) en orden. Con los crudos y la cache de la libreria
# ya presentes, 00, 01 y 01b no hacen peticiones de red (todo sale de la cache); si la cache se borro, las rehacen dentro
# del tope de la tarea indepaz_fase1 (200). Uso: python -I correr_todo.py
import subprocess, sys, pathlib
AQUI = pathlib.Path(__file__).resolve().parent
for s in ["00_descubrir.py", "01b_wayback_consultar.py", "01_bajar_listas.py", "02_parsear_html.py", "03_parsear_pdf.py",
          "04_unificar.py", "05_reproducir_v9.py", "06_exportar.py", "07_validar_fechas_2016.py"]:
    print(f"==== {s}", flush=True)
    r = subprocess.run([sys.executable, "-I", "-W", "ignore", str(AQUI / s)], cwd=str(AQUI))
    if r.returncode != 0:
        sys.exit(f"fallo {s}")
