"""Reúne las cifras de todos los generadores y escribe el registro único ``cifras/cifras.csv`` y ``cifras/cifras.tex``.

Fuentes, en el orden en que el documento las carga (el mismo de la referencia congelada):

1. ``cifras_canonicas``: ``analisis/a01_base_y_cifra/08_cifras_canonicas.py`` (con su tabla de metadatos).
2. ``cifras_f11``: ``analisis/a09_cifras/cifras_documento.py``.
3. ``cifras_grupos``: ``analisis/a07_texto_y_grupos/grupos_armados/g12_cifras.py`` (etapa local: se lee su salida).
4. ``cifras_externos``: ``analisis/a09_cifras/x02_cifras_externos.py``.
5. ``cifras_v2``: ``analisis/a09_cifras/x07_cifras_v2.py``.
6. ``cifras_masacres``: ``analisis/a05_masacres/masacres/guiones/m14_cifras.py`` (etapa local: se lee su salida).
7. ``cifras_masacres_p3``, ``cifras_g1``, ``cifras_anios``: los generadores homónimos de ``analisis/a09_cifras``.
8. ``cifras_sensibilidad``: ``resultados/cifras_generadas/cifras_sensibilidad.tex``, de los guiones de
   ``analisis/a10_sensibilidad`` (``07_cifras_sensibilidad.py``; la salida está versionada y es obligatoria).
9. Cálculos nuevos (C1 a C6) y macros pedidas por el artículo: ``resultados/cifras_generadas/nuevas_*.csv``.

Las dos claves canónicas renombradas (``escenarioFtres*`` → ``escenarioCenso*``) se escriben con los dos nombres de
macro, para que los textos que usan el nombre anterior compilen igual. Este guion no calcula nada: solo reúne.
"""

from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "analisis" / "comun"))
from macros_tex import comentarios_de_macros, leer_macros, linea_macro  # noqa: E402

GENERADAS = RAIZ / "resultados" / "cifras_generadas"
A = RAIZ / "analisis"
FUENTES = [
    ("cifras_canonicas", A / "a01_base_y_cifra" / "cifras_canonicas.tex", "analisis/a01_base_y_cifra/08_cifras_canonicas.py"),
    ("cifras_f11", GENERADAS / "cifras_documento.tex", "analisis/a09_cifras/cifras_documento.py"),
    ("cifras_grupos", A / "a07_texto_y_grupos" / "grupos_armados" / "cifras_grupos.tex",
     "analisis/a07_texto_y_grupos/grupos_armados/g12_cifras.py"),
    ("cifras_externos", GENERADAS / "cifras_externos.tex", "analisis/a09_cifras/x02_cifras_externos.py"),
    ("cifras_v2", GENERADAS / "cifras_v2.tex", "analisis/a09_cifras/x07_cifras_v2.py"),
    ("cifras_masacres", A / "a05_masacres" / "masacres" / "cifras_masacres.tex",
     "analisis/a05_masacres/masacres/guiones/m14_cifras.py"),
    ("cifras_masacres_p3", GENERADAS / "cifras_masacres_p3.tex", "analisis/a09_cifras/cifras_masacres_p3.py"),
    ("cifras_g1", GENERADAS / "cifras_g1.tex", "analisis/a09_cifras/cifras_g1.py"),
    ("cifras_anios", GENERADAS / "cifras_anios.tex", "analisis/a09_cifras/cifras_anios.py"),
    ("cifras_sensibilidad", GENERADAS / "cifras_sensibilidad.tex", "analisis/a10_sensibilidad/"),
]
OPCIONALES: set[str] = set()   # toda fuente es obligatoria: si falta, el registro no se escribe
RENOMBRADAS = {"cifEscenarioCensoSinNota": "cifEscenarioFtresSinNota",
               "cifEscenarioCensoCerosFalsos": "cifEscenarioFtresCerosFalsos"}
COLUMNAS = ["clave", "valor", "texto", "unidad", "denominador", "clase", "metodo", "semilla", "guion", "origen", "grupo"]


def valor_de_texto(texto: str) -> str:
    """Convierte el texto de una macro en número (punto decimal) si es un número; si no, devuelve vacío."""
    limpio = texto.replace("\\,", "").replace("{,}", ",").replace("$-$", "-").replace("~", "").strip()
    if re.fullmatch(r"-?\d+(,\d+)?", limpio):
        return limpio.replace(",", ".")
    return ""


def canonicas() -> dict[str, dict]:
    """Metadatos de las cifras canónicas, por nombre de macro."""
    with (A / "a01_base_y_cifra" / "cifras_canonicas.csv").open(encoding="utf-8") as f:
        return {"cif" + fila["clave"][0].upper() + fila["clave"][1:]: fila for fila in csv.DictReader(f)}


def nuevas() -> list[dict]:
    """Filas de los cálculos nuevos (C1 a C6), en el orden de sus archivos."""
    filas = []
    for ruta in sorted(GENERADAS.glob("nuevas_*.csv")):
        with ruta.open(encoding="utf-8") as f:
            for fila in csv.DictReader(f):
                filas.append({c: fila.get(c, "") for c in COLUMNAS} | {"grupo": "nuevas"})
    return filas


def reunir() -> list[dict]:
    """Devuelve todas las filas del registro, en orden."""
    meta = canonicas()
    filas = []
    for grupo, ruta, guion in FUENTES:
        if not ruta.exists() and grupo in OPCIONALES:
            continue
        if not ruta.exists():
            raise FileNotFoundError(f"falta la salida de {guion}: {ruta.relative_to(RAIZ)}")
        comentarios = comentarios_de_macros(ruta)
        for clave, texto in leer_macros(ruta):
            fila = {c: "" for c in COLUMNAS}
            fila.update(clave=clave, texto=texto, valor=valor_de_texto(texto), guion=guion, grupo=grupo,
                        origen=comentarios.get(clave, ""))
            if grupo == "cifras_canonicas" and clave in meta:
                m = meta[clave]
                fila.update(valor=m["valor"], unidad=m["unidad"], denominador=m["denominador"], semilla=m["semilla"],
                            guion=f"analisis/a01_base_y_cifra/{m['guion']}" if m["guion"].endswith(".py") else guion,
                            origen="analisis/a01_base_y_cifra/cifras_canonicas.csv", metodo=m.get("nota", ""))
            filas.append(fila)
            if clave in RENOMBRADAS:
                filas.append(dict(fila, clave=RENOMBRADAS[clave], origen=f"alias de \\{clave} (nombre anterior)"))
    claves = [f["clave"] for f in filas]
    for fila in nuevas():
        if fila["clave"] in claves:
            raise ValueError(f"clave nueva repetida: {fila['clave']}")
        filas.append(fila)
        claves.append(fila["clave"])
    if len(claves) != len(set(claves)):
        raise ValueError("hay claves repetidas en el registro")
    return filas


NOTAS_NUEVAS = """# Macros nuevas y macros sin guion

Generado por `cifras/escribir_cifras.py`. No editar a mano: las notas viven en ese guion.

## Notas

- **Juguete (C1).** La enumeración da 188 matrices, 24 llegan al NODF máximo y el p exacto es 0,128, como se esperaba.
  El NODF sale 60,19 (media nula 55,38), no 47,79 (media 43,98): con la convención del repositorio (la de `c04_nodf`)
  la víctima de grado 0 se quita antes de contar. Si se la deja, los pares de víctimas pasan de 21 a 28 y el NODF
  total da 1 625 / 34 = 47,79, que es el valor anterior. Manda el del guion.
- **Escalera (C2).** En el peldaño 2 (grados de víctima fijos, medios al azar) la homofilia por hecho queda dentro de
  la banda del nulo (z = 0,8); en los peldaños 0, 1 y 3 queda fuera. La región y la cercanía quedan fuera en todos.
  El peldaño «hecho como nodo» se calcula solo para los dos NODF y su observado es el de la red por hecho.
- **Tabla por año (C3).** El nulo por año (2 000 redes de lazos por año) terminó en unos 10 s por año: la Tabla 2
  lleva el nulo en las tres columnas.
- **Cota con la máscara de la red (C6).** Con la máscara de la red siguen 64 víctimas sin nota y la cota inferior
  sigue en 28; cambian las celdas sin observar (288) y las aristas (1 042).
- **Sin guion (cuatro macros de `cifras_documento.py`).** `nNotasUno` (1 195; la tabla del flujo da 1 196 notas con
  código final 1), `pdetDifIC`, `pdetOR` y `pdetORIC` (su tabla vive fuera del repositorio). Se copian de la
  referencia congelada y su origen lo dice.

## Macros nuevas

| Clave | Texto | Guion | Qué es |
|---|---|---|---|
"""


def escribir_nuevas_md(filas: list[dict]) -> None:
    """Escribe cifras/NUEVAS.md con las notas y la lista de macros nuevas."""
    lineas = [NOTAS_NUEVAS.rstrip("\n")]
    for f in filas:
        if f["grupo"] == "nuevas":
            lineas.append(f"| `{f['clave']}` | `{f['texto']}` | `{f['guion']}` | {f['metodo']} |")
    (RAIZ / "cifras" / "NUEVAS.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main() -> None:
    """Escribe cifras.csv, cifras.tex y NUEVAS.md."""
    filas = reunir()
    with (RAIZ / "cifras" / "cifras.csv").open("w", encoding="utf-8", newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=COLUMNAS)
        escritor.writeheader()
        escritor.writerows(filas)
    lineas = ["% cifras.tex: generado por cifras/escribir_cifras.py desde cifras/cifras.csv. No editar a mano."]
    grupo_actual = None
    for fila in filas:
        if fila["grupo"] != grupo_actual:
            grupo_actual = fila["grupo"]
            lineas.append(f"% ---- {grupo_actual}")
        lineas.append(linea_macro(fila["clave"], fila["texto"]))
    (RAIZ / "cifras" / "cifras.tex").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    escribir_nuevas_md(filas)
    print(f"cifras: {len(filas)} macros ({sum(f['grupo'] == 'nuevas' for f in filas)} nuevas)")


if __name__ == "__main__":
    main()
