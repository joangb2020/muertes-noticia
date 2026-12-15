# Límites y validez: lo que la base no puede decir

Este documento responde a «¿hasta dónde se le puede creer a la base?». Enumera lo que la base no mide, la validación que
hubo de verdad y la que no, la dirección de cada error y qué partes son exploratorias. Cada punto lleva la cifra y el guion o la
tabla que la sostiene. Las decisiones que producen estos límites, con sus alternativas, están en
[DECISIONES.md](DECISIONES.md).

## 1. Qué mide la base y qué no

- **Mide** si, en el catálogo recorrible de once medios digitales, el protocolo localizó al menos una nota que una cadena
  de lectores automáticos codificó como nota sustantiva de la víctima, dentro de la ventana de tres días antes a
  veintiún días después del hecho.
- **No mide** si el medio publicó o no publicó sobre la víctima. Una celda en 0 quiere decir «sin nota localizada bajo el
  protocolo». La palabra «cobertura», cuando aparece, se refiere a esa variable observada, no a una cobertura verdadera
  latente.
- **No mide** la intención del medio, la extensión de la nota, su lugar en la portada, su audiencia ni su encuadre (los
  campos de encuadre del lector B existen en `pares_v10.csv`, columnas `B_*`, pero no están validados para análisis).
- **No es una muestra** de la prensa colombiana: los once medios son los que tienen archivo recorrible. Quedan fuera los
  grandes medios cuyos mapas del sitio solo listan los últimos días (El Tiempo, Semana, El Colombiano, El País, RCN).
- **No es una muestra** de las muertes de líderes: es la lista de Indepaz tal como estaba publicada el 27 de noviembre de
  2026, con su propia definición de liderazgo.

## 2. La validación que hubo de verdad

| Qué se comprobó | Con qué | Resultado | Dónde |
|---|---|---|---|
| Acuerdo entre el lector de reglas (A) y el modelo local (B) | 4 286 pares del núcleo leídos por los dos | kappa 0,851 binario (1 frente al resto; 0,801 a 0,894 por remuestreo de hechos), 0,670 con cuatro códigos (0,584 a 0,763); 769 desacuerdos; guion `analisis/a01_base_y_cifra/06b_kappa.py` | [INSTRUMENTO_DE_LECTURA.md](INSTRUMENTO_DE_LECTURA.md) |
| Calibración de B | partición reservada de 474 pares, contra el código final de una versión anterior de la base (también automático) y contra 65 etiquetas de un revisor automático | kappa binario 0,93 y 0,87 | `insumos/04_cuerpos_y_lectura/codificacion_v10/c05*.py` |
| Lectura humana | cinco pares, revisados a mano como ilustración (cuatro hechos; los cinco eran 1) | ninguna estimación de error | sección 8.4 de [INSUMOS_Y_PROCEDIMIENTO.md](INSUMOS_Y_PROCEDIMIENTO.md) |
| Estabilidad de la lista | tablas de 2024 y 2025 bajadas el 11 y el 27 de noviembre de 2026 | mismas filas, ningún campo cambió | sección 2.2 de [INSUMOS_Y_PROCEDIMIENTO.md](INSUMOS_Y_PROCEDIMIENTO.md) |
| Sexo inferido del nombre | años 2016 a 2019, donde la lista trae el sexo | acierta 686 de 690 comparables (99,4 %); deja sin inferir el 28,0 % | `insumos/01_lista_indepaz/indepaz/04_unificar.py` |
| Fecha del mapa frente a la de la página | notas leídas de cada medio | coincidencia exacta del 79,6 % al 91,7 % según medio y año | sección 4.3 de [INSUMOS_Y_PROCEDIMIENTO.md](INSUMOS_Y_PROCEDIMIENTO.md) |
| Completitud del catálogo de mapas | catálogo externo GDELT: celdas en que GDELT halla una nota con el nombre en el título | de 86 celdas del núcleo, 82 tienen nota en la base y 4 son ceros leídos | [CONSULTAS.md](CONSULTAS.md), catálogos externos |
| Reproducción de los cálculos | corrida completa desde `datos/` | todas las cifras coinciden salvo un p de Monte Carlo | [`../resultados/COMPROBACION.md`](../resultados/COMPROBACION.md) |

Todos los acuerdos de la tabla son entre instrumentos automáticos. **No hay estimación de la sensibilidad ni de la
especificidad de la lectura frente a una lectura humana.** El instrumento para hacerla está preparado y no se ha
aplicado: una aplicación local de lectura a ciegas (fuera del repositorio porque lleva texto de las notas) con 400 pares
en tres tandas (los unos de las 91 víctimas con nota en un solo medio, lo descartado para las víctimas sin nota y una
muestra aleatoria estratificada por código y lector, con pesos), cinco repetidos por tanda, una submuestra del 20 % para
un segundo lector y una búsqueda independiente de 15 de las 64 víctimas en los once medios, desde tres días antes del
hecho y hecha antes de ver sus candidatas, que separa las notas dentro de la ventana de las posteriores (versión 2, con un
plan de 9 h 36 min). Ninguna respuesta humana existe
todavía; el diseño completo está en [estudios/2026-12-11/LECTURA_HUMANA.md](estudios/2026-12-11/LECTURA_HUMANA.md). Por eso la cifra central se dice «sin nota localizada bajo un
protocolo de lectura automática».

## 3. Qué decide solo el lector de reglas

El lector B lee 4 286 de los 17 539 pares leídos del núcleo. Los otros 13 253 quedan con el código del lector de reglas,
sin segundo lector (código final: 13 222 en 0 y 31 en X; 1 764 de ellos leídos solo con el titular): 12 704 de la
búsqueda ampliada sin el nombre de la víctima en el cuerpo, que reciben 0 o X de la confirmación por el cuerpo del
instrumento (`confirmar_por_cuerpo`), y 549 de la copia del archivo de Internet con solo el código de A. Su exactitud depende de que esa función reconozca el nombre (dos tokens del nombre a cuatro palabras o
menos, con clave fonética o razón de Levenshtein de 85 o más). El kappa de 0,85 no dice nada sobre esos pares: se calcula
en un subconjunto donde los unos son cerca de un tercio (33,9 % según A y 34,3 % según B). Un nombre escrito de otra forma en la nota
(alias, nombre civil o de guerra, nombre indígena, segundo apellido omitido) puede dar un falso 0.

## 4. La dirección del error en la cifra central

La cifra central (64 víctimas sin nota localizada) puede estar sesgada en los dos sentidos:

- **Hacia arriba** (sobran víctimas en las 64): notas que existen y el protocolo no propuso (ceros sin candidatas: 975
  celdas del núcleo), notas propuestas que no se leyeron (ceros por corte: 100 celdas), lectura que descartó mal una
  nota, nombres escritos distinto, celdas sin observar que en realidad tienen nota (255).
- **Hacia abajo** (faltan víctimas en las 64): un falso positivo basta para sacar a una víctima de la cifra. Las 91
  víctimas con nota en un solo medio (`resultados/cifras_ancla.json`, `un_solo_medio`) son las más expuestas: un
  homónimo o un error de identidad en su única nota la saca de las 64.

Sin la lectura humana no se conoce el signo del error neto. Las cotas que sí se pueden calcular sin supuestos son 28 (las
víctimas sin nota con sus once celdas observadas) y 64; las dos tratan los ceros como ceros.

**La cifra central no tiene intervalo de muestreo.** 64 es un conteo sobre la lista completa bajo el protocolo, no una
estimación de una muestra; su incertidumbre es de medición. Lo que hay son escenarios explícitos (recontados desde
`datos/base/`; detalle en [estudios/2026-12-11/REANALISIS.md](estudios/2026-12-11/REANALISIS.md)): sin tocar las celdas sin
observar, de 53 (toda X, M y nota de solo titular con el nombre pasan a 1) a 68 (se retiran los unos adjudicados); si
además de eso todas las celdas sin observar fueran nota, 25 (por debajo de la cota de 28 porque combina los dos
supuestos). El modelo bayesiano por hecho (B2h, 58,9; 54 a 63) **no** es un intervalo de
la cifra: solo imputa las celdas sin observar y supone que el instrumento no inventa notas (especificidad 1), así que
solo puede corregir hacia abajo. Su previa de sensibilidad, Beta(87, 1), cuenta 86 de 86 celdas halladas por GDELT
cuando 4 de ellas son ceros leídos en la base (82 de 86, o 82 de 82 si esos 4 no eran notas de la muerte); con una previa
plana la sensibilidad posterior sale igual de cerca de 1 (0,986; 0,953 a 0,9997 en el modelo por víctima B3; 0,979 en el
modelo por hecho B3h), lo que indica que la fija la estructura
del modelo más que los datos.

**La confirmación por el cuerpo sostiene la mayoría de los ceros leídos.** De las 2 193 celdas en cero leído, 1 552
(70,8 %) solo tienen pares decididos por esa regla, sin segundo lector; entre las celdas de las 64 víctimas sin nota, 309.
No hay medición de su acuerdo ni de su sensibilidad.

## 5. La dependencia entre la prensa y la lista

Indepaz arma su lista en parte con prensa. Una muerte que no llegó a la prensa tiene menos probabilidad de entrar a la
lista. Por eso la proporción de víctimas de la lista sin nota no es la proporción de muertes de líderes sin nota en el
universo: la lista se condiciona en parte en la cobertura, y es de esperar que esa proporción sea menor en la lista que en
el universo. La base no permite estimar cuánto; haría falta una segunda lista independiente (por ejemplo, la de la
Oficina de la ONU para los Derechos Humanos o un registro oficial de defunciones) cruzada víctima por víctima, y ese cruce
no se ha hecho. Por la misma razón, la captura y recaptura entre medios (`analisis/a02_red/margenes_fijos/04_modelos_simples.R`) no estima el
universo de muertes: sus supuestos de independencia no se cumplen con la lista como marco.

## 6. El Heraldo en 2024

El Heraldo no publica mapa diario antes del 6 de septiembre de 2024. Para esas celdas el único instrumento es el archivo
de Internet, que guarda del 62 % al 67 % de lo que el medio publicaba. La regla es asimétrica: una nota hallada cuenta
como 1; no hallarla deja la celda sin archivo (`NA_sin_archivo`, `cobertura_segundo` = 0,62 en 110 celdas). Así, las
celdas de El Heraldo de 2024 anteriores a esa fecha solo pueden ser 1 o sin observar: entre las observadas, la proporción
de unos está inflada por construcción. Esto pesa en cualquier estadístico que use los grados de El Heraldo o compare
regiones. Además, el intercambio del nulo de márgenes fijos puede mover esos unos a otro medio y dejar un 0 de El Heraldo
en una celda que solo está observada porque era 1: el nulo genera estados que la regla de observación no permite. Una
máscara simétrica (las 143 celdas de esas víctimas sin observar) es la alternativa limpia; con ella la red queda con
1 042 unos y 288 sin observar, y la cifra central sigue en 64. Los resultados de red de `resultados/` usan la máscara
actual; el reanálisis ([estudios/2026-12-11/REANALISIS.md](estudios/2026-12-11/REANALISIS.md)) corre las dos máscaras con el
mismo muestreador (20 000 redes cada una): la homofilia por hecho, la homofilia por región y la cercanía regional pasan
todas las correcciones con cualquiera de las dos; la co-cobertura de pares de medios de 2024 sí depende de la máscara.

## 7. Otros límites, sin rodeos

- **Contrastes de red sin familia en este repositorio.** `resultados/` informa cada valor p por separado, sin declarar
  qué contrastes son afirmaciones del estudio ni corregir por comparaciones múltiples; algunos dependen de la
  definición (modularidad: semilla 1 frente a mejor de cinco; NODF con víctimas de grado cero o sin ellas) y de la corrida
  (NODF con el hecho como nodo, 0,040 o 0,058). La familia declarada y corregida está en el reanálisis: por encima de los
  grados quedan solo el hecho y la región (homofilia por hecho, por región y cercanía regional). Esa familia se fijó antes
  del reanálisis, pero se eligió durante la exploración de los mismos datos: no es un registro previo, y la cercanía se
  añadió después de ver resultados ([estudios/2026-12-11/NULO_DE_LA_RED.md](estudios/2026-12-11/NULO_DE_LA_RED.md), sección 4).
- **Convergencia de `lme4`.** Las salidas de M0 a M4h (`resultados/modelos_glmm.txt`, `resultados/modelos_hecho.txt`)
  traen avisos de Hessiano degenerado o casi no identificable; por su posición parecen de pliegues de la validación
  cruzada, pero no se puede descartar que alguno sea de un ajuste principal. En el reanálisis, el modelo con efecto de
  hecho da ajuste singular en los diez pliegues de la validación cruzada (aviso en la salida de
  `analisis/a03_modelos/05_modelos_validacion.R`). Después se escribió el diagnóstico de convergencia con
  las dos máscaras y se corrieron el modelo con cercanía y efecto de hecho: M1 a M3 y M2c convergen sin avisos, y los
  modelos con efecto de hecho quedan en la frontera, donde no separan víctima de hecho
  ([estudios/2026-12-12/MODELOS_DOS_MASCARAS.md](estudios/2026-12-12/MODELOS_DOS_MASCARAS.md)). La bondad de ajuste con bootstrap
  paramétrico que reajusta el modelo no se corrió.
- **Covariables de municipio.** `datos/territorio/covariables_municipio.csv` (PDET, ruralidad, pobreza) no tiene guion,
  versión ni fecha de las listas de origen en el repositorio, y no está en el manifiesto.
- **Raíces fijas y guiones que faltan.** Los guiones de `insumos/` apuntan a dos raíces fijas de la máquina original
  (`<raiz_de_trabajo>` y `<carpeta_de_propuestas>`, esta última con los mapas y resultados de las versiones 6 a 9),
  sin variable de configuración. Los guiones que bajaron los mapas del núcleo de 2024 y 2025 no están en el repositorio:
  aun con la caché, el catálogo del núcleo no se puede rehacer desde aquí.
- **Selección de medios.** Por conveniencia (archivo recorrible), sin criterio de audiencia ni de representatividad.
- **El cero sin candidatas** depende de que el slug o el titular den una pista (nombre, municipio o rol). Las notas sin
  esa pista son el punto ciego del instrumento, y también el de la comprobación con GDELT, que usa las mismas reglas sobre
  el título.
- **Fechas.** En varios medios la fecha del mapa es la de última modificación (ver [CONSULTAS.md](CONSULTAS.md), 2.2). Se corrige con la página leída, pero no en
  las notas que no se leyeron; por eso hay márgenes de «fecha por confirmar».
- **Notas de pago.** Se leen solo por titular y descripción (2 148 pares del núcleo). Una nota de pago con el nombre solo
  en el cuerpo no se puede codificar 1. El peso es muy desigual por medio: Cambio 763 de 864 pares leídos (88 %), El
  Espectador 1 365 de 2 608 (52 %), El Heraldo 20, los demás ninguno. En Cambio, 238 de sus 284 celdas en cero leído se
  decidieron solo con titular y entradilla (en El Espectador, 9 de 185): en Cambio un cero leído quiere decir casi siempre
  «el titular no nombra a la víctima».
- **Catálogos truncados.** Un día cuenta como cubierto con una respuesta 200 que traiga direcciones; no se revisó si
  algún mapa diario tiene un tope de direcciones por respuesta. En Cambio el código pide a lo sumo diez hojas por mes. No
  se midió cuántas notas cuya fecha de última modificación cae fuera del periodo pedido quedaron fuera del catálogo.
- **Momento de la descarga.** Los catálogos de 2024 y 2025 del núcleo se bajaron con guiones anteriores a este
  repositorio; 2025 se armó en más de una descarga (Infobae 2025 junta una primera descarga cortada a mediados de agosto, un relleno
  de noviembre de 2026 y el mapa de 2026), y los listados de WordPress de 2025 se pidieron desde el 1 de enero de 2025, no
  desde el 29 de diciembre. La fecha exacta de cada descarga no está en el repositorio.
- **Medio que reescribe notas.** Infobae publica con frecuencia notas de agencias o de otros medios; cuenta como un medio
  más, lo que puede subir el grado de víctimas ya cubiertas.
- **Muestreador del nulo.** En la corrida de este repositorio cada red nula parte de la observada y recibe 400 pasos por
  año; los márgenes se conservan por construcción, pero no hay diagnóstico de mezcla ni comprobación de uniformidad. El
  reanálisis con cadenas largas está en [estudios/2026-12-11/REANALISIS.md](estudios/2026-12-11/REANALISIS.md); ese
  intercambio (curveball restringido) no es irreducible para toda máscara, y la referencia del artículo es una cadena de
  lazos con soporte y uniformidad comprobados en casos pequeños enumerables, que en estos datos da las mismas medias, colas
  y valores p ([estudios/2026-12-11/NULO_DE_LA_RED.md](estudios/2026-12-11/NULO_DE_LA_RED.md)).
- **Hechos.** Un hecho es misma fecha y mismo municipio. Dos víctimas de un mismo ataque registradas con fechas distintas
  quedan en hechos distintos.
- **Sexo.** Inferido del nombre de pila; 124 de las 418 quedan sin determinar. «ND» no quiere decir hombre.
- **Sector.** Indepaz cambia sus etiquetas entre años; el sector agrupado no es comparable entre años.
- **Reproducibilidad de la lectura.** El lector B da el mismo resultado solo con el mismo modelo, versión de Ollama y
  corrida en serie; la adjudicación no es determinista y no se puede repetir byte a byte (sus respuestas están guardadas
  con huella en `insumos/05_adjudicacion_y_cierre/MANIFIESTO_adjudicacion.csv`).
- **Versiones de librerías** el día de cada descarga: no quedaron registradas.
- **`robots.txt`:** se guardó la copia de la última consulta, no la de cada día.

## 8. Partes exploratorias y complementarias

- **Capa regional** (ocho medios: tres diarios regionales, cuatro periódicos locales y Radio Nacional, que entra con
  alcance nacional): sin búsqueda ampliada, ni confirmación por el cuerpo, ni archivo de Internet, ni lectura dirigida;
  con alcance definido por el propio corpus.
- **Años 2022, 2023 y 2026**: en la base, pero fuera del núcleo; 2026 cortado en la lista. En La Silla Vacía de 2022
  (catálogo con una sola dirección) y de 2023 hasta septiembre, la regla de cobertura da días por cubiertos que no lo
  están, y la base trata esas celdas como ceros sin candidatas cuando son celdas sin observar
  ([estudios/2026-12-11/SERIE_DE_TIEMPO.md](estudios/2026-12-11/SERIE_DE_TIEMPO.md)). No afecta al núcleo.
- **Marco ampliado** (capa regional, catálogos externos GDELT y Media Cloud, mapas de medios locales; 64 baja a 38):
  cambia el estimando; cada catálogo ve una
  fracción distinta de cada medio, así que sus escalones no son proporciones de un marco definido. 38 es un escenario
  acumulado de fuentes y búsqueda, sin cota inferior propia; con el mismo protocolo en las dos capas, la capa regional
  quita 13 víctimas y la búsqueda pesa más
  ([estudios/2026-12-11/CONTRASTE_DE_MARCO.md](estudios/2026-12-11/CONTRASTE_DE_MARCO.md)).
- **Masacres y grupos armados**: estudios complementarios leídos solo por lectores automáticos, con dos lectores y
  adjudicador: en las masacres, el lector de reglas, el lector B y el adjudicador del instrumento (kappa binario 0,64); en
  la atribución de grupos armados, un lector de reglas y el modelo local, con adjudicador (kappa 0,41)
  ([estudios/2026-12-11/MASACRES.md](estudios/2026-12-11/MASACRES.md),
  [estudios/2026-12-11/GRUPOS_ARMADOS.md](estudios/2026-12-11/GRUPOS_ARMADOS.md)).
- **Campos de encuadre** del lector B y cálculos sobre el texto (`analisis/a07_texto_y_grupos/texto/`): sin validar.
