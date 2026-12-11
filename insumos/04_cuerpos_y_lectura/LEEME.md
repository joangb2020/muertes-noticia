# Cuerpos y lectura

**Entra:** las notas candidatas.
**Sale:** texto limpio por nota (no entra) y, por par, el código del lector de reglas (A) y del modelo de lenguaje
local (B), con sus campos.
**Cómo se corre:** `codificacion_v10/c07_ciclo.py <anio>` (registra, baja, extrae, codifica A, decide qué lee B) y
`c10_produccion.py`; el lector B necesita Ollama con `qwen3:8b`. `wayback_heraldo_v12/` lee El Heraldo de 2024 en el
archivo de Internet. Instrucciones y esquemas de los lectores en `codificacion_v10/prompts/`; libro de códigos en
`docs/libro_de_codigos_v10.md`. El método está en `METODO.md`.
**Estado:** requiere la caché local de páginas, que no se distribuye; la descarga requiere red.

Rutas: los guiones usan la raíz del proyecto de trabajo (`MN`, carpeta con `02_datos/`) y el intérprete de Python en
curso. Se conservan tal como corrieron; solo se reescribieron comentarios y se cambiaron rutas de usuario por el
intérprete en curso. No se cambió la lógica. Todos compilan con `python -m py_compile`.
