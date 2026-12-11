# Mapa de literatura para el artículo A (y lo que pasa al B)

Revisión bibliográfica, 11 de diciembre de 2026. Todas las claves están en `referencias_verificadas.bib`. Lo que cada referencia
dice se tomó de su resumen (OpenAlex o Crossref) o, cuando se indica, solo de título y metadatos: ver
`nuevas_referencias.csv`, columna `base_de_la_frase`. Nada de esto lo leyó una persona en texto completo: lo leyó un
lector automático sobre resúmenes y fichas.

Claves nuevas en **negrita**; las demás ya estaban en el manuscrito.

## 1. Lo más cercano ya publicado, dicho con franqueza

La pregunta «de una lista completa de víctimas o hechos, cuáles llegan a la prensa y qué lo explica» **no es nueva**.
Tiene al menos cuatro antecedentes directos con denominador conocido:

| Trabajo | Lista de referencia | Prensa | Qué se parece | En qué se diferencia este trabajo |
|---|---|---|---|---|
| **jacobs2023** (Journalism Studies) | Todos los delitos de odio registrados por la policía neerlandesa en 2017 (3 379) | Noticias del país | Población completa como denominador; cobertura como resultado; valores noticiosos y tipo de víctima | Aquí la unidad es la celda víctima por medio (no «tuvo noticia o no»); hay medios regionales y nacionales; se separan ceros de celdas sin observar; se contrasta la estructura de la red con un nulo de márgenes fijos |
| **peelo2004** (British Journal of Criminology; Crossref solo registra a la primera autora) | 2 685 homicidios de Inglaterra y Gales | Tres diarios nacionales | Registro completo frente a varios medios | Prensa impresa de los noventa, tres diarios nacionales y sin lectura de red; aquí once sitios digitales con cercanía regional |
| sorenson1998, **taylor2002**, gruenewald2013, schildkraut2012, paulsen2003, **kaufman2020** | Homicidios (o heridos por arma) de una ciudad | Un diario o pocos medios | Registro frente a prensa, rasgos de la víctima | Un medio y una ciudad; víctimas de homicidio común, no violencia política |
| **oliver1999**, **oliver2000** | Eventos públicos en registros policiales de una ciudad | Dos diarios locales | Denominador independiente; «la prensa cubrió el 32 %» es el mismo tipo de cifra que la de este trabajo | Eventos de protesta, no víctimas; sin red ni nulo |

Otros dos grupos cercanos:

- **Muertes y cobertura en línea con un registro detrás**: **sommers2016** (personas desaparecidas), **zuckerman2019**
  (muertes en encuentros con la policía), **alshebli2025** (víctimas en Gaza, sin registro nominal sino conteos). Muestran
  disparidades de quién llega a la noticia, pero sin la matriz por medio.
- **Colombia, prensa y líderes sociales**: osorio2018, cardenas2022, correa2024, **suarez2023** estudian cómo se cubre
  (calidad, encuadre, discurso) a las víctimas que sí tienen notas. dearteaga2019 analiza datos de estos asesinatos para
  periodismo de investigación (no se releyó su resumen en esta revisión). Ninguno de los que se vieron mide cuántas víctimas
  de la lista quedan sin nota localizada ni cómo se reparte la cobertura entre medios.

**Hueco que llena el artículo A** (redacción sugerida, sin «por primera vez»): una red víctima por medio con denominador
declarado (la lista de Indepaz), celdas en tres estados (con nota, en cero, sin observar), cotas sin modelo para la cifra
de víctimas sin nota localizada, un nulo de márgenes fijos con máscara que funciona como prueba exacta tipo Rasch, la
cercanía regional como estructura que los grados no explican, y un ejercicio de captura y recaptura en el que, dentro del
protocolo, se conoce la verdad. Lo nuevo no es la pregunta sino el objeto (la celda víctima por medio con sus faltantes) y
el uso de la lista como verdad conocida para evaluar estimadores de listas múltiples hechas con prensa.

Riesgo que conviene decir en la introducción: la lista no es independiente de la prensa (indepaz2025 declara que revisa
prensa). Eso acerca el diseño a los de **price2014** y davenport2002: ninguna lista es una muestra aleatoria.

## 2. Por sección del artículo A

### Introducción

- Qué muertes cuentan: **butler2009** (marco normativo), **christie1986** (víctima ideal).
- La pregunta con denominador conocido ya se ha hecho: **jacobs2023**, **peelo2004**, **oliver1999** (ver tabla). Citarlos
  evita que un árbitro diga que se ignora la literatura.
- Contexto colombiano: **prem2022** (los asesinatos de líderes aumentaron donde se fue la guerrilla tras el cese al
  fuego), **pinto2022** (quiénes son las víctimas), **wesche2021** (protección estatal), ball2018lideres, **rozo2019**,
  rozo2024lideres (estimaciones del universo con listas múltiples).
- Bases construidas con prensa y su subregistro: earl2004, **woolley2000**, **raleigh2010**, sundberg2013.

### Marco: selección de noticias

- Valores noticiosos: galtung1965 (ya citado), **harcup2001**, **harcup2017**.
- Filtro editorial y rutinas de fuente: **shoemaker2009**. El hallazgo de que un tercio de las notas nombra a Indepaz es un
  resultado de rutinas de fuente; se ancla aquí.
- Jerarquía de víctimas: **chermak1995**, **gekoski2012** (los periodistas describen víctimas «perfectas» y «no
  merecedoras»), sorenson1998, pritchard1997, gruenewald2013, **bjornstrom2010**.
- Falta: Shoemaker y Reese (2014), *Mediating the Message in the 21st Century*. Crossref y OpenAlex solo muestran a
  Shoemaker como autora; no se incluyó porque el coautor no se vio en una fuente (ver RESULTADOS, «fuera»).

### Marco: datos de eventos tomados de prensa

- Sesgo de selección y de descripción: mccarthy1996, earl2004, ortiz2005, **oliver1999**, **oliver2000**, **woolley2000**,
  **davenport2009** (la ubicación y orientación del medio cambian lo que se reporta: sostiene la cercanía regional).
- Conflicto: eck2012, baum2015, weidmann2016, **weidmann2015**, **dietrich2020** (depender solo de medios deja fuera
  hechos), **broache2025** (reglas de codificación que subregistran), **miller2022**, **rainey2026** (normalizar por el
  escrutinio mediático), parkinson2024.
- Sesgo urbano o de capital: **kalyvas2004**, **hammond2014** (GDELT exagera la violencia en capitales), **croicu2017**
  y **hollenbach2017** (infraestructura de comunicación), **borzyskowski2021** (error sistemático lejos de los centros),
  **demarest2018** y **dowd2020** (fuentes locales frente a internacionales o redes). Sostienen la brecha PDET y la
  cercanía regional, y advierten que GDELT y Media Cloud no son marcos neutrales.
- Catálogos automáticos: **wang2016**, **hammond2014**, leskovec2009.

### Datos e instrumento

- La lista y sus discrepancias con otras: **melo2021** (las cifras cambian con la fuente y la definición de líder),
  **krain2026** (base internacional de asesinatos de defensores, 2 877 casos 2014-2023), **fernandez2024**.
- Nota frente a hecho: **weidmann2015rod** (separar reportes de eventos), **trilling2020** (el evento noticioso como unidad).
- Emparejar fuentes: **donnay2019**.

### Validación del instrumento (adjudicador automático y lectura humana)

- Modelos de lenguaje como codificadores, con validación por tarea: **gilardi2023**, **ziems2024**, **heseltine2024**,
  **pangakis2025**, **lin2026**.
- Estabilidad y elecciones de configuración: **barrie2026**, **baumann2025**.
- Propagar el error del clasificador a la cifra con una muestra humana: **egami2023**, **angelopoulos2023**,
  **fong2021**, **teblunthuis2024**. Es el método para la acción 1 de la revisión metodológica (doble lectura humana estratificada).
- Dos instrumentos sin patrón de oro: **hui1980**, **joseph1995**; detección imperfecta con repeticiones:
  **mackenzie2002** (un cero observado no es ausencia). Sostienen el apéndice de sensibilidad con dos instrumentos.
- Faltantes: **little2019**; redes con datos faltantes: kossinets2006, handcock2010, koskinen2013.

### Cifra y cotas

- manski2003 (identificación parcial) y **little2019**. **llopis2023** para decir que los descriptores bipartitos son
  sensibles al muestreo incompleto.

### Red: nulo de márgenes fijos

- Nulo y muestreo: rao1996, snijders1991, verhelst2008, strona2014, carstens2015, **gotelli2000**, **fosdick2018**
  (declarar espacio de matrices y núcleo), **chen2005sis** (alternativa por importancia), **besag1989** (valores p con
  réplicas de una cadena).
- Lectura tipo Rasch: ponocny2001, chen2005rasch.
- Anidamiento: almeidaneto2008, **ulrich2009**, **bascompte2003**.
- Nulo de grados promedio como comparación (lo pide la revisión metodológica): **saracco2015**, **saracco2017**, **straka2018**.
- Proyecciones y su validación: latapy2008, **neal2014**, **neal2021**, **zweig2011**.
- Pruebas múltiples: holm1979, **westfall1993** (mínimo p, acción 1 de la revisión metodológica), phipson2010.

### Red: cercanía regional y comunidades

- barber2007, **beckett2016** (modularidad bipartita), traag2019.
- Remuestreo en diseño cruzado víctima por medio: **mccullagh2000**, **owen2007**; conglomerados: **abadie2023**.

### Modelos de heterogeneidad

- Evaluar en estadísticos no ajustados: **hunter2008gof**; espacio latente y bloques: hoff2002, nowicki2001.
- Comparaciones por pares: bradley1952, hunter2004, **turner2012**.

### Captura y recaptura con verdad conocida

- Prensa como lista de captura: siegler2008, feldman2017, hendrix2015, dahab2019, **jamaluddine2025** (obituarios en redes
  como una de tres listas en Gaza).
- Listas múltiples en derechos humanos: lum2013, **lum2010** (Casanare, Colombia), **bird2018**, **manrique2013**,
  manrique2022, manrique2016, sadinle2018, **gargiulo2026** (versión publicada en Demography; reemplaza a gargiulo2025),
  **vanderheijden2022**, binette2022, silverman2020, aleshin2024, rendon2019 y manrique2019rap.
- Por qué la documentación deja huella: **price2014**, **price2015**.

### Discusión

- Lo que no se puede inferir: **price2014**, **miller2022**, **butts2003**, **newman2018** y **young2020** (redes medidas
  con error: suaviza la frase «casi nunca se propaga ese error», como pidió la segunda revisión metodológica).

## 3. Lo que pasa al artículo B (texto y medios)

grimmer2013, **trilling2020**, **teblunthuis2024**, **taylor2002** (cómo se cubre), **alshebli2025**, **suarez2023**,
**cardenas2020**, osorio2018, correa2024, boumans2018, vliegenthart2008, monroe2008, deerwester1990, salton1988,
broder1997, mcinnes2018.
