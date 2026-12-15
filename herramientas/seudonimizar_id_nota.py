"""Reemplaza ``id_nota`` de la copia publicada de la base por un seudónimo con clave.

En la base de trabajo, ``id_nota`` es el SHA-1 de la dirección canónica de la nota. Como los mapas del sitio son
públicos, ese SHA-1 se invierte recalculándolo sobre sus direcciones. La copia publicada lleva en su lugar

    id_nota = HMAC-SHA-256(sal, sha1_de_la_direccion)[:16]   (16 hexadecimales)

con una sal aleatoria de 32 bytes que vive en un archivo LOCAL fuera de git (por omisión
``herramientas/sal_id_nota_LOCAL.txt``; otra ruta con la variable ``MN_SAL_ID_NOTA``). Sin la sal no se puede revertir
el seudónimo ni volver a enlazar la base publicada con la base de trabajo, la caché de páginas o los mapas del sitio;
con ella, el enlace se rehace aplicando la misma función al SHA-1 de la base de trabajo.

Ningún guion del mando recalcula ``id_nota`` desde la dirección: los cálculos solo cuentan notas distintas y unen
pares dentro de la base, y eso no cambia con una función inyectiva (el guion comprueba que no haya colisiones). Los
guiones de la etapa local que sí calculan el SHA-1 de una dirección leen la base de trabajo, no esta copia.

Archivos versionados con ``id_nota``: ``datos/base/pares_v10.csv`` (único; el guion busca la columna en todos los CSV
de ``datos/base``). El guion es idempotente: si los valores ya tienen 16 hexadecimales, no hace nada. Reescribe con el
mismo fin de línea y actualiza bytes y SHA-256 en ``datos/base/MANIFIESTO.json``.

Uso: python herramientas/seudonimizar_id_nota.py            (crea la sal si no existe)
"""

from __future__ import annotations

import csv
import hashlib
import hmac
import io
import json
import os
import re
import secrets
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
BASE = RAIZ / "datos" / "base"
SAL = Path(os.environ.get("MN_SAL_ID_NOTA", RAIZ / "herramientas" / "sal_id_nota_LOCAL.txt"))
LARGO = 16
SHA1 = re.compile(r"[0-9a-f]{40}")


def leer_sal() -> bytes:
    """Lee la sal (hexadecimal); si no existe, la crea."""
    if not SAL.exists():
        SAL.write_text(secrets.token_hex(32) + "\n", encoding="ascii")
        print(f"sal nueva en {SAL}")
    return bytes.fromhex(SAL.read_text(encoding="ascii").strip())


def seudonimo(sal: bytes, sha1: str) -> str:
    """HMAC-SHA-256 del SHA-1 de la dirección, truncado a 16 hexadecimales."""
    return hmac.new(sal, sha1.encode("ascii"), hashlib.sha256).hexdigest()[:LARGO]


def seudonimizar(ruta: Path, sal: bytes) -> int:
    """Reescribe la columna id_nota de un CSV; devuelve cuántos valores cambió (0 si ya estaba hecho)."""
    crudo = ruta.read_bytes()
    fin = "\r\n" if b"\r\n" in crudo[:4096] else "\n"
    filas = list(csv.reader(io.StringIO(crudo.decode("utf-8"), newline="")))
    if "id_nota" not in filas[0]:
        return 0
    i = filas[0].index("id_nota")
    valores = {f[i] for f in filas[1:]}
    if all(len(v) == LARGO for v in valores):
        return 0
    malos = [v for v in valores if not SHA1.fullmatch(v)]
    if malos:
        raise ValueError(f"{ruta.name}: {len(malos)} valores de id_nota sin forma de SHA-1")
    mapa = {v: seudonimo(sal, v) for v in valores}
    if len(set(mapa.values())) != len(mapa):
        raise ValueError(f"{ruta.name}: colisión al truncar el seudónimo")
    salida = io.StringIO(newline="")
    escritor = csv.writer(salida, lineterminator=fin)
    escritor.writerow(filas[0])
    for fila in filas[1:]:
        fila[i] = mapa[fila[i]]
        escritor.writerow(fila)
    ruta.write_bytes(salida.getvalue().encode("utf-8"))
    return len(mapa)


def main() -> None:
    """Seudonimiza id_nota en los CSV de datos/base y actualiza el manifiesto."""
    sal = leer_sal()
    for ruta in sorted(BASE.glob("*.csv")):
        n = seudonimizar(ruta, sal)
        if n:
            print(f"{ruta.name}: {n} valores de id_nota seudonimizados")
    manifiesto_ruta = BASE / "MANIFIESTO.json"
    manifiesto = json.loads(manifiesto_ruta.read_text(encoding="utf-8"))
    for entrada in manifiesto["archivos"]:
        datos = (BASE / entrada["archivo"]).read_bytes()
        entrada["bytes"] = len(datos)
        entrada["sha256"] = hashlib.sha256(datos).hexdigest()
    manifiesto["nota_id_nota"] = (
        "id_nota es HMAC-SHA-256 con sal del SHA-1 de la dirección, truncado a 16 hexadecimales "
        "(herramientas/seudonimizar_id_nota.py; la sal no se distribuye; ver DATOS.md).")
    manifiesto_ruta.write_text(json.dumps(manifiesto, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
