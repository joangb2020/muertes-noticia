# correr_pruebas.py: corre todas las pruebas del instrumento v10 y deja el resultado en intermedios\instrumento_v10\pruebas.json.
#   1. Batería de 00_revision\construccion\pruebas contra interfaz_v10.py: todo verde, salvo la prueba de datos que se deselecciona
#      (test_la_fecha_del_mapa_es_la_de_colombia_en_las_notas_leidas: no usa el módulo; mide los CSV de mapas de la v9, que guardaron la
#      fecha en UTC sin hora. En la v10 la fecha se resuelve aparte; la reemplaza tests\test_fechas_reales.py).
#   2. La misma batería contra interfaz_v9.py: debe fallar exactamente en fallos_conocidos_v9.txt (regresión del modo v9 en la suite).
#   3. Pruebas propias (tests\): regresión bit a bit de la v9 con datos reales, una prueba o más por corrección, verdad por celda.
# Uso: python -I correr_pruebas.py
import sys, os, subprocess, pathlib, json, re
AQUI = pathlib.Path(__file__).resolve().parent
SUITE = AQUI.parents[2] / "00_revision" / "construccion" / "pruebas"
SAL = AQUI.parents[1] / "intermedios" / "instrumento_v10"
PY = sys.executable
DESELECT = ["tests/test_09_casos_reales.py::test_la_fecha_del_mapa_es_la_de_colombia_en_las_notas_leidas"]


def pytest(cwd, args, env_extra=None):
    env = dict(os.environ, **(env_extra or {}))
    r = subprocess.run([PY, "-I", "-W", "ignore", "-m", "pytest", "-q", *args], cwd=cwd, capture_output=True, text=True, env=env, timeout=3600)
    ult = [l for l in r.stdout.splitlines() if re.search(r"\d+ (passed|failed)", l)]
    return {"codigo": r.returncode, "resumen": ult[-1] if ult else r.stdout[-500:], "fallos": [l for l in r.stdout.splitlines() if l.startswith("FAILED")]}


def main():
    res = {}
    args10 = [f"--instrumento={AQUI / 'interfaz_v10.py'}"] + [f"--deselect={d}[{a}]" for d in DESELECT for a in (2024, 2025)]
    res["bateria_v10"] = pytest(SUITE, args10)
    f9 = SAL / "_fallos_bateria_modo_v9.txt"
    res["bateria_modo_v9"] = pytest(SUITE, [f"--instrumento={AQUI / 'interfaz_v9.py'}"], {"ESCRIBIR_FALLOS": str(f9)})
    con = {l.strip() for l in (SUITE / "fallos_conocidos_v9.txt").read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")}
    obt = {l.strip() for l in f9.read_text(encoding="utf-8").splitlines() if l.strip()} if f9.exists() else set()
    res["bateria_modo_v9"]["igual_a_fallos_conocidos_v9"] = con == obt
    res["bateria_modo_v9"]["solo_en_modo_v9"] = sorted(obt - con); res["bateria_modo_v9"]["solo_en_conocidos"] = sorted(con - obt)
    res["bateria_modo_v9"].pop("fallos")
    res["propias"] = pytest(AQUI, [])
    (SAL / "pruebas.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
