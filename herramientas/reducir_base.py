"""Quita de la copia publicada de la base las columnas que ningún cálculo lee y que, cruzadas con la lista pública
de origen, ayudan a identificar a cada víctima o a cada hecho.

Columnas quitadas (comprobado con búsqueda en analisis/, figuras/ y pruebas/: ningún guion las lee de estos archivos):

- ``victimas_v10.csv``: ``responsable_lista``.
- ``hechos_v10.csv``: ``fecha``, ``departamento``, ``municipio``, ``divipola_mpio`` (ningún cálculo lee este archivo;
  el hecho se forma desde ``victimas_v10.csv``).
- ``pares_v10.csv``: las salidas del segundo lector que ningún cálculo usa (``B_regla_sin_nombre`` y las de la lista
  ``QUITAR``). Se conservan ``B_codigo_crudo``, ``B_nombra`` y ``B_rol_nombrado``, que leen los estudios de texto.

Se quedan, porque algún guion las lee: en ``victimas_v10.csv``, ``lat`` y ``lon`` (cercanía a 250 km de la sede,
``analisis/a02_red/03_cercania.R``), ``sexo_inferido`` (``analisis/a02_red/margenes_fijos/01_base_red.R``,
``analisis/a03_modelos/modelos/funciones.R``), ``fecha``, ``municipio`` y ``departamento`` (orden del núcleo y máscara
de la red, región, PDET). La base de origen fuera del repositorio no se toca.

El guion es idempotente: si una columna ya no está, no hace nada con ella. Reescribe cada archivo con el mismo fin de
línea y actualiza bytes y SHA-256 en ``datos/base/MANIFIESTO.json``, donde anota las columnas quitadas.
Uso: python herramientas/reducir_base.py
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "datos" / "base"
QUITAR = {
    "victimas_v10.csv": ["responsable_lista"],
    "hechos_v10.csv": ["fecha", "departamento", "municipio", "divipola_mpio"],
    "pares_v10.csv": ["B_regla_sin_nombre", "B_es_otra_victima", "B_apellido_coincide", "B_trata_muerte",
                      "B_responsable", "B_atribuye", "B_voces", "B_estigma", "B_quien_estigma", "B_agencia",
                      "B_organizacion_social", "B_hecho_colectivo", "B_replica_agencia", "B_formato", "B_version",
                      "B_huella", "B_modelo", "B_digest"],
}


def reducir(ruta: Path, columnas: list[str]) -> list[str]:
    """Reescribe el CSV sin esas columnas y devuelve las que quitó."""
    crudo = ruta.read_bytes()
    fin = "\r\n" if b"\r\n" in crudo[:4096] else "\n"
    filas = list(csv.reader(io.StringIO(crudo.decode("utf-8"), newline="")))
    cabecera = filas[0]
    quitar = [c for c in columnas if c in cabecera]
    if not quitar:
        return []
    conservar = [i for i, c in enumerate(cabecera) if c not in quitar]
    salida = io.StringIO(newline="")
    escritor = csv.writer(salida, lineterminator=fin)
    for fila in filas:
        escritor.writerow([fila[i] for i in conservar])
    ruta.write_bytes(salida.getvalue().encode("utf-8"))
    return quitar


def main() -> None:
    """Quita las columnas y actualiza el manifiesto."""
    manifiesto_ruta = BASE / "MANIFIESTO.json"
    manifiesto = json.loads(manifiesto_ruta.read_text(encoding="utf-8"))
    anotadas = manifiesto.setdefault("columnas_quitadas", {})
    for archivo, columnas in QUITAR.items():
        quitadas = reducir(BASE / archivo, columnas)
        if quitadas:
            anotadas[archivo] = sorted(set(anotadas.get(archivo, [])) | set(quitadas))
        print(f"{archivo}: quitadas {len(quitadas)}")
    for entrada in manifiesto["archivos"]:
        datos = (BASE / entrada["archivo"]).read_bytes()
        entrada["bytes"] = len(datos)
        entrada["sha256"] = hashlib.sha256(datos).hexdigest()
    manifiesto["nota_columnas_quitadas"] = (
        "Copia publicada: se quitaron columnas que ningún cálculo lee (herramientas/reducir_base.py; ver DATOS.md).")
    manifiesto_ruta.write_text(json.dumps(manifiesto, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
