# Réplica con cuatro años: ocho medios, 2022 a 2025

Documento interno del estudio de captura y recaptura, réplica con cuatro años (5 de diciembre de
2026). Solo cifras agregadas. Todas las cifras están en `cifras_captura.csv` (claves `m8.*` y `lcmcr_previa.*`).

## Qué se hizo

- **Marco.** Base derivada de ocho medios (Blu, Cambio, Colombia Informa, El Espectador, Las2orillas, La Silla
  Vacía, Vanguardia y Verdad Abierta), años 2022 a 2025, versión «después de la lectura de 2022 y 2023»
  (`datos_nuevos\LOCAL\marco8_2022_2025\*_despues.csv`, solo lectura). Matriz de 877 víctimas por 8 medios con tres
  estados. Control contra `conteos_marco8_despues.csv`: coincide en los cuatro años (víctimas, todo observado, con
  nota, sin nota, sin nota con los ocho observados, y celdas con nota, cero y sin observar). Guion
  `guiones\g11_marco8.py`.
- **Universo conocido** = las víctimas del marco. Cada estimador ve solo a las víctimas con alguna nota en los ocho
  medios y estima cuántas no tienen ninguna.
- **Tres tratamientos** de la celda sin observar: (i) como cero; (ii) solo víctimas con los ocho medios observados
  (el universo se reduce a ellas); (iii) verosimilitud que omite la celda (la lista no operó para esa víctima), que
  solo admiten los dos modelos condicionales (Mt de Huggins y Rasch con efecto aleatorio).
- **Métodos** (los mismos guiones del paso 3, `guiones\r_bateria.R`, llamados desde `guiones\r11_marco8.R`): cota
  inferior de Chao; cobertura de muestra; Mt; Mth de Darroch, sola y con interacciones entre pares de medios elegidas
  por BIC y por AIC; Rasch con efecto aleatorio normal y verosimilitud truncada en cero; clases latentes bayesianas
  (LCMCR). Por año (cuatro réplicas) y con los cuatro años juntos. Semillas fijas.
- **Dependencia** dado Rasch con los cuatro años juntos (`guiones\g05_dependencia.py` con la matriz del marco).
- **Clases latentes**: sensibilidad a la previa de concentración y al número de clases (`guiones\r11b_lcmcr_previas.R`).

## Verdad por año

| Año | Víctimas | Sin nota (verdad, tratamientos i y iii) | Sin nota con los ocho observados (cota inferior; verdad del tratamiento ii) |
|---|---|---|---|
| 2022 | 231 | 81 | 72 |
| 2023 | 228 | 110 | 65 |
| 2024 | 196 | 75 | 67 |
| 2025 | 222 | 65 | 60 |
| Cuatro años | 877 | 331 | 264 |

Con ocho medios, entre 29 % y 48 % de las víctimas de cada año no tiene nota (en el núcleo de once medios, 15,3 %).
El rango de 2023 es ancho (65 a 110) porque Cambio tiene ese año 68 % de celdas observadas.

## Tabla: víctimas sin nota estimadas, tratamiento i (sin observar como cero)

Estimación (intervalo de 95 %). Error = estimación menos verdad.

| Método | 2022 (verdad 81) | 2023 (110) | 2024 (75) | 2025 (65) | Cuatro años (331) |
|---|---|---|---|---|---|
| Chao, cota inferior | 70 (39 a 125); -11 | 130 (69 a 244); +20 | 28 (13 a 57); -47 | 42 (23 a 77); -23 | 223 (163 a 306); -108 |
| Cobertura de muestra | 123 (73 a 194); +42 | 178 (103 a 299); +68 | 53 (25 a 89); -22 | 85 (47 a 130); +20 | 388 (296 a 500); +57 |
| Mt | 17 (7 a 29); -64 | 26 (12 a 44); -84 | 10 (3 a 18); -65 | 16 (7 a 27); -49 | 68 (47 a 91); -263 |
| Mth Darroch | 112 (55 a 202); +31 | 115 (50 a 226); +5 | 54 (23 a 104); -21 | 79 (38 a 140); +14 | 314 (223 a 426); -17 |
| Mth Darroch + pares (BIC) | 112 (55 a 202); +31 | 115 (50 a 226); +5 | 69 (29 a 138); -6 | 78 (37 a 139); +13 | 325 (232 a 439); -6 |
| Mth Darroch + pares (AIC) | 112 (55 a 202); +31 | 163 (59 a 387); +53 | 61 (25 a 121); -14 | 77 (36 a 138); +12 | 381 (264 a 532); +50 |
| Rasch, efecto aleatorio | 224 (70 a 718); +143 | 277 (63 a 1 222); +167 | 70 (27 a 181); -5 | 104 (44 a 243); +39 | 484 (292 a 802); +153 |
| Clases latentes (LCMCR) | 21 (10 a 43); -60 | 24 (11 a 48); -86 | 14 (5 a 28); -61 | 28 (14 a 51); -37 | 147 (99 a 221); -184 |

En 2022 la selección de pares no añadió ninguno: las tres variantes de Mth Darroch coinciden.

## Tratamientos ii y iii, en resumen

- **ii (solo víctimas con los ocho observados).** El patrón no cambia; Mth Darroch se acerca más: errores de +20,
  +12, -1 y +10 por año (verdades 72, 65, 67 y 60) y -4 con los cuatro años (verdad 264); con pares por BIC, +1.
  Chao: -9, +13, -37, -25 y -86. LCMCR: -55, -51, -49, -37 y -138. Rasch: +111, +144, +40, +39 y +169.
- **iii (celda omitida).** Mt de Huggins queda igual (17, 26, 10, 16; 68 con los cuatro años). Rasch sube: 218, 303,
  86, 97 y 501.
- **Cobertura de los intervalos de 95 %, por año (cuatro réplicas, tratamiento i):** Mth Darroch con y sin pares,
  cobertura de muestra y Rasch cubren la verdad 4 de 4 veces (Rasch con intervalos de hasta 1 200); Chao 3 de 4; Mt y
  LCMCR 0 de 4. Estimado sobre verdadero, mínimo y máximo de los cuatro años: Mth Darroch 0,72 a 1,39; con pares por
  BIC 0,91 a 1,39; cobertura 0,71 a 1,62; Chao 0,37 a 1,18; Rasch 0,94 a 2,77; LCMCR 0,19 a 0,43; Mt 0,13 a 0,25.

## ¿Se repite el orden entre métodos del núcleo?

En el núcleo (once medios, 2024 y 2025, verdad 64) el orden por error fue: Mth Darroch con pares por AIC (+0,5), Mth
Darroch (+2,5), cobertura (+4,5), Mth Darroch con pares por BIC (+6,3), Chao (-11,7), Rasch (+32), LCMCR (-47), Mt
(-58).

Lo que se repite con ocho medios, en los cuatro años y con los cuatro juntos:

1. **Mt y las clases latentes subestiman siempre y mucho** (recuperan entre 13 % y 43 % de las víctimas sin nota).
   Es lo más estable de toda la réplica.
2. **Rasch con efecto aleatorio normal y verosimilitud truncada sobrestima** en tres de cuatro años y con los cuatro
   juntos, con intervalos enormes; solo en 2024 acierta (-5), y en el tratamiento ii sobrestima en todos.
3. **La familia de Mth Darroch es la más cercana más veces**: mejor o casi mejor en 2023, 2024, 2025 y con los cuatro
   años juntos, y la única, con la cobertura de muestra, cuyos intervalos cubren la verdad en las cuatro réplicas.

Lo que no se repite:

1. **El error de un mismo método cambia de signo entre años.** Mth Darroch va de -21 a +31 (estimado sobre verdadero
   de 0,72 a 1,39); la cobertura de muestra, de -22 a +68. En el núcleo ambas parecían casi exactas (+2,5 y +4,5):
   con un solo año de ocho medios, esa precisión no se reproduce.
2. **Chao no es siempre cota inferior.** Subestima en 2022, 2024 y 2025 y con los cuatro años (-108), pero sobrestima
   en 2023 (+20), el año en que la verdad está inflada por las celdas sin observar de Cambio tratadas como cero.
3. **La interacción entre pares no ayuda de forma consistente**: por BIC mejora 2024 y los cuatro años juntos (-6 en
   lugar de -17); por AIC empeora 2023 (+53) y los cuatro años (+50).
4. **Juntar años no es inocuo**: con los cuatro años juntos Chao pierde 108 víctimas y la cobertura añade 57; la mezcla
   de años con coberturas distintas es heterogeneidad adicional que los métodos más simples no absorben.

Conexión con el paso 4 del núcleo: allí, con ocho de los once medios, el mejor log-lineal por AIC tenía mediana de
estimado sobre verdadero de 0,94 y Chao de 0,68. Aquí, con ocho medios distintos (sin Caracol, Infobae ni El
Heraldo, que son tres de los cuatro que más cubren), Mth Darroch da 0,72 a 1,39 por año y 0,95 con los cuatro años, y
Chao 0,37 a 1,18 por año y 0,68 con los cuatro años. La mediana se parece a la del paso 4; la dispersión entre años
es mayor, porque estos ocho medios capturan mucho menos (entre 52 % y 71 % de las víctimas con alguna nota, frente a
84,7 % con once).

## Dependencia dado Rasch (cuatro años juntos)

- 17 de 28 pares de medios tienen todas sus casillas de al menos cinco víctimas y se informan.
- Razón de momios marginal: 16 de 17 mayores que 1 con intervalo que no toca 1 (mediana 3,85).
- Dado el modelo de Rasch (cuasi simetría: efecto de medio y puntaje libre): ninguna mayor que 1 con significación;
  una menor que 1 (Colombia Informa con El Espectador, 0,28, intervalo 0,15 a 0,51); mediana 0,92.
- El 76 % del cociente de verosimilitud de los 17 pares lo llevan cinco pares; el mayor es el negativo de Colombia
  Informa con El Espectador, y los cuatro siguientes son positivos y no significativos (pares con Cambio, Blu y El
  Espectador).
- Es el mismo patrón del núcleo: la dependencia positiva entre medios es casi toda heterogeneidad de las víctimas, y
  la única dependencia que queda es negativa y viene de un medio alternativo. La relación con el texto compartido no
  se mide aquí: el insumo de texto es de 2024 y 2025.

## Clases latentes: previas, ajustes y sensibilidad

- Ajuste usado en la tabla: paquete LCMCR 0.4.14, modelo de clases latentes con proceso de Dirichlet truncado en K
  clases, previa gamma(0,25; 0,25) sobre la concentración alfa (la que el paquete trae por omisión), previas de las
  probabilidades de captura por clase y lista fijas en el paquete, previa sobre N proporcional a 1/N; K = 10;
  20 000 iteraciones de calentamiento y 5 000 muestras con adelgazamiento de 20 (paso 3); en la réplica, lo mismo.
- Sensibilidad (`resultados\lcmcr_previas.csv`): cinco previas de alfa, gamma(0,25; 0,25), (1; 1), (1; 10), (1; 0,1)
  y (10; 1), con medias de alfa de 0,1 a 10; K = 10 y 30; dos semillas; 30 000 de calentamiento y 4 000 muestras.
  Núcleo: mediana de víctimas sin nota entre 17 y 19 en las 20 corridas (verdad 64). Cuatro años con ocho medios:
  entre 146 y 151 (verdad 331).
- Antes (`resultados\p3_lcmcr_diagnostico.csv`): K = 2, 5, 10 y 20 con tres semillas y cadenas de 300 000
  iteraciones dan 17 en el núcleo; las mitades de cada cadena coinciden. Quitar los dos medios con menos de cinco
  capturas sube la estimación a 39 a 44.
- Lectura: la subestimación de las clases latentes no depende de la previa de concentración, del número de clases,
  de la semilla ni del largo de la cadena; sí depende de qué listas entran (las muy pequeñas la empujan hacia abajo).
  Queda sin probar una previa distinta sobre las probabilidades de captura, que el paquete no expone.

## Límites

- Son ocho medios y no once. Faltan Caracol, Infobae y El Heraldo (sin archivo útil antes de 2024 o con mapas diarios
  caídos), tres de los cuatro que más víctimas cubren en el núcleo; por eso la fracción sin nota se duplica o triplica
  y los estimadores extrapolan mucho más.
- En 2023 un 32 % de las celdas de Cambio no se observó; el rango de la verdad de ese año (65 a 110) es ancho y el
  tratamiento i infla la verdad.
- La lista de referencia no es el universo de asesinatos de líderes y firmantes: es la lista de Indepaz, que se arma
  en parte con prensa; las víctimas que ningún medio cubre tienen, probablemente, menos probabilidad de estar en ella.
  El ejercicio mide si la prensa permite recuperar a las víctimas de la lista que ella misma no cubrió, no el total
  de asesinatos.
- La lectura de las notas es automática; cuatro años siguen siendo pocos para separar el error de cada método de la
  variación entre años.

## Lectura franca

La réplica confirma lo cualitativo y desmiente lo cuantitativo del núcleo. Confirma que Mt y las clases latentes
subestiman de forma sistemática, que el Rasch con cola normal sobrestima y que la dependencia entre medios es
heterogeneidad de las víctimas, no copia. Desmiente que haya un método que acierte con precisión: el mejor de la
familia (Mth Darroch) se equivoca por año entre -21 y +31 víctimas sobre verdades de 65 a 110, aunque sus intervalos
siempre cubren la verdad. Lo que se puede afirmar con ocho medios es un rango honesto, no una cifra.
