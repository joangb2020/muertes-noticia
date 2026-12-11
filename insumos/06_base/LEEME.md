# Base ampliada

**Entra:** la base con lectura dirigida y los intermedios de la ampliación.
**Sale:** `datos/base/` (base ampliada v12, 2022 a 2026), con `a9_base_ampliada.py`.
**Cómo se corre:** `ampliada_v12/a0` a `a10c` en orden; `a8_unir.py --modelo <modelo>` une la adjudicación.
**Estado:** requiere la caché local de páginas y los intermedios, que no se distribuyen. La base resultante está en
`datos/base/` con sus huellas, y `comprobar.py` verifica que no cambió.

Rutas: los guiones usan la raíz del proyecto de trabajo (`MN`, carpeta con `02_datos/`) y el intérprete de Python en
curso. Se conservan tal como corrieron; solo se reescribieron comentarios y se cambiaron rutas de usuario por el
intérprete en curso. No se cambió la lógica. Todos compilan con `python -m py_compile`.
