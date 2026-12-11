# Estudio complementario: las masacres como segunda red (piloto, 11 de diciembre de 2026)

Este documento responde: ¿qué pasa si en lugar de víctimas con nombre se toman las masacres de Indepaz y se arma con el
mismo procedimiento una red masacre por medio? Qué se preguntó, cómo se hizo, qué salió, sus límites y qué guiones lo
producen. Solo agregados. Los guiones y sus salidas viven fuera de este repositorio, en la carpeta de trabajo del
proyecto `ronda_2026-12-11_tarde/F4_masacres/` (los archivos con datos por hecho llevan `LOCAL` y no salen de ella).

## Qué se preguntó

¿Las masacres (homicidio de tres o más personas en estado de indefensión en un mismo hecho, según la definición de
Indepaz) reciben más o menos nota localizada que los asesinatos de líderes y firmantes, en los mismos once medios, y
la red que forman tiene la misma estructura?

## Cómo se hizo

- **Lista.** Tabla de masacres de Indepaz (una tabla HTML por año, con fecha, departamento, municipio y número de
  víctimas, sin nombres), bajada el 11 de diciembre de 2026 en una sola petición; no forma parte del manifiesto de la
  lista de líderes de este repositorio. 2024: 76 masacres y 267 víctimas; 2025: 78 y 256. Piloto: 154
  masacres en 114 municipios (`f4_01_inventario.py`).
- **Candidatas** (`f4_02_candidatas.py`). Las mismas piezas del instrumento de la base (normalización, control de
  departamento, léxico de muerte, fecha en hora de Bogotá, márgenes de fecha, cobertura del catálogo por medio y día),
  con anclas de masacre en el slug y el titular, y la misma ventana de tres días antes a veintiuno después:

| Regla | Anclas | Pares | Direcciones |
|---|---|---|---|
| P1 | municipio de la masacre y marca de hecho colectivo (masacre, triple homicidio, tres o más víctimas) | 808 | 787 |
| P2 | municipio y palabra de muerte, sin marca colectiva | 2 077 | 1 980 |
| D | marca colectiva y departamento o subregión, sin municipio | 499 | 344 |
| S | «masacre» sin ningún lugar | 3 021 | 437 |

  93 celdas con más de cinco candidatas P2 (ciudades grandes) quedan saturadas y no se leen, como en la base.
- **Lectura** (`f4_lector.py`, `f4_03_lectura.py`). Una masacre no tiene nombre; la regla equivalente a «ningún 1 sin
  el nombre» exige a la vez el municipio (con departamento compatible si es homónimo), una marca de hecho colectivo, la
  fecha de publicación en la ventana, que la nota trate del hecho (municipio y muerte en el titular o en los cuatro
  primeros párrafos, o titular con marca colectiva y el departamento) y, si otra masacre ocurrió en el mismo municipio a 30
  días o menos, que el número de víctimas las distinga. Recuentos de tres o más municipios son M. Un solo lector de
  reglas: no hubo lector B ni adjudicador. El titular basta para un 1 si cumple todo con fecha fiable.
- **Texto.** Unas 400 direcciones ya tenían texto en la caché de la base; se bajaron 243 páginas más con la librería de
  descarga del proyecto (tarea `masacres_piloto_2026-12-11`, 250 peticiones contando siete `robots.txt`, todas con
  respuesta 200; solo HTML; `f4_04_bajar.py`).
- **Red** (`f4_05_red.py`). Celdas con los mismos estados de la base; nulo curveball por año que conserva grados y celdas
  sin observar, 1 000 redes, semilla 20261211.
- **Contraste** (`f4_06_cruce.py`, `f4_06b_recuperacion.py`). Masacres frente a los 386 hechos de la lista que no
  coinciden con una masacre, a igual año y departamento (pesos de Cochran, Mantel y Haenszel; permutación del tipo dentro
  de estrato, 2 000 permutaciones) y logit por celda con efectos fijos de año, departamento y medio y errores agrupados
  por hecho.
- **Validación de la lectura** (`f4_08_muestra_validacion.py`). Dos muestras a ciegas de 32 pares, estratificadas por el
  código del lector, codificadas por un segundo lector automático (un modelo de lenguaje, el mismo que diseñó la regla).
  No hubo lectura humana.

## Qué salió

Estados de las 1 694 celdas (154 masacres por once medios):

| Estado | 2024 | 2025 | Total |
|---|---|---|---|
| Con nota | 237 | 289 | 526 |
| Cero leído | 44 | 66 | 110 |
| Cero sin candidatas | 232 | 261 | 493 |
| Cero por corte (regla S o P2 saturada sin leer) | 207 | 163 | 370 |
| Sin archivo | 68 | 27 | 95 |
| Sin decidir | 48 | 52 | 100 |

| | Masacres | Líderes y firmantes, víctima como nodo | Líderes y firmantes, hecho como nodo |
|---|---|---|---|
| Nodos | 154 | 418 | 398 |
| Celdas observadas | 1 499 de 1 694 | 4 343 de 4 598 | 4 161 de 4 378 |
| Aristas | 526 | 1 075 | 1 000 |
| Densidad | 0,351 | 0,248 | 0,240 |
| Sin nota localizada | 17 (11,0 %) | 64 (15,3 %) | 64 (16,1 %) |
| Medios con nota, media | 3,42 | 2,57 | 2,51 |
| NODF observado frente a media nula (corrida propia de este estudio, 1 000 redes, semilla 20261211; la de `resultados/` da 57,41 y p 0,028) | 66,46 frente a 66,79 (p = 0,46) | 56,74 frente a 57,42 (p = 0,020) | 56,38 frente a 57,01 (p = 0,038) |
| Asortatividad observada frente a nula | −0,260 frente a −0,253 (p = 0,70) | −0,274 frente a −0,293 (p = 0,12) | −0,285 frente a −0,301 (p = 0,21) |

- Ninguna de las 17 masacres sin nota tiene todas sus celdas observadas y resueltas: la cifra se mueve entre 6 (si las
  celdas sin decidir fueran 1) y 17.
- A igual año y departamento, una masacre tiene más nota localizada: +0,089 en la proporción de medios observados con
  nota y +0,76 medios (39 estratos con los dos tipos; p = 0,0005). En el logit por celda, odds 2,19 veces mayores (IC 95 %
  1,72 a 2,80).
- Los medios se ordenan casi igual en las dos redes (Spearman 0,96 entre las proporciones de hechos con nota por medio).
- 22 víctimas de la lista murieron en una masacre del piloto (mismo municipio y fecha a un día o menos). De sus 158 pares
  con 1 en la base, 67 (42 %) son también nota con 1 de la masacre; de sus 105 celdas con nota, en 75 (71 %) el mismo
  medio tiene nota de la masacre.
- Validación con el segundo lector automático, muestra limpia (semilla 20261212): acuerdo binario 27 de 32, kappa binario
  0,67, kappa con cuatro códigos 0,42.

## Límites

- Lectura toda automática y con un solo lector; el segundo lector de la validación también es automático y no es
  independiente de quien escribió la regla.
- Los instrumentos difieren: el de líderes busca nombres y el de masacres, lugar y marca colectiva (el titular da el 68 %
  de los unos del piloto). La comparación de niveles (odds 2,19) mezcla cobertura e instrumento; la de órdenes entre
  medios (Spearman 0,96) es más firme.
- 370 celdas por corte cuentan como cero observado; una muestra de 43 direcciones de la regla S sugiere unas 29 notas
  detrás (cálculo grueso, sin intervalo).
- El Heraldo antes de septiembre de 2024 queda sin archivo: aquí no se usó el archivo de Internet.
- La lista de masacres tiene su propio criterio de entrada y también se arma en parte con prensa.
