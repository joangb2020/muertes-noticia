# Bibliografía

Responde: ¿están bien las referencias del manuscrito (autores, título, año, volumen, páginas, DOI), qué literatura nueva sostiene cada sección del artículo y a qué revistas conviene enviarlo?

## Archivos

- `referencias_verificadas.bib`: las referencias del manuscrito verificadas contra Crossref, arXiv u OpenAlex (parte 1) y las nuevas (parte 2).
- `verificacion_bib.csv`: por clave, el estado (correcta, corregida, no reabierta), qué se corrigió, la fuente de la verificación y el DOI.
- `MAPA_DE_LITERATURA.md`: qué dice cada referencia y qué frase del artículo sostiene, por tema.
- `REVISTAS.md`: revistas candidatas con acceso abierto, cobro y ajuste temático.

## Guiones (`herramientas/`)

| Guion | Qué hace |
|---|---|
| `red.py` | Cliente de red mínimo: solo metadatos académicos, agente de usuario genérico, pausa y registro de cada petición. |
| `bibutil.py` | Lectura simple de BibTeX y utilidades de comparación. |
| `verifica_bib.py` | Paso 1: consulta Crossref y arXiv por cada entrada del manuscrito. |
| `segunda_pasada.py` | Paso 1b: repite las consultas fallidas y busca por DOI candidato. |
| `busca_nuevas.py`, `explora.py`, `tercera_pasada.py`, `cuarta_pasada.py` | Paso 2: búsqueda dirigida y exploratoria de literatura nueva y sus metadatos. |
| `genera_nuevas.py` | Escribe las referencias nuevas en BibTeX con su tabla de apoyo. |
| `revistas.py` | Metadatos de las revistas candidatas en OpenAlex. |
| `construye_bib.py` | Paso 3: arma `referencias_verificadas.bib` y `verificacion_bib.csv`. |
| `anota_web.py` | Anota en el registro de red las consultas web hechas fuera de `red.py`. |

## Entradas

Los dos .bib del manuscrito (carpeta marcada como `<carpeta_del_articulo>`) y las respuestas crudas de las consultas, que se guardan en `trabajo/` y no están en el repositorio.

Notas sobre la copia: en `referencias_verificadas.bib` el título de gilardi2023 lleva las mayúsculas protegidas con llaves (se imprime igual). En `busca_nuevas.py` la consulta de esa obra se hace sin la primera palabra del título, y en `genera_nuevas.py` dos resúmenes en español nombran el modelo de lenguaje evaluado de forma genérica.

## ¿Se puede repetir desde el repositorio?

No del todo. Los pasos 1 y 2 usan la red (Crossref, arXiv, OpenAlex) y sus respuestas cambian con el tiempo; `construye_bib.py` necesita los .bib del manuscrito y los JSON de `trabajo/`, que no están aquí.
