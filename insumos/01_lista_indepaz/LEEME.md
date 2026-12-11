# Lista de Indepaz

**Entra:** las páginas y PDF públicos de Indepaz con los listados de líderes sociales y firmantes de paz asesinados
(2016 a 2026), bajados con `herramientas/prensa_web.py` (tope de la tarea: 200 peticiones).
**Sale:** una fila por víctima con fecha, lugar, rol y sector, identificador interno y hecho
(`02_datos/intermedios/`), que es la columna vertebral de `victimas_v10.csv` y `hechos_v10.csv`.
**Cómo se corre:** `python -I indepaz/correr_todo.py` (00 descubrir, 01 bajar, 01b consultar el archivo de Internet
para los PDF caídos, 02 y 03 extraer tablas de HTML y PDF, 04 unificar, 05 reproducir la versión anterior, 06
exportar, 07 validar fechas).
**Estado:** requiere red y da resultados distintos porque los sitios cambian; con la caché local de páginas, que no se
distribuye, se repite sin red. Las copias crudas llevan nombres y no entran: entra `MANIFIESTO_crudos_indepaz.csv`,
con la dirección pública, la respuesta, la fecha de consulta, los bytes y la huella SHA-256 de cada archivo crudo.

Rutas: los guiones usan la raíz del proyecto de trabajo (`MN`, carpeta con `02_datos/`) y el intérprete de Python en
curso. Se conservan tal como corrieron; solo se reescribieron comentarios y se cambiaron rutas de usuario por el
intérprete en curso. No se cambió la lógica. Todos compilan con `python -m py_compile`.
