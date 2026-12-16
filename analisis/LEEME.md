# Análisis: carpetas y correspondencia con la organización anterior

Los cálculos leen `datos/` (y las cachés de `resultados/cache/`) y escriben en su carpeta o en `resultados/`. Las rutas
salen de `comun/rutas.py` y `comun/rutas.R` (raíz en `MN_REPO` o la carpeta que contiene `reproducir.py`). Qué guion
corre en cada modo: `python reproducir.py --listar`.

| Carpeta | Contenido |
|---|---|
| `comun/` | `rutas.*`; `red_comun.R` (datos del núcleo, máscara de la red, NODF, homofilia, valor p de dos colas `p_mc`); `nulo_lazos.R` (lazos sin cuerdas y la cadena en R); `nucleos.cpp` (cadenas en C++); `red_datos.R` (red con la máscara de la red y estadísticos de la escalera); `nodf.py` (NODF en Python, misma convención); `macros_tex.py`; `para_figuras.py` (llena `resultados/para_figuras/`). |
| `a01_base_y_cifra/` | Cifras ancla, flujo de lectura (06), kappa (06b), dirección del error (07), cifras canónicas (08), brechas (09, archivo de trabajo), cota con la máscara de la red (`c6_cota_mascara_red.py`); `tablas/` del reanálisis; `conciliacion/`, `marco_ampliado/`, `revision_de_ceros/`. |
| `a02_red/` | Nulo de la familia con bola curva (01, 02), cercanía (03), mezcla (04), réplica de La Silla (10), figura de nulos (11); `nulo_lazos/` (cadena de ciclos: verificación, cadena, tablas); `margenes_fijos/` (primer nulo de la red); cálculos nuevos `20_juguete.py`, `20b_juguete_cadena.R`, `21_escalera.R`, `22_tabla_por_anio.R`, `23_red_barajada.R`, `24_exportar_nulo.R`. |
| `a03_modelos/` | Validación pareada de los modelos (05); `modelos/`, `bloques/`, `sensibilidad/`; `modelos_dos_mascaras/`. |
| `a04_captura/` | Captura y recaptura con los medios como listas: guiones y resultados agregados. |
| `a05_masacres/` | `masacres/` y `masacres_parte3/`. |
| `a06_anios/` | `todos_los_anios/` y `serie_de_tiempo/`. |
| `a07_texto_y_grupos/` | `texto/`, `grupos_armados/`, `texto_tiempo/`. |
| `a08_lectura_humana/` | Diseño de la validación por lectura humana. |
| `a09_cifras/` | Generadores de macros: `x02_cifras_externos.py`, `x07_cifras_v2.py`, `cifras_anios.py`, `cifras_g1.py`, `cifras_masacres_p3.py`, `cifras_documento.py` (las cifras que antes se escribían a mano), `cifras_nuevas.py` y `cifras_pedidas.py`. Las canónicas salen de `a01_base_y_cifra/08_cifras_canonicas.py`. |
| `historico/` | Verificaciones que no producen cifras (`integracion/`, `contradicciones/`). |

`MANIFIESTO_TABLAS.json` guarda las huellas de las tablas públicas de los estudios (rutas relativas a esta carpeta).

## Correspondencia

| Antes | Ahora |
|---|---|
| `analisis/cifras_ancla.py` | `a01_base_y_cifra/cifras_ancla.py` |
| `analisis/rutas.py`, `analisis/rutas.R` | `comun/rutas.py`, `comun/rutas.R` |
| `ronda_2026-12-11/reanalisis/comun.R` | `comun/red_comun.R` |
| `ronda_2026-12-11/reanalisis/{00,01,02,03,04,10,11}_*.R`, `figuras/` | `a02_red/` |
| `ronda_2026-12-11/reanalisis/05_modelos_validacion.R` | `a03_modelos/` |
| `ronda_2026-12-11/reanalisis/{06,06a,06b,07,08,09}_*.py`, `cifras_canonicas.*`, `tablas/` | `a01_base_y_cifra/` |
| `ronda_2026-12-11/reanalisis/LEEME.md` | `a01_base_y_cifra/LEEME_reanalisis.md` |
| `ronda_2026-12-11/verificaciones/nulo/` (`v2_nucleos.cpp` → `comun/nucleos.cpp`) | `a02_red/nulo_lazos/` |
| `ronda_2026-12-11/verificaciones/conciliacion/` | `a01_base_y_cifra/conciliacion/` |
| `ronda_2026-12-11/verificaciones/integracion/` (x02 y x07 → `a09_cifras/`) | `historico/integracion/` |
| `ronda_2026-12-11/verificaciones/contradicciones/`, `LEEME.md` | `historico/` |
| `ronda_2026-12-11/verificaciones/texto_tiempo/` | `a07_texto_y_grupos/texto_tiempo/` |
| `ronda_2026-12-11/marco_ampliado/`, `revision_de_ceros/` | `a01_base_y_cifra/` |
| `ronda_2026-12-11/masacres/`, `ronda_2026-12-12/masacres_parte3/` | `a05_masacres/` |
| `ronda_2026-12-12/todos_los_anios/`, `ronda_2026-12-11/serie_de_tiempo/` | `a06_anios/` |
| `ronda_2026-12-12/modelos_dos_mascaras/`, `modelos/`, `bloques/`, `sensibilidad/` | `a03_modelos/` |
| `texto/`, `ronda_2026-12-11/grupos_armados/` | `a07_texto_y_grupos/` |
| `ronda_2026-12-11/lectura_humana/` | `a08_lectura_humana/` |
| `ronda_2026-12-11/bibliografia/` | `docs/bibliografia/` |
| `red/` | `a02_red/margenes_fijos/` |
| `ronda_2026-12-1{1,2}/MANIFIESTO_TABLAS.json` | `MANIFIESTO_TABLAS.json` (uno solo) |
| Fuera del repositorio: generadores `cifras_anios.py`, `cifras_g1.py`, `cifras_masacres_p3.py` del informe | `a09_cifras/` |
| Fuera: guiones y resultados agregados de captura y recaptura | `a04_captura/` |
| Fuera: `c04_dc_lazos` y `c04_dc_cadena` | `comun/nulo_lazos.R` |
| Fuera: cachés del nulo | `resultados/cache/nulo/` (huellas en `cifras/HUELLAS_CACHE.json`) |
| Fuera: macros del documento escritas a mano | `a09_cifras/cifras_documento.py` |
| `articulo/{informe_15,fuente,*.pdf}` | `articulo/anteriores/` |
| `docs/ronda_2026-12-1{1,2}/` | `docs/estudios/2026-12-1{1,2}/` |
| `README.md` anterior | `docs/PANORAMA.md` |
