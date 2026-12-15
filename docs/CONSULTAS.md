# Consultas: qué se pidió a la red, con qué forma exacta y cuántas veces

Este documento responde: ¿de dónde sale el catálogo de cada medio, con qué plantilla de dirección, para qué periodo y con
qué huecos?, ¿cómo se decide qué nota es candidata de qué víctima?, ¿qué se consultó a los catálogos externos (GDELT,
Media Cloud, dominios locales) y con qué parámetros?, ¿con qué cortesía se pidió cada página? y ¿qué no se hizo? Las
plantillas son formas, no casos: ninguna lleva nombre, municipio ni fecha de un hecho. Las direcciones se escriben sin
esquema (`https://`) para que no se confundan con enlaces. Todo lo que sigue sale del código; donde un documento
anterior dice otra cosa, va en la sección 8.

## 1. La librería de descarga (`herramientas/prensa_web.py`)

Toda petición de páginas de prensa posterior al 27 de noviembre de 2026 pasa por esta librería; las excepciones están en
la sección 1.8.

### 1.1 Identidad

- Agente de usuario: `Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0
  Safari/537.36`. Encabezados: `Accept-Language: es-CO,es;q=0.9`, `Accept: */*`. Sin galletas propias, sin
  autenticación, sin nombre, institución ni correo de nadie. Sigue redirecciones.
- Por qué un agente de usuario genérico: para que ningún dato personal viaje en las peticiones. Costo: el sitio no puede saber quién
  pide. Ver [INSUMOS_Y_PROCEDIMIENTO.md](INSUMOS_Y_PROCEDIMIENTO.md), sección 5.4.

### 1.2 Pausa y turnos entre procesos

- 3,5 s entre dos peticiones al mismo servidor; 4,0 s para el archivo de Internet. La pausa es por servidor exacto
  (`www.x` y `x` llevan turnos distintos).
- Entre procesos: un candado en disco (carpeta `<servidor>.lock` creada de forma atómica) reparte turnos en orden de
  llegada; el turno asignado es el mayor entre «ahora», el próximo turno libre y la última petición más la pausa. Un
  candado de más de 180 s se considera huérfano.
- La librería no lee `Crawl-delay`. La capa regional sí (`insumos/02_mapas_del_sitio/medios_regionales/comun_reg.py`):
  pausa = máximo entre 3,5 s y lo que pida el sitio (Chocó 7 Días 20 s, La Última 10 s). Ningún medio nacional pide
  demora.

### 1.3 `robots.txt`

- Se baja una vez por día por servidor (la copia en disco lleva en su primera línea la fecha y el código de respuesta) y
  se reutiliza ese día. Cada día nuevo sobrescribe la copia: solo queda la del último día.
- Cada dirección se evalúa antes de pedirla con `urllib.robotparser`, `can_fetch("*", url)`: se aplican las reglas que el
  sitio pone para cualquier programa. El lector estándar no interpreta los comodines `*` y `$`; una relectura de todas
  las peticiones con un lector que sí los interpreta las dio todas permitidas.
- `robots.txt` con 401 o 403: sitio entero vetado. Con 404, error de servidor o sin respuesta: todo permitido. El destino
  de una redirección no se vuelve a evaluar.
- Dirección no permitida: no se pide; fila en la bitácora con código −1 y motivo «vetado o robots.txt». Hubo 10 en total
  (logotipos e imágenes y un mapa regional sondeado; ninguna nota ni mapa del núcleo).
- Copias: `insumos/02_mapas_del_sitio/robots/` (59 archivos; la carpeta de trabajo tiene 93).

### 1.4 Rutas vetadas por regla propia, aunque el sitio las permita

Expresiones regulares sobre la dirección sin esquema, sin distinguir mayúsculas:

| Patrón | Veta |
|---|---|
| `(^\|\.)news\.google\.` y `(^\|\.)google\.[a-z.]+/search` | Google Noticias y el buscador de Google |
| `(^\|\.)bing\.com/search`, `duckduckgo\.com` | otros buscadores |
| `(^\|\.)(x\|twitter\|facebook\|instagram\|tiktok\|threads)\.(com\|net)` | redes sociales |
| `/wp-json/` | interfaz de WordPress |
| `[?&](s\|q\|query\|buscar)=` y `/(buscar\|busqueda\|search)(/\|$\|\?)` | buscadores internos de los medios |
| `/(login\|wp-login\|wp-admin\|mi-cuenta\|suscripcion)` | inicio de sesión, administración, cuenta, suscripción |

Los servicios del archivo de Internet y de Common Crawl no pasan por estos vetos (su ruta se llama `search`). La librería
admite excepciones por tarea; ningún guion las usa.

### 1.5 Reintentos, tiempo máximo y tope

- Ante 429, 503 o falta de respuesta: hasta tres reintentos con esperas de 30, 90 y 270 s; cada intento cuenta y deja su
  fila. 500, 504 y 404 no se reintentan dentro de la librería.
- Tiempo máximo por respuesta: 40 s (180 s en las tareas del archivo de Internet).
- **Tope por tarea**: cada tarea declara un máximo de peticiones de red (`Raspador(raiz, tarea, tope)`); el conteo es
  acumulado entre corridas con el mismo nombre de tarea; al llegar al tope se detiene. Cuentan `robots.txt` y reintentos;
  no cuentan los aciertos de caché. Topes globales por encima: 2 500 para todas las tareas del archivo de Internet del 27
  de noviembre, 80 para la recuperación de mapas caídos, 210 para El Heraldo de 2024.

### 1.6 Caché y bitácora

- Caché: un archivo comprimido por dirección exacta pedida (`cache_web/<sha1[:2]>/<sha1>.json.gz`), solo para
  respuestas 200. Una dirección en caché se sirve sin red **y sin dejar fila en la bitácora**.
- Bitácora: un CSV por tarea, columnas `t, tarea, host, url, http, bytes, desde_cache, motivo`. `desde_cache` vale 1 solo
  en las direcciones vetadas. No está en el repositorio (lleva direcciones de notas); su resumen por sitio es
  `insumos/resumen_peticiones_por_sitio.csv`, que se reproduce con `herramientas/resumen_bitacoras.py`.

### 1.7 Interfaz

`Raspador(raiz, tarea, tope, pausa=3.5, permitir=(), timeout=40, respetar_vetos=True)` con los métodos `bajar(url)`,
`robots(url)`, `permitido(url)`, `wayback_cdx(...)` y `wayback_pagina(timestamp, original)`; funciones `extraer(html,
url)`, `fecha_publicacion(d)` y `mapa_urls(xml)`. No tiene interfaz de línea de órdenes: su uso está en el comentario de
cabecera.

### 1.8 Lo que no pasó por la librería

| Qué | Cómo se pidió | Cortesía |
|---|---|---|
| Mapas del núcleo de 2024 | guion previo con `curl`, un hilo por sitio, mismo agente de usuario | 3,5 s tras cada petición; `robots.txt` bajado una vez por sitio y evaluado por dirección; registro de 2 160 filas |
| Mapas del núcleo de 2025 | guion de la primera descarga de 2025 con `curl`, mismo agente de usuario | **1,2 s** entre peticiones; `robots.txt` comprobado con una sola ruta de prueba por sitio, no por dirección |
| GDELT | consultas SQL en la consola de BigQuery (sección 5.1) | no aplica: no se piden páginas a los medios |
| Media Cloud | cliente oficial `mediacloud` 5.2.0 (sección 5.2) | esperas propias; sin bitácora en disco |

Los mapas de 2025 son la única descarga de páginas de los medios hecha con una pausa menor que la regla del proyecto.

## 2. Catálogo de cada medio

### 2.1 Periodo

Para las víctimas del año `a`: del 29 de diciembre de `a − 1` al 21 de enero de `a + 1` (2024: 390 días; 2025: 389), para
que la ventana `[t − 3, t + 21]` de toda víctima quede dentro.

### 2.2 Los once medios del marco y Pulzo

Plantillas de `insumos/02_mapas_del_sitio/medios_nacionales/n01_mapas.py` (iguales en los guiones de 2024 y 2025):

| Medio | Plantilla del catálogo | Pieza | Reglas propias | Cobertura 2024 / 2025 (días cubiertos) |
|---|---|---|---|---|
| El Espectador | `www.elespectador.com/sitemap.xml?yyyy=AAAA&mm=MM&dd=DD` | día | | 390/390 · 389/389 |
| Caracol Radio | `caracol.com.co/arc/outboundfeeds/news-sitemap/AAAA-MM-DD/?outputType=xml` | día (noticias) | fecha de publicación en UTC | 389/390 · 383/389 |
| Infobae | `www.infobae.com/arc/outboundfeeds/sitemap/AAAA-MM-DD/?outputType=xml` | día | solo direcciones con `/colombia/` | 390/390 · 389/389 |
| El Heraldo | `www.elheraldo.co/arc/outboundfeeds/sitemap/AAAA-MM-DD/?outputType=xml` | día | sin archivo diario antes del 6 de septiembre de 2024 (sección 3) | 131/390 · 381/389 |
| Vanguardia | `www.vanguardia.com/arc/outboundfeeds/sitemap/AAAA-MM-DD/?outputType=xml` | día | | 388/390 · 387/389 |
| Blu Radio | `www.bluradio.com/sitemap-AAAAMM.xml` | mes | | 390/390 · 374/389 |
| Cambio | `cambiocolombia.com/sitemap/articles/AAAA-MM/N`, N = 0 a 9 | mes en hojas | pide la hoja 0, 1, 2... y para en la primera vacía, con un máximo de diez hojas por mes (no se registró si algún mes llegó a la décima llena) | 388/390 · 389/389 |
| La Silla Vacía | índice `www.lasillavacia.com/sitemap_index.xml` y hojas `post-sitemapN.xml` | hojas numeradas | de la más reciente a la más vieja, hasta pasar el inicio del periodo | 373/390 · 367/389 |
| Las2orillas | 2024 y 2025: `www.las2orillas.co/wp-json/wp/v2/posts?per_page=100&page=N&after=<inicio>T00:00:00&before=<fin>T23:59:59&_fields=date,link,title&orderby=date&order=asc`; otros años: canal mensual `www.las2orillas.co/AAAA/MM/feed/` | consulta por fechas | listado completo | 390/390 · 386/389 |
| Colombia Informa | igual con `www.colombiainforma.info` | consulta por fechas | listado completo; quita parámetros `utm` | 390/390 · 386/389 |
| Verdad Abierta | 2024 y 2025: la misma interfaz; otros años: canal general paginado `verdadabierta.com/feed/?paged=N` | consulta por fechas | listado completo | 390/390 · 386/389 |
| Pulzo (fuera del marco) | `www.pulzo.com/sitemap/sitemap-pt-post-AAAA-MM.xml` | mes | truncado: con 125 direcciones o menos por mes no cubre ningún día | 0/390 · 0/389 |

- **Campos guardados**: dirección, fecha, titular (`news:title` o `title`), fuente de la fecha, fecha de publicación y de
  modificación con hora y zona, pieza del mapa. Los mapas de 2024 y 2025 guardan solo dirección, fecha y titular.
- **La interfaz de WordPress en 2024 y 2025**: la librería veta `/wp-json/` por regla propia, así que esos catálogos se
  bajaron con los guiones previos; los `robots.txt` de esos tres sitios no vetan esa ruta (dos solo vetan
  `/wp-admin/` y Verdad Abierta no publica `robots.txt`). Donde se solapan con el canal mensual (29 de diciembre de 2023
  a 21 de enero de 2024) dan las mismas direcciones, fechas y titulares (611 de 611, 18 de 18 y 1 de 1).
- **Qué fecha trae el mapa.** El campo de fecha de cada fila es la publicación (`news:publication_date`) cuando el mapa la
  trae y, si no, la última modificación (`lastmod`). `insumos/02_mapas_del_sitio/medios_nacionales/comun_nac.py` rotula
  como «última modificación» a Blu Radio, Cambio y La Silla Vacía; el documento de insumos (4.3) cuenta siete medios
  porque incluye los mapas diarios de Arc y El Espectador, cuyo `lastmod` no se usa como fecha si existe el día pedido o
  la fecha de la ruta. Lo que decide el margen de «fecha por confirmar» no es esa lista sino la fiabilidad **medida** de
  la fecha sin página frente a la de la página (sección 4.4) y la fuente de la fecha de cada nota (`mapa_lastmod`).
- **WordPress en 2025**: la interfaz se pidió desde el 1 de enero de 2025, no desde el 29 de diciembre de 2024
  (`insumos/03_candidatas/instrumento_v10/datos.py`, `listado_pedido`); por eso los tres listados completos cubren 386 de
  389 días en 2025.
- **Lo que no se distribuye**: los registros por día (respuesta y número de direcciones) y los mapas guardados quedan
  fuera porque llevan direcciones de notas; no hay un resumen anónimo por medio y día en el repositorio.
- **Filas por medio y año** en el núcleo: tabla de la sección 4.3 de
  [INSUMOS_Y_PROCEDIMIENTO.md](INSUMOS_Y_PROCEDIMIENTO.md) (de 84 en Verdad Abierta 2025 a 78 308 en Infobae 2024).

### 2.3 Huecos: reglas exactas

1. **Día de mapa diario**: cubierto si la última petición de ese día respondió 200 con al menos una dirección.
2. **Volumen anómalo** (`insumos/03_candidatas/instrumento_v10/instrumento.py`, `cobertura`): fuera de los tres listados
   completos, un día es hueco si tiene menos del 20 % de la mediana móvil centrada de nueve semanas **del mismo día de la
   semana** (mínimo cuatro), con esa mediana en 10 o más y la mediana diaria del medio en 10 o más. Con mediana menor que
   10 la regla no actúa (un mapa casi vacío cuenta como cubierto; no pasa en el núcleo).
3. **Listados completos** (Las2orillas, Colombia Informa, Verdad Abierta): sin regla de volumen; cubiertos desde el
   inicio pedido salvo los meses cuya primera página no respondió 200.
4. **Festivos** en La Silla Vacía, Vanguardia y Blu Radio: ver [COMO_SE_HIZO_LA_BASE.md](COMO_SE_HIZO_LA_BASE.md), etapa 4.
5. **Mapas caídos** (`insumos/06_base/ampliada_v12/a3_mapas.py`): los días de 2024 y 2025 de Caracol y El Heraldo cuya
   última respuesta no fue 200 se volvieron a pedir una vez (15 días: El Heraldo 8, Caracol 7); respondió 200 uno solo.
   Peticiones: 26 a Caracol y 8 a El Heraldo, contando las candidatas nuevas que trajo el día recuperado.

### 2.4 Capa regional (ocho medios)

`r01_mapas.py <medio>` baja el índice de mapas, toma las hojas de entradas según el gestor (Yoast `post-sitemapN.xml`,
Drupal `sitemap.xml?page=N`, WordPress `wp-sitemap-posts-post-N.xml`), las recorre de la más reciente a la más vieja y para
cuando dos hojas seguidas tienen el 95 % o más de sus fechas antes del periodo. Fecha: publicación del mapa pasada a
Bogotá, o la de la ruta, o la de última modificación. Un hueco de archivo es una racha de tres o más días sin ninguna
dirección. Índices: `choco7dias.com/sitemap_index.xml`, `proclamadelpacifico.com/sitemap_index.xml`,
`www.radionacional.co/sitemap.xml`, `www.minuto30.com/sitemap_index.xml`, `www.laopinion.co/sitemap.xml`,
`periodicodelmeta.com/sitemap_index.xml`, `www.lanacion.com.co/sitemap_index.xml`, `www.periodicolaultima.com/sitemap.xml`.

## 3. El archivo de Internet (El Heraldo antes del 6 de septiembre de 2024)

- **Índice de capturas** (`insumos/04_cuerpos_y_lectura/wayback_heraldo_v12/e2_comun.py`, `e05`, `e08`): punto de acceso
  `web.archive.org/cdx/search/cdx` con `matchType=prefix`, `filter=statuscode:200`, `filter=mimetype:text/html`,
  `filter=!original:.*[?].*`, `fl=original,timestamp`, `collapse=urlkey`, `limit=1000` por página, `from` y `to` por rango de
  primera captura. Ante 504, se repite la misma posición con la mitad de filas una vez; 10 s tras cada página y 20 s entre
  secciones.
- **Prefijos**: `elheraldo.co/<sección>/` con las secciones `colombia`, `judicial`, `politica`, `cesar`, `bolivar`,
  `la-guajira`, `atlantico`, `cordoba`, `sucre`, `magdalena` y `region-caribe` (leídas de dos copias archivadas del mapa
  viejo del sitio), rango del 26 de diciembre de 2023 al 20 de septiembre de 2024. La sección `colombia` antes del 1 de
  febrero de 2024 quedó incompleta (504 sin filas).
- **Listado**: 34 589 direcciones de nota, 19 074 en el periodo, **17 483 sin duplicar** (tres formas de dirección; las
  viejas se fecharon por el identificador interno o por la primera captura).
- **Candidatas**: el mismo instrumento sobre el slug, con márgenes de fecha según la forma (ruta 0 y 0; identificador 1 y
  1; captura 0 y 7 días).
- **Copias**: `web.archive.org/web/<marca>id_/<dirección original>` (sufijo `id_`: la página sin la barra del archivo), una
  por vez, 25 s entre páginas, 120 s tras dos fallos; tarea con tope 210 y relanzamiento tras 600 s si el servicio
  respondía 429 o 503. 145 páginas pedidas, 145 con texto.
- **Cobertura medida**: en un tramo listado de la sección `colombia`, de las direcciones de formato nuevo con fecha en el
  periodo, el 62,2 % (365 de 587; Wilson 58,2 % a 66,0 %) aparece también capturada en su momento; 67,2 % si se suma el
  formato nuevo suponiendo independencia. La medición se hizo fuera de este repositorio y el 0,62 entra como constante
  (`a9_base_ampliada.py --cobertura-heraldo`).

## 4. Reglas de candidatura

Detalle del recorrido en [COMO_SE_HIZO_LA_BASE.md](COMO_SE_HIZO_LA_BASE.md), etapa 5. Aquí, las reglas con su forma
exacta. Todos los ejemplos son **inventados** (nombres, lugares y titulares ficticios).

### 4.1 Texto que se compara

Solo el slug (último segmento de la dirección, con guiones como espacios) y el titular del catálogo, normalizados: sin
tildes, minúsculas, todo lo que no sea letra o dígito pasa a espacio. Nunca las carpetas de la ruta. Clave fonética por
token (la misma de [INSTRUMENTO_DE_LECTURA.md](INSTRUMENTO_DE_LECTURA.md), sección 3).

### 4.2 Léxicos

- **Muerte o violencia** (primera pasada): asesin*, homicid*, feminicid*, mataron, matan, mato, matar*, crimen*, sicari*,
  atentado*, disparo*, balea*, baleo, muert*, muere, mueren, murio, fallec*, masacre*, ultim* (salvo «última hora»,
  «últimas noticias», «último minuto», «última noticia», «último momento»), acribill*, cadaver*, sin vida, quitaron la
  vida, hallan, encuentran, desaparec*, tiros, balas, bala, ataque*, atacad*, atacan, emboscad*, tortur*, sepult*,
  sepelio*, exequias, velorio*, funeral*, velaton*.
- **Ampliado** (búsqueda ampliada): lo anterior más impact*, hallad*, cuerpo*, arma(s) de fuego, quien era, in memoriam,
  homenaje*, luto, victima*.
- **Rol núcleo**: lider(es), lideresa(s), liderazgo, firmante*, excombatiente*, exguerriller*, desmovilizad*,
  reincorporad*, exfarc, defensor(a)(es)(as), comuner*, comunal*, jac, indigena*, cabildo*, sindical*, campesin*,
  ambientalista*, activista*, reclamante*, mayor espiritual, medico tradicional, juez de paz, guardia indígena,
  campesina o cimarrona, gobernador indígena, presidente de (la) junta, JAC, asociación, cabildo o consejo comunitario.
- **Rol genérico**: presidente, presidenta, social*, junta, docente*, `profesor\w*`, maestr*, pastor*, guardia, afro*,
  concejal*, exconcejal*, exalcalde*, edil*, gobernador*, dirigente*.
- **Trampas de rol** que se borran antes: «presidente Petro», «presidente de la República», «presidente electo», «redes
  sociales», «seguridad social», «junta directiva», «junta militar», «desarrollo social», «protesta social», «estallido
  social», «inversión social», «pacto social», «programas sociales», «prosperidad social», «líder del clan, ELN, grupo,
  frente, cartel o bloque», «cabecilla».

### 4.3 Primera pasada

Una nota del catálogo, con una palabra de muerte o violencia, es candidata de una víctima cuya fecha `t` cumple
`t − 3 ≤ fecha de la nota ≤ t + 21` si cumple una regla:

| Regla | Condición exacta | Cierta | Ejemplo inventado (slug) |
|---|---|---|---|
| N | Dos o más tokens distintos del nombre, al menos uno que no sea nombre de pila; contiguos en el slug o el titular, o, si no, con un segundo ancla (rol núcleo o el municipio). Si todos los tokens fuertes son palabras comunes o lugares, no | siempre | víctima ficticia «Arnulfo Pérez Quintero»: `asesinan-a-arnulfo-perez-quintero-en-zona-rural` |
| P | Alguna forma del municipio de la víctima (oficial, alias, forma de prensa), tras borrar trampas (otro municipio o frase que la contiene) | sí, salvo: la nota nombra otro departamento y no el de la víctima; municipio homónimo sin el departamento; nombra a otra víctima por N; hay más víctimas posibles que las que dice la nota | municipio ficticio «Villaserena»: `asesinan-a-lider-comunal-en-villaserena` |
| R | Rol núcleo o genérico y el departamento de la víctima o una subregión que contiene su municipio | sí con rol núcleo y una sola víctima posible; ambigua con rol genérico | `matan-a-firmante-de-paz-en-el-departamento-ficticio` |

El número de víctimas que dice la nota se lee de «dos» a «ocho» o de los dígitos 2 a 8 junto a un sustantivo de víctima;
«masacre» cuenta como 3 y un plural de rol como 2.

### 4.4 Candidatas extra

- **Violencia y municipio sin rol**: en ventana, sin rol, con el municipio. Si una víctima junta más de cinco en un medio
  (ciudad grande), todas pasan a «saturada» y no se leen.
- **Apellido raro**: con rol, sin P ni R, un solo token fuerte del nombre que aparece en menos del 0,05 % de las
  direcciones del año en todos los medios. Ejemplo inventado: apellido ficticio «Quirámbula» en
  `asesinan-a-lider-quirambula`.
- **Fecha por confirmar**: nota justo fuera de la ventana (hasta un día a cada lado, o hasta 30 días después si la fecha
  del mapa es de última modificación) con regla N o con rol y municipio. Se aplica donde la fecha sin página no es fiable:
  menos del 95 % de coincidencia exacta con la fecha de la página en 20 o más notas leídas del medio y año.

### 4.5 Búsqueda ampliada

Todas las notas del medio en la ventana con una palabra del léxico ampliado y un ancla de la víctima, sin exigir rol. Si
la nota nombra departamentos y ninguno es el de la víctima, no hay ancla. Prioridad = la menor de sus anclas:

| Prioridad | Ancla | Ejemplo inventado |
|---|---|---|
| 1 | Un apellido de la víctima (token fuerte de cuatro o más letras que no sea palabra común ni lugar) | `hallan-cuerpo-de-hombre-de-apellido-quintero` |
| 2 | El municipio, o barrio, vereda o corregimiento si la lista lo trae | `luto-en-villaserena-por-crimen-de-agricultor` |
| 3 | Rol núcleo, si la nota no nombra **ningún** municipio | `asesinan-a-lider-social-anoche` |
| 4 | Otro oficio (periodista, comerciante, conductor, docente, entre otros), sin ningún municipio | `matan-a-comerciante-en-zona-rural` |
| 5 | Solo el departamento o la subregión, sin otro municipio | `violencia-en-el-departamento-ficticio-deja-dos-muertos` |

Solo las prioridades 1 a 3 cuentan para la celda. Las 4 y 5 se leen en una muestra de 300 direcciones por año
(semilla `20261127 + año`, estratos por medio con asignación proporcional, solo direcciones de celdas observadas).

## 5. Catálogos externos (marco ampliado, exploratorio)

Ninguno entra a `datos/base/`. Sus guiones y salidas están fuera de este repositorio
(`articulo_2026-12/fuentes_externas/` en la carpeta de trabajo del proyecto). Sirven para saber qué ve el catálogo de
mapas y qué hay fuera de los once medios.

### 5.1 GDELT (tabla pública en BigQuery)

- **Servicio**: tabla `gdelt-bq.gdeltv2.gkg_partitioned` de BigQuery, consultas corridas a mano en la consola. No se
  piden páginas a los medios.
- **Consultas** (`sql/`): `00a` y `00b` crean un esquema propio y una tabla de dominio por mes (2022 a 2025); `01`, `01b`
  y `01c` miden cobertura por medio y mes; `02` (2024) y `02b` (2022, 2023 y 2025) sacan una fila por dirección de 28
  dominios con `SourceCommonName`, `DocumentIdentifier`, la fecha mínima en que GDELT vio la dirección
  (`PARSE_DATE('%Y%m%d', SUBSTR(DATE,1,8))`) y el título
  (`REGEXP_EXTRACT(Extras, '<PAGE_TITLE>(.*?)</PAGE_TITLE>')`), filtradas por `_PARTITIONTIME`, sin filtro temático;
  `03` (2024 y 2025) toma todo dominio `.co` (salvo `.gov.co`, `.edu.co`, `.mil.co`) y 194 dominios colombianos de Media
  Cloud, menos los 28, con un prefiltro de palabras de violencia sobre la dirección y el título. Ninguna consulta lleva
  nombres de víctimas.
- **Volumen**: `02` leyó 68 GB y dio 532 246 filas (27 dominios con datos); `02b`, 1 250 191; `03`, 42 556 filas (38 552
  notas distintas de 69 dominios). Cuota de la cuenta: 1 TB al mes.
- **Cruce** (`cruce/c1_emparejar_gdelt.py`): el mismo instrumento de candidatas (reglas N, P y R, ventana `[−3, +21]`)
  sobre los títulos; una celda está «observada por GDELT» si el medio tiene notas en GDELT en el 80 % o más de los días
  de la ventana. 7 442 pares.
- **Qué ve GDELT**: de 1 319 celdas con nota en la base cuya ventana GDELT observa (2022 a 2025), encuentra 259 por alguna
  regla (19,6 %) y 131 por nombre; por medio, del 3 % (Blu Radio) al 89 % (La Opinión). En el núcleo, la sensibilidad por
  nombre sobre 771 celdas con nota observadas por GDELT es 10,6 %. No hallar algo en GDELT no vale como cero. De las 86
  celdas del núcleo en que GDELT halla el nombre, 4 son ceros leídos: la dirección de GDELT ya era candidata y la lectura
  automática la codificó 0; ninguna persona las releyó. Sobre los ceros: GDELT observa la ventana de 1 802 celdas en cero
  del núcleo y halla el nombre en un titular en menos de cinco
  ([estudios/2026-12-11/REVISION_DE_CEROS.md](estudios/2026-12-11/REVISION_DE_CEROS.md)).

### 5.2 Media Cloud

- **Servicio**: cliente oficial `mediacloud` 5.2.0 (`DirectoryApi`, `SearchApi`) en un entorno aparte. La **credencial
  existe** y se lee de un archivo local fuera del repositorio; no se imprime ni se guarda en ningún documento.
- **Llamadas**: `source_list` y `collection_list` (fuentes y colecciones colombianas), `story_count`,
  `story_count_over_time` y `story_list` (`page_size = 1000`, paginado con `pagination_token`).
- **Consultas** (sin nombres ni lugares): «tema» = raíces de violencia letal combinadas con frases de rol, en las 30
  colecciones colombianas; «violencia extendida» = solo las raíces de violencia, en las fuentes colombianas menos
  Infobae; los días sin respuesta se repitieron con la consulta `*` por día y la palabra de violencia exigida después en
  el título.
- **Cortesía**: esperas de 0, 20, 45, 90, 180, 300 y 300 s entre reintentos; si una ventana no responde, se parte en dos
  hasta el día; tiempo máximo 150 s. Cuota de la cuenta: 10 000 consultas por semana. El número de llamadas hechas no
  quedó registrado en disco.
- **Volumen**: corpus del tema 2022 a 2025, 38 857 notas en 48 meses (42 días sin respuesta); violencia extendida, enero a
  mayo de 2024, 47 896 notas; 320 fuentes colombianas; 6 943 pares candidatos.

### 5.3 Lecturas con red de los cruces (con la librería)

| Tarea | Tope | Peticiones de red |
|---|---|---|
| `gdelt_cruce_2026-12-10` | 60 | 50 (11 de `robots.txt`) |
| `marco_ampliado_pr_2026-12-11` y `marco_ampliado_wayback_2026-12-11` | 90, 52 y 10 | 54 |
| `lectura_mediacloud_2026-12-11` | 250 | 235 (46 de `robots.txt`) |

La última lectura usó el mismo protocolo de lectura de la base (lector de reglas, `qwen3:8b` y adjudicación ciega), fuera
de ella; la búsqueda de candidatas sí es distinta en cada fuente.

### 5.4 La escalera 64, 63, 47, 43, 40, 38

Víctimas del núcleo sin nota localizada, según lo que se mire:

| Escalón | Qué significa |
|---|---|
| 64 (15,3 %) | Once medios, base de este repositorio |
| 63 (15,1 %) | Una celda de El Heraldo sin archivo gana nota tras leer la coincidencia de GDELT con el protocolo; sigue dentro de los once medios |
| 47 (11,2 %) | Más 16 víctimas con nota confirmada en medios del catálogo de GDELT fuera de los once |
| 43 (10,3 %) | Más 4 víctimas con nota en medios locales pequeños halladas por Media Cloud y GDELT, leídas con el protocolo |
| 40 (9,6 %) | Más la capa regional de la base (ocho medios con su propio protocolo: primera pasada y extra, sin búsqueda ampliada, solo celdas dentro del alcance de cada medio) |
| 38 (9,1 %) | Más notas recuperadas del archivo de Internet, mapas del sitio de seis medios locales y el corpus de violencia de Media Cloud de enero a julio de 2024 |

Límites: cada escalón cambia a la vez los medios y la búsqueda; son escenarios acumulados de fuentes y búsqueda, y 38 no
tiene cota inferior propia. Los escalones 47 y 43 dependen de cuánto ve cada catálogo (del 3 % al 89 % de cada medio) y
de qué consultas se hicieron; no son proporciones de un marco definido y no tienen cota inferior con sentido. El orden es
el cronológico de los cruces. El contraste que separa los medios de la búsqueda está en
[estudios/2026-12-11/CONTRASTE_DE_MARCO.md](estudios/2026-12-11/CONTRASTE_DE_MARCO.md). Detalle, incertidumbre y atribución por tipo de medio en [estudios/2026-12-11/MARCO_AMPLIADO.md](estudios/2026-12-11/MARCO_AMPLIADO.md).

## 6. Cuántas peticiones, por tarea y por medio

Las bitácoras (276 archivos del 27 de noviembre al 11 de diciembre de 2026) registran **24 110 peticiones de red** a 91
servidores (151 de `robots.txt`, 215 reintentos) y 10 rechazos por veto. El resumen del repositorio
(`insumos/resumen_peticiones_por_sitio.csv`) es la foto de las 271 bitácoras anteriores a las 05:10 del 11 de diciembre:
23 203 peticiones; las 907 de diferencia son de cinco tareas posteriores (estudios complementarios y lecturas de los
cruces). A esto se suman los registros de los mapas de 2024 (2 160 peticiones) y los de 2025 (por día, sin bitácora
común).

| Familia de tareas | Peticiones | Qué es |
|---|---|---|
| `nac_cuerpos*` | 8 068 | cuerpos de candidatas de los medios nacionales, todos los años |
| `nac_mapas*` | 5 194 | catálogos nacionales de 2022, 2023, 2026 y relleno de Infobae 2025 |
| `corpus_*` | 2 956 | cuerpos del corpus de lectura |
| `reg_*` | 3 259 | capa regional: catálogos 482, fechas 210, cuerpos 1 073, ampliadas 1 494 |
| `dirigida_v12_*` | 995 | lectura dirigida |
| `nucleo_v12_*` | 988 | ampliación del núcleo |
| `wb_*` y `wayback_*_v12` | 831 | archivo de Internet (prueba del 27 de noviembre y El Heraldo de 2024) |
| Otras (validación, sondeos, Indepaz, cruces, estudios complementarios) | 1 819 | |

Por servidor principal de cada medio del marco: Caracol 3 724 (504 en 128), Infobae 3 392, El Espectador 3 297, Blu
Radio 2 801, Vanguardia 2 659, El Heraldo 1 225, La Silla Vacía 586, Las2orillas 498, Cambio 482, Colombia Informa 228
(31 con 404: la página siguiente a la última de cada mes del canal), Verdad Abierta 56; archivo de Internet 843 (630 con
200).

## 7. Lo que no se hizo

- **Buscadores**: ni generales ni internos de los medios (vetados en la librería). GDELT y Media Cloud se consultaron por
  dominio y por palabras de violencia, nunca por nombre de una víctima.
- **Redes sociales**: vetadas. No hay patrón para otras plataformas de video o profesionales; no aparecen en las
  bitácoras.
- **Inicio de sesión y muros de pago**: ninguna cuenta ni galleta; nada intenta saltar un muro (sin cambiar el agente de usuario,
  sin versiones AMP o de impresión). Una nota que se declara de pago se lee solo por titular y descripción.
- **Archivos**: no se bajaron PDF ni hojas de cálculo de los medios. Los únicos binarios de las bitácoras son 96
  archivos comprimidos de GDELT de un sondeo inicial.
- **Common Crawl**: la librería lo soporta; no se usó.

## 8. Diferencias entre documentos y código

| Documento | Dice | El código hace |
|---|---|---|
| `METODO.md` (antes de esta versión) | Toda petición pasa por la librería | No pasan los mapas del núcleo de 2024 y 2025, GDELT ni Media Cloud (sección 1.8) |
| `docs/INSUMOS_Y_PROCEDIMIENTO.md` 5.2 | Los mapas de 2024 y 2025 se bajaron con 3,5 s y `robots.txt` verificado | Cierto para 2024; los de 2025 con 1,2 s y una ruta de prueba por sitio |
| `docs/INSUMOS_Y_PROCEDIMIENTO.md` 5.4 | En los sitios que piden demora, la librería usa la que piden | La librería no lee `Crawl-delay`; lo aplica la capa regional |
| `DATOS.md` y `resumen_bitacoras.py` | El resumen cuenta las peticiones servidas desde la caché | La caché no deja fila; la columna `desde_cache` cuenta rechazos por veto (7) |
| Cabecera de `prensa_web.py` | `robots.txt` una vez por ejecución | Una vez por día en disco y una vez por instancia en memoria |
| `docs/INSUMOS_Y_PROCEDIMIENTO.md` 4.4 | Cobertura del archivo de Internet del 62 % al 67 % | 62,2 % medido; 67,2 % es la unión suponiendo independencia |
| `insumos/02_mapas_del_sitio/LEEME.md` | Los mapas salen en `02_datos/intermedios/` | Salen en `02_datos/crudos/mapas/` y `crudos/mapas_regionales/` |
| Guiones de cobertura nacional `n01b`, `n02` | Una regla de volumen | Usan la regla anterior (mediana móvil de 29 días); la base usa la del mismo día de la semana |
