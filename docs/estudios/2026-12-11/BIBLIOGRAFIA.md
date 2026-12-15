# Estudio complementario: verificación de la bibliografía (11 de diciembre de 2026)

Este documento responde: ¿las referencias que cita el estudio existen y están bien escritas, y qué literatura se sumó?
Solo agregados. Los guiones y el archivo de referencias viven fuera de este repositorio, en la carpeta de trabajo
`ronda_2026-12-11_tarde/F12_bibliografia/` (`herramientas/verifica_bib.py`, `segunda_pasada.py`, `construye_bib.py`;
`verificacion_bib.csv`, `nuevas_referencias.csv`, `referencias_verificadas.bib`).

## Cómo se hizo

Cada entrada se contrastó de forma automática con los metadatos de Crossref y OpenAlex y con páginas públicas (título,
autores, año, volumen, páginas, DOI). Ninguna persona leyó los textos completos de las referencias.

## Qué salió

| Estado de las 137 referencias previas | Entradas |
|---|---|
| Correctas (algunas solo completadas con DOI, número o páginas) | 117 |
| Corregidas (autores mal escritos, subtítulos, año, volumen, tipo de documento) | 15 |
| No halladas | 0 |
| Fuentes institucionales no reabiertas (Indepaz, DANE, decreto PDET) | 5 |

Unas 40 entradas sin DOI recibieron el que devuelve Crossref. Una preimpresión citada ya está publicada y se actualizó.

| Tema de las 93 referencias nuevas | Entradas |
|---|---|
| Datos de eventos tomados de prensa y su sesgo (ACLED, GDELT, UCDP, sesgo de capital) | 22 |
| Redes bipartitas, nulos de márgenes fijos, proyecciones, redes con error | 20 |
| Selección de noticias, valores noticiosos, víctimas noticiables | 16 |
| Anotación con modelos de lenguaje y error de clasificadores | 12 |
| Líderes sociales y defensores | 10 |
| Listas múltiples y captura y recaptura | 6 |
| Medición con dos instrumentos, detección imperfecta, faltantes | 4 |
| Comparaciones por pares, pruebas múltiples, conglomerados | 3 |

Los 230 registros compilan sin errores con la plantilla del artículo.

## Límites

- Verificación de metadatos, no de contenido: para diez entradas nuevas solo hubo título y metadatos, sin resumen.
- Tres obras recomendadas quedaron fuera por no hallarse en una fuente con todos sus datos.
