# Estudio complementario: la red como serie de tiempo, 2022 a 2026 (11 de diciembre de 2026)

Este documento responde: ¿se puede leer la base completa (2022 a 2026) como serie de tiempo, y si se puede, cambió la
cobertura? **La lectura por año vigente** (sin nota, concentración, red frente al nulo y brechas por año y panel, medios
locales por año, masacres por año y el panel aparte de 2019 a 2021) **está en
[`../ronda_2026-12-12/TODOS_LOS_ANIOS.md`](../ronda_2026-12-12/TODOS_LOS_ANIOS.md)**, que es la que usa el informe de entrega;
este documento conserva el modelo de tendencia, la red por semestres y la primera nota recuperada. Solo agregados. Los guiones viven fuera del repositorio, en `ronda_2026-12-11_tarde/F8_serie_de_tiempo/guiones/`
(`g01_volumen_catalogo.py`, `g02_observabilidad.py`, `g02b_instrumento.py`, `g03_series.py`, `g04_modelos.R`,
`g05_red_ventanas.R`, `g06_primera_nota.R`, `g07_coyuntura.R`, `g08_figuras.py`). Todo sale de `datos/base/` y de los
catálogos ya bajados, sin red; la lectura de las notas es la automática de la base.

## Qué se preguntó y por qué no basta el núcleo

Los once medios no se observan igual en el tiempo: Caracol Radio no tiene mapa útil antes del tercer trimestre de 2022,
Infobae antes de 2023 y El Heraldo antes de septiembre de 2024. Además:

- **La Silla Vacía en 2022 y 2023.** Su catálogo de 2022 tiene una sola dirección en el periodo, y en septiembre de 2023 el
  sitio reescribió su archivo (su mapa fecha por última modificación). La regla de cobertura de la base, que no actúa con
  medianas menores que 10, da esos días por cubiertos, y la base trata sus 231 celdas de 2022 como «cero sin candidatas»:
  son, en realidad, celdas sin observar. **Afecta a 2022 y 2023, fuera del núcleo.** Con una regla de catálogo añadida
  (mes con menos del 20 % de la mediana mensual del medio en 2024 y 2025), pasan a sin observar 469 celdas que la base da
  por observadas.
- **Notas de pago que cambian por año** en El Espectador y Cambio (la fracción leída solo por titular va de 0,39 a 0,65):
  su serie mezcla cobertura e instrumento.
- **Lectura extra del núcleo**: 2024 y 2025 tuvieron tandas de lectura propias (22 y 54 unos nuevos frente a la versión
  cerrada).

## Cómo se hizo

Paneles de medios observados de forma continua: **P5** (Blu Radio, Colombia Informa, Las2orillas, Vanguardia, Verdad
Abierta; 2022 T1 a 2026 T3; 1 008 víctimas; 75 % o más de celdas observadas en cada trimestre) y **P8** (P5 más Caracol,
Infobae y La Silla Vacía; 2023 T4 a 2026 T3; 598 víctimas). Modelo por celda con efectos de medio, rol, región y hecho
múltiple, errores agrupados por hecho; red por ventanas semestrales con el nulo de márgenes fijos; días hasta la primera
nota.

## Qué salió

| Año | Víctimas | Sin nota, P5 | Medios con nota por víctima, P5 | Sin nota, P8 | Medios con nota por víctima, P8 |
|---|---|---|---|---|---|
| 2022 | 231 | 52,4 % | 0,71 | | |
| 2023 | 228 | 53,5 % | 0,60 | 20,4 % (solo el último trimestre) | 2,08 |
| 2024 | 196 | 45,9 % | 0,85 | 18,4 % | 2,01 |
| 2025 | 222 | 44,6 % | 0,77 | 20,3 % | 1,86 |
| 2026, a septiembre | 131 | 54,2 % | 0,63 | 23,7 % | 1,68 |

- Con todos los medios, la proporción sin nota parece caer de 31 % (2022) a 15 % (2024): es la entrada de medios al
  marco, no un cambio de cobertura.
- En P5, sin tendencia: razón de odds anual 0,99 (0,91 a 1,08); un episodio (valle a comienzos de 2023, pico de finales de
  2023 a mediados de 2024) movido sobre todo por un medio regional. En P8, razón de odds anual 0,82 (0,71 a 0,94), con
  tres años que no bastan para separarla del pico inicial.
- En cada semestre el anidamiento es el que dictan los grados, la red es disasortativa y la cercanía regional aparece en
  las dieciséis ventanas.
- Primera nota recuperada: mediana al día siguiente del hecho en todos los años. Entre las 474 víctimas del panel ancho
  (ocho medios, octubre de 2023 a septiembre de 2026) con nota fechada en esos medios, la primera nota recuperada salió el
  mismo día del hecho en el 35 %, al día siguiente o antes en el 74 % y en los tres primeros días en el 96 %. Es la
  primera nota que recuperó el instrumento, que deja de leer una celda al hallar una nota: el día real de la primera
  publicación en esos medios es ese o anterior (si las candidatas sin leer fueran notas, el mismo día subiría a lo sumo dos
  puntos sobre el total, de 27,8 % a 29,8 % de las 598 víctimas). Las 474 son el 79,3 % de las 598 víctimas del panel:
  ese porcentaje es la proporción con nota, no un resultado de tiempo. Como una nota solo cuenta si sale entre tres días
  antes y veintiún días después de la fecha de la lista, la ventana no se puede justificar con estos datos y la curva no
  tiene censura: es una distribución acumulada truncada en el día 21 por definición. Guiones `g06_primera_nota.R` y, para
  esta reconciliación, `analisis/ronda_2026-12-11/verificaciones/texto_tiempo/guiones/v4_04_primera_nota.R`
  (`tablas/primera_nota_v4.csv`).

## Límites

- Cinco u ocho medios, no el país; los niveles no se comparan entre paneles. La tabla de arriba trae, para 2023 en el
  panel de ocho, solo el último trimestre; las tablas por año vigentes lo dejan fuera.
- La lista termina el 2 de octubre de 2026 y puede registrar más tarde los casos sin prensa.
- Muchos contrastes sin corrección por multiplicidad; lo firme es lo que se repite entre paneles.
- Lectura automática, sin validación humana.
