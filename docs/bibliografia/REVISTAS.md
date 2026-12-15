# Revistas candidatas

Revisión bibliográfica, 11 de diciembre de 2026. Fuentes: la página de cada revista cuando se pudo leer (anotada en
`bitacora_red.csv`) y la ficha de la revista en OpenAlex (`trabajo\revistas_crudo.json`, guion `herramientas\revistas.py`).
Las editoriales Elsevier, Taylor & Francis, Springer y la página de Cuadernos.info rechazaron al lector automático (403
o desvío a inicio de sesión, que no se siguió): para esas revistas los datos de acceso abierto y cobro vienen solo de
OpenAlex y **las normas de extensión y de IA no se vieron**. Los cobros de OpenAlex son el precio de lista que registra
esa base, no una cotización; antes de enviar hay que confirmarlos en la página.

Los ejemplos «de este corte» son artículos que se vieron en Crossref u OpenAlex como publicados en esa revista.

## Artículo A: selección y red (orden por encaje)

### 1. Journal of Peace Research (PRIO, Oxford University Press)

- Alcance (página de OUP): revista bimestral de investigación sobre paz, con foco en las causas de la violencia y la
  resolución de conflictos.
- Tipos y extensión (página de PRIO): artículo regular 11 000 palabras, nota de investigación 6 000, artículo de datos
  (special data feature) 6 000, revisión 14 000. **Todo cuenta**: resumen, texto, tablas y figuras, citas, referencias y
  notas; el suplemento en línea no cuenta. En el primer envío se acepta un 10 % de exceso.
- Idioma: inglés; resumen en inglés.
- Acceso abierto: híbrido; la página no da el precio. OpenAlex lista 3 900 USD.
- Datos: declaración de replicación desde el primer envío; tras la aceptación condicional, datos (preferible CSV),
  guiones, libro de códigos y registro de salida; se alojan en la página de JPR.
- IA: declarar el uso de IA generativa al enviar y en Métodos o Agradecimientos (borradores, figuras, análisis o código);
  las herramientas solo de corrección de lengua no se declaran; no puede ser autora.
- De este corte: baum2015 (sesgo de reporte en la prensa internacional sobre Libia), restrepo2006 (datos del conflicto
  colombiano), sundberg2013 (UCDP GED), **rainey2026** (normalizar eventos por escrutinio mediático), weidmann2015rod.
- Qué cambiar: bajar a unas 11 000 palabras **con referencias**; el foco pasa a «qué deja fuera una base hecha con
  prensa» (escalera, cercanía regional, brecha PDET como asociación), el apéndice técnico al suplemento. Replicación
  completa con la matriz desidentificada (claves internas, sin nombres), lo que ya exige la regla de privacidad del proyecto.

### 2. Journal of the Royal Statistical Society Series A (Royal Statistical Society, OUP)

- Alcance (página de instrucciones): estadística aplicada a problemas reales, con preferencia por enfoques cuantitativos
  claros sobre problemas actuales antes que el detalle técnico; también recolección de datos y ética con relevancia
  estadística.
- Extensión: los manuscritos de más de 24 páginas de la revista difícilmente se aceptan; resumen de hasta 200 palabras.
- Idioma: inglés con ortografía británica.
- Acceso abierto: opción con licencia CC BY o CC BY-NC con cobro (la página no da el monto; OpenAlex lista 2 621 GBP).
- Datos y código: declaración de disponibilidad obligatoria; repositorio público preferido; si los datos no se pueden
  publicar hay que justificarlo al enviar, y los editores pueden rechazar si la justificación no basta.
- IA: no puede ser autora; declarar su uso en la carta y en Métodos o Agradecimientos.
- De este corte: silverman2020 y binette2022 (sistemas múltiples), **vanderheijden2022**, fienberg1999.
- Qué cambiar: el centro pasa a ser la medición: cotas, captura y recaptura con verdad conocida, sensibilidad con dos
  instrumentos y la validación humana (sin ella, la revisión metodológica dice que esta opción no se sostiene).

### 3. Revista Colombiana de Estadística (Universidad Nacional de Colombia)

- Alcance (página «about»): artículos originales en inglés y español sobre cualquier rama de la estadística; también de
  revisión y divulgación. Semestral (enero y julio).
- Acceso abierto inmediato, licencia Creative Commons Attribution; la página no menciona cobros (OpenAlex no lista APC).
- Indexación declarada: Scopus, Publindex, SciELO Colombia, REDIB, Latindex, Dialnet, zbMATH.
- Extensión, datos e IA: la página remite a unas instrucciones cuyo enlace devolvió 404; **no se vieron**. Hay una
  plantilla de LaTeX.
- De este corte: sosa2021rce (revisión de modelos de espacio latente), sosa2026jep (minería de texto y redes en audiencias
  de la JEP), sosa2026rce.
- Qué cambiar: versión en inglés o español con notación fija y la contribución metodológica explícita (nulo con máscara,
  captura y recaptura con verdad conocida). Es la opción más barata y con la línea de trabajo del proyecto.

### 4. Research & Politics (SAGE)

- Alcance: revista general de ciencia política, de acceso abierto.
- Extensión: artículos de hasta 4 000 palabras con notas y referencias; no más de 12 notas.
- Cobro: 1 450 USD según la página de normas de SAGE, pagadero tras la aceptación (OpenAlex lista 800 USD; manda la
  página).
- Datos: depósito público obligatorio, preferiblemente en su Dataverse, con un README; sin información personal
  identificable.
- IA: declarar el uso; no puede ser autora (la lista de usos prohibidos está en otra página, no se leyó).
- De este corte: **hammond2014**, **hollenbach2017**, **dowd2020**, hegre2020, rendon2019.
- Qué cambiar: una nota corta con un solo resultado: la escalera de víctimas sin nota localizada y la cercanía regional.

### 5. Estudios Políticos (Universidad de Antioquia)

- Alcance: ciencia política en nueve áreas (comportamiento político, política comparada, metodología política, entre
  otras); evaluación doble ciega.
- Extensión: hasta 8 500 palabras (34 páginas con tablas y figuras); resumen de 120 a 180 palabras; título, resumen y
  palabras clave también en inglés.
- Acceso abierto con licencia CC BY-NC-SA 4.0; la página no menciona cobros; OpenAlex la marca en DOAJ.
- Datos e IA: la página no los menciona.
- De este corte: cardenas2022 (representación en medios digitales de la violencia contra líderes sociales), valencia2021,
  **fernandez2024**.
- Qué cambiar: versión en español, menos aparato estadístico en el cuerpo y más diálogo con la literatura colombiana sobre
  líderes. Publicó el antecedente colombiano más cercano: el encaje temático es alto.

### 6. Colombia Internacional (Universidad de los Andes)

- Alcance (política editorial): ciencia política y relaciones internacionales; números de tema libre y temáticos.
- Idiomas: español, inglés o portugués.
- Acceso abierto diamante (sin cobro a autores ni lectores), licencia CC BY-NC-ND 4.0.
- IA: tiene «Lineamientos para el uso de inteligencia artificial generativa» (no se leyó su contenido). Extensión: la
  página de preparación no la mostró; una guía de otra universidad la cita en 8 000 a 12 000 palabras (no confirmado).
- De este corte: en la muestra revisada no apareció un artículo sobre datos de prensa; hay trabajos sobre violencia
  política.
- Qué cambiar: lo mismo que JPR en español, con más peso en el argumento político (documentación de la violencia,
  territorio) y PDET como asociación.

### 7. Social Networks (Elsevier)

- Normas no leídas (403). OpenAlex: híbrida, 3 520 USD.
- De este corte: borgatti1997, latapy2008, kossinets2006, koskinen2013, **neal2014**, **butts2003**.
- Qué cambiar: hacer central el nulo con máscara (irreducibilidad, comparación con el BiCM de **saracco2015**) y la red
  medida con error; menos Colombia.

### 8. Análisis Político (Universidad Nacional de Colombia, IEPRI)

- Revista colombiana de estudios sociales y políticos; artículos de 50 000 a 60 000 caracteres; resumen de hasta 10
  líneas y palabras clave en inglés y español; licencia CC BY-NC-ND 3.0; la página declara Q2 en Scimago-Scopus, SciELO y
  Publindex A2; no menciona cobros ni IA.
- De este corte: **cardenas2020** (líderes sociales en la agenda digital de congresistas).
- Qué cambiar: versión en español con foco político; la convocatoria vigente es un dossier sobre la paz.

### 9. Journal of Computational Social Science (Springer)

- Normas no leídas (desvío a inicio de sesión). OpenAlex: híbrida, 3 390 USD.
- De este corte: kimhahm2023 (cobertura de organizaciones en medios).

## Artículo B: texto y medios (orden por encaje)

### 1. Communication Methods and Measures (Taylor & Francis)

- Normas no leídas (403). OpenAlex: no es de acceso abierto completo y no lista cobro.
- De este corte: **teblunthuis2024** (la clasificación errónea de clasificadores automáticos sesga regresiones y se puede
  corregir con validación humana).
- Qué cambiar: B centrado en el instrumento (adjudicador automático validado contra lectura humana, error propagado).

### 2. Journalism Studies (Routledge)

- Normas no leídas (403). OpenAlex: no lista cobro.
- De este corte: **jacobs2023** (qué delitos de odio llegan a las noticias, con la población policial completa),
  **harcup2001**, **harcup2017**.
- Qué cambiar: marco de valores noticiosos y filtro editorial, menos fórmulas, la parte de Indepaz como fuente.

### 3. Palabra Clave (Universidad de La Sabana)

- Investigación y reflexión en comunicación; español, inglés o portugués.
- Extensión: 5 000 a 7 500 palabras con título, resumen, tablas y referencias; resumen de hasta 250 palabras.
- Sin cobros de envío, procesamiento ni publicación; licencia CC BY 4.0.
- Datos: se declara disponibilidad en un documento de responsabilidad y transparencia.
- IA: declarar herramienta y propósito en una sección de la declaración; no puede ser autora; puede haber rechazo si no
  se declara.
- De este corte: un artículo de 2022 sobre la visibilización de la mujer en el conflicto armado colombiano y otro de 2014
  sobre noticias conmemorativas en la prensa colombiana (solo título y metadatos en OpenAlex).

### 4. Cuadernos.info (Pontificia Universidad Católica de Chile)

- Normas no leídas (403). OpenAlex: acceso abierto, en DOAJ, sin cobro listado.
- De este corte: osorio2018 (cobertura del asesinato de líderes sociales en Colombia).

Otras que se vieron solo en OpenAlex: Digital Journalism (Taylor & Francis; ejemplo **trilling2020**), International
Journal of Communication (acceso abierto; ejemplos boumans2018 y **zuckerman2019**), Comunicación y Sociedad
(Universidad de Guadalajara, acceso abierto en DOAJ, sin cobro listado).

## Recomendación

- **Artículo A**: (1) Journal of Peace Research, porque publica justo esta discusión (qué deja fuera una base hecha con
  prensa) y exige replicación, que el proyecto puede dar con la matriz desidentificada; (2) JRSS A, si la validación
  humana se hace y la captura y recaptura con verdad conocida pasa al centro; (3) Revista Colombiana de Estadística, sin
  costo, bilingüe y en la línea del proyecto. En español y ciencia política, Estudios Políticos es la mejor opción temática.
- **Artículo B**: (1) Communication Methods and Measures, si B es un artículo de medición; (2) Journalism Studies, si es
  de selección y valores noticiosos; (3) Palabra Clave o Cuadernos.info en español, sin costo.
- Antes de enviar a cualquiera: confirmar en la página la extensión, el cobro y la política de IA. Todas las que se
  leyeron piden declarar el uso de IA (el adjudicador automático y la asistencia en el análisis tendrían que declararse).
