# Preguntas y respuestas

Este documento responde, una por una, las preguntas que haría un lector exigente de estadística y redes que no vio el
proceso. Cada respuesta es corta, lleva la cifra si aplica y dice dónde se comprueba (documento, guion o tabla). Van
agrupadas por tema y, dentro de cada grupo, las incómodas primero. Las cifras son del núcleo (2024 y 2025, once medios)
salvo que se diga otra cosa; las de red y modelos son las de la corrida de este repositorio (`resultados/`).

## A. Las preguntas incómodas

1. **¿Alguna persona leyó las notas?** No para decidir códigos. Toda la lectura es automática; a mano se revisaron cinco
   pares como ilustración. → [LIMITES_Y_VALIDEZ.md](LIMITES_Y_VALIDEZ.md), sección 2.
2. **¿Entonces cuánto se equivoca la lectura?** No se sabe. Hay acuerdo entre lectores automáticos (kappa binario 0,85) y
   coherencia con versiones anteriores, no exactitud frente a una persona. → [INSTRUMENTO_DE_LECTURA.md](INSTRUMENTO_DE_LECTURA.md), secciones 9 a 11.
3. **¿El 15,3 % es la proporción de muertes de líderes que la prensa no cubrió?** No. Es la proporción de víctimas de la
   lista de Indepaz sin nota localizada por un protocolo automático en once medios con archivo recorrible. → [LIMITES_Y_VALIDEZ.md](LIMITES_Y_VALIDEZ.md), sección 1.
4. **¿Hacia dónde va el error de la cifra central?** En los dos sentidos: notas no halladas la inflan; un falso positivo
   en la única nota de una víctima la reduce. El signo neto no se conoce. → [LIMITES_Y_VALIDEZ.md](LIMITES_Y_VALIDEZ.md), sección 4.
5. **¿Cuántas víctimas dependen de una sola nota?** 86 de las 354 con nota; 91 dependen de un solo medio. → [DECISIONES.md](DECISIONES.md), D3; `resultados/cifras_ancla.json`.
6. **¿La lista de Indepaz es independiente de la prensa?** No: se arma en parte con prensa. La proporción sin nota en la
   lista tiende a ser menor que en el universo de muertes; cuánto, no se sabe. → [LIMITES_Y_VALIDEZ.md](LIMITES_Y_VALIDEZ.md), sección 5.
7. **¿El kappa de 0,85 vale para los 17 539 pares leídos?** No: solo para los 4 286 con dos lectores, donde los unos son
   cerca de un tercio. Los otros 13 253 no tienen segundo lector: 12 704 ampliadas sin el nombre en el cuerpo, que decidió
   la confirmación por el cuerpo, y 549 de la copia del archivo de Internet con solo el código de A. → [INSTRUMENTO_DE_LECTURA.md](INSTRUMENTO_DE_LECTURA.md), secciones 4 y 9.
8. **¿Algún 1 lo decidió un solo lector?** Ninguno: de los 1 373 pares con 1, 1 277 son acuerdo de A y B, 56 adjudicados
   y 40 del archivo de Internet (con A y B o adjudicados). → [INSTRUMENTO_DE_LECTURA.md](INSTRUMENTO_DE_LECTURA.md), sección 6.
9. **¿Los ceros son ceros?** Son «sin nota localizada»: 2 193 leídos, 975 sin ninguna candidata (el cero más débil) y 100
   por corte. → [DICCIONARIO_DE_DATOS.md](DICCIONARIO_DE_DATOS.md), estados de celda.
10. **¿La máscara de celdas observadas depende del resultado?** En parte: un 1 cuenta aunque la ventana no esté
    observada (86 celdas en 1 con ventana incompleta; 33 de El Heraldo por el archivo de Internet). En El Heraldo de 2024
    antes del 6 de septiembre, las celdas observadas son todas 1. → [LIMITES_Y_VALIDEZ.md](LIMITES_Y_VALIDEZ.md), sección 6.
11. **¿Se eligieron los medios por representatividad?** No: por conveniencia, porque su archivo se puede recorrer. → [DECISIONES.md](DECISIONES.md), D2.
12. **¿Todas las descargas respetaron la pausa de 3,5 s?** No todas: los mapas del núcleo de 2025 se bajaron antes de la
    librería con 1,2 s y sin evaluar `robots.txt` por dirección. → [CONSULTAS.md](CONSULTAS.md), sección 1.8.
13. **¿El adjudicador es una tercera lectura independiente?** No: ve los dos códigos (sin saber de quién es cada uno) y
    elige entre ellos en la mayoría de los casos; es un desempate ciego. → [INSTRUMENTO_DE_LECTURA.md](INSTRUMENTO_DE_LECTURA.md), sección 7.
14. **¿Se puede repetir la base desde el repositorio?** No: requiere la red o la caché local de páginas. Se repite la
    etapa de cálculos. → [COMO_SE_HIZO_LA_BASE.md](COMO_SE_HIZO_LA_BASE.md), «Qué se repite».
15. **¿Hay cifras que no coinciden al repetir?** Una declarada: el p del NODF con el hecho como nodo (0,058 frente a 0,040),
    por Monte Carlo y quizá por la regla de colapso del hecho. Además, dos cifras que `COMPROBACION.md` da por iguales
    salen de otro guion que el que tiene el mismo nombre (una probabilidad por medio: 15,7 en `03_modularidad.R` y 15,1
    en `04_modelos_simples.R`; razón de odds mediana: 3,5 y 3,87). Las réplicas desde cachés vacías de las etapas rápidas
    dieron salidas idénticas. → `resultados/COMPROBACION.md`; [COMO_SE_HIZO_LA_BASE.md](COMO_SE_HIZO_LA_BASE.md), diferencias.

## B. La lista

16. **¿De dónde sale?** De la página pública de Indepaz con las tablas de 2024, 2025 y 2026, bajada el 27 de noviembre de
    2026. → `insumos/01_lista_indepaz/MANIFIESTO_crudos_indepaz.csv`.
17. **¿Cuántas filas y víctimas?** 430 filas, 418 víctimas (348 líderes y 70 firmantes). → `analisis/a01_base_y_cifra/cifras_ancla.py`.
18. **¿Por qué se quitaron 12 filas?** Eran personas en las tablas de líderes y de firmantes a la vez; quedan como
    firmantes con `tambien_lider = 1`. 11 por regla, 1 por nombre completo idéntico. → [COMO_SE_HIZO_LA_BASE.md](COMO_SE_HIZO_LA_BASE.md), etapa 1.
19. **¿Cambió la lista entre consultas?** Entre el 11 y el 27 de noviembre las tablas de 2024 y 2025 no cambiaron fila a
    fila. → [INSUMOS_Y_PROCEDIMIENTO.md](INSUMOS_Y_PROCEDIMIENTO.md), 2.2.
20. **¿Es la cifra oficial actual de Indepaz?** No: es lo que Indepaz publicó como lista ese día. → ídem, 2.5.
21. **¿Cómo se define el rol?** Por la tabla en que aparece la persona. → [DICCIONARIO_DE_DATOS.md](DICCIONARIO_DE_DATOS.md).
22. **¿Cómo se infiere el sexo?** Del primer nombre con listas y terminaciones; 124 de 418 quedan `ND`. En 2016 a 2019 la
    regla acierta 686 de 690. → `insumos/01_lista_indepaz/indepaz/reglas_v9.py`.
23. **¿Qué es un hecho?** Víctimas con la misma fecha y municipio en un año: 398 hechos, 12 con varias víctimas (32
    víctimas). → `resultados/red_base_red.txt`.
24. **¿Y dos víctimas del mismo ataque con fechas distintas?** Quedan en hechos distintos; no se midió cuántas hay. → [DECISIONES.md](DECISIONES.md), D9.
25. **¿Coordenadas de qué?** De la cabecera municipal (GeoNames), no del centroide. → [DICCIONARIO_DE_DATOS.md](DICCIONARIO_DE_DATOS.md).
26. **¿La lista trae responsable o sexo?** No en 2022 a 2026: esas columnas están vacías. → ídem.
27. **¿Hay permiso para publicar la lista?** No está tramitado; nada por víctima sale del equipo. → [INSUMOS_Y_PROCEDIMIENTO.md](INSUMOS_Y_PROCEDIMIENTO.md), 2.5.

## C. Los medios y el marco

28. **¿Cuáles son los once?** El Espectador, Caracol Radio, Infobae (Colombia), Blu Radio, Cambio, El Heraldo, Vanguardia,
    La Silla Vacía, Las2orillas, Colombia Informa y Verdad Abierta. → `datos/base/medios_v10.csv`.
29. **¿Por qué no El Tiempo o Semana?** Sus mapas solo listan los últimos días: no se puede distinguir un cero de una
    celda no observada. → [DECISIONES.md](DECISIONES.md), D2.
30. **¿Por qué Pulzo está fuera?** Su mapa mensual está truncado (125 direcciones o menos por mes). → [CONSULTAS.md](CONSULTAS.md), 2.2.
31. **¿Infobae no repite notas de otros?** A veces; cuenta como un medio más. → [LIMITES_Y_VALIDEZ.md](LIMITES_Y_VALIDEZ.md).
32. **¿Qué es la capa regional?** Ocho medios (tres diarios regionales, cuatro periódicos locales y Radio Nacional) con
    alcance definido por el corpus y su propio protocolo de búsqueda; fuera de su alcance la celda es estructural, no
    dato. No entra al núcleo. → [GLOSARIO.md](GLOSARIO.md).
33. **¿Qué es el panel de ocho?** Los once menos Caracol, Infobae y El Heraldo, para comparar años. → `f5_base.py`.

## D. Los catálogos

34. **¿Qué es un mapa del sitio?** Un XML que el medio publica con sus direcciones y fechas. → [GLOSARIO.md](GLOSARIO.md).
35. **¿Qué plantilla se pidió en cada medio?** Tabla completa en [CONSULTAS.md](CONSULTAS.md), 2.2.
36. **¿Qué periodo se recorre?** Del 29 de diciembre del año anterior al 21 de enero del siguiente. → ídem, 2.1.
37. **¿Cuántas direcciones hay?** De 84 (Verdad Abierta 2025) a 78 308 (Infobae 2024) por medio y año; unas 840 000 en
    total. → [INSUMOS_Y_PROCEDIMIENTO.md](INSUMOS_Y_PROCEDIMIENTO.md), 4.3.
38. **¿La fecha del mapa es la de publicación?** En siete medios es la de última modificación; coincide exactamente con la
    de la página del 79,6 % al 91,7 % según medio y año. Por eso hay márgenes. → ídem.
39. **¿Qué es un día sin archivo?** Mapa diario sin 200 con filas, o volumen menor al 20 % de la mediana del mismo día de
    la semana. → [CONSULTAS.md](CONSULTAS.md), 2.3.
40. **¿Cuántos días cubiertos por medio?** Ver la tabla de [CONSULTAS.md](CONSULTAS.md), 2.2 (El Heraldo 2024: 131 de 390).
41. **¿Qué pasa con los festivos?** En La Silla Vacía, Vanguardia y Blu Radio, un festivo con mapa bien bajado cuenta como
    observado (el archivo de Internet no tenía notas de esos días que el mapa no tuviera: 0 de 303). 72 celdas. → [COMO_SE_HIZO_LA_BASE.md](COMO_SE_HIZO_LA_BASE.md), etapa 4.
42. **¿Por qué Cambio no tiene esa regla?** No hubo con qué contrastar. → ídem.
43. **¿Se recuperaron mapas caídos?** Se pidieron de nuevo 15 días; respondió uno. → [CONSULTAS.md](CONSULTAS.md), 2.3.
44. **¿Cómo se usó la interfaz de WordPress si está vetada?** Se usó en 2024 y 2025 con guiones anteriores a la librería;
    los sitios no la vetan. → ídem, 2.2.

## E. La búsqueda de candidatas

45. **¿Qué se compara?** Solo el slug y el titular del catálogo, normalizados. → [CONSULTAS.md](CONSULTAS.md), 4.1.
46. **¿Por qué no las carpetas de la dirección?** Para que una sección como «judicial» no cuente como palabra de
    violencia. → ídem.
47. **¿Qué ventana?** `[t − 3, t + 21]`. → [DECISIONES.md](DECISIONES.md), D1.
48. **¿Qué pasa con otra ventana?** Empezar en el día del hecho da 67; `[t − 3, t + 7]` da 65; `[t − 3, t + 14]`, 64. → ídem.
49. **¿Cuáles son las reglas N, P y R?** Nombre, lugar y rol, con condiciones exactas en [CONSULTAS.md](CONSULTAS.md), 4.3.
50. **¿Cuándo una coincidencia es ambigua?** Rol solo genérico, otro departamento, municipio homónimo sin departamento,
    otra víctima nombrada, más víctimas posibles que las que dice la nota. → ídem.
51. **¿Qué son las candidatas extra?** Violencia y municipio sin rol (hasta cinco por celda), apellido raro, fecha por
    confirmar. → ídem, 4.4.
52. **¿Qué es la búsqueda ampliada?** Violencia amplia y un ancla en cinco prioridades; cuentan las 1 a 3. → ídem, 4.5.
53. **¿Cuántas candidatas?** 21 477 pares sobre 6 539 notas: primera pasada 4 027, extra 1 111, ampliadas 13 447, archivo
    de Internet 2 892. → [COMO_SE_HIZO_LA_BASE.md](COMO_SE_HIZO_LA_BASE.md), etapa 5.
54. **¿Cuánto se pierde con las prioridades 4 y 5?** Hay una muestra de 300 direcciones por año diseñada para estimarlo
    (Horvitz-Thompson), pero en la base del núcleo no hay ningún par de búsqueda ampliada de prioridad 4 o 5: esa muestra
    no se leyó para esta base y la pérdida no está estimada. La revisión de ceros midió algo parecido por otra vía (0 de
    264 ceros falsos por reglas sobre el catálogo, cota superior 1,7 %; 3 de 264 al buscar el nombre en cuerpos ya
    descargados). → `verdad.py`, `tasa_omitida`; [estudios/2026-12-11/REVISION_DE_CEROS.md](estudios/2026-12-11/REVISION_DE_CEROS.md).
55. **¿Qué es el cero sin candidatas?** Una celda observada donde el instrumento no propuso nada: 975. Depende de que el
    titular dé una pista. → [LIMITES_Y_VALIDEZ.md](LIMITES_Y_VALIDEZ.md), sección 7.
56. **¿Se probó el instrumento?** 93 pruebas automáticas (75 pasan, 6 fallan por nombres ficticios desalineados, 12 se
    omiten sin los datos de la versión 9) (`insumos/03_candidatas/instrumento_v10/tests/`). Son pruebas de
    código, no de validez.

## F. La lectura

57. **¿Quiénes leen?** Lector de reglas A, confirmación por el cuerpo (ampliadas), modelo local B (`qwen3:8b`) y un
    adjudicador. → [INSTRUMENTO_DE_LECTURA.md](INSTRUMENTO_DE_LECTURA.md).
58. **¿Qué códigos hay?** 1, M, 0, X (y F para un 1 fuera de ventana). → ídem, sección 1.
59. **¿Qué texto ven?** Titular, entradilla, cuerpo y pies; nunca «lea también», redes, avisos ni plantillas. → ídem, 2.
60. **¿Qué pasa con una nota de pago?** Se lee solo titular y descripción: 2 148 pares. → ídem.
61. **¿Qué parámetros tiene B?** Temperatura 0, semilla 20261127, `top_k` 1, contexto 16 384, razonamiento apagado,
    salida JSON fija; instrucción `b_v3`. → ídem, 5.
62. **¿B sabe qué dijo A?** No; tampoco la regla, la prioridad ni la celda. Sí ve el medio, la fecha y la ficha. → ídem.
63. **¿Qué es la regla «ningún 1 sin nombre»?** Un 1 exige el nombre en la nota; se adoptó porque 50 de 796 aristas sin
    nombre eran de otra persona. → ídem, 1.
64. **¿Cuántos desacuerdos?** 769 de 4 286 (82,1 % de acuerdo con cuatro códigos). → ídem, 9.
65. **¿Cuántos se adjudicaron: 390, 396 o 400?** 390 vigentes; 396 y 400 son otras definiciones explicadas en la tabla. → ídem, 7.
66. **¿Cuántos quedaron sin adjudicar?** 356 (más 19 del archivo de Internet sin código). → ídem.
67. **¿Qué modelo adjudicó?** Un segundo modelo de lenguaje, distinto de B; su identificador por tanda está en la tabla. → ídem, 7.
68. **¿El adjudicador sabe cuál código es de A?** No: rótulos P y Q sorteados con semilla; la clave va en otra carpeta. → ídem.
69. **¿Se puede repetir la adjudicación?** No byte a byte; sus respuestas tienen huella en
    `insumos/05_adjudicacion_y_cierre/MANIFIESTO_adjudicacion.csv`. → ídem.
70. **¿Se leen todas las candidatas?** No: el ciclo deja de leer una celda al hallar un 1 provisional. → ídem, 8.
71. **¿Por qué 17 546 y 17 539?** 17 546 pares tienen texto; 17 539 están marcados leídos. → [COMO_SE_HIZO_LA_BASE.md](COMO_SE_HIZO_LA_BASE.md), diferencias.
72. **¿Cómo se calibró B?** Contra el código final de la versión 9 y un revisor automático: kappa binario 0,93 y 0,87 en
    474 pares de evaluación. Referencias automáticas. → [INSTRUMENTO_DE_LECTURA.md](INSTRUMENTO_DE_LECTURA.md), 10.
73. **¿Qué kappa tiene con cuatro códigos?** 0,67; el desacuerdo está en 0, M y X. → ídem, 9.
74. **¿Se usan los campos de encuadre?** No: no están validados. → ídem, 5.

## G. Los ceros y lo no observado

75. **¿Cuántas celdas sin observar?** 255: 209 sin archivo y 46 sin decidir. → [DICCIONARIO_DE_DATOS.md](DICCIONARIO_DE_DATOS.md).
76. **¿De qué medios son?** El Heraldo 151 sin archivo; Caracol 23; Cambio 21; Blu 11. → ídem.
77. **¿Cómo se tratan?** Como faltantes en los modelos; en el nulo y en la bondad de ajuste entran como 0 fijo que el nulo
    conserva. → [DECISIONES.md](DECISIONES.md), D6.
78. **¿Qué es el cero por corte?** Primera pasada y extra resueltas sin 1, pero queda una ampliada de prioridad 1 a 3 sin
    resolver: 100 celdas. → [GLOSARIO.md](GLOSARIO.md).
79. **¿Por qué el cero sin candidatas cuenta como cero si la función de verdad lo deja vacío?** Decisión declarada en
    `base_comun.py`; la variante `z_estricta` lo deja vacío. → [DICCIONARIO_DE_DATOS.md](DICCIONARIO_DE_DATOS.md).
80. **¿Qué pasa con El Heraldo de 2024?** Solo por el archivo de Internet (cobertura medida 62,2 %): hallar nota da 1, no
    hallarla deja sin archivo. 33 celdas a 1, 110 sin archivo. → [COMO_SE_HIZO_LA_BASE.md](COMO_SE_HIZO_LA_BASE.md), etapa 8.
81. **¿Cuántas celdas sin observar deciden la cota?** 40, todas sin archivo (El Heraldo 30, Caracol 7, Cambio 2, Blu 1). → `resultados/red_base_red.txt`.

## H. La cifra central

82. **¿Cuál es y qué intervalo tiene?** 64 de 418 sin nota localizada (15,3 %). Es un conteo sobre la lista completa, sin
    intervalo de muestreo; su incertidumbre es de medición y se expresa con escenarios: de 53 a 68 sin tocar las celdas
    sin observar; 25 si, además de pasar X, M y solo titular a nota, todas las celdas sin observar fueran nota. → `analisis/a01_base_y_cifra/cifras_ancla.py`; [LIMITES_Y_VALIDEZ.md](LIMITES_Y_VALIDEZ.md), sección 4.
83. **¿Y la cota inferior?** 28 (6,7 %): las 64 que además tienen sus once celdas observadas. → ídem.
84. **¿Por qué 28 y no 217?** 217 víctimas tienen sus once celdas observadas; 28 de ellas no tienen nota. → ídem.
85. **¿Y con los ceros por corte como no observados?** 24. → `datos/base/comparacion_resumen.json`.
86. **¿Cómo cambió con más lectura?** 77, 65 y 64 en las tres versiones (cotas 25, 26 y 28). → [DECISIONES.md](DECISIONES.md), D7.
87. **¿Leer más ya no cambia nada?** Leer más dentro de las candidatas propuestas casi no mueve la cifra; no dice nada de
    las notas que nunca fueron candidatas. → ídem.
88. **¿Y si M o X contaran como nota?** 61 y 59. → [DECISIONES.md](DECISIONES.md), D3 y D8.
89. **¿Y sin El Heraldo de 2024?** Si las celdas sin archivo de El Heraldo de 2024 dejan de
    contar como sin observar (la salida dice «se ignoran»), la cota inferior sube de 28 a 47. → `resultados/red_base_red.txt`.
90. **¿Y con medios fuera del marco?** La escalera del marco ampliado va 64, 63, 47, 43, 40 y 38 (9,1 %): con los ocho
    medios de la capa regional de la base, dos catálogos externos y mapas de medios locales. Son escenarios acumulados de
    fuentes y búsqueda: cambia el estimando y 38 no tiene cota inferior propia. Con el mismo protocolo en las dos capas,
    la capa regional quita 13 víctimas (85 a 72); con el de cada capa, 64 baja a 53 (cota 17). → [estudios/2026-12-11/MARCO_AMPLIADO.md](estudios/2026-12-11/MARCO_AMPLIADO.md), [estudios/2026-12-11/CONTRASTE_DE_MARCO.md](estudios/2026-12-11/CONTRASTE_DE_MARCO.md).
91. **¿Con el hecho como nodo?** 64 de 398 hechos sin nota (16,1 %). → [DECISIONES.md](DECISIONES.md), D4.

## I. La red y el nulo

92. **¿Qué es la red?** Bipartita víctima por medio con las 1 075 celdas en 1; densidad 0,248 sobre 4 343 observadas. → `analisis/a02_red/margenes_fijos/01_base_red.R`.
93. **¿Está conectada?** Una componente con 354 víctimas y los 11 medios; 8 medios son puntos de articulación. → `resultados/red_base_red.txt`.
94. **¿Qué conserva el nulo?** El grado de cada víctima, el de cada medio en cada año y las celdas sin observar. → `analisis/a02_red/margenes_fijos/02_nulo_margenes_fijos.R`.
95. **¿Cómo muestrea?** Intercambios entre dos filas de medios, solo en víctimas observadas en las dos y del mismo año;
    cada red parte de la observada y recibe 400 pasos por año (sin calentamiento). 2 000 redes, semilla 20261210. → ídem; [`../METODO.md`](../METODO.md).
96. **¿Se comprobó que muestrea uniforme?** No en `resultados/`: los márgenes se conservan por construcción, pero no hay
    diagnóstico de mezcla escrito. El reanálisis con cuatro cadenas largas (R-hat de 0,9999 a 1,0004) da una media nula
    del NODF muy parecida (56,97 con otra máscara) y muestra que el curveball restringido no es
    irreducible para toda máscara. La referencia del artículo es una cadena de ciclos cuyo soporte completo y uniformidad
    se comprobaron en 100 casos pequeños enumerables; con 20 000 redes de cada cadena, medias, colas y valores p
    coinciden y ninguna decisión cambia. → [LIMITES_Y_VALIDEZ.md](LIMITES_Y_VALIDEZ.md), sección 7; [estudios/2026-12-11/REANALISIS.md](estudios/2026-12-11/REANALISIS.md); [estudios/2026-12-11/NULO_DE_LA_RED.md](estudios/2026-12-11/NULO_DE_LA_RED.md).
97. **¿Qué da el anidamiento?** NODF 56,74 frente a 57,41 nulo, p 0,028 (dos colas). → `resultados/red_nulo_victima.txt`.
98. **¿Y la asortatividad?** −0,274 frente a −0,293, p 0,104. → ídem.
99. **¿Cómo se calcula el valor p?** (1 + c)/(B + 1) por cola, doblado y con tope 1, salvo la suma de z², que es de una
    cola (exceso): (1 + 2)/2 001 = 0,0015. → `02_nulo_margenes_fijos.R`.
100. **¿Hay corrección por comparaciones múltiples?** En `resultados/` cada contraste se informa por separado, sin familia
     declarada: son exploratorios. La familia de 24 (25 con la cercanía regional, añadida después de ver resultados) se
     fijó antes del reanálisis, pero se eligió durante la exploración de los mismos datos: es una familia declarada, no un
     registro previo. Corregida con Holm (la de referencia), Bonferroni y Westfall y Young por bloques, con 20 000 redes
     de la cadena de ciclos, pasan la homofilia por hecho y por región y la cercanía regional (con cualquier máscara); la
     región sin los dos diarios regionales y la G² de pares quedan al borde; anidamiento, asortatividad y modularidad no.
     → [estudios/2026-12-11/REANALISIS.md](estudios/2026-12-11/REANALISIS.md), [estudios/2026-12-11/NULO_DE_LA_RED.md](estudios/2026-12-11/NULO_DE_LA_RED.md).
102b. **¿Cuánto vale la cercanía regional y en qué unidad?** En aristas: con la máscara simétrica, 44 de las 156 aristas de
     El Heraldo y Vanguardia (28,2 %) van a víctimas de su región, frente a 13,4 % bajo el nulo; con la actual, 57 de 189.
     Razón de odds condicional 9,1 (5,0 a 17,6 por remuestreo de hechos). → [estudios/2026-12-11/REANALISIS.md](estudios/2026-12-11/REANALISIS.md).
101. **¿Qué modularidad?** Louvain (Newman, red de un modo) para la partición y Barber evaluada después: 0,2378 (semilla
     1), nulo 0,2335, p 0,339. La conclusión depende de la definición: con el mejor de cinco semillas en observado y en
     nulo (y la máscara simétrica) da p 0,034 con la bola curva y 0,036 con la cadena de ciclos, que tampoco pasa la
     corrección de la familia. → `analisis/a02_red/margenes_fijos/03_modularidad.R`.
102. **¿Qué es la suma de z²?** Suma sobre los 55 pares de medios del z de su co-cobertura frente al nulo: 106,77 frente a
     54,97, p 0,0015. Hay otra «suma de z²» frente a independencia (898) en los modelos: son estadísticos distintos. Ojo también con el NODF: el del nulo quita las víctimas de grado cero (56,74) y el de
     `funciones.R` las conserva (40,69); el cuadro de modelos usa `nodf_proy`, que las quita. → `analisis/a03_modelos/modelos/funciones.R`.

## J. Los modelos

103. **¿Qué modelos?** M0 a M4 (logísticos con `lme4`), M4h (por hecho), M5 (bloques), M6 (espacio latente propio), M7
     (ERGM) y bayesianos con detección imperfecta. → [`../METODO.md`](../METODO.md).
104. **¿Cómo se juzga el ajuste?** 500 redes simuladas con la máscara de celdas sin observar; p mínimo posible 0,004. → `resultados/modelos/tabla_gof_p.csv`.
105. **¿Qué AUC?** Por hechos completos, con las predicciones de los diez pliegues juntas: M1 y M2 0,796; M4h 0,807.
     Promediado por pliegue, como en el artículo: M1 y M2 0,807; M4h 0,812. Las diferencias pareadas (0,0002 y 0,010) son
     del agrupado. → `resultados/modelos/tabla_prediccion.csv`; [DECISIONES.md](DECISIONES.md), D5.
106. **¿Cuántos bloques?** El paquete elige 2 × 4 por ICL; con el ICL del ajuste propio, 2 × 5 es mayor, pero los dos ICL no están
     en la misma escala y el ajuste propio muestra óptimos locales: no es una comparación limpia. → `resultados/sensibilidad_sbm_K.txt`.
107. **¿Las celdas sin observar entran a los modelos?** Fuera de la verosimilitud en M0 a M5, salvo en los bloques con
     covariable, donde entran como ceros. → [COMO_SE_HIZO_LA_BASE.md](COMO_SE_HIZO_LA_BASE.md), diferencias.
108. **¿De dónde sale la previa Beta(87, 1)?** De 86 celdas en que GDELT halla el nombre; 4 de ellas son ceros leídos en
     la base, así que no son 86 éxitos. Es un supuesto, no una medición de la sensibilidad. Con previa plana
     la sensibilidad posterior sale igual de cerca de 1, señal de que la fija el modelo. → `analisis/a03_modelos/modelos/05_bayes.R`;
     [LIMITES_Y_VALIDEZ.md](LIMITES_Y_VALIDEZ.md), sección 4.

## K. El texto

109. **¿Se analiza el texto de las notas?** Sí, pero requiere el corpus local, que no se distribuye; no forma parte de la
     ruta verificada. → `analisis/a07_texto_y_grupos/texto/LEEME.md`.

## L. Las fuentes externas

110. **¿Qué es GDELT aquí?** Un catálogo de títulos y direcciones consultado en BigQuery para ver qué pierde el catálogo de
     mapas y qué hay fuera de los once medios. → [CONSULTAS.md](CONSULTAS.md), 5.1.
111. **¿GDELT halló notas que la base perdió?** En 86 celdas halla el nombre; 82 ya tienen nota y 4 son ceros leídos. → ídem.
112. **¿Qué es Media Cloud aquí?** Un segundo catálogo consultado por palabras de violencia y rol; su credencial existe y
     no está en el repositorio. → ídem, 5.2.
113. **¿Cuántas consultas a Media Cloud?** No quedó registrado. → ídem.

## M. Reproducibilidad

114. **¿Qué corro?** `python comprobar.py` y `python reproducir.py`. → [`../README.md`](../README.md).
115. **¿Qué versiones?** Python 3.14, R 4.6.2 y los paquetes de `entorno/`. → `entorno/sessionInfo_R.txt`.
116. **¿Cuánto tarda?** Los cálculos más largos, unos 8,5 minutos cada uno. → `resultados/tiempos.csv`.
117. **¿Qué semillas?** Están en cada guion y en `reproducir.py` (por ejemplo, 20261210 en el nulo). → `reproducir.py`.
118. **¿Corren los guiones de `insumos/`?** No tal cual: apuntan a la raíz de trabajo original y a la caché local. → [COMO_SE_HIZO_LA_BASE.md](COMO_SE_HIZO_LA_BASE.md).
119. **¿Dónde está el kappa en el código?** En `analisis/a01_base_y_cifra/06b_kappa.py`: binario 0,851 (0,801 a
     0,894 por remuestreo de hechos), cuatro códigos 0,670 (0,584 a 0,763). También en el fragmento de [INSTRUMENTO_DE_LECTURA.md](INSTRUMENTO_DE_LECTURA.md), 9.

## N. Ética y privacidad

120. **¿Hay nombres en el repositorio?** No: identificadores internos. `auditar.py` revisa nombres, direcciones de notas,
     correos y claves. → `auditar.py`.
121. **¿Por qué no están las direcciones de las notas?** Permitirían reconstruir el corpus; la dirección suele llevar el
     titular. → [`../DATOS.md`](../DATOS.md).
122. **¿Se respetó `robots.txt`?** Sí, evaluado por dirección en la librería; ninguna ruta usada estaba vetada. Excepción
     de procedimiento: los mapas de 2025. → [CONSULTAS.md](CONSULTAS.md), 1.3 y 1.8.
123. **¿Se saltaron muros de pago?** No. → ídem, 7.
124. **¿Quién puede usar los datos?** Uso reservado a la auditoría y reproducción. → [`../DATOS.md`](../DATOS.md).

## O. Límites

125. **¿Qué no puede decir la base?** Si el medio publicó, por qué, con qué extensión o audiencia. → [LIMITES_Y_VALIDEZ.md](LIMITES_Y_VALIDEZ.md).
126. **¿Qué es exploratorio o complementario?** Capa regional, otros años, marco ampliado, masacres, grupos armados,
     encuadre. → ídem, 8; [estudios/2026-12-11/MASACRES.md](estudios/2026-12-11/MASACRES.md), [estudios/2026-12-11/GRUPOS_ARMADOS.md](estudios/2026-12-11/GRUPOS_ARMADOS.md).
127. **¿Qué haría falta primero?** Una lectura humana con muestra probabilística, incluidas víctimas sin nota y víctimas de
     un solo medio. → ídem, 2.
