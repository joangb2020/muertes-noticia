"""Llena ``resultados/para_figuras/``, la entrada única de las figuras, con nombres estables.

Cada archivo de destino sale de una tabla que produce un guion del repositorio. La correspondencia
(destino, origen, guion) está en ``COPIAS`` y se repite en ``resultados/para_figuras/LEEME.md``. Las salidas de
los cálculos nuevos C1 a C5 las escriben sus propios guiones en la misma carpeta; aquí solo se listan.
"""

from __future__ import annotations

import shutil
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
DESTINO = RAIZ / "resultados" / "para_figuras"

# (destino, origen relativo a la raíz, guion que produce el origen, qué es)
COPIAS = [
    ("celdas_base.csv", "datos/base/celdas_v10.csv", "datos/base (sin guion: base congelada)",
     "celdas víctima por medio con su estado; Figura 1a y Figura 2"),
    ("medios_base.csv", "datos/base/medios_v10.csv", "datos/base (sin guion: base congelada)",
     "medios con nombre, capa y observación por año; Figura 1a"),
    ("flujo_lectura.json", "analisis/a01_base_y_cifra/tablas/06_flujo_lectura.json",
     "analisis/a01_base_y_cifra/06_flujo_lectura.py", "embudo del archivo a la celda; Figura 2"),
    ("direccion_error.json", "analisis/a01_base_y_cifra/tablas/07_direccion_error.json",
     "analisis/a01_base_y_cifra/07_direccion_error.py", "fragilidad de las 354 y revisión de ceros; Figura 4"),
    ("marco_puro.csv", "analisis/a01_base_y_cifra/conciliacion/v3_02_marco_puro.csv",
     "analisis/a01_base_y_cifra/conciliacion/v3_02_marco_puro.py", "marco puro; Figura 4"),
    ("marco_ampliado_escalera.csv", "analisis/a01_base_y_cifra/marco_ampliado/escalera.csv",
     "analisis/a01_base_y_cifra/marco_ampliado/f09_escalera.py", "escalera del marco ampliado; Figura 4"),
    ("nulo_contrastes.csv", "analisis/a02_red/nulo_lazos/tablas/v2_03_contrastes.csv",
     "analisis/a02_red/nulo_lazos/v2_03_tablas.R", "contrastes del nulo (usar nulo == lz_emp); Figuras 3 y 5b"),
    ("nulo_correcciones.csv", "analisis/a02_red/nulo_lazos/tablas/v2_03_correcciones.csv",
     "analisis/a02_red/nulo_lazos/v2_03_tablas.R", "Holm y Bonferroni (nulo lz_emp, familia F25); Figura 5b"),
    ("modelos_bondad_ajuste.csv", "analisis/a03_modelos/modelos_dos_mascaras/tablas/01_simetrica_bondad_ajuste.csv",
     "analisis/a03_modelos/modelos_dos_mascaras/guiones/01_modelos_mascara.R",
     "bondad de ajuste por simulación con la máscara de la red; Figura 6a"),
    ("captura_estimadores.csv", "analisis/a04_captura/resultados/p3_tabla_estimadores.csv",
     "analisis/a04_captura/guiones/r03_estimadores.R", "estimadores de captura y recaptura; Figura 6b"),
]


# Salidas que escriben los cálculos nuevos (no se copian; se listan en el LEEME).
NUEVAS = [
    ("juguete_matriz.csv, juguete_enumeracion.csv, juguete_resumen.csv", "analisis/a02_red/20_juguete.py",
     "C1: el juguete 8 × 4 (matriz, las 188 matrices con su NODF, resumen); Figura 3a y 3b"),
    ("juguete_cadena.csv", "analisis/a02_red/20b_juguete_cadena.R",
     "C1: pruebas de las cadenas en el juguete y en el contraejemplo (las lee pruebas/test_cadena.py)"),
    ("escalera_peldanos.csv", "analisis/a02_red/21_escalera.R", "C2: peldaños 0 a 2 de la escalera; Figura 5a"),
    ("tabla_por_anio.csv", "analisis/a02_red/22_tabla_por_anio.R", "C3: Tabla 2 por año"),
    ("red_barajada_estados.csv", "analisis/a02_red/23_red_barajada.R",
     "C4: estados por celda (base, observado y barajado), posiciones por grado, sin identificadores; Figura 1a y 1b"),
    ("cota_mascaras.csv", "analisis/a01_base_y_cifra/c6_cota_mascara_red.py",
     "C6: sin nota, cota inferior, celdas sin observar y aristas con las dos máscaras"),
    ("nulo_lazos_estadisticos.csv, nulo_lazos_observado.csv, nulo_lazos_parametros.csv", "analisis/a02_red/24_exportar_nulo.R",
     "C5: los 20 000 estadísticos del nulo de lazos; Figuras 3c y 5a (peldaño 3 y hecho)"),
]


def escribir_leeme() -> None:
    """Escribe ``LEEME.md`` con la tabla archivo, origen y guion."""
    lineas = [
        "# Entrada única de las figuras",
        "",
        "Generado por `analisis/comun/para_figuras.py`. No editar a mano.",
        "",
        "| Archivo | De dónde sale | Guion | Qué es |",
        "|---|---|---|---|",
    ]
    for destino, origen, guion, que in COPIAS:
        lineas.append(f"| `{destino}` | `{origen}` | `{guion}` | {que} |")
    for destino, guion, que in NUEVAS:
        estado = "" if all((DESTINO / d.strip()).exists() for d in destino.split(",")) else " (aún no escrito)"
        lineas.append(f"| `{destino}`{estado} | cálculo propio | `{guion}` | {que} |")
    lineas += ["", "Las cifras sueltas que rotulan las figuras se leen de `cifras/cifras.csv` por su clave."]
    (DESTINO / "LEEME.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main() -> None:
    """Copia las tablas y escribe el LEEME."""
    DESTINO.mkdir(parents=True, exist_ok=True)
    for destino, origen, _, _ in COPIAS:
        shutil.copyfile(RAIZ / origen, DESTINO / destino)
    escribir_leeme()
    print(f"para_figuras: {len(COPIAS)} archivos copiados escritos en {DESTINO.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
