# Mapas del sitio

**Entra:** los índices de páginas que publica cada medio (mapas del sitio diarios o mensuales, listados de secciones) y,
cuando faltan, las capturas del archivo de Internet (`wayback/`).
**Sale:** por medio y día, las direcciones indexadas con su fecha y titular (`02_datos/intermedios/`). Esas tablas
llevan el titular en la dirección y no entran.
**Cómo se corre:** `medios_nacionales/n01_mapas.py <medio> <anio>`, `medios_regionales/r01_mapas.py`,
`wayback/w01_cdx.py`; las cadenas `cadena_*.sh` muestran el orden en que corrieron.
**Estado:** requiere red y da resultados distintos porque los sitios cambian.
`robots/` guarda el `robots.txt` de cada sitio tal como se leyó (texto de los sitios, sin cambios).
`../resumen_peticiones_por_sitio.csv` resume las bitácoras de peticiones por sitio (las bitácoras llevan direcciones de
notas y no entran).

Rutas: los guiones usan la raíz del proyecto de trabajo (`MN`, carpeta con `02_datos/`) y el intérprete de Python en
curso. Se conservan tal como corrieron; solo se reescribieron comentarios y se cambiaron rutas de usuario por el
intérprete en curso. No se cambió la lógica. Todos compilan con `python -m py_compile`.
