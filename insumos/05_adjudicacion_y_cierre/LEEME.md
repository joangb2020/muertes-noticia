# Adjudicación y cierre

**Entra:** los pares con códigos de A y B.
**Sale:** lotes de desacuerdos para el adjudicador (llevan texto: no entran), la unión de sus respuestas y la base
cerrada; luego la lectura dirigida.
**Cómo se corre:** `cierre_v10/f1_fase_cpu.py`, `f2_lotes.py`, `f3_codificador_B.py`, adjudicación, `f4_unir.py
--modelo <modelo>`, `f5_base.py`, `f6_manifiesto.py`; `dirigida_v12/d0` a `d9` en orden.
**Estado:** requiere la caché local de páginas, que no se distribuye. La adjudicación la hizo un modelo de lenguaje con
la instrucción `instruccion_adjudicador*.md` y no tiene guion que la repita (ver `METODO.md`). `MANIFIESTO_adjudicacion.csv` guarda la huella SHA-256 de los
376 archivos de lotes, respuestas y claves (calculado con `herramientas/manifiesto_adjudicacion.py`).

Rutas: los guiones usan la raíz del proyecto de trabajo (`MN`, carpeta con `02_datos/`) y el intérprete de Python en
curso. Se conservan tal como corrieron; solo se reescribieron comentarios y se cambiaron rutas de usuario por el
intérprete en curso. No se cambió la lógica. Todos compilan con `python -m py_compile`.
