---
title: "¿Qué muertes son noticia? Insumos y procedimiento de construcción de los datos"
author: "Joan Gabriel Bofill Barrera, MSc"
date: "11 de diciembre de 2026"
lang: es
---

# Propósito y alcance de este documento

Este documento describe, paso por paso, de dónde sale cada dato de la base con la que estudio qué asesinatos de líderes
sociales y de firmantes del Acuerdo de Paz reciben cobertura en la prensa digital colombiana. Lo escribo como apartado de
datos de un artículo, pero con más detalle del que cabe en una revista, para que cada cifra se pueda rastrear hasta un
archivo y para que el procedimiento se pueda repetir.

El objeto central es una matriz bipartita víctima por medio. Cada fila de la lista pública de Indepaz es una víctima; cada
medio es un sitio de prensa con archivo recorrible; cada celda dice si encontré y confirmé al menos una nota de ese medio
sobre la muerte de esa víctima dentro de una ventana fija alrededor del hecho. El núcleo del trabajo son las víctimas de
2024 y 2025 y once medios nacionales. La base también trae 2022, 2023 y 2026 y una capa de medios regionales; las describo
cuando hace falta, pero las cifras de este documento son las del núcleo salvo que diga otra cosa.

Tres advertencias van al frente porque condicionan todo lo demás:

1. **Toda la lectura de las notas es automática.** Las notas las leen tres instrumentos automáticos (un lector de reglas de
   texto, un modelo de lenguaje local y un segundo modelo de lenguaje que adjudica los desacuerdos). A mano solo revisé
   cinco pares, como ilustración. Lo que llamo acuerdo entre lectores es acuerdo entre instrumentos automáticos, no
   validez frente a una lectura humana. Esa validación, una lectura a ciegas de 60 pares, está diseñada y es el primer
   paso del plan de la sección 11.
2. **Un cero no es una ausencia demostrada.** Una celda en cero quiere decir que, con el archivo del medio que pude
   recorrer y las reglas que describo, no localicé ninguna nota de esa víctima. Hay celdas que no se pudieron observar y
   se distinguen de los ceros.
3. **Ni la lista ni las notas se redistribuyen.** Indepaz no publica sus listas con licencia abierta, así que publicar
   atributos derivados de ellas requiere su permiso; el texto de las notas es de sus medios. La base que describo es de
   uso analítico local.

Las rutas completas de cada archivo están en el anexo A; las fuentes de cada cifra, en el archivo aparte
`FUENTES_DE_CADA_CIFRA.md`. Uso coma decimal y espacio para los miles. Las celdas de una tabla con 1 a 4 casos van como
«<5» cuando se refieren a víctimas.

# 1. El flujo en una página

| Etapa | Entra | Sale | Conteo (núcleo: 2024 y 2025, once medios) |
|---|---|---|---|
| 1. Lista | Página de Indepaz con seis tablas (líderes y firmantes de 2024, 2025 y 2026), copia del 27 de noviembre de 2026 | Filas de 2024 y 2025 | 430 filas (2024: 173 líderes y 31 firmantes; 2025: 187 y 39) |
| 2. Unificación | Filas | Una fila por víctima, sin duplicados | 418 víctimas (348 líderes y 70 firmantes); 12 filas retiradas por estar a la vez como líder y como firmante |
| 3. Hechos | Víctimas | Grupos de víctimas con misma fecha y municipio | 398 hechos |
| 4. Mapas del sitio | Índices públicos de cada medio | Catálogo de direcciones de notas con fecha | Del orden de 12 000 a 78 000 direcciones por medio y año en los medios grandes (tabla de la sección 4) |
| 5. Candidatas | Catálogo, víctimas y ventana de 3 días antes a 21 días después del hecho | Pares nota y víctima propuestos | 21 477 pares sobre 6 539 notas distintas |
| 6. Cuerpos | Pares | Texto limpio de cada nota y su fecha de publicación | 17 539 pares con nota descargada y leída |
| 7. Lectura | Texto y ficha de la víctima | Código por par (1, M, 0, X) | Lector de reglas en los 17 539; modelo local en 4 286 |
| 8. Adjudicación | Pares en que los dos lectores difieren | Código final | 769 desacuerdos; 390 adjudicados en el núcleo |
| 9. Celdas | Códigos de todas las candidatas de la celda | Estado de cada celda víctima por medio | 4 598 celdas: 1 075 con nota, 3 268 en cero, 255 sin observar (209 sin archivo y 46 sin decidir) |
| 10. Red | Celdas | Matriz bipartita y atributos | 64 víctimas sin ninguna nota localizada en los once medios |

# 2. La lista de Indepaz

## 2.1 Qué publica Indepaz y en qué formato

Indepaz (Instituto de Estudios para el Desarrollo y la Paz) publica en su sitio listas nominales de líderes sociales,
defensores de derechos humanos y firmantes del Acuerdo de Paz asesinados. No hay un archivo de datos descargable: hay
páginas web con tablas y, para años viejos, documentos PDF. El formato y las columnas cambian de un año a otro:

| Años | Lista que uso | Formato | Campos que trae |
|---|---|---|---|
| 2024 a 2026 | Una página con seis tablas (líderes y firmantes de cada año) | HTML | Número en la lista, nombre, fecha, departamento, municipio y sector social; los firmantes de 2025 traen además «nombre civil» |
| 2023 | Página anual | HTML | Como 2024, con «Sector social» y el departamento antes que el municipio; fechas de fin de año con año de dos dígitos |
| 2021 y 2022 | Páginas anuales | HTML | Número, nombre, fecha, municipio, departamento y una columna llamada «Calidad», que es el sector social |
| 2020 | Página del observatorio | HTML | Como 2021; además una tabla de familiares de líderes que no entra; firmantes sin fila de cabecera y con fechas sin año |
| 2017 a 2019 (líderes) | Listado desde la firma del Acuerdo, agosto de 2020 | PDF de 348 páginas | Nombre en mayúsculas, sexo, fecha, municipio, departamento, presuntos responsables, pertenencia organizativa, sector |
| 2016 (líderes) y firmantes hasta abril de 2018 | «Todos los nombres, todos los rostros», junio de 2018 | PDF | Nombre, sexo, fecha, municipio, departamento, presunto responsable, pertenencia; sin sector en 2016 |

Para cada año tomé la versión publicada más reciente que cubre el año completo; las demás versiones sirven de contraste.
El núcleo (2024 y 2025) sale entero de la primera fila de la tabla.

## 2.2 Las páginas y los PDF, en el sitio y en la copia local

Bajé cada página y cada PDF el 27 de noviembre de 2026 y guardé la copia exacta con su huella SHA-256 (una huella es un
resumen numérico del archivo: si cambia un solo byte, cambia la huella). El enlace «Indepaz» abre la versión en vivo, que
puede haber cambiado desde entonces; el enlace «copia» abre la que usé.

| Años | Qué es | En el sitio | Copia local | Consulta | Bytes | SHA-256 (inicio) |
|---|---|---|---|---|---|---|
| 2024, 2025 y 2026 | Página con seis tablas: líderes y firmantes de cada año (fuente del núcleo) | [Indepaz](https://indepaz.org.co/?p=18125) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/crudos/indepaz/html/2024_2026_lideres_y_firmantes.html) | 2026-11-27 | 384 165 | `475b70e91393` |
| 2023 | Página anual de líderes y firmantes | [Indepaz](https://indepaz.org.co/lideres-sociales-defensores-de-dd-hh-y-firmantes-de-acuerdo-asesinados-en-2023/) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/crudos/indepaz/html/2023_lideres_y_firmantes.html) | 2026-11-27 | 361 645 | `3081e227efb6` |
| 2022 | Página anual de líderes y firmantes | [Indepaz](https://indepaz.org.co/lideres-sociales-defensores-de-dd-hh-y-firmantes-de-acuerdo-asesinados-en-2022/) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/crudos/indepaz/html/2022_lideres_y_firmantes.html) | 2026-11-27 | 327 938 | `4709409ec4d0` |
| 2021 | Página anual de líderes, defensores y firmantes | [Indepaz](https://indepaz.org.co/lideres-sociales-y-defensores-de-derechos-humanos-asesinados-en-2021/) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/crudos/indepaz/html/2021_lideres_y_defensores.html) | 2026-11-27 | 338 779 | `346c6342f9cb` |
| 2020 | Página del observatorio de 2020 | [Indepaz](https://indepaz.org.co/observatorio-de-derechos-humanos-y-conflictividades/lideres/) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/crudos/indepaz/html/2020_observatorio_lideres.html) | 2026-11-27 | 242 846 | `745cf23e0d87` |
| 2017 a 2019 (líderes) | Listado desde la firma del Acuerdo, agosto de 2020 (PDF de 348 pp.) | [Indepaz](https://indepaz.org.co/wp-content/uploads/2020/08/1.-Listado-líderes-para-publicar.pdf) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/crudos/indepaz/pdf/2020_listado_lideres_para_publicar_ago.pdf) | 2026-11-27 | 1 724 066 | `f32037da9b7e` |
| 2016 (líderes) y firmantes hasta abril de 2018 | «Todos los nombres, todos los rostros», junio de 2018 (PDF) | [Indepaz](https://indepaz.org.co/wp-content/uploads/2020/07/1.-INFORME-ESPECIAL-Todos-los-nombres-todos-los-rostros.-5-de-junio-2018-Indepaz-Marcha-Cumbre.pdf) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/crudos/indepaz/pdf/2018_todos_los_nombres_5jun.pdf) | 2026-11-27 | 6 390 023 | `ea273981ae7d` |
| 2020 a 2022 | Tabla única «desde 2020» | [Indepaz](https://indepaz.org.co/listado-lideres-y-defensores-de-ddhh-asesinados-desde-2020/) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/crudos/indepaz/html/2020_desde_2020.html) | 2026-11-27 | 354 245 | `5a675ff9b96c` |
| 2020 | Informe de líderes del 21 de diciembre de 2020 (PDF) | [Indepaz](https://indepaz.org.co/wp-content/uploads/2021/04/Informe-Líderes.pdf) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/crudos/indepaz/pdf/2020_informe_lideres_21dic.pdf) | 2026-11-27 | 2 498 699 | `034ee6943888` |
| 2019 | Violaciones a los derechos humanos, septiembre de 2019 (PDF) | [Indepaz](https://indepaz.org.co/wp-content/uploads/2020/07/2.-Informe-Violaciones-a-los-Derechos-Humanos-en-tiempos-de-Paz.-Septiembre-de-2019-18-09-19.pdf) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/crudos/indepaz/pdf/2019_violaciones_ddhh_sep.pdf) | 2026-11-27 | 2 657 482 | `d09cef29ddbd` |
| 2018 | Separata del 19 de noviembre de 2018 (PDF) | [Indepaz](https://indepaz.org.co/wp-content/uploads/2018/11/Separata-de-actualización-de-INFORME-ESPECIAL-Todos-los-nombres-todos-los-rostros.-19-de-noviembre-2018-2.pdf) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/crudos/indepaz/pdf/2018_separata_19nov.pdf) | 2026-11-27 | 1 425 357 | `848f0c3df3b3` |
| 2016 | Informe final de 2016 (PDF) | [Indepaz](https://indepaz.org.co/wp-content/uploads/2017/02/Informe-final-2016-Indepaz-L.pdf) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/crudos/indepaz/pdf/2016_informe_final_L.pdf) | 2026-11-27 | 566 298 | `08d6986266b6` |
| 2016 a 2026 | Balance de cien días, noviembre de 2026 (PDF; serie anual vigente de Indepaz) | [Indepaz](https://indepaz.org.co/wp-content/uploads/2026/11/Los-primeros-100-dias-del-gobierno-de-Abelardo-de-la-Espriella.pdf) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/crudos/indepaz/pdf/2026_100_dias_balance_2016_2026.pdf) | 2026-11-27 | 1 693 748 | `ccb58e6c7c5f` |

Enlaces que respondieron 404 el día de la consulta:

- [pdf/2016_asesinados_en_2016_nov.pdf](https://indepaz.org.co/wp-content/uploads/2016/11/asesinados-en-2016.pdf) (PDF de Indepaz con listado nominal)
- [pdf/2018_informe_lideres_y_defensores_mayo.pdf](https://indepaz.org.co/wp-content/uploads/2018/05/Informe-l%C3%ADderes-y-defensores-2018.pdf) (PDF de Indepaz con listado nominal)
- [pdf/2021_listado_desde_firma_acuerdo.pdf](https://indepaz.org.co/wp-content/uploads/2021/11/Listado-líderes-desde-firma-del-acuerdo.pdf) (PDF de Indepaz con listado nominal)

Copias usadas en la tabla de contraste y de descubrimiento: [carpeta html](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/crudos/indepaz/html), [carpeta pdf](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/crudos/indepaz/pdf), [mapas del sitio de Indepaz](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/crudos/indepaz/descubrimiento), [consultas al archivo de Internet](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/crudos/indepaz/wayback), [manifiesto](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/crudos/indepaz/MANIFIESTO.csv).

Para hallar las listas recorrí el índice de mapas del sitio de Indepaz y sus seis mapas de entradas y de páginas (2 403
direcciones); dos páginas de balance de noviembre de 2026 no las tomó el filtro de palabras y las hallé por enlaces
internos. En total quedaron 52 archivos con respuesta 200 (7 mapas del sitio, 25 páginas HTML, 16 PDF, una captura del
archivo de Internet y tres consultas a su índice) y tres direcciones de PDF con respuesta 404, que se listan arriba.

**Comprobación de estabilidad.** Para 2024 y 2025 comparé la página bajada el 27 de noviembre con la consultada el 11 de
noviembre de 2026: las seis tablas tienen las mismas filas, y fila a fila ningún nombre, fecha, lugar ni sector cambió. La
huella del HTML sí cambia entre las dos fechas porque la página tiene partes dinámicas; por eso la comparación se hace
sobre las tablas extraídas y no sobre el archivo.

## 2.3 De la tabla a una fila por víctima

- **Rol.** El rol (líder o firmante) no es una columna de Indepaz: es la tabla en la que aparece la persona. Las filas de
  la tabla de líderes reciben el identificador `L<año>_<nnn>` y las de firmantes `F<año>_<nnn>`, en el orden de la lista
  dentro de cada año y rol; `n_lista` guarda el número que pone Indepaz.
- **Fecha.** Leo la fecha tal como viene. Si la fila trae un año distinto del de la tabla, uso el año de la tabla (en 2024
  hay una fila con el año escrito con un error de tecleo). En 2023 interpreto los años de dos dígitos. En 2020 los
  firmantes traen fechas sin año y les pongo el de la tabla.
- **Lugar.** Normalizo el municipio contra GeoNames (unidades administrativas de segundo nivel y, si falla, lugar poblado
  del departamento) con un segundo paso de grafías viejas y coincidencia aproximada (umbral 0,8) solo cuando el primero
  falla. De ahí salen el código DIVIPOLA del municipio y del departamento. Las coordenadas son las de la cabecera municipal
  (o, si no la hay, las del lugar poblado del mismo nombre, y en último caso el punto de la unidad administrativa). La
  región sale del departamento; la distancia a Bogotá y a la capital del departamento se mide entre cabeceras.
- **Sector.** Indepaz cambia sus etiquetas de sector entre años; el sector agrupado sale de una regla de palabras sobre la
  etiqueta de Indepaz. No es comparable entre años.
- **Sexo.** La lista de 2020 en adelante no trae sexo. Lo infiero del primer nombre con una lista de nombres de pila; si el
  nombre no permite decidir, queda «ND». En el núcleo: 258 hombres, 36 mujeres y 124 sin determinar. En 2016 a 2019,
  donde la lista sí trae el sexo, la regla acierta en 686 de 690 casos comparables (99,4 %) y deja sin inferir el 28,0 %.
  Las «ND» no son hombres por defecto.
- **Lo que la lista no trae.** Edad, etnia, organización con nombre (después de 2019), presunto responsable (después de
  2019), barrio o vereda. Ninguna de esas variables entra a la base desde la lista.

## 2.4 Duplicados y hechos

- **Duplicado líder y firmante.** Una persona puede aparecer en la tabla de líderes y en la de firmantes. La regla
  marca como la misma persona dos filas del mismo año y municipio, con fechas a tres días o menos y al menos dos palabras
  del nombre en común; queda la fila de firmante, con la marca `tambien_lider` = 1. En el núcleo la regla retira 11 filas
  (7 en 2024 y 4 en 2025). Una duodécima, de 2024, tiene el mismo nombre completo y municipio en las dos tablas con fechas
  separadas por meses; la traté como la misma persona porque la prensa local describe una sola muerte, en la fecha de la
  tabla de firmantes, y ningún mapa del sitio tiene una nota con ese municipio en las semanas de la otra fecha. No consulté
  a Indepaz. Resultado: 430 filas, 12 retiradas, 418 víctimas.
- **Hecho.** Un hecho es el conjunto de víctimas de la lista con la misma fecha y el mismo municipio normalizado
  (`id_hecho`). En el núcleo hay 398 hechos; la mayoría tiene una sola víctima. El hecho es atributo de la víctima, no una
  regla de búsqueda.

## 2.5 Lo que no se pudo bajar y el permiso de uso

- Tres PDF con listados nominales dan 404 (tabla de arriba). El archivo de Internet no guardó el más útil de ellos (el
  listado completo desde la firma del Acuerdo, de noviembre de 2021).
- No hay lista nominal de firmantes entre mayo de 2018 y diciembre de 2019. Los tableros de Power BI del observatorio
  muestran datos, pero no ofrecen descarga y no los usé.
- Las listas publicadas no son la serie vigente de Indepaz: para años viejos, Indepaz revisa sus cifras y no actualiza las
  páginas. La base es «lo que Indepaz publicó como lista», no su cifra oficial actual. En 2024 y 2025 no encontré
  diferencias que afecten al núcleo.
- **Permiso.** Indepaz no publica las listas con licencia abierta. El permiso de uso se gestiona antes de publicar; hasta tenerlo, nada
  de la lista (ni nombres ni atributos por víctima) sale de este equipo.

# 3. Los medios

## 3.1 Qué medios y por qué

Los medios son una selección de conveniencia, no una muestra: entran los sitios de prensa colombianos cuyo archivo se
puede recorrer completo con mapas del sitio o con listados públicos fechados. Quedan fuera El Tiempo, Semana, El
Colombiano, El País y RCN porque sus mapas del sitio solo listan los últimos días. Esa es toda la justificación que quedó
escrita; no hubo un criterio de audiencia ni de representatividad.

El **marco del núcleo** son once medios nacionales. Pulzo tiene mapa, pero truncado en los años del núcleo, y queda fuera
del marco. La **capa regional** son ocho medios con sede fuera de Bogotá; para cada uno defino un alcance (la región de la
sede más todo departamento que concentre el 10 % o más de sus notas de violencia con lugar; Radio Nacional, por ser la
radio pública nacional, tiene alcance nacional), y fuera de ese alcance la celda es un cero estructural, no un dato. No
hay medio regional con archivo recorrible para Arauca, Casanare, Cesar ni La Guajira.

| Medio | Capa | Tipo | En el marco del núcleo |
|---|---|---|---|
| El Espectador | nacional | comercial | sí |
| Caracol Radio | nacional | comercial | sí |
| Infobae (sección Colombia) | nacional | comercial | sí |
| Blu Radio | nacional | comercial | sí |
| Cambio | nacional | comercial | sí |
| El Heraldo | nacional | regional con sede en Barranquilla, en el marco nacional | sí |
| Vanguardia | nacional | regional con sede en Bucaramanga, en el marco nacional | sí |
| La Silla Vacía | nacional | independiente o alternativo | sí |
| Las2orillas | nacional | independiente o alternativo | sí |
| Colombia Informa | nacional | independiente o alternativo | sí |
| Verdad Abierta | nacional | independiente o alternativo | sí |
| Pulzo | nacional | fuera del marco | no |
| Chocó 7 Días, Proclama del Cauca, La Última, Minuto30, La Opinión, Periódico del Meta, La Nación, Radio Nacional | regional | regional dentro de su alcance | no |

La tabla de la base es `medios_v10.csv` (una fila por medio, con su capa, tipo, marco, alcance y la proporción de celdas
observadas por año).

# 4. Las páginas indexadas de cada medio

## 4.1 Qué es un mapa del sitio

Un **mapa del sitio** (en inglés, *sitemap*) es un archivo XML que el propio medio publica para los buscadores: una lista
de direcciones de sus páginas, a menudo con la fecha de publicación o de última modificación y a veces con el titular.
Muchos sitios publican un **índice de mapas**, que a su vez enumera mapas por día, por mes o numerados. Para un medio que
mantiene mapas de todo su archivo, recorrerlos da un catálogo casi completo de lo que publicó en un periodo, sin usar su
buscador interno y sin abrir nota por nota. Ese catálogo es lo que llamo «páginas indexadas». En los sitios hechos con
WordPress usé, en lugar del mapa, el **canal de sindicación** mensual (feed RSS, otra lista pública fechada que el
gestor genera) o la interfaz pública de entradas de WordPress, según el año (sección 4.3).

De cada dirección guardé: la dirección, la fecha que da el mapa, el titular si lo trae, la fuente de la fecha (publicación
o última modificación), la fecha cruda de publicación y de modificación con su zona horaria, y la pieza del mapa de la que
salió (día pedido, mes o número de hoja). La pieza permite corregir la fecha cuando el mapa da la de modificación.

## 4.2 Periodo que se recorre

Para las víctimas de un año recorro del 29 de diciembre del año anterior al 21 de enero del siguiente: así la ventana de
cada víctima, de tres días antes a veintiún días después del hecho, queda dentro del periodo. Para 2024 el periodo va del
29 de diciembre de 2023 al 21 de enero de 2025 (390 días); para 2025, del 29 de diciembre de 2024 al 21 de enero de 2026
(389 días).

## 4.3 Medio por medio (núcleo)

Direcciones catalogadas en los mapas que usa el núcleo. El rango de fechas de algunos mapas pasa del periodo porque la
fecha es la de última modificación; el instrumento lo corrige (sección 6).

| Medio | Índice o patrón del mapa | Organización | Filas 2024 | Filas 2025 | Cobertura y huecos conocidos |
|---|---|---|---|---|---|
| El Espectador | [mapa diario](https://www.elespectador.com/sitemap.xml?yyyy=2024&mm=05&dd=15) (`sitemap.xml?yyyy=&mm=&dd=`) | por día | 77 207 | 66 595 | 390 de 390 días en 2024; en 2025, 389 días con direcciones y 6 respuestas 403 registradas. Fecha de última modificación |
| Caracol Radio | [mapa de noticias diario](https://caracol.com.co/arc/outboundfeeds/news-sitemap/2024-05-15/?outputType=xml) | por día (noticias) | 76 020 | 75 348 | 388 días con direcciones y 2 con error de servidor en 2024; 383 y 9 en 2025. Fecha de publicación, en hora UTC |
| Infobae | [mapa diario](https://www.infobae.com/arc/outboundfeeds/sitemap/2024-05-15/?outputType=xml), solo direcciones con «/colombia/» | por día | 78 308 | 78 071 | 390 de 390 días en 2024; en 2025, 389 de 389 con el mapa completado |
| El Heraldo | [mapa diario](https://www.elheraldo.co/arc/outboundfeeds/sitemap/2024-09-15/?outputType=xml) | por día | 15 532 | 47 965 | Sin archivo diario antes del 6 de septiembre de 2024: 259 días de 2024 responden 200 vacíos y 131 traen direcciones. En 2025, 381 días con direcciones y 17 con error. Huecos de 2024 cubiertos en parte por el archivo de Internet (4.4) |
| Vanguardia | [mapa diario](https://www.vanguardia.com/arc/outboundfeeds/sitemap/2024-05-15/?outputType=xml) | por día | 49 597 | 38 994 | 390 de 390 y 389 de 389 días. Fecha de última modificación |
| Blu Radio | [mapa mensual](https://www.bluradio.com/sitemap-202405.xml) (`sitemap-AAAAMM.xml`) | por mes | 66 451 | 59 808 | Meses completos; fecha de última modificación |
| Cambio | [mapa de artículos por mes](https://cambiocolombia.com/sitemap/articles/2024-05/0) (`/sitemap/articles/AAAA-MM/N`) | por mes, en hojas numeradas | 14 943 | 12 341 | Fecha de última modificación |
| La Silla Vacía | [índice de mapas](https://www.lasillavacia.com/sitemap_index.xml) y hojas `post-sitemapN.xml` | numerado | 36 110 | 25 978 | Hojas ordenadas por última modificación; se recorren de la más reciente a la más vieja hasta pasar el periodo |
| Las2orillas | interfaz pública de entradas de WordPress (2024 y 2025); [canal mensual](https://www.las2orillas.co/2024/05/feed/) en los demás años | por consulta de fechas | 12 395 | 8 137 | Su mapa de Yoast solo publica la primera hoja |
| Colombia Informa | ídem; [canal mensual](https://www.colombiainforma.info/2024/05/feed/) | por consulta de fechas | 364 | 332 | Su mapa no trae fechas |
| Verdad Abierta | ídem; [canal general](https://verdadabierta.com/feed/) paginado | por consulta de fechas | 109 | 84 | Su mapa está ordenado por última modificación |
| Pulzo (fuera del marco) | [mapa mensual](https://www.pulzo.com/sitemap/sitemap-pt-post-2024-05.xml) | por mes | 6 658 | 1 094 | Truncado: por eso queda fuera del marco |

Copias locales: [mapas de 2024](file:///D:/Maestria2024/Clases/Redes/Proyecto/propuestas/pruebas_v9/A/ext2024/datos/sitemaps),
[mapas de 2025](file:///D:/Maestria2024/Clases/Redes/Proyecto/propuestas/pruebas_v6/noticia/ronda2/datos/sitemaps),
[mapa completo de Infobae 2025](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/crudos/mapas/2025),
[mapas de 2022, 2023 y 2026](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/crudos/mapas) y
[mapas regionales](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/crudos/mapas_regionales).
Cada mapa es un CSV por medio (`<medio>.csv`) y, en los mapas diarios, un registro de la respuesta de cada día
(`<medio>_dias.csv`: día, código de respuesta y número de direcciones).

**La interfaz de WordPress en 2024 y 2025.** Para Las2orillas, Colombia Informa y Verdad Abierta, los catálogos de 2024 y
2025 salen de la interfaz pública de entradas de WordPress (consultas de 100 entradas por página filtradas por fecha). Sus
`robots.txt` no la vetan (Las2orillas y Colombia Informa solo vetan `/wp-admin/`; Verdad Abierta no publica `robots.txt`).
La librería de descarga que uso para todo lo demás veta esa ruta por regla propia (sección 5.3), así que para 2022, 2023 y
2026 usé el canal mensual. Comprobé que las dos fuentes dan lo mismo donde se solapan (29 de diciembre de 2023 a 21 de
enero de 2024): las mismas direcciones, fechas y titulares en Las2orillas (611 de 611), Colombia Informa (18 de 18) y Verdad
Abierta (1 de 1).

**Fecha del mapa.** En El Espectador, Vanguardia, El Heraldo, Infobae, Blu, Cambio y La Silla Vacía la fecha del mapa es
la de última modificación, no la de publicación. Medí cuánto falla contra la fecha de publicación de las páginas leídas:
por ejemplo, la fecha coincide exactamente en 90,9 % (2024) y 91,7 % (2025) de las notas de El Espectador por día pedido, y
en 79,6 % y 86,0 % en Infobae por la fecha de la ruta. Por eso el instrumento lleva márgenes de fecha (sección 6).

## 4.4 Huecos y el archivo de Internet

Un día sin mapa o con el mapa caído deja sin observar las ventanas que lo tocan. En el núcleo los huecos son de tres
clases:

1. **El Heraldo antes del 6 de septiembre de 2024.** El medio no tiene archivo diario antes de esa fecha (migró de
   sistema). Para esas celdas usé un **segundo instrumento**: el archivo de Internet (Wayback Machine,
   [web.archive.org](https://web.archive.org/)), que guarda copias de páginas tomadas en distintos momentos. Consulté su
   índice de capturas (el servicio CDX) por prefijo de sección del sitio, armé un listado de 17 483 direcciones de notas
   del periodo y lo pasé por el mismo instrumento de candidatas; luego bajé las copias archivadas (sin la barra del
   archivo, sufijo `id_`) y las leí con el mismo procedimiento. Medí que el archivo de Internet cubre del 62 % al 67 % de
   lo que el medio publicaba. Por eso la regla es asimétrica: **una nota hallada cuenta como 1; no hallarla no da un
   cero**, y la celda sigue «sin archivo», con la cobertura anotada (`cobertura_segundo` = 0,62 en 110 celdas). Resultado
   en el núcleo: 143 celdas de El Heraldo pasaron por este instrumento.
2. **Mapas diarios caídos** (respuestas 500, 503 o 504 persistentes), sobre todo de Caracol y El Heraldo. Volví a
   pedirlos; los que siguieron caídos dejan su ventana sin observar.
3. **Días de volumen anómalo.** Un día con menos del 20 % de la mediana del mismo día de la semana (nueve semanas
   centradas) se trata como hueco, salvo en los listados completos (Las2orillas, Colombia Informa, Verdad Abierta). Los
   festivos caen con frecuencia bajo esa regla; contrasté los festivos con el archivo de Internet y este no tenía ninguna
   nota de esos días que el mapa no tuviera (0 de 303), así que los festivos con mapa bien bajado cuentan como observados
   en La Silla Vacía, Vanguardia y Blu. En Cambio no hubo con qué contrastar y siguen sin archivo.

Celdas del núcleo que quedan sin observar, por medio:

| Medio | Sin archivo | Sin decidir |
|---|---|---|
| El Heraldo | 151 | 6 |
| Caracol Radio | 23 | 5 |
| Cambio | 21 | 5 |
| Blu Radio | 11 | 5 |
| El Espectador | 0 | 8 |
| La Silla Vacía | 0 | 7 |
| Vanguardia | 0 | 7 |
| Infobae | 0 | <5 |
| Colombia Informa, Las2orillas, Verdad Abierta | <5 cada uno | 0 |
| **Total** | **209** | **46** |

# 5. Permisos: `robots.txt` y las reglas propias de descarga

## 5.1 Qué es `robots.txt` y qué no es

`robots.txt` es un archivo de texto que un sitio publica en su raíz (por ejemplo, `https://www.infobae.com/robots.txt`)
para decir a los programas que recorren la web qué rutas no deben pedir. Las reglas van por agente de usuario: un bloque para
«`User-agent: *`» se aplica a cualquier programa, y otros bloques nombran programas concretos. Puede declarar dónde están
los mapas del sitio (`Sitemap:`) y pedir una demora mínima entre peticiones (`Crawl-delay:`). Es una convención de
cortesía y no un mecanismo de control: nada impide técnicamente pedir una ruta vetada. **Tampoco es una licencia**: que
una ruta esté permitida no da derecho a reproducir lo que contiene; eso lo deciden los términos de uso del sitio y el
derecho de autor (sección 11).

## 5.2 Cómo lo aplica la librería de descarga

Toda petición de red de este trabajo, salvo los mapas del núcleo de 2024 y 2025 (ver abajo), pasa por una sola librería,
`prensa_web.py`. Sobre `robots.txt` hace lo siguiente:

- Antes de la primera petición a un sitio en el día, baja su `robots.txt` y guarda una copia en disco con la fecha y el
  código de respuesta en la primera línea. Ese día no lo vuelve a pedir.
- Evalúa **cada dirección** antes de pedirla, con el lector estándar de Python (`urllib.robotparser`) y como agente de usuario «*»:
  me aplico las reglas que el sitio pone para cualquier programa.
- Si `robots.txt` responde 401 o 403, trata el sitio entero como vetado; si responde 404 u otro código, lo trata como
  permitido (la convención usual).
- Si la dirección no está permitida, no la pide: escribe en la bitácora una fila con código −1 y motivo «vetado o
  robots.txt».

Los mapas de 2024 y 2025 del núcleo los bajé con guiones anteriores a la librería que aplican las mismas reglas de fondo
(mismo agente de usuario, 3,5 segundos entre peticiones a un mismo sitio, `robots.txt` bajado y verificado para las rutas
de los mapas); sus copias de `robots.txt` y sus registros están en sus carpetas (anexo A).

Hay dos limitaciones que declaro:

1. La copia de `robots.txt` que queda en la carpeta común es la **del último día** en que la librería pidió el sitio: cada
   día nuevo la sobrescribe. No guardé las versiones intermedias, así que no puedo mostrar el `robots.txt` exacto vigente
   el día de cada petición vieja; puedo mostrar el de la última consulta (fechas en la tabla).
2. El lector estándar de Python compara rutas por prefijo y no interpreta los comodines `*` y `$` que muchos sitios usan.
   Para comprobar que eso no dejó pasar nada, volví a evaluar las 23 116 peticiones de red de las bitácoras (sin contar las
   87 de los propios `robots.txt`) contra la copia guardada de su sitio, con una lectura que sí interpreta comodines y
   aplica la regla más específica: **todas están permitidas**.

## 5.3 Tabla por sitio

Para cada sitio: enlace al `robots.txt` en vivo, enlace a la copia guardada, fecha y respuesta de esa copia, cuántas
reglas de veto pone para el agente de usuario «*», si declara mapas del sitio, si pide demora y si las rutas que uso (mapas o
listados y notas) están permitidas según la copia.

| Sitio | robots.txt en vivo | Copia local | Fecha de la copia | Respuesta | Rutas vetadas para «*» | Mapas declarados | Demora pedida | Rutas usadas permitidas |
|---|---|---|---|---|---|---|---|---|
| El Espectador | [robots.txt](https://www.elespectador.com/robots.txt) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/robots/www.elespectador.com.txt) | 2026-12-10 | 200 | 73 | 7 | no | sí |
| Caracol Radio | [robots.txt](https://caracol.com.co/robots.txt) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/robots/caracol.com.co.txt) | 2026-12-10 | 200 | 27 | 6 | no | sí |
| Infobae | [robots.txt](https://www.infobae.com/robots.txt) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/robots/www.infobae.com.txt) | 2026-12-10 | 200 | 2 | 17 | no | sí |
| El Heraldo | [robots.txt](https://www.elheraldo.co/robots.txt) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/robots/www.elheraldo.co.txt) | 2026-12-10 | 200 | 15 | 3 | no | sí |
| Vanguardia | [robots.txt](https://www.vanguardia.com/robots.txt) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/robots/www.vanguardia.com.txt) | 2026-12-10 | 200 | 29 | 3 | no | sí |
| Blu Radio | [robots.txt](https://www.bluradio.com/robots.txt) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/robots/www.bluradio.com.txt) | 2026-12-10 | 200 | 3 | 8 | no | sí |
| Cambio | [robots.txt](https://cambiocolombia.com/robots.txt) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/robots/cambiocolombia.com.txt) | 2026-12-10 | 405 | ninguna | no | no | sí |
| La Silla Vacía | [robots.txt](https://www.lasillavacia.com/robots.txt) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/robots/www.lasillavacia.com.txt) | 2026-12-10 | 200 | 2 | 1 | no | sí |
| Las2orillas | [robots.txt](https://www.las2orillas.co/robots.txt) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/robots/www.las2orillas.co.txt) | 2026-12-10 | 200 | 1 | 3 | no | sí |
| Colombia Informa | [robots.txt](https://www.colombiainforma.info/robots.txt) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/robots/www.colombiainforma.info.txt) | 2026-12-10 | 200 | 1 | 1 | no | sí |
| Verdad Abierta | [robots.txt](https://verdadabierta.com/robots.txt) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/robots/verdadabierta.com.txt) | 2026-12-10 | 404 | ninguna | no | no | sí |
| Pulzo | [robots.txt](https://www.pulzo.com/robots.txt) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/robots/www.pulzo.com.txt) | 2026-12-10 | 200 | 10 | 36 | no | sí |
| Chocó 7 Días | [robots.txt](https://choco7dias.com/robots.txt) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/robots/choco7dias.com.txt) | 2026-11-27 | 200 | ninguna | no | 20 s | sí |
| Proclama del Cauca | [robots.txt](https://proclamadelpacifico.com/robots.txt) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/robots/proclamadelpacifico.com.txt) | 2026-11-27 | 200 | ninguna | 1 | no | sí |
| Radio Nacional | [robots.txt](https://www.radionacional.co/robots.txt) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/robots/www.radionacional.co.txt) | 2026-11-27 | 200 | 34 | no | no | sí |
| Minuto30 | [robots.txt](https://www.minuto30.com/robots.txt) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/robots/www.minuto30.com.txt) | 2026-12-10 | 200 | 5 | 2 | no | sí |
| La Opinión (índice) | [robots.txt](https://www.laopinion.co/robots.txt) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/robots/www.laopinion.co.txt) | 2026-11-27 | 200 | 34 | no | no | sí |
| La Opinión (notas) | [robots.txt](https://laopinion.com.co/robots.txt) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/robots/laopinion.com.co.txt) | 2026-11-27 | 200 | 34 | no | no | sí |
| Periódico del Meta | [robots.txt](https://periodicodelmeta.com/robots.txt) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/robots/periodicodelmeta.com.txt) | 2026-11-27 | 200 | 1 | 1 | no | sí |
| La Nación | [robots.txt](https://www.lanacion.com.co/robots.txt) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/robots/www.lanacion.com.co.txt) | 2026-12-10 | 200 | 4 | 1 | no | sí |
| La Última | [robots.txt](https://periodicolaultima.com/robots.txt) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/robots/periodicolaultima.com.txt) | 2026-11-27 | 200 | 15 | no | 10 s | sí |
| La Última (www) | [robots.txt](https://www.periodicolaultima.com/robots.txt) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/robots/www.periodicolaultima.com.txt) | 2026-11-27 | 200 | 15 | no | 10 s | sí |
| Indepaz | [robots.txt](https://indepaz.org.co/robots.txt) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/robots/indepaz.org.co.txt) | 2026-12-11 | 200 | 2 | 1 | no | sí |
| Indepaz (www) | [robots.txt](https://www.indepaz.org.co/robots.txt) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/robots/www.indepaz.org.co.txt) | 2026-12-10 | 200 | 2 | 1 | no | sí |
| Archivo de Internet (Wayback) | [robots.txt](https://web.archive.org/robots.txt) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/robots/web.archive.org.txt) | 2026-12-10 | 404 | ninguna | no | no | sí |
| Archivo de Internet | [robots.txt](https://archive.org/robots.txt) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/robots/archive.org.txt) | 2026-12-10 | 200 | 2 | 1 | no | sí |
| Archivo de Internet (www) | [robots.txt](https://www.archive.org/robots.txt) | [copia](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/robots/www.archive.org.txt) | 2026-12-10 | 200 | 2 | 1 | no | sí |

Qué vetan que importe aquí: los grandes (El Espectador, Caracol, El Heraldo, Vanguardia) vetan su buscador interno, sus
interfaces internas de programación y, en algunos casos, una lista de notas concretas (El Espectador y Vanguardia vetan
direcciones de notas antiguas, ninguna de mis candidatas); La Silla Vacía veta la interfaz de WordPress; La Última veta
sus canales de sindicación por sección, su buscador y sus etiquetas. Ninguna ruta que necesitaba quedó vetada: los mapas,
los listados y las notas están permitidos en todos. Cambio responde a `robots.txt` con 405 y Verdad Abierta y el dominio
del archivo de Internet con 404, así que en ellos no hay reglas publicadas. Dos sitios piden demora: Chocó 7 Días, 20
segundos, y La Última, 10 segundos; en esos dos subí la pausa a lo que piden. Que un sitio no declare mapas en
`robots.txt` no quiere decir que no los tenga: los índices que uso son públicos y están enlazados desde el propio sitio.

Siete direcciones quedaron vetadas y no se pidieron (código −1 en la bitácora): seis imágenes de logotipos (tres en El
Heraldo, cuya regla veta `/pf/resources/`, y tres en un servidor de imágenes) y el mapa del sitio de un medio regional
sondeado como candidato. Ninguna era una nota ni un mapa del núcleo.

## 5.4 Reglas propias, más allá de `robots.txt`

`robots.txt` es el piso. La librería aplica además estas reglas, sin excepción salvo autorización explícita y anotada en
la tarea:

- **Pausa mínima por sitio.** 3,5 segundos entre dos peticiones al mismo sitio, coordinada entre procesos: un candado en
  disco reparte turnos por orden de llegada, de modo que dos procesos nunca piden al mismo sitio a la vez. Para el archivo
  de Internet la pausa es de 4 segundos. En los sitios que piden demora, la pausa es la que piden.
- **Reintentos con espera creciente.** Ante 429 (demasiadas peticiones), 503 o falta de respuesta, espera 30, 90 y 270
  segundos antes de reintentar; cada intento cuenta. Tiempo máximo de espera por respuesta: 40 segundos.
- **Tope por tarea.** Cada tarea de descarga declara un número máximo de peticiones de red; al llegar a él se detiene. En
  la descarga de los medios nacionales de 2022, 2023 y 2026 amplié el tope global dos veces durante el trabajo (de 11 000
  a 14 000 y luego a 16 500 peticiones); se hicieron 13 302.
- **Rutas vetadas aunque el sitio las permita.** Buscadores generales y Google News, redes sociales (X, Twitter, Facebook,
  Instagram, TikTok, Threads), la interfaz de WordPress (`/wp-json/`), buscadores internos de los medios (parámetros `s`,
  `q`, `query`, `buscar` y rutas `/buscar`, `/busqueda`, `/search`) y rutas de inicio de sesión, administración, cuenta o
  suscripción.
- **Nada de iniciar sesión ni de saltar muros de pago.** No uso cuentas ni galletas de sesión. Si una nota se declara de
  pago, no uso su cuerpo aunque el HTML llegue completo (sección 7.4).
- **Agente de usuario.** Las peticiones se identifican con una cadena genérica de navegador de escritorio («Mozilla/5.0
  (Windows NT 10.0; Win64; x64) ... Chrome/130.0 Safari/537.36») y el encabezado de idioma `es-CO`. No lleva nombre,
  institución ni correo de nadie: así ningún dato personal viaja en las peticiones. La razón para no usar un agente de usuario
  propio fue esa, no ocultar el programa; pero un agente de usuario genérico tiene un costo de transparencia, porque el sitio no puede
  saber quién pide ni a quién escribir. **Para una publicación conviene discutir con los coautores si las descargas que
  falten se hacen con un agente de usuario identificado y una dirección de contacto del proyecto**, y declarar en el artículo cómo se
  hicieron las de ahora.
- **El texto de terceros no se redistribuye.** El HTML de cada nota vive solo en la caché local; la base guarda
  identificadores, códigos y atributos, sin direcciones, titulares ni texto.

## 5.5 Cuántas peticiones y con qué respuestas

Las bitácoras de la librería tienen una fila por petición. Las conté todas: hay **271 bitácoras** con **23 203 peticiones
de red** (las que se sirvieron de la caché no cuentan), de las cuales **22 687 respondieron 200**. Las peticiones van a 57
nombres de servidor, que son 50 dominios si se quita el prefijo «www.» (uno de ellos es un nombre de Caracol mal formado
por un error de construcción de direcciones, con 8 peticiones sin respuesta). A esto se suman los registros de los guiones
con que bajé los mapas de 2024 y 2025 (anexo A), que no están en estas 271 bitácoras.

| Sitio | Peticiones | 200 | 404 | 5xx | Sin respuesta | Otra |
|---|---|---|---|---|---|---|
| Caracol Radio | 3 621 | 3 456 | 0 | 144 | 21 | 0 |
| Infobae | 3 275 | 3 213 | 9 | 53 | 0 | 0 |
| El Espectador | 3 227 | 3 222 | 1 | 0 | 4 | 0 |
| Blu Radio | 2 743 | 2 741 | 1 | 0 | 1 | 0 |
| Vanguardia | 2 598 | 2 596 | 2 | 0 | 0 | 0 |
| El Heraldo | 1 163 | 1 153 | 2 | 8 | 0 | 0 |
| Minuto30 | 1 049 | 1 043 | 0 | 1 | 5 | 0 |
| Archivo de Internet (web.archive.org) | 743 | 548 | 2 | 166 | 14 | 13 |
| La Opinión | 635 | 635 | 0 | 0 | 0 | 0 |
| La Silla Vacía | 564 | 563 | 1 | 0 | 0 | 0 |
| Radio Nacional | 535 | 535 | 0 | 0 | 0 | 0 |
| La Nación | 501 | 501 | 0 | 0 | 0 | 0 |
| Las2orillas | 467 | 458 | 6 | 0 | 3 | 0 |
| Cambio | 455 | 454 | 0 | 0 | 0 | 1 |
| Pulzo | 415 | 415 | 0 | 0 | 0 | 0 |
| La Última | 292 | 290 | 0 | 0 | 2 | 0 |
| Colombia Informa | 223 | 188 | 31 | 0 | 4 | 0 |
| Proclama del Cauca | 170 | 170 | 0 | 0 | 0 | 0 |
| Chocó 7 Días | 108 | 108 | 0 | 0 | 0 | 0 |
| GDELT (catálogo externo) | 97 | 96 | 1 | 0 | 0 | 0 |
| Periódico del Meta | 81 | 81 | 0 | 0 | 0 | 0 |
| Verdad Abierta | 56 | 53 | 3 | 0 | 0 | 0 |
| Indepaz | 56 | 53 | 3 | 0 | 0 | 0 |
| Otros 34 nombres de servidor (sondeos de medios, imágenes, variantes con «www.» y el dominio principal del archivo de Internet) | 129 | 115 | | | | |
| **Total** | **23 203** | **22 687** | | | | |

La tabla completa por nombre de servidor está en `conteos\peticiones_por_sitio.csv`. Los 404 de Colombia Informa son la
página siguiente a la última de cada mes en su canal; los 5xx de Caracol, Infobae y El Heraldo son sobre todo mapas
diarios caídos; los del archivo de Internet son errores de su servicio.

## 5.6 Qué se revisa antes de publicar

- **Términos de uso de cada medio.** Su revisión es previa a publicar: `robots.txt` no los reemplaza. Hay que leerlos y
  decidir qué se puede citar (por ejemplo, titulares) y qué no.
- **Permiso de Indepaz** para usar y, si lo autoriza, publicar los atributos derivados de su lista.
- **Agente de usuario identificado** para las descargas que falten (5.4).
- **Archivo de Internet.** Su servicio de índice no publica `robots.txt` (404) y el del dominio principal solo veta dos
  rutas; conviene citar sus condiciones de uso en el artículo.

# 6. De los mapas a las notas candidatas

## 6.1 La idea

No leo todas las notas de un medio: propongo, para cada celda víctima por medio, las notas del catálogo que podrían ser
de esa víctima, y luego leo esas candidatas. El instrumento que las propone trabaja solo con lo que da el catálogo: la
dirección (su último segmento, el *slug*, que en la prensa digital suele repetir el titular) y el titular cuando el mapa
lo trae. No usa las carpetas de la dirección, para que una sección llamada, por ejemplo, «judicial» no cuente como
palabra de violencia.

## 6.2 Ventana temporal

Una nota es candidata de una víctima si su fecha cae entre **tres días antes y veintiún días después del hecho**
(`[t − 3, t + 21]`). Los tres días antes absorben errores de fecha de la lista y del mapa. La fecha de la nota se toma en
este orden: la fecha de publicación de la página ya leída, en hora de Bogotá; la de publicación del mapa con su zona
pasada a Bogotá; la fecha de la ruta (`/AAAA/MM/DD/`); el día pedido del mapa diario; la fecha del mapa. Donde medí que la
fecha sin la página no es fiable (menos del 95 % de coincidencia exacta con al menos 20 notas leídas), las notas justo
fuera de la ventana entran como candidatas «fecha por confirmar»: un día a cada lado si la fuente falla por un día, y
hasta 30 días después de `t + 21` si la fuente es la última modificación. Al leer la página, la fecha real decide.

## 6.3 Las reglas

Primera pasada, tres reglas sobre el slug y el titular, que exigen además una palabra de muerte o violencia de un léxico
fijo (asesinan, matan, homicidio, masacre, hallan muerto, sepelio, entre otras):

- **N (nombre):** aparece el nombre de la víctima como secuencia contigua, o un apellido que no sea palabra común ni
  lugar junto con un segundo ancla (rol o municipio).
- **P (lugar):** aparece el municipio de la víctima, con control de departamento.
- **R (rol):** aparece un rol núcleo (líder social, firmante, comunal, indígena, campesino, defensor, presidente de junta).

Una coincidencia es **cierta** o **ambigua**. Es ambigua cuando el rol es solo genérico (presidente, docente, concejal),
cuando la nota nombra otro departamento y no el de la víctima, cuando el municipio tiene homónimos y la nota no dice el
departamento, cuando nombra a otra víctima de la lista, o cuando dice «dos líderes» y hay más víctimas posibles que las
que el número cubre. Las ambiguas no se descartan: se leen.

Candidatas **extra**: un apellido raro (en menos del 0,05 % de las direcciones del año) con rol y violencia; violencia y
municipio sin rol (si una celda acumula más de cinco, el municipio es una ciudad grande y no se llevan a lectura); y las de
fecha por confirmar.

**Búsqueda ampliada**: notas del medio en la ventana con una palabra de muerte o violencia de un léxico más amplio y un
ancla de la víctima, sin control de rol, en cinco prioridades: 1 un apellido; 2 el municipio; 3 un rol núcleo sin ningún
lugar nombrado; 4 otro oficio sin lugar; 5 solo el departamento. En el núcleo se leen todas las de prioridad 1 a 3; las de
prioridad 4 y 5 se leen solo en una muestra aleatoria estratificada de direcciones (300 por año, semilla fija), que sirve
para estimar cuánto se pierde por el corte.

## 6.4 Conteos en el núcleo

| Tipo de candidata | Pares | De ellos leídos |
|---|---|---|
| Primera pasada, regla N | 972 | |
| Primera pasada, regla P | 632 | |
| Primera pasada, regla R | 2 423 | |
| Primera pasada (subtotal) | 4 027 | 3 269 |
| Extra | 1 111 | 703 |
| Búsqueda ampliada, prioridades 1 a 3 | 13 447 | 12 885 |
| Archivo de Internet (El Heraldo 2024) | 2 892 | 682 |
| **Total** | **21 477** | **17 539** |

De los pares de primera pasada, las coincidencias ciertas son 1 004 por N, 352 por P y 298 por R (contando también las
del archivo de Internet). Los 21 477 pares corresponden a 6 539 notas distintas: una nota puede ser candidata de varias
víctimas. De los 3 938 pares sin leer, 2 210 son direcciones del archivo de Internet que no se bajaron; para los demás,
la base no guarda el motivo par por par, pero el ciclo de lectura deja de leer una celda cuando la confirma con un 1.

# 7. Descarga y limpieza de los cuerpos

## 7.1 Descarga, caché e identificador de nota

Cada candidata se baja con la librería. La respuesta se guarda comprimida en una **caché** local: un archivo por
dirección, nombrado con el SHA-1 de la dirección. Si la misma dirección se pide otra vez, se sirve de la caché y no hay
petición de red. El **identificador estable de nota** (`id_nota`) es el SHA-1 de la dirección canónica: esquema https,
servidor sin «www.», ruta decodificada, sin parámetros, fragmento, sufijo AMP ni barra final. No depende del contenido
descargado.

## 7.2 Extracción del texto y papel de los párrafos

Extraigo el texto principal con `trafilatura` (sin comentarios ni tablas, con preferencia por precisión). Cada párrafo
recibe un papel: cuerpo, pie de foto, relacionado («lea también» y titulares de otras notas), aviso de redes, inserción de
redes sociales, ficha del autor, aviso legal, aviso de muro de pago, aviso de contenido generado y plantilla del sitio.
Una **plantilla** es un párrafo con la misma huella en cinco o más notas del medio y en al menos el 1 % de ellas; las
calculé una vez y las congelé (35 plantillas en 8 medios). Los lectores ven solo titular, entradilla, cuerpo y pies.

## 7.3 Fecha de publicación y el problema de la hora

La fecha de publicación sale, en orden, del JSON-LD de la página (`datePublished`), de la meta
`article:published_time`, y de `htmldate` en modo de fecha original. En el núcleo, de los 17 506 pares con fecha de
página, 17 231 la toman del JSON-LD, 274 de `htmldate` y 1 de la meta. Las fechas con hora se pasan a la hora de Bogotá (UTC − 5) antes de
cortar al día: una nota publicada a las 9 de la noche en Bogotá es del día siguiente en UTC, y sin esa corrección cae un
día después. Esto pesa en Caracol, cuyo mapa da la hora en UTC (13,0 % de sus filas de 2026 quedan un día corridas).

## 7.4 Notas de pago y notas con solo titular

Una nota que se declara de pago (`isAccessibleForFree` falso en el JSON-LD, o una meta de nivel de contenido «locked» o
«metered») no se usa por su cuerpo, aunque el HTML llegue completo: conservo solo lo que el sitio muestra sin pagar
(titular, descripción, fechas y sección). En el núcleo, 2 148 pares leídos quedaron con solo el titular, 14 736 con el
cuerpo y 662 con el cuerpo de la copia del archivo de Internet.

# 8. Lectura y adjudicación

## 8.1 Unidad y libro de códigos

La unidad de lectura es el **par nota y víctima**. El libro de códigos define cuatro códigos de cobertura:

| Código | Significado | Cuenta como nota de la víctima |
|---|---|---|
| 1 | Sustantiva: la nota identifica a esta víctima por su nombre y trata de su muerte o de sus consecuencias inmediatas (el ataque, el hallazgo, la reacción, el sepelio, la captura o el proceso a los responsables); incluye notas de un hecho con varias víctimas que la nombran | sí |
| M | Mención: la nombra, pero no trata de su muerte (recuento, contexto, otro tema) | no |
| 0 | No trata de ella: otra persona, otro hecho u otro lugar | no |
| X | Identidad dudosa: podría ser ella, pero los datos no alcanzan o no calzan; incluye la cobertura colectiva sin nombre | no; la celda queda sin decidir mientras no se resuelva |

Las reglas de decisión van en orden: primero la identidad (variantes de grafía aceptadas; coincidir solo en el nombre de
pila no es identidad); **ningún 1 sin el nombre de la víctima en la nota**; si la nota trata de un hecho colectivo en el
que la lista pone a la víctima pero no la nombra, X; un mismo municipio, departamento o rol no basta. La ventana no la
juzga el lector: la calcula el código con la fecha de publicación. El libro define además diez campos de encuadre por par
(rol con que se nombra, responsable atribuido y quién lo atribuye, voces citadas, estigma, agencia del verbo, organización
social, hecho colectivo, réplica de agencia, formato) que no uso en este documento y que no están validados.

## 8.2 Los tres lectores

**Lector A, reglas de texto.** Busca las posiciones del nombre de la víctima en titular y párrafos con coincidencia por
token (clave fonética o razón de Levenshtein de 85 o más, en tokens de cinco o más letras), un término de muerte de un
léxico ampliado y otras víctimas de la lista nombradas. Da 1 si en un mismo bloque hay dos o más posiciones del nombre con
un token que no es nombre de pila común y un término de muerte; M sin término de muerte; X si hay un solo token fuerte y
el municipio; 0 en lo demás. Lee todos los pares leídos (17 539). En la búsqueda ampliada, una candidata sin el nombre en
el cuerpo queda con el código de A (0, o X si identifica sin nombre) y no pasa al lector B.

**Lector B, modelo de lenguaje local.** `qwen3:8b` servido con Ollama 0.40.18 en el computador (huella del modelo
`500a1f067a9f`), sin modo de razonamiento, temperatura 0, `top_k` 1, semilla 20261127, contexto de 16 384 tokens, hasta
900 tokens de salida, y salida obligada a un esquema JSON fijo. La instrucción es la versión `b_v3` (huella
`297fab8f1f`), que copia las secciones de decisión del libro de códigos. Es ciego: recibe solo el texto limpio con los
párrafos numerados y la ficha de la víctima (con las otras víctimas de la lista del mismo departamento a 30 días o menos),
nunca el código de A, la regla ni la celda; las notas se le presentan barajadas con semilla fija. Si devuelve 1 sin el
nombre (cobertura colectiva), el código pasa a X de forma automática y el 1 crudo se conserva aparte. Lee 4 286 pares del
núcleo: los de primera pasada y extra, y los ampliados con el nombre en el cuerpo. Cada fila guarda la versión de la
instrucción, su huella, el modelo y la huella del mensaje. Advertencia de reproducibilidad: con varias colas concurrentes
la decodificación puede variar en casos raros respecto de una corrida en serie.

**Adjudicador, segundo modelo de lenguaje.** Los pares en que A y B difieren van a un adjudicador que es otro modelo de
lenguaje (su identificador está en `METODO.md`). Ve el texto limpio numerado, la ficha, las otras víctimas
cercanas y **los dos códigos rotulados P y Q en orden aleatorio** con semilla fija; la clave que dice cuál es de A y cuál
de B está en otra carpeta y el adjudicador no la ve. Puede elegir P, Q u otro código, y debe citar el párrafo que decide y
dar un motivo de 20 palabras o menos, sin nombres. El código final del par es el común si A y B coinciden y el del
adjudicador si no. En una tanda posterior de lectura, 51 pares de todo el conjunto se adjudicaron con otro modelo de la
misma familia (identificador en `METODO.md`), y así quedó registrado; de esos, 8 pares son del núcleo. Esa
diferencia de instrumento solo cambió a 1 el código de cuatro celdas regionales y ninguna del núcleo: los unos del núcleo
de esa tanda salieron de acuerdos entre A y B.

## 8.3 Acuerdos medidos

En los 4 286 pares del núcleo con los dos lectores, A y B coinciden en 82,1 % de los pares (769 desacuerdos). El kappa de
Cohen es **0,85 para la decisión binaria** (1 frente a todo lo demás) y **0,67 con los cuatro códigos**: la mayor parte
del desacuerdo está en distinguir 0, M y X, no en decidir si hay nota. El adjudicador eligió el código de A en 235 pares,
el de B en 116 y otro en 45. Códigos finales en el núcleo: 1 373 pares en 1, 31 en M, 15 646 en 0, 114 en X y 4 313 sin
código (no leídos o pendientes).

Antes de usar B lo calibré en una partición de desarrollo y lo evalué en una partición reservada de 476 pares (sin
ninguna nota en las dos), contra referencias que también son automáticas: frente al código final de la versión anterior
de la base, kappa binario 0,93, sensibilidad 0,95 y especificidad 0,98; frente a las etiquetas de un revisor automático
(65 pares), kappa binario 0,87. El código final tras adjudicar llega a kappa binario de 0,96 y 0,94 frente a esas
referencias.

## 8.4 Alcance de la validación

- La lectura es automática en todos los pares. A mano revisé cinco, como ilustración (cuatro hechos; los cinco eran 1).
- Todos los acuerdos de 8.3 son entre instrumentos automáticos. No son sensibilidad ni especificidad respecto de una
  lectura humana.
- La lectura humana a ciegas de 60 pares (8 hechos, dos lectores) está **diseñada** y es el primer paso del plan (sección
  11). Con ella se estima la tasa de error de la lectura automática, que hoy no tiene estimación.
- Los campos de encuadre no están validados para análisis.

# 9. La base

## 9.1 Tablas y llaves

| Tabla | Una fila por | Llave | Filas (toda la base) | Núcleo |
|---|---|---|---|---|
| `victimas_v10.csv` | víctima | `id_victima` | 1 010 (2022 a 2026) | 418 |
| `hechos_v10.csv` | hecho | `id_hecho` | 969 | 398 |
| `medios_v10.csv` | medio | `medio` | 20 | 11 en el marco |
| `celdas_v10.csv` | víctima por medio | `id_victima`, `medio` | 20 200 | 4 598 |
| `pares_v10.csv` | nota por víctima | `id_nota`, `id_victima` | 50 553 | 21 477 |

`id_victima` une víctimas, celdas y pares; `id_hecho` une víctimas y hechos; `id_nota` es el SHA-1 de la dirección
canónica (7.1). Ninguna tabla trae nombres, direcciones, titulares ni texto. El manifiesto de la base guarda bytes, filas y
SHA-256 de cada archivo.

## 9.2 Los tres estados de la celda

La verdad de cada celda la decide una sola función, igual para todos los años, a partir de los códigos de todas sus
candidatas:

| Estado | Cuándo | Valor | Núcleo |
|---|---|---|---|
| Con nota | alguna candidata leída es 1 | 1 | 1 075 |
| Cero leído | todas las candidatas leídas y todas 0, M o fuera de ventana | 0 | 2 193 |
| Cero sin candidatas | la ventana está observada y el instrumento no propuso ninguna nota | 0 | 975 |
| Cero por corte | las candidatas de primera pasada y extra están resueltas sin un 1, pero quedan candidatas ampliadas sin leer; es cero solo bajo el corte de lectura declarado | 0 | 100 |
| Sin archivo | la ventana no está cubierta por el archivo del medio | sin valor | 209 |
| Sin decidir | quedan candidatas sin resolver aun con el corte: una X, un desacuerdo sin adjudicar, una candidata sin leer o sin el lector B | sin valor | 46 |

Los tres estados de fondo son, entonces: **con nota** (1 075), **en cero** (3 268) y **sin observar** (255). El cero sin
candidatas es el más débil: depende de que el slug y el titular den alguna pista.

## 9.3 Núcleo y versión ampliada

El **núcleo** son las 418 víctimas de 2024 y 2025 en los once medios del marco (4 598 celdas). La base trae además 2022,
2023 y 2026 (592 víctimas más, con 2026 cortado al 2 de octubre en la lista), Pulzo como medio fuera del marco y ocho
medios regionales. La versión que describo añade sobre la anterior la lectura de todas las candidatas pendientes del
núcleo hasta el corte, los pares colaterales de notas ya bajadas, un mapa diario recuperado, la regla de festivos (4.4) y
El Heraldo de 2024 por el archivo de Internet. Las columnas `lectura_dirigida`, `lectura_otras` y `tipo_hueco` de las
celdas marcan de qué tanda de lectura viene cada cambio.

**Cifra central.** 64 de las 418 víctimas (15,3 %) no tienen ninguna nota localizada en los once medios. No es una
estimación de cuántas no tuvieron cobertura: depende de las celdas sin observar y de las ceros por corte, y la lectura es
automática.

# 10. Trazabilidad

- **Bitácoras.** Cada tarea de descarga escribe un CSV con una fila por petición: hora, tarea, servidor, dirección,
  código de respuesta, bytes, si vino de la caché y motivo (robots, reintento, vetada). Son 271 en la carpeta común,
  más los registros de los guiones de mapas de 2024 y 2025.
- **Manifiestos con huella.** La lista de Indepaz tiene un manifiesto con dirección, fecha de consulta, bytes y SHA-256 de
  cada archivo. La base tiene un manifiesto JSON con bytes, filas y SHA-256 de cada tabla y la huella del manifiesto de la
  base de la que parte.
- **Caché.** Todo HTML bajado queda en la caché, con la fecha de descarga. Con la caché presente, los guiones de la lista
  de Indepaz no hacen ninguna petición y producen los mismos archivos (mismas huellas en dos corridas).
- **Copias de `robots.txt`.** Una por sitio, con la fecha de la última consulta (5.2).
- **Lectura.** La salida cruda de B por par se guarda con la huella de la instrucción, del modelo y del mensaje. Las
  respuestas del adjudicador y la clave de los rótulos se guardan aparte.

**Qué se puede repetir hoy sin red:** la extracción de la lista desde las copias guardadas; el instrumento de candidatas
desde los mapas guardados; la extracción de texto y fechas desde la caché; el lector A; la función de verdad por celda; y
la construcción de la base desde los códigos guardados. **Qué no:** volver a bajar los mapas y las notas (los sitios
cambian y la copia en vivo puede ser distinta); el lector B da el mismo resultado solo con el mismo modelo y versión de
Ollama, y en serie; la adjudicación no es determinista y no se puede repetir byte a byte, aunque sus respuestas quedaron
guardadas. Las versiones de las librerías instaladas hoy son Python 3.14.10, `requests` 2.34.2, `trafilatura` 2.4.0,
`htmldate` 1.11.0, `beautifulsoup4` 4.15.0, `lxml` 6.1.3 y `extruct` 0.18.0; no quedó registrado qué versión exacta de
cada librería estaba instalada el día de cada descarga.

# 11. Límites y plan antes de publicar

1. **Lectura humana.** Hacer la lectura a ciegas de 60 pares y estimar con ella la sensibilidad y especificidad de la
   lectura automática; sin eso, la cifra de 64 es «sin nota localizada bajo un protocolo automático».
2. **El cero sin candidatas** depende de que el slug o el titular den una pista. Las notas sin nombre, rol ni lugar en
   el titular son el punto ciego del instrumento.
3. **El Heraldo de 2024** solo se observa por un archivo con cobertura del 62 % al 67 %; sus celdas sin hallazgo no son
   ceros.
4. **Selección de medios** por conveniencia: los grandes medios sin archivo recorrible quedan fuera.
5. **Fechas de mapa** de última modificación en siete medios; corregidas con la página leída, pero no en las notas que
   no se leyeron.
6. **Permisos.** Revisar los términos de uso de los medios, obtener el permiso de Indepaz y decidir el agente de usuario
   (5.4 y 5.6).
7. **Versiones y huellas.** Congelar en un archivo de requisitos las versiones de las librerías y guardar el `robots.txt`
   de cada día, no solo el último.

# Anexo A. Etapa por etapa: guiones, entradas y salidas

MN = `D:\Maestria2024\Clases\Redes\Proyecto\MuertesNoticia`; P = `D:\Maestria2024\Clases\Redes\Proyecto\propuestas`.

| Etapa | Guion | Entradas | Salidas |
|---|---|---|---|
| Lista de Indepaz | `MN\02_datos\scripts\indepaz\correr_todo.py` (00 descubrir, 01 bajar, 02 y 03 parsear HTML y PDF, 04 unificar y derivar, 05 reproducir la versión anterior, 06 exportar, 07 validar fechas de 2016; reglas en `reglas_v9.py`) | Sitio de Indepaz; GeoNames | `MN\02_datos\crudos\indepaz\` (copias y `MANIFIESTO.csv`), `MN\02_datos\intermedios\victimas_2016_2026.csv` |
| Mapas 2024 | `P\pruebas_v9\A\ext2024\scripts\a01_bajar_mapas_2024.py` | Índices de cada medio | `P\pruebas_v9\A\ext2024\datos\sitemaps\`; registro `P\pruebas_v9\A\ext2024\resultados\bitacora_mapas_2024.csv`; robots en `P\pruebas_v9\A\ext2024\datos\robots\` |
| Mapas 2025 | `P\pruebas_v6\noticia\ronda2\scripts\00_robots.py` y `02_bajar_medios.py` | Índices de cada medio | `P\pruebas_v6\noticia\ronda2\datos\sitemaps\` (registros de consola `.out` y `_log.json`); robots en `P\pruebas_v6\noticia\ronda2\datos\robots\` |
| Mapas 2022, 2023, 2026 e Infobae 2025 | `MN\02_datos\scripts\medios_nacionales\n01_mapas.py`, `n01c_infobae_2025.py`, `n01b_cobertura.py` | Índices | `MN\02_datos\crudos\mapas\<año>\`; bitácoras `MN\02_datos\bitacoras\nac_*.csv` |
| Mapas regionales | `MN\02_datos\scripts\medios_regionales\r01_mapas.py` (configuración en `comun_reg.py`) | Índices | `MN\02_datos\crudos\mapas_regionales\<medio>\`; bitácoras `reg_*.csv` |
| Librería de descarga | `MN\herramientas\prensa_web.py` | | `MN\02_datos\cache_web\`, `MN\02_datos\bitacoras\`, `MN\02_datos\robots\` |
| Candidatas | `MN\02_datos\scripts\instrumento_v10\correr.py` (`instrumento.py`, `datos.py`, `verdad.py`, `municipios_v10.csv`, `nombres_pila_v10.txt`) | Víctimas y mapas | `MN\02_datos\intermedios\instrumento_v10\` |
| Cuerpos | `MN\02_datos\scripts\codificacion_v10\c01_corpus_bajar.py`, `c02_corpus_extraer.py` (papeles en `limpieza.py`, identificador en `cv_comun.py`); `MN\02_datos\scripts\medios_nacionales\n04_cuerpos.py` | Candidatas | `MN\02_datos\intermedios\corpus_v10\` |
| Lector A | `c03_codificador_A.py` | Texto limpio | `MN\02_datos\intermedios\codificacion_v10\` |
| Lector B | `c04_codificador_B.py`, `b_modelo.py`; instrucción `prompts\b_v3_sistema.md` y esquema `prompts\b_v3_esquema.json` | Texto limpio y ficha | `codificacion_v10\b_crudo_LOCAL\` |
| Adjudicación | `c06_adjudicar.py`, `prompts\adjudicador_v1.md` | Desacuerdos | `codificacion_v10\adjudicacion\` y `adjudicacion_clave\` |
| Ciclo de lectura | `c07_ciclo.py`, `c12_prioridad.py` | Candidatas | Pares leídos |
| El Heraldo por el archivo de Internet | `MN\02_datos\scripts\wayback_heraldo_v12\` (e01 a e09) | Índice CDX y capturas | `MN\02_datos\intermedios\wayback_heraldo_v12\`; bitácora `wayback_heraldo_v12.csv` |
| Base | `MN\02_datos\scripts\ampliada_v12\a9_base_ampliada.py` (con `MN\02_datos\scripts\cierre_v10\base_comun.py` y `f5_base.py`) | Todo lo anterior | `MN\02_datos\base_v12_ampliada\` (con `LEEME.md` y `MANIFIESTO.json`) |
| Conteos de este documento | `MN\documentacion_insumos_2026-12-11\guiones\g01` a `g06` | Base, bitácoras, robots, mapas | `MN\documentacion_insumos_2026-12-11\conteos\` |

Enlaces a las carpetas:
[lista de Indepaz](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/crudos/indepaz),
[guiones de Indepaz](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/scripts/indepaz),
[copias de robots.txt](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/robots),
[bitácoras](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/bitacoras),
[librería](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/herramientas/prensa_web.py),
[instrumento](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/scripts/instrumento_v10),
[lectura](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/scripts/codificacion_v10),
[libro de códigos](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/03_documentacion/libro_de_codigos_v10.md),
[base](file:///D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/base_v12_ampliada),
[registros de mapas de 2024](file:///D:/Maestria2024/Clases/Redes/Proyecto/propuestas/pruebas_v9/A/ext2024/resultados),
[robots.txt de los mapas de 2024](file:///D:/Maestria2024/Clases/Redes/Proyecto/propuestas/pruebas_v9/A/ext2024/datos/robots),
[robots.txt de los mapas de 2025](file:///D:/Maestria2024/Clases/Redes/Proyecto/propuestas/pruebas_v6/noticia/ronda2/datos/robots).

# Anexo B. Glosario breve

- **Bitácora:** archivo con una fila por petición de red (hora, dirección, respuesta, bytes).
- **Caché:** copia local de cada página bajada; evita pedirla otra vez.
- **Canal de sindicación (feed RSS):** lista pública y fechada de las últimas entradas de un sitio; en WordPress existe por
  mes.
- **Celda:** víctima por medio; su valor dice si hay al menos una nota de ese medio sobre esa víctima en la ventana.
- **Código de respuesta HTTP:** 200 es éxito; 404, no existe; 403, prohibido; 5xx, error del servidor; 429, demasiadas
  peticiones.
- **Huella (SHA-256 o SHA-1):** resumen numérico de un archivo o una cadena; cambia si cambia un byte.
- **JSON-LD:** bloque de datos estructurados dentro de la página (fecha de publicación, autor, si es de pago).
- **Mapa del sitio (sitemap):** lista XML de direcciones de un sitio, publicada para los buscadores.
- **Par:** una nota y una víctima.
- **`robots.txt`:** archivo de un sitio que dice qué rutas no deben pedir los programas automáticos; no es una licencia.
- **Slug:** último segmento de la dirección de una nota, que suele repetir su titular.
- **Ventana:** de tres días antes a veintiún días después del hecho.
