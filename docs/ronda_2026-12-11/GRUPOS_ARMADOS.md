# Estudio complementario: presencia de grupos armados (piloto, 11 de diciembre de 2026)

Este documento responde: ¿qué grupos armados nombra la prensa en las notas del núcleo, coincide con lo que registra una
fuente independiente, y la presencia armada en el municipio se asocia con que una víctima quede sin nota localizada? Qué
se preguntó, cómo se hizo, qué salió, sus límites y qué guiones lo producen. Solo agregados. Los guiones viven fuera de
este repositorio, en la carpeta de trabajo `ronda_2026-12-11_tarde/F5_grupos_armados/` (`g02_piloto_A.py`,
`g03_piloto_B.py`, `g04_figuras.py`; lo que va por víctima lleva `LOCAL` y no sale de ella).

## Qué se preguntó

1. A partir del texto de las notas del núcleo, ¿qué grupos nombra la prensa y cómo se reparten por territorio?
2. ¿Coincide esa red con la presencia registrada por una fuente independiente?
3. ¿La presencia armada en el municipio separa a las víctimas sin nota localizada?

## Fuentes de presencia examinadas

| Fuente | Unidad | Usada | Por qué |
|---|---|---|---|
| Columna `responsable_lista` de la lista de Indepaz | víctima | no | vacía en las 1 010 víctimas: la lista HTML no trae presunto responsable |
| UCDP GED 26.1 (ya en disco) | evento letal con municipio | sí | fuente independiente sin descarga nueva |
| Informes de presencia de Indepaz | municipio | no | son PDF; no se descargan archivos sin autorización |
| Visor de Indepaz | víctima | no | tablero que no se puede leer como HTML |
| Alertas tempranas de la Defensoría | municipio | no | página con JavaScript y alertas en PDF |

Red: 11 peticiones de un tope de 80, con la librería del proyecto (tarea `grupos_armados_piloto_2026-12-11`), solo HTML.

## Cómo se hizo

- **Piloto A, lo que nombra la prensa.** Diccionario de 11 grupos específicos y 2 genéricos («disidencias» sin
  especificar y «paramilitares») aplicado con expresiones regulares al texto normalizado de las 1 142 notas del núcleo con
  cuerpo, sin las palabras del rol (para que el pasado del firmante no cuente). Un grupo queda unido a una víctima si se
  nombra en al menos una de sus notas. «Señal de atribución»: una expresión como «presuntos», «a manos de» o «integrantes
  de» a menos de 90 caracteres.
- **Piloto B, presencia por UCDP.** «Presente» = el grupo tiene al menos un evento letal en el municipio de la víctima en
  los 365 días previos al hecho, sin la semana previa ni el día del hecho. Sensibilidades: ventana simétrica de ±365 días
  y nivel departamento. Modelos logísticos con año y rol, intervalos por remuestreo de 1 000 hechos.

## Qué salió

- De las 354 víctimas con al menos una nota con cuerpo, 213 (60,2 %) tienen un grupo específico nombrado; ELN (132
  víctimas), EMC (96) y Clan del Golfo (94) concentran las menciones.
- La red departamento por grupo que arma la prensa no tiene comunidades distinguibles del azar (modularidad de Louvain
  0,236 frente a 0,226 en 300 barajas con grados fijos; p = 0,19).
- Prensa y UCDP coinciden en la red departamento por grupo mucho más que al azar (Jaccard 0,57 frente a 0,35 con grados
  fijos; p < 0,001), y el alcance de cada grupo casi coincide (Spearman 0,96).
- Dentro de un mismo departamento, un grupo de UCDP asignado al azar coincide casi igual de seguido con el que nombra la
  prensa (90,5 % frente a 91,9 %; p = 0,23). Solo con señal de atribución el acuerdo supera al azar (87,1 % frente a
  81,8 %; 70 víctimas; p = 0,02, sin corregir por cinco pruebas).
- Presencia y cifra central:

| Grupos presentes (UCDP) | Víctimas | Sin nota localizada | % |
|---|---|---|---|
| Ninguno | 171 | 24 | 14,0 |
| Uno | 142 | 25 | 17,6 |
| Dos o más | 105 | 15 | 14,3 |

  Odds de quedar sin nota para dos o más grupos frente a ninguno: 0,98 (IC 95 % 0,46 a 2,11); con PDET en el modelo,
  0,66 (0,28 a 1,55). El 78 % de las víctimas con dos o más grupos está en municipios PDET: presencia y PDET no se
  separan con estos datos.

## Límites

- UCDP registra muertes con actor identificado, no control territorial, y se codifica en parte con prensa.
- La prensa nombra, no necesariamente atribuye: el diccionario cuenta menciones en todo el texto. La señal de atribución
  es una ventana de palabras, no una lectura. Ninguna persona leyó las menciones.
- Con 64 víctimas sin nota en tres categorías, los intervalos van de 0,3 a 2,6: solo se descartaría un efecto grande.
