# Presencia de grupos armados

Responde: ¿qué grupos armados nombra la prensa en las notas del núcleo (418 víctimas, 1 142 notas con cuerpo) y en qué departamentos, y se relaciona la presencia armada registrada por UCDP con que una víctima tenga o no nota localizada? Es un piloto con lectura por reglas (expresiones regulares), no humana.

## Guiones

| Guion | Qué hace |
|---|---|
| `g00_explorar.py`, `g00b_explorar.py` | Exploración de insumos; solo imprimen conteos. |
| `g01_web.py` | Inventario de fuentes de presencia armada en páginas HTML públicas, sin descargar archivos (con red, por la librería del proyecto). |
| `g02_piloto_A.py` | Piloto A: red departamento por grupo armado nombrado en las notas. |
| `g03_piloto_B.py` | Piloto B: presencia registrada por UCDP GED 26.1 por municipio y su cruce con la red de víctimas por medios. |
| `g04_figuras.py` | Dos figuras (PNG y PDF). |

## Entradas

Las notas del núcleo con cuerpo (caché local de texto), la base `02_datos/base_v12_ampliada` (solo lectura) y el extracto de UCDP GED 26.1 para Colombia ya en disco. Rutas absolutas cambiadas por `<raiz_de_trabajo>`.

## Tablas y figuras

- Piloto A: `A_tabla_grupos.csv`, `A_departamento_por_grupo.csv`, `A_region_por_grupo.csv`, `A_medios_por_grupo.csv`, `A_proyeccion_grupos.csv` y `A_red.json` (resumen de la red: grados, modularidad y comunidades).
- Piloto B: `B_tabla_presencia_cobertura.csv`, `B_modelos.csv`, `B_acuerdo_por_grupo.csv`, `B_matriz_acuerdo_departamento_grupo.csv`, `B_red_comparacion_grupos.csv` y `B_resumen.json`.
- Figuras: `figura_red_prensa_ucdp` y `figura_presencia_cobertura` (PNG y PDF).

`web_inventario.csv` se dejó fuera porque trae direcciones. Casillas de 1 a 4 como «<5».

## ¿Se puede repetir desde el repositorio?

No. Se necesitan la caché local de texto de las notas, la base de trabajo y el extracto de UCDP; `g01_web.py` usa la red.
