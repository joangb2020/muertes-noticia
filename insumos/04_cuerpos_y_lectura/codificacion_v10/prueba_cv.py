# prueba_cv.py: pruebas del frente de codificacion v10 (corre con python -I prueba_cv.py; sin red, sin Ollama).
import sys, ast, pathlib
sys.path.insert(0, pathlib.Path(__file__).resolve().parent.as_posix())
import pandas as pd
from cv_comun import url_canonica, id_nota, COD, CORPUS, RAIZ
from c03_codificador_A import codificar_A
import b_modelo as B

fallos = []


def comprobar(nombre, cond):
    print(("ok    " if cond else "FALLA ") + nombre)
    if not cond: fallos.append(nombre)


# 1. URL canonica identica a la del instrumento v10 (se carga solo esa funcion de su archivo)
src = (RAIZ / "02_datos" / "scripts" / "instrumento_v10" / "instrumento.py").read_text(encoding="utf-8")
fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "url_canonica")
ns = {}; exec("import re, urllib.parse\n" + ast.get_source_segment(src, fn), ns)
urls = pd.read_csv(CORPUS / "urls_corpus.csv", dtype=str).url.tolist() if (CORPUS / "urls_corpus.csv").exists() else []
comprobar(f"url_canonica igual a la del instrumento en {len(urls)} URL", all(url_canonica(u) == ns["url_canonica"](u) for u in urls))
v = ["https://www.ejemplo.com/a/nota-uno/", "http://ejemplo.com/a/nota-uno", "https://ejemplo.com/a/nota-uno/amp", "https://ejemplo.com/a/nota-uno?utm_source=x#f"]
comprobar("id de nota estable ante www, barra final, amp, parametros y fragmento", len({id_nota(x) for x in v}) == 1)

# 2. Codificador A
vic = {"id": "L2099_001", "anio": 2099, "nombre": "Yeison Ávila Ávila", "seudonimo": None, "municipio": "Toribío", "departamento": "Cauca"}
nota = lambda tit, *ps: {"titulo": tit, "descripcion": "", "parrafos": [{"t": p, "papel": "cuerpo"} for p in ps]}
a = codificar_A(nota("Asesinan a líder comunal en Toribío", "Hombres armados dispararon contra un líder en Toribío."), vic)
comprobar("sin via municipio: municipio + rol + muerte sin nombre no es 1", a["codigo_A"] == "0" and a["A_sin_nombre_rol_lugar"] == 1)
a = codificar_A(nota("Duelo en el Cauca", "A Jeison Ávila le quitaron la vida en la vereda."), vic)
comprobar("variante de una letra en el nombre y lexico ampliado (le quitaron la vida)", a["codigo_A"] == "1")
a = codificar_A(nota("Reunión comunal", "Yeison Ávila Ávila presidió la junta en Toribío."), vic)
comprobar("nombre sin termino de muerte: M", a["codigo_A"] == "M" and a["A_posiciones"] == 3)
a = codificar_A(nota("Homenaje", "Ávila, el ganador del torneo, celebró en Toribío."), vic)
comprobar("apellido repetido por posicion: un token en el texto cuenta dos posiciones; sin nombre de pila es X si esta el municipio",
          a["A_posiciones"] == 2 and a["codigo_A"] in ("M", "1"))

# 3. Validador de B
ver = B.cargar_version("b_v1")
comprobar("validador detecta valores fuera de escala", any("fuera de la escala" in p for p in B.validar({**{k: "" for k in ver["esquema"]["required"]}, "codigo": "Z"}, ver["esquema"])))

# 4. Particion sin fuga
E = pd.read_csv(COD / "eval_pares.csv", dtype=str)
comprobar("ninguna nota en desarrollo y evaluacion a la vez", E.groupby("id_nota").particion.nunique().max() == 1)
print("fallos:", len(fallos))
sys.exit(1 if fallos else 0)
