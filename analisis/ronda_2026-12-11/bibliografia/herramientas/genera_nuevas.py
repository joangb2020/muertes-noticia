"""Paso 2e: escribe trabajo/nuevas_verificadas.bib y nuevas_referencias.csv con las referencias nuevas.

Los metadatos salen de lo que devolvió Crossref (o OpenAlex/arXiv) en trabajo/*_crudo.json; las pocas sin DOI se
escriben a mano con la fuente indicada. La frase «qué dice» resume el resumen leído (o dice «solo metadatos»).
Uso: python -I -X utf8 genera_nuevas.py
"""
import csv
import json
import os
import re

AQUI = os.path.dirname(os.path.abspath(__file__))
DIR_BIB = os.path.dirname(AQUI)
T = os.path.join(DIR_BIB, "trabajo")


def carga(n):
    return json.load(open(os.path.join(T, n), encoding="utf-8"))


NU, TE, CU = carga("nuevas_crudo.json"), carga("tercera_crudo.json"), carga("cuarta_crudo.json")


def meta(origen, k):
    if origen == "n":
        return NU[k]["mejor"]
    if origen == "t":
        return TE[k]["crossref"]
    if origen == "c":
        return CU[k]["crossref"]
    raise KeyError


# clave nueva: (origen, clave en el crudo, cambios, tema, qué dice, base, sección del artículo, frase que sostiene)
# Secciones del artículo A: Intro, Marco-noticias, Marco-eventos, Datos-lista, Instrumento-validación, Cifra-cotas,
# Red-nulo, Red-cercanía, Modelos, Captura-recaptura, Discusión. B = artículo B (texto y medios).
R = "resumen"
M = "solo título y metadatos"
N = {
    # --- selección de noticias y víctimas noticiables
    "harcup2001": ("n", "harcup2001", {}, "noticias", "Pone a prueba la taxonomía de valores noticiosos de Galtung y Ruge con noticias de tres diarios británicos y propone una lista revisada.", R, "Marco-noticias", "La selección de lo que es noticia responde a valores noticiosos que la literatura ha revisado desde Galtung y Ruge."),
    "harcup2017": ("n", "harcup2017", {"title": "What is news? {News} values revisited (again)"}, "noticias", "Revisa de nuevo los valores noticiosos de su lista de 2001 y discute cómo cambian en el periodismo digital.", R, "Marco-noticias", "Los valores noticiosos siguen operando en la prensa digital, con cambios respecto de las listas clásicas."),
    "shoemaker2009": ("n", "shoemaker2009", {}, "noticias", "Libro sobre la teoría del filtro editorial (gatekeeping): cómo y por qué unos hechos pasan a ser noticia y otros no, en varios niveles de análisis.", R, "Marco-noticias; Discusión", "La cobertura localizada es el resultado de un filtro editorial con niveles individual, de rutinas, organizacional y de fuentes."),
    "christie1986": ("n", "christie1986", {"booktitle": "From Crime Policy to Victim Policy"}, "noticias", "Capítulo que define la «víctima ideal»: quién recibe con más facilidad el estatus legítimo de víctima.", R, "Marco-noticias", "Algunas víctimas se reconocen con más facilidad que otras (la víctima ideal)."),
    "peelo2004": ("n", "peelo2004", {}, "noticias", "Compara 2 685 homicidios de Inglaterra y Gales con su reporte en tres diarios nacionales y describe las distorsiones de cuáles se cubren.", R, "Marco-noticias; Intro", "Cruzar un registro completo de homicidios con la prensa muestra que solo una parte llega a las noticias y no al azar."),
    "taylor2002": ("t", "injprev2002", {}, "noticias", "Con homicidios cubiertos por un diario de Los Ángeles, examina si la visibilidad y el contenido de la nota cambian con la etnia de la víctima y su relación con el agresor.", R, "Marco-noticias; B", "Además de qué hechos se cubren, varía cuánto y cómo se cubren según rasgos de la víctima."),
    "gekoski2012": ("t", "bjc2012newsworthy", {}, "noticias", "Cuestionarios a periodistas de tabloides británicos: los homicidios con víctimas «perfectas» o rasgos inusuales casi siempre son noticia; los de víctimas «no merecedoras» en circunstancias comunes casi nunca.", R, "Marco-noticias; Discusión", "Los propios periodistas describen una jerarquía de víctimas noticiables."),
    "bjornstrom2010": ("t", "socprob2010", {}, "noticias", "Modela la raza o etnia reportada de agresores y víctimas en noticias de televisión con rasgos de la historia y del mercado, comparando con datos oficiales.", R, "Marco-noticias", "La representación de víctimas en las noticias se aparta de su distribución en los registros oficiales."),
    "kaufman2020": ("t", "prevmed2020", {}, "noticias", "Asocia rasgos de víctimas de heridas por arma de fuego con que su caso aparezca en los medios.", M, "Intro; Marco-noticias", "Diseños que cruzan un registro de víctimas con la prensa para ver quién llega a la noticia (caso de armas de fuego)."),
    "sommers2016": ("manual", None, None, "noticias", "Con datos de personas desaparecidas en Estados Unidos, muestra disparidades por raza y género en la cobertura de noticias en línea.", R, "Intro; Marco-noticias", "La cobertura desigual de víctimas según su perfil se ha medido cruzando registros oficiales con noticias en línea."),
    "zuckerman2019": ("manual", None, None, "noticias", "Analiza la atención mediática a muertes de personas negras desarmadas en encuentros con la policía y su aumento tras un caso de alto perfil.", R, "Intro; Marco-noticias", "La atención a una muerte depende de casos previos y de la agenda, no solo del hecho."),
    "chermak1995": ("manual", None, None, "noticias", "Libro sobre cómo la prensa y la televisión construyen las noticias de crimen y presentan a las víctimas (análisis de unas 3 000 noticias y etnografía en redacciones, según la ficha del NCJRS).", M + " (fichas de catálogo)", "Marco-noticias", "Base clásica de la jerarquía de víctimas en las noticias de crimen."),
    "butler2009": ("manual", None, None, "noticias", "Ensayo sobre los marcos que hacen que unas vidas cuenten como dignas de duelo y otras no, a propósito de la cobertura de la guerra.", "reseñas y ficha (Choice, Feminist Media Studies)", "Intro; Discusión", "Marco normativo de qué muertes cuentan."),
    "alshebli2025": ("t", "gaza2025arxiv", {}, "noticias", "Con más de 14 000 notas de cuatro medios en el primer año de la guerra en Gaza, documenta sesgos sistemáticos en cómo se presenta a víctimas de cada lado.", R, "Intro; B", "Estudios recientes miden a gran escala qué víctimas se individualizan en la cobertura de un conflicto."),
    "jacobs2023": ("t", "jacobs2023", {}, "noticias", "Con la población completa de delitos de odio registrados por la policía neerlandesa en 2017 (3 379), explica cuáles llegan a las noticias según valores noticiosos (proximidad cultural, conflicto) y tipo de víctima.", R, "Intro; Marco-noticias; Discusión", "Lo más cercano en diseño: un registro completo como denominador y la cobertura como resultado."),
    "trilling2020": ("t", "trilling2020", {}, "noticias", "Propone el «evento noticioso» como nivel de análisis entre la nota y el tema, y métodos computacionales para detectarlo.", R, "B; Instrumento-validación", "El hecho (no la nota) es la unidad natural para comparar coberturas."),
    # --- datos de eventos tomados de prensa
    "oliver1999": ("t", "oliver1999", {"author": "Oliver, Pamela E. and Myers, Daniel J."}, "eventos", "De 382 eventos públicos registrados por la policía en una ciudad, los diarios locales cubrieron el 32 %, con preferencia por los grandes, conflictivos, céntricos y patrocinados por empresas.", R, "Marco-eventos; Intro", "Con un registro independiente como denominador se puede medir qué fracción de los hechos llega a la prensa y qué la explica."),
    "oliver2000": ("n", "oliver2000", {}, "eventos", "Con datos de una ciudad, muestra la interacción entre proceso político, valor noticioso y rutinas en la cobertura de protestas frente a otros eventos.", R, "Marco-eventos", "La selección no es solo sesgo: interactúan agenda política, valores noticiosos y rutinas."),
    "woolley2000": ("n", "woolley2000", {}, "eventos", "Revisa los problemas de usar datos tomados de medios (atención y conteo de eventos) en ciencia política.", R, "Marco-eventos", "Los conteos de eventos construidos con medios heredan la selección de los medios."),
    "davenport2009": ("t", "davenport2010", {}, "eventos", "Libro que compara cómo distintos diarios reportaron la interacción entre los Panteras Negras y el gobierno; la ubicación y orientación del medio cambian lo que se reporta.", R, "Marco-eventos; Red-cercanía", "La cercanía geográfica del medio cambia qué y cómo se reporta."),
    "kalyvas2004": ("c", "kalyvas2004", {"title": "The urban bias in research on civil wars"}, "eventos", "Sostiene que la investigación sobre guerras civiles arrastra un sesgo urbano porque depende de fuentes secundarias con perspectiva urbana.", "metadatos de Crossref y descripción del buscador (el resumen de OpenAlex es un fragmento del texto)", "Marco-eventos; Red-cercanía", "Las fuentes centrales ven mejor lo urbano: sesgo de capital frente a periferia."),
    "hammond2014": ("n", "hammond2014", {}, "eventos", "Compara GDELT con dos bases codificadas a mano y concluye que su correlación es mediocre para análisis subnacionales y que exagera la violencia en capitales.", R, "Marco-eventos; Datos-lista", "Los catálogos automáticos de noticias tienen sesgo de capital y sirven mal a escala subnacional."),
    "croicu2017": ("n", "croicu2017", {}, "eventos", "Encuentra que los hechos violentos cercanos a redes modernas de comunicación están mejor reportados.", R, "Marco-eventos; Red-cercanía", "La probabilidad de reporte depende de la infraestructura de información del lugar."),
    "weidmann2015": ("n", "weidmann2015", {}, "eventos", "Evalúa la exactitud de los datos de conflicto tomados de medios frente a registros militares en Afganistán.", R, "Marco-eventos", "Los datos de conflicto basados en medios tienen errores medibles cuando hay un registro de referencia."),
    "weidmann2015rod": ("n", "jager2015", {}, "eventos", "Propone separar reportes y eventos al codificar violencia desde medios para hacer explícita la incertidumbre.", R, "Instrumento-validación", "Conviene distinguir la nota (reporte) del hecho al construir la matriz."),
    "raleigh2010": ("t", "raleigh2010", {}, "eventos", "Presenta ACLED, base de eventos de conflicto georreferenciados construida con reportes.", R, "Marco-eventos", "ACLED es una de las bases de eventos de conflicto construidas con reportes de prensa."),
    "wang2016": ("n", "wang2016gdelt", {}, "eventos", "Comentario sobre la promesa y los problemas de la codificación automática de eventos (GDELT y afines).", R + " (breve)", "Marco-eventos; Datos-lista", "Los catálogos automáticos de eventos tienen problemas de cobertura y duplicación."),
    "dietrich2020": ("n", "dietrich2020", {}, "eventos", "Usa la variación de fuentes en UCDP GED (medios y no medios) para medir el sesgo que introduce depender solo de noticias.", R, "Marco-eventos", "Depender solo de medios deja fuera hechos que otras fuentes registran."),
    "borzyskowski2021": ("n", "borzyskowski2021", {}, "eventos", "Compara datos de eventos tomados de medios con encuestas a observadores electorales y halla error sistemático en la violencia electoral, sobre todo lejos de los centros.", R, "Marco-eventos; Red-cercanía", "El error de los datos de medios es sistemático y geográfico."),
    "demarest2018": ("n", "demarest2018", {}, "eventos", "Compara tres bases de eventos de conflicto para Nigeria y muestra que difieren mucho según se basen en medios internacionales o locales.", R, "Marco-eventos; Datos-lista", "La elección de fuentes (locales o internacionales) cambia lo que se cuenta."),
    "price2014": ("n", "price2014", {}, "eventos", "Explica cómo el proceso de generación de información sobre muertes en conflicto sesga los patrones estadísticos de los datos disponibles.", R, "Marco-eventos; Captura-recaptura", "Ninguna lista de muertes es completa ni una muestra aleatoria: el proceso de documentación deja huella."),
    "price2015": ("n", "price2015syria", {}, "eventos", "Muestra que la dinámica de documentación de muertes en Siria revela tanto como los conteos.", R, "Captura-recaptura; Discusión", "Lo que se documenta y lo que no dice algo sobre el conflicto y sobre los documentadores."),
    "broache2025": ("t", "jogss2025", {}, "eventos", "Muestra que los protocolos de UCDP privilegian la versión gubernamental y subregistran víctimas civiles de bombardeos.", R, "Marco-eventos", "Las reglas de codificación de una base pueden producir subregistro sistemático."),
    "miller2022": ("t", "scidata2022", {}, "eventos", "Agenda de curadores de bases de conflicto para identificar y tratar los sesgos de sus datos.", R, "Marco-eventos; Discusión", "Las bases de conflicto reconocen sesgos y proponen documentarlos."),
    "donnay2019": ("t", "donnay2018", {}, "eventos", "Propone integrar varias bases de eventos con un método automático de emparejamiento (MELTT) para medir cobertura relativa.", R, "Datos-lista; Captura-recaptura", "Emparejar varias fuentes permite comparar su cobertura."),
    "rainey2026": ("t", "rainey2026", {}, "eventos", "Propone medir disenso con la tasa de eventos de disenso sobre el total de eventos reportados, para ajustar por la variación del escrutinio mediático, con un modelo jerárquico.", R, "Marco-eventos; Discusión", "El volumen de cobertura varía y hay que normalizarlo antes de comparar."),
    "hollenbach2017": ("t", "hollenbach2017", {}, "eventos", "Análisis de sensibilidad del sesgo de reporte asociado a la cobertura celular en datos de violencia basados en medios.", R, "Marco-eventos", "El sesgo de reporte por infraestructura se puede someter a análisis de sensibilidad."),
    "dowd2020": ("t", "dowd2020", {}, "eventos", "Compara reportes de violencia en Twitter y en ACLED durante las elecciones de Kenia de 2017: la geografía y el tiempo de lo registrado cambian según la fuente.", R, "Marco-eventos; Datos-lista", "Fuentes distintas registran violencias distintas."),
    # --- captura y recaptura y listas
    "lum2010": ("n", "lum2010casanare", {}, "mse", "Estimación por sistemas múltiples con promedio bayesiano de modelos aplicada a violaciones letales en Casanare (Colombia).", R, "Captura-recaptura", "Hay antecedentes colombianos de estimación por listas múltiples de víctimas."),
    "bird2018": ("n", "bird2018", {}, "mse", "Revisión de la estimación por sistemas múltiples para políticas públicas, sus supuestos y aplicaciones.", R, "Captura-recaptura", "Revisión general de captura y recaptura con listas."),
    "manrique2013": ("n", "manrique2013ccc", {"booktitle": "Counting Civilian Casualties: An Introduction to Recording and Estimating Nonmilitary Deaths in Conflict"}, "mse", "Capítulo que introduce la lógica de la estimación por sistemas múltiples en conflictos y lo que pasa cuando se violan sus supuestos.", R, "Captura-recaptura", "Los supuestos de independencia y homogeneidad rara vez se cumplen con listas de víctimas."),
    "jamaluddine2025": ("t", "lancet2025gaza", {}, "mse", "Captura y recaptura de tres listas (hospitales, encuesta y obituarios en redes) para estimar muertes traumáticas en Gaza.", R, "Captura-recaptura; Intro", "Las listas tomadas de medios y redes ya se usan como sistema de captura en conteos de víctimas."),
    "gargiulo2026": ("c", "gargiulo2026", {}, "mse", "Flujo de trabajo de estimación por sistemas múltiples para mortalidad en conflicto con datos faltantes (versión publicada de gargiulo2025).", R, "Captura-recaptura", "Versión publicada del flujo de trabajo de listas múltiples; conviene citarla en lugar de la preimpresión."),
    "hui1980": ("n", "hui1980", {}, "medicion", "Con dos pruebas aplicadas en dos poblaciones e independencia condicional, se estiman los errores de ambas pruebas sin patrón de oro.", R, "Instrumento-validación", "Con dos instrumentos y supuestos declarados se pueden estimar sensibilidad y especificidad sin patrón de oro."),
    "joseph1995": ("n", "joseph1995", {}, "medicion", "Estimación bayesiana de prevalencia y de los parámetros de pruebas diagnósticas sin patrón de oro.", R, "Instrumento-validación", "Versión bayesiana de la estimación de errores con instrumentos imperfectos."),
    "mackenzie2002": ("n", "mackenzie2002", {"author": "MacKenzie, Darryl I. and Nichols, James D. and Lachman, Gideon B. and Droege, Sam and Royle, J. Andrew and Langtimm, Catherine A."}, "medicion", "Modelo de ocupación: no detectar no implica ausencia si la detección es menor que uno; con visitas repetidas se estiman ocupación y detección.", R, "Instrumento-validación; Cifra-cotas", "Un cero observado no es ausencia: con repeticiones se separa cobertura de detección."),
    # --- líderes sociales y defensores
    "vanderheijden2022": ("t", "vanderheijden2021", {}, "mse", "Estimación por sistemas múltiples con cuatro listas enlazadas y covariables con faltantes y error de medición (población maorí).", R, "Captura-recaptura", "Las covariables con error o faltantes se pueden incorporar en listas múltiples."),
    "teblunthuis2024": ("t", "teblunthuis2024", {}, "llm", "Muestra que la clasificación errónea de clasificadores automáticos sesga regresiones posteriores y que con datos de validación humana se puede corregir.", R, "Instrumento-validación; Modelos", "Sin corregir el error del clasificador, las asociaciones estimadas quedan sesgadas."),
    "prem2022": ("c", "prem2022", {}, "lideres", "El cese al fuego de las FARC se asoció con más asesinatos de líderes sociales en zonas antes controladas por ellas, donde otros grupos disputaron el control.", R, "Intro; Datos-lista", "Los asesinatos de líderes sociales tras el acuerdo tienen una lógica territorial."),
    "pinto2022": ("t", "zapata2022perfiles", {}, "lideres", "Con un logit relacional sobre asesinatos de líderes sociales (2016-2020), asocia el riesgo con ser hombre, vivir en zonas de conflicto, defender causas indígenas o campesinas y pertenecer a una Junta de Acción Comunal.", R, "Intro; Datos-lista", "Antecedente cuantitativo sobre quiénes son los líderes asesinados."),
    "suarez2023": ("t", "uniminuto2023", {}, "lideres", "Libro sobre cómo los discursos noticiosos representan las violencias homicidas contra lideresas y líderes sociales en Colombia.", R, "Intro; B", "Antecedente colombiano sobre la representación noticiosa de estos asesinatos (cualitativo)."),
    "krain2024": ("t", "prq2023hrd", {}, "lideres", "Estudio comparado de cuándo se asesina a defensores de derechos humanos: más en contextos democráticos con protección débil.", R, "Intro", "La literatura comparada sobre asesinatos de defensores existe y usa conteos internacionales."),
    "krain2026": ("t", "hrdtk2026", {}, "lideres", "Presenta una base georreferenciada de 2 877 asesinatos de defensores de derechos humanos en el mundo entre 2014 y 2023.", R, "Datos-lista; Discusión", "Hay bases internacionales de asesinatos de defensores con las que se podría contrastar la lista."),
    "wesche2021": ("t", "jhrp2021", {}, "lideres", "Estudio cualitativo de la protección estatal a defensores en la transición colombiana y de por qué la violencia se vuelve sistémica.", R, "Intro", "Contexto de la violencia contra defensores en el posacuerdo."),
    "melo2021": ("t", "culturacientifica2021", {"volume": "19", "number": None}, "lideres", "Compara cifras de vulneraciones a líderes y defensores (2015-2019) según fuentes estatales y no estatales y discute sus definiciones.", R, "Datos-lista", "Las cifras de líderes asesinados cambian según la fuente y la definición de líder."),
    "fernandez2024": ("t", "fernandez2024", {"author": "Fern{\\'a}ndez Arbel{\\'a}ez, Olga Luc{\\'i}a and Mart{\\'i}nez Valois, Leisa Yohana"}, "lideres", "Estudio cualitativo que caracteriza a defensores y líderes asesinados en un departamento entre 2017 y 2022 a partir de registros y experiencias locales.", R, "Datos-lista", "Las caracterizaciones regionales usan registros de asesinatos de varias fuentes."),
    "cardenas2020": ("t", "cardenas2020", {}, "lideres", "Analiza cómo los congresistas colombianos trataron el tema de los líderes sociales en Twitter en los primeros cien días de un gobierno.", R, "B", "La agenda sobre líderes sociales tiene sesgo político (antecedente para el artículo B)."),
    "rozo2019": ("manual", None, None, "lideres", "Actualización a 2018 de la estimación por sistemas múltiples del total de líderes sociales asesinados.", "página de HRDAG", "Datos-lista; Captura-recaptura", "Serie de estimaciones del universo de líderes asesinados con varias listas."),
    # --- redes bipartitas y nulos
    "ulrich2009": ("n", "ulrich2009", {}, "redes", "Guía de las métricas de anidamiento y de los modelos nulos para evaluarlas.", R, "Red-nulo", "El anidamiento debe juzgarse contra un nulo apropiado; hay varias métricas y nulos."),
    "bascompte2003": ("n", "bascompte2003", {}, "redes", "Muestra que 52 redes mutualistas son muy anidadas: los especialistas interactúan con subconjuntos de lo que tocan los generalistas.", R, "Red-nulo", "Origen ecológico del anidamiento en redes bipartitas."),
    "gotelli2000": ("n", "gotelli2000", {}, "redes", "Compara nueve algoritmos de modelos nulos para matrices de presencia y ausencia, incluidos los de márgenes fijos, por sus errores tipo I y II.", R, "Red-nulo", "Fijar márgenes de filas y columnas es el nulo conservador estándar para matrices binarias."),
    "saracco2015": ("n", "saracco2015", {}, "redes", "Introduce el modelo de configuración bipartito (BiCM), que fija los grados en promedio, como nulo para redes bipartitas.", R, "Red-nulo", "El BiCM es la alternativa de grados promedio al nulo de márgenes exactos."),
    "saracco2017": ("n", "saracco2017", {}, "redes", "Usa el BiCM para validar estadísticamente las proyecciones de redes bipartitas.", R, "Red-nulo; Red-cercanía", "Las aristas de una proyección se validan contra un nulo que conserva los grados."),
    "straka2018": ("t", "cimini2018", {}, "redes", "Revisión de modelos nulos de entropía máxima para redes bipartitas.", M, "Red-nulo", "Revisión de nulos bipartitos de entropía máxima."),
    "neal2014": ("t", "neal2014", {}, "redes", "Métodos para extraer la red de relaciones significativas (backbone) de una proyección bipartita.", M, "Red-nulo; Red-cercanía", "La co-cobertura entre medios debe filtrarse contra un nulo antes de interpretarse."),
    "neal2021": ("n", "neal2021", {}, "redes", "Compara el modelo de secuencia de grados fija con alternativas más rápidas para extraer el backbone de proyecciones bipartitas.", R, "Red-nulo", "El nulo de grados fijos es la referencia; hay aproximaciones con costo menor."),
    "zweig2011": ("n", "zweig2011", {}, "redes", "Enfoque sistemático para proyectar grafos bipartitos a un modo con modelos nulos.", M, "Red-nulo", "Proyectar sin nulo infla la similitud entre nodos de alto grado."),
    "beckett2016": ("n", "beckett2016", {}, "redes", "Algoritmo (DIRTLPAwb+) para detectar comunidades en redes bipartitas ponderadas maximizando la modularidad.", R, "Red-cercanía", "Hay algoritmos de modularidad bipartita mejores que los genéricos."),
    "besag1989": ("n", "besag1989", {}, "redes", "Pruebas de Monte Carlo válidas cuando las réplicas nulas salen de una cadena de Markov iniciada en los datos.", R, "Red-nulo", "Los valores p con réplicas de una cadena (curveball) necesitan el esquema de Besag y Clifford."),
    "chen2005sis": ("n", "chen2005sis", {}, "redes", "Muestreo secuencial por importancia para tablas 0-1 con márgenes fijos, casi uniforme, para aproximar distribuciones nulas.", R, "Red-nulo", "Alternativa al curveball para muestrear matrices con márgenes fijos."),
    "hunter2008gof": ("n", "hunter2008gof", {}, "redes", "Propone evaluar modelos de red comparando estadísticos estructurales observados con los de redes simuladas del modelo ajustado.", R, "Modelos", "Un modelo se evalúa en estadísticos que no ajustó."),
    "fosdick2018": ("n", "fosdick2018", {}, "redes", "Aclara qué espacio de grafos y qué muestreo definen los modelos de configuración con secuencia de grados fija.", R, "Red-nulo", "Hay que declarar el espacio de matrices y el núcleo de transición del nulo."),
    "butts2003": ("n", "butts2003", {}, "redes", "Inferencia bayesiana de la red real a partir de informantes con error.", M, "Instrumento-validación; Discusión", "Existe literatura sobre redes medidas con error (informantes inexactos)."),
    "newman2018": ("c", "newman2018noisy", {}, "redes", "Estimar la estructura de una red a partir de mediciones ricas pero ruidosas.", M, "Instrumento-validación; Discusión", "El error de medición en aristas se puede modelar al inferir la red."),
    "young2020": ("n", "young2020", {}, "redes", "Método bayesiano para reconstruir redes a partir de datos observacionales poco fiables.", R, "Instrumento-validación; Discusión", "Propagar el error de las aristas a los estadísticos de red es posible con un modelo de medición."),
    "llopis2023": ("t", "ecology2023sampling", {}, "redes", "Evalúa cómo el muestreo incompleto y la resolución taxonómica alteran descriptores de redes bipartitas.", R, "Cifra-cotas; Red-nulo", "Los descriptores de redes bipartitas son sensibles al muestreo incompleto."),
    "mccullagh2000": ("n", "mccullagh2000", {}, "redes", "Muestra que el bootstrap ingenuo falla en arreglos intercambiables por filas y columnas y estudia alternativas.", R, "Red-cercanía; Modelos", "En un diseño cruzado víctima por medio el remuestreo debe respetar la estructura de filas y columnas."),
    "owen2007": ("n", "owen2007", {}, "redes", "Bootstrap de palomar para datos con efectos aleatorios cruzados muy desbalanceados.", R, "Red-cercanía; Modelos", "Remuestreo para diseños cruzados como la matriz víctima por medio."),
    # --- anotación con modelos de lenguaje
    "gilardi2023": ("n", "gilardi2023", {}, "llm", "En cuatro muestras de tuits y noticias, un modelo de lenguaje comercial de OpenAI supera a trabajadores de crowdsourcing en varias tareas de anotación.", R, "Instrumento-validación; B", "Los modelos de lenguaje anotan bien, pero su desempeño debe medirse contra codificación humana."),
    "ziems2024": ("n", "ziems2024", {}, "llm", "Hoja de ruta y evaluación de modelos de lenguaje como herramientas de anotación en ciencias sociales computacionales.", R, "Instrumento-validación; B", "El desempeño varía por tarea y no reemplaza la validación."),
    "heseltine2024": ("t", "heseltine2024", {}, "llm", "Compara la codificación de un modelo de lenguaje comercial de OpenAI (versión 4) con expertos humanos en textos políticos de cuatro países.", R, "Instrumento-validación", "Evidencia de acuerdo entre modelo y expertos en textos noticiosos, variable por tarea."),
    "pangakis2025": ("t", "pangakis2025", {}, "llm", "Replica 27 tareas de anotación de artículos publicados con un modelo de lenguaje comercial de OpenAI (versión 4) y propone un marco centrado en validar contra etiquetas humanas.", R, "Instrumento-validación", "La anotación automática requiere validación por tarea con muestra humana."),
    "barrie2026": ("t", "barrie2026", {}, "llm", "Propone una medida de estabilidad de las respuestas del modelo frente a variaciones del prompt.", R, "Instrumento-validación", "Hay que informar la estabilidad del adjudicador ante cambios de instrucción."),
    "baumann2025": ("t", "baumann2025", {}, "llm", "Muestra que las decisiones de configuración del modelo (modelo, prompt) pueden cambiar las conclusiones de análisis posteriores.", R, "Instrumento-validación", "Las elecciones de configuración del adjudicador deben fijarse y declararse antes de ver resultados."),
    "lin2026": ("t", "sscr2025llm", {}, "llm", "Marco para usar modelos de lenguaje en anotación de textos de movimientos sociales y reportar su validez y confiabilidad.", R, "Instrumento-validación", "Pauta de reporte de validez y confiabilidad para anotación con modelos."),
    "egami2023": ("t", "egami2023", {"booktitle": "Advances in Neural Information Processing Systems 36"}, "llm", "Algoritmo que combina etiquetas imperfectas de modelos de lenguaje con una muestra experta para inferencia insesgada.", R, "Instrumento-validación; Cifra-cotas", "Con una muestra humana aleatoria se puede corregir el sesgo de las etiquetas automáticas."),
    "angelopoulos2023": ("n", "angelopoulos2023", {}, "llm", "Inferencia impulsada por predicción: intervalos válidos combinando predicciones de aprendizaje automático con una muestra etiquetada.", R, "Instrumento-validación; Cifra-cotas", "Marco para propagar el error del clasificador a la cifra con una muestra de verificación."),
    "fong2021": ("n", "fong2021", {}, "llm", "Muestra el sesgo de usar predicciones de aprendizaje automático como covariables y propone corregirlo con una submuestra validada.", R, "Instrumento-validación; Modelos", "Usar etiquetas predichas como si fueran verdad sesga los modelos posteriores."),
    "grimmer2013": ("n", "grimmer2013", {}, "llm", "Guía de análisis automático de texto en ciencia política y su principio de validar siempre.", R, "B", "El análisis automático de texto exige validación (base del suplemento de texto)."),
    # --- comparaciones por pares y pruebas múltiples
    "abadie2023": ("manual", None, None, "pares", "Argumenta que los errores estándar por conglomerados se justifican por el diseño de muestreo o de asignación, no solo por la correlación dentro de grupos.", R, "Modelos; Red-cercanía", "Conglomerar por municipio o por hecho debe justificarse por el diseño."),
    "little2019": ("manual", None, None, "medicion", "Libro de referencia sobre análisis estadístico con datos faltantes (tercera edición).", M, "Cifra-cotas; Instrumento-validación", "Las celdas sin observar son datos faltantes cuyo mecanismo hay que declarar."),
    "turner2012": ("n", "turner2012", {"title": "{Bradley-Terry} models in {R}: The {BradleyTerry2} package"}, "pares", "Paquete de R para ajustar modelos de Bradley y Terry, con versiones estructuradas.", R, "Modelos", "Implementación de referencia del modelo de Bradley y Terry."),
    "westfall1993": ("manual", None, None, "pares", "Libro sobre ajustes de valores p por remuestreo en pruebas múltiples (mínimo p).", "ficha de la editorial y reseñas", "Red-nulo", "El ajuste de Westfall y Young por mínimo p controla la familia de contrastes."),
}

MANUAL = {
    "sommers2016": "@article{sommers2016,\n  author  = {Sommers, Zach},\n  title   = {Missing white woman syndrome: An empirical analysis of race and gender disparities in online news coverage of missing persons},\n  journal = {Journal of Criminal Law and Criminology},\n  volume  = {106},\n  number  = {2},\n  pages   = {275--314},\n  year    = {2016},\n  note    = {Metadatos de OpenAlex (registro del repositorio bepress/SSRN)}\n}\n",
    "zuckerman2019": "@article{zuckerman2019,\n  author  = {Zuckerman, Ethan and Matias, J. Nathan and Bhargava, Rahul and Bermejo, Fernando},\n  title   = {Whose death matters? {A} quantitative analysis of media attention to deaths of {Black} {Americans} in police confrontations, 2013-2016},\n  journal = {International Journal of Communication},\n  volume  = {13},\n  year    = {2019},\n  note    = {Metadatos de OpenAlex; sin DOI ni páginas en la ficha}\n}\n",
    "chermak1995": "@book{chermak1995,\n  author    = {Chermak, Steven M.},\n  title     = {Victims in the News: Crime and the {American} News Media},\n  publisher = {Westview Press},\n  address   = {Boulder},\n  year      = {1995}\n}\n",
    "butler2009": "@book{butler2009,\n  author    = {Butler, Judith},\n  title     = {Frames of War: When Is Life Grievable?},\n  publisher = {Verso},\n  address   = {Londres y Nueva York},\n  year      = {2009}\n}\n",
    "rozo2019": "@techreport{rozo2019,\n  author      = {Rozo {\\'A}ngel, Valentina and Ball, Patrick},\n  title       = {Killings of social movement leaders in {Colombia}: An estimation of the total population of victims. {Update} 2018},\n  institution = {Human Rights Data Analysis Group},\n  year        = {2019},\n  url         = {https://hrdag.org/colombia/}\n}\n",
    "westfall1993": "@book{westfall1993,\n  author    = {Westfall, Peter H. and Young, S. Stanley},\n  title     = {Resampling-Based Multiple Testing: Examples and Methods for p-Value Adjustment},\n  publisher = {John Wiley \\& Sons},\n  address   = {Nueva York},\n  year      = {1993}\n}\n",
}
MANUAL["abadie2023"] = "@article{abadie2023,\n  author  = {Abadie, Alberto and Athey, Susan and Imbens, Guido W. and Wooldridge, Jeffrey M.},\n  title   = {When should you adjust standard errors for clustering?},\n  journal = {The Quarterly Journal of Economics},\n  volume  = {138},\n  number  = {1},\n  pages   = {1--35},\n  year    = {2023},\n  doi     = {10.1093/qje/qjac038},\n  note    = {Crossref registra 2022 como a{\\~n}o de la versi{\\'o}n en l{\\'i}nea; volumen 138(1)}\n}\n"
MANUAL["little2019"] = "@book{little2019,\n  author    = {Little, Roderick J. A. and Rubin, Donald B.},\n  title     = {Statistical Analysis with Missing Data},\n  edition   = {Tercera},\n  publisher = {Wiley},\n  series    = {Wiley Series in Probability and Statistics},\n  year      = {2019},\n  doi       = {10.1002/9781119482260}\n}\n"
MANUAL_DOI = {"abadie2023": "10.1093/qje/qjac038", "little2019": "10.1002/9781119482260", "sommers2016": "", "zuckerman2019": "", "chermak1995": "", "butler2009": "", "rozo2019": "", "westfall1993": ""}

TIPOS = {"journal-article": "article", "book": "book", "monograph": "book", "edited-book": "book", "book-chapter": "incollection",
         "proceedings-article": "inproceedings", "posted-content": "misc", "preprint": "misc"}


def limpia(s):
    s = re.sub(r"<[^>]+>", "", s or "")
    s = " ".join(s.split()).replace("&amp;", "&")
    return s


PROPIOS = {"Galtung", "Ruge", "Colombia", "Colombian", "Gaza", "Israel", "Oct", "June", "Strip", "Africa", "African", "Casanare",
           "Monte", "Carlo", "Bayesian", "Bradley-Terry", "R", "BradleyTerry2", "ACLED", "UK", "HRD-TK", "World", "Trade", "Web",
           "Black", "Panther", "Party", "Americans", "American", "LLMs", "Syrian", "AI", "GDELT", "Cross-National"}


def protege(titulo):
    """La plantilla pasa los títulos a minúscula inicial: se protegen solo nombres propios y siglas."""
    todo_mayus = titulo.upper() == titulo
    if todo_mayus:
        titulo = titulo.lower()
        titulo = titulo[:1].upper() + titulo[1:]
    pals = titulo.split(" ")
    out = []
    for i, p in enumerate(pals):
        m = re.match(r"^([(\"'“]*)([\w\-]+)(.*)$", p)
        if i > 0 and m and not p.startswith("{"):
            nucleo = m.group(2)
            if nucleo in PROPIOS or (len(nucleo) >= 2 and nucleo.isupper()):
                p = m.group(1) + "{" + nucleo + "}" + m.group(3)
        out.append(p)
    return " ".join(out)


def esc(v):
    return re.sub(r"(?<!\\)&", r"\\&", v)


def entrada(clave, m, cambios, origen, k):
    tipo = TIPOS.get(m.get("tipo"), "article")
    if origen == "t" and k == "gaza2025arxiv":
        tipo = "misc"
    titulo = limpia(m.get("titulo"))
    sub = limpia(m.get("subtitulo"))
    if sub and sub.lower() not in titulo.lower():
        titulo = titulo + ": " + sub
    f = {}
    autores = m.get("autores") or []
    if autores:
        f["author"] = " and ".join((a[0] + ", " + a[1]).strip(", ") for a in autores)
    elif tipo == "book" and k == "seybolt2013":
        pass
    f["title"] = protege(titulo)
    rev = limpia(m.get("revista"))
    if tipo == "article":
        f["journal"] = rev
    elif tipo in ("incollection", "inproceedings"):
        f["booktitle"] = rev
    if m.get("editorial") and tipo in ("book", "incollection"):
        f["publisher"] = m["editorial"]
    if m.get("volumen"):
        f["volume"] = m["volumen"]
    if m.get("numero"):
        f["number"] = m["numero"]
    pag = m.get("paginas") or m.get("articulo")
    if pag:
        f["pages"] = pag.replace("-", "--") if re.match(r"^\d+-\d+$", pag) else pag
    f["year"] = str(m.get("anio_print") or m.get("anio_issued") or "")
    f["doi"] = m.get("doi")
    if tipo == "misc" and m.get("doi", "").startswith("10.48550"):
        f["howpublished"] = "arXiv"
    f.update(cambios)
    ancho = max(len(x) for x in f)
    f = {x: v for x, v in f.items() if v}
    ancho = max(len(x) for x in f)
    cuerpo = ",\n".join("  %s = {%s}" % (x.ljust(ancho), v if x in ("doi", "url") else esc(v)) for x, v in f.items())
    return "@%s{%s,\n%s\n}\n" % (tipo, clave, cuerpo), f.get("doi") or ""


def main():
    salida, filas = [], []
    for clave, (origen, k, cambios, tema, que, base, sec, frase) in N.items():
        if origen == "manual":
            txt, doi = MANUAL[clave], MANUAL_DOI[clave]
        else:
            m = meta(origen, k)
            if origen == "t" and k == "gaza2025arxiv":
                oa = TE[k]["openalex"]
                m = {"tipo": "preprint", "titulo": oa["titulo"], "autores": [(a.split()[-1], " ".join(a.split()[:-1])) for a in oa["autores"]],
                     "anio_issued": oa["anio"], "doi": "10.48550/arXiv.2510.06453"}
            if origen == "t" and k == "baumann2025":
                oa = TE[k]["openalex"]
                m = {"tipo": "preprint", "titulo": oa["titulo"], "autores": [(a.split()[-1], " ".join(a.split()[:-1])) for a in oa["autores"]],
                     "anio_issued": oa["anio"], "doi": "10.48550/arXiv.2509.08825"}
            txt, doi = entrada(clave, m, cambios, origen, k)
        salida.append(txt)
        filas.append([clave, tema, que, base, sec, frase, doi])
    open(os.path.join(T, "nuevas_verificadas.bib"), "w", encoding="utf-8").write("\n".join(salida))
    with open(os.path.join(DIR_BIB, "nuevas_referencias.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["clave", "tema", "que_dice", "base_de_la_frase", "seccion_del_articulo", "frase_que_sostiene", "doi"])
        w.writerows(filas)
    from collections import Counter
    print(len(salida), Counter(r[1] for r in filas))


if __name__ == "__main__":
    main()
