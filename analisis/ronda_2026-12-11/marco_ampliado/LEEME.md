# Marco ampliado

Responde: de las 64 víctimas del núcleo (2024 y 2025, 418 víctimas) sin nota localizada en los once medios, ¿cuántas siguen sin nota cuando el marco se amplía a otros catálogos y a medios locales? La escalera final baja de 64 a 38 (9,1 % de 418) bajo el protocolo.

## Guiones

| Guion | Qué hace |
|---|---|
| `f00_explorar.py` | Conteos de las lecturas previas para las 64 víctimas sin nota; no escribe nada. |
| `f01_procedencia.py` | Reconstruye de dónde sale cada escalón de la escalera 64, 63, 47, 43. |
| `f02a_archivo.py` | Recupera notas que antes no se pudieron leer (vivas o en el archivo de Internet). |
| `f02b_residuo.py` | Junta las coincidencias ciertas aún no leídas en medios fuera del marco de los catálogos. |
| `f03_mc_violencia.py` | Completa el corpus de violencia de Media Cloud de junio de 2024 a enero de 2026 (usa la API, con tope de llamadas). |
| `f04_mapas_locales.py` | Recorre los mapas del sitio de medios locales de los departamentos con víctimas sin nota. |
| `f05_emparejar.py` | Aplica el instrumento v10 (reglas N, P y R) a los catálogos nuevos. |
| `f06_bajar.py`, `f06b_archivo.py` | Bajan los cuerpos de las coincidencias nuevas; las que dan 404 se buscan en el archivo de Internet. |
| `f07_codificar.py` | Codificación doble con el protocolo de la base: lector de reglas y lector `qwen3:8b` (versión b_v3). |
| `f07b_sensibilidad_pago.py` | Sensibilidad fuera de la escalera canónica: relee los pares de solo titular cuya página se declara gratuita. |
| `f08_adjudicar.py` | Adjudicación ciega de los desacuerdos entre los dos lectores. |
| `f09_escalera.py` | Escalera completa, procedencia por tipo de medio, por rol y año, y perfil de las que siguen sin nota. |

## Entradas

La base `02_datos/base_v12_ampliada` (solo lectura), las lecturas previas con GDELT y Media Cloud, las cachés de texto y los archivos de trabajo con `LOCAL` en el nombre (identificadores y textos), que no están en el repositorio. Las rutas absolutas se cambiaron por el marcador `<raiz_de_trabajo>`, y la carpeta que contenía los estudios por `<carpeta_de_estudios>`.

## Tablas

- `escalera.csv`: la escalera por pasos, con cotas.
- `escalera_rol_anio.csv`: sin nota por rol y año, en el marco de once y en el ampliado.
- `procedencia.csv`, `procedencia_f01.csv`: de qué tipo de medio y de qué fuente salen las víctimas que ganan nota.
- `perfil.csv`: perfil de las víctimas que siguen sin nota.
- `f04_sitios.csv`: mapas del sitio recorridos por medio local (direcciones, rango de fechas del catálogo, robots.txt).
- `tipo_medio.csv`: clasificación de cada medio (nacional, regional, local pequeño, etc.).

Celdas de 1 a 4 aparecen como «<5».

## ¿Se puede repetir desde el repositorio?

No. Los guiones necesitan la base de trabajo, las cachés locales de texto y los archivos `LOCAL`; `f03`, `f04`, `f06` y `f06b` además usan la red. Las tablas son el resultado guardado de la corrida del 11 de diciembre de 2026.
