# instrumento.py: instrumento de emparejamiento víctima por medio, v9 y v10, en un solo módulo de funciones puras.
#
# modo="v9"  reproduce bit a bit la v9 (03_emparejar_v2.py de 2025, a02_emparejar_2024.py de 2024, V8 01_ventanas_observables.py
#            y a03_estados_2024.py). Sus piezas están copiadas sin cambiar la lógica (marcadas "copia v9").
# modo="v10" aplica las correcciones 1 a 11 del informe del instrumento (00_revision\construccion\instrumento\informe.md) y las
#            de la batería de pruebas (00_revision\construccion\pruebas\hallazgos.md, PRU-01 a PRU-12). Cada cambio lleva su id.
#
# Ninguna función lee ni escribe archivos ni hace peticiones, salvo la carga de dos tablas fijas al importar (municipios_v10.csv y
# nombres_pila_v10.txt, que escribe construir_municipios.py). Los envoltorios (correr.py) leen mapas y víctimas y escriben salidas.
import re, unicodedata, urllib.parse, pathlib, warnings
from types import SimpleNamespace as NS
import numpy as np, pandas as pd

warnings.filterwarnings("ignore", message="This pattern is interpreted as a regular expression")
AQUI = pathlib.Path(__file__).resolve().parent
VERSION = "instrumento v10 (27-nov-2026); modo v9 = copia fiel de la v9"
MODOS = ("v9", "v10")
VENT = (-3, 21)
VENT_PREVIA = (-30, -4)        # corrección 11 (INS-12): cobertura previa al deceso, variable aparte
MEDIOS = {"espectador": "nacional", "caracol": "nacional", "infobae": "nacional", "blu": "nacional", "cambio": "nacional",
          "pulzo": "nacional", "heraldo": "regional", "vanguardia": "regional", "lasilla": "independiente",
          "las2orillas": "independiente", "colombiainforma": "alternativo", "verdadabierta": "alternativo"}
DIARIOS = {"espectador", "caracol", "infobae", "heraldo", "vanguardia"}
LISTADOS_COMPLETOS = {"las2orillas", "colombiainforma", "verdadabierta"}   # listados WordPress (API en la v9, feeds en la fase 1)
RUTA_CON_FECHA = {"caracol", "infobae", "heraldo", "vanguardia"}          # Arc: /AAAA/MM/DD/ en la ruta, fecha local

# ===================================================================================================== constantes (copia v9)
PART = {"de", "del", "la", "las", "los", "y", "san", "e"}
ROL = re.compile(r"\b(lider\w*|firmante\w*|excombatiente\w*|exguerriller\w*|desmovilizad\w*|reincorporad\w*|exfarc|defensor\w*|comuner\w*|comunal\w*|jac|indigena\w*|gobernador\w*|cabildo\w*|guardia|sindical\w*|campesin\w*|concejal\w*|exconcejal\w*|exalcalde\w*|edil\w*|junta|presidente\w*|presidenta|ambientalista\w*|docente\w*|profesor\w*|maestr\w*|pastor\w*|activista\w*|dirigente\w*|afro\w*|social\w*|reclamante\w*|mayor espiritual|medico tradicional|juez de paz)\b")
VIOL = re.compile(r"\b(asesin\w*|homicid\w*|mataron|matan|mato|crimen\w*|sicari\w*|atentado\w*|disparos|balea\w*|baleo|muert\w*|muere|murio|masacre\w*|ultim\w*|acribill\w*|cadaver|sin vida|hallan|encuentran|desaparec\w*|tiros|balas)\b")
PLURAL = re.compile(r"\b(lideres|lideresas|firmantes|excombatientes|comuneros|indigenas|campesinos|masacre\w*)\b")
NUM = {"dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7, "ocho": 8}
SUBREG = {
    "catatumbo": ("norte de santander", "tibu teorama el tarra convencion hacari san calixto sardinata abrego ocana el carmen la playa"),
    "uraba": ("antioquia", "apartado turbo chigorodo carepa necocli arboletes san juan de uraba san pedro de uraba mutata"),
    "bajo cauca": ("antioquia", "caucasia el bagre zaragoza caceres nechi taraza"),
    "nordeste antioqueno": ("antioquia", "segovia remedios amalfi anori vegachi yali yolombo cisneros san roque santo domingo"),
    "norte de antioquia": ("antioquia", "ituango briceno valdivia toledo san andres de cuerquia yarumal campamento angostura"),
    "norte del cauca": ("cauca", "santander de quilichao caloto corinto toribio miranda jambalo suarez buenos aires caldono padilla puerto tejada villa rica guachene"),
    "sur del cauca": ("cauca", "argelia balboa patia mercaderes bolivar florencia sucre la vega almaguer"),
    "oriente del cauca": ("cauca", "inza paez totoro silvia"),
    "sur de bolivar": ("bolivar", "santa rosa del sur simiti morales arenal montecristo tiquisio san pablo cantagallo"),
    "montes de maria": ("bolivar", "el carmen de bolivar carmen de bolivar san jacinto maria la baja ovejas chalan colosó"),
    "norte del tolima": ("tolima", "herveo fresno mariquita libano falan casabianca villahermosa armero"),
    "sur del tolima": ("tolima", "chaparral planadas rioblanco ataco"),
    "magdalena medio": ("santander", "barrancabermeja puerto wilches sabana de torres yondo puerto berrio cimitarra"),
}
ALIAS = {"santander de quilichao": ["quilichao"], "san vicente del caguan": ["caguan"], "carmen de bolivar": ["el carmen de bolivar"],
         "valle del guamuez": ["la hormiga"], "bogota d c": ["bogota"], "santiago de cali": ["cali"]}
GIVEN = set("""maria ana luz rosa luisa carmen sandra nancy edna elizabeth gloria martha marta blanca diana yolanda claudia sonia esperanza
miriam ruth leidy yaneth janeth olga lucia patricia adriana beatriz alba aura carolina paola angela erika jenny karen marisol maribel nelly
omaira dora fanny flor isabel ines judith lilia ligia marleny mercedes nidia nubia piedad rocio sara viviana jose juan luis carlos jorge
pedro miguel william jhon john edwin edwar oscar hector ruben wilson nelson fabio alexander alejandro andres hernan hernando jaime javier
jesus julio manuel mario nestor ramon raul ricardo roberto rodrigo victor wilmer alfredo alberto alvaro antonio arley cesar cristian
daniel david dario diego eduardo efren elkin emilio enrique ernesto esteban felipe fernando francisco gabriel german gilberto gonzalo
guillermo gustavo henry hugo ivan jair jairo jhonatan jonathan leonardo marco mauricio milton orlando pablo rafael reinaldo rene samuel
sebastian sergio humberto ismael omar camilo angel""".split())


# ===================================================================================================== normalización
def norm_v9(s):  # copia v9 (03_emparejar_v2.py líneas 50 a 52)
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9 ]", " ", s); return re.sub(r"\s+", " ", s).strip()


def norm_v10(s):
    """PRU-01: los signos sin equivalente ASCII (rayas, apóstrofo tipográfico, espacio de ancho cero) separan palabras."""
    s = unicodedata.normalize("NFKD", str(s))
    s = "".join(ch if ord(ch) < 128 else ("" if unicodedata.combining(ch) else " ") for ch in s).lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", s)).strip()


def norm(s, modo="v10"):
    return norm_v9(s) if modo == "v9" else norm_v10(s)


def key(t):  # copia v9: clave fonética de un token normalizado
    t = t.replace("ll", "y"); t = re.sub(r"(?<!c)h", "", t); t = t.replace("v", "b").replace("z", "s").replace("y", "i")
    t = re.sub(r"c(?=[ei])", "s", t); t = re.sub(r"(.)\1+", r"\1", t)
    return t[:-1] if len(t) > 4 and t.endswith("s") else t


def texto_v9(url, titulo):  # copia v9 (líneas 57 a 59)
    path = re.sub(r"^https?://[^/]+", "", str(url))
    return " " + norm_v9(path.replace("-", " ").replace("_", " ").replace("/", " ") + " " + (titulo if isinstance(titulo, str) else "")) + " "


GIVENK = {key(g) for g in GIVEN}


# ===================================================================================================== URL (PRU-11, INS-20)
def url_canonica(url):
    """Sin esquema, 'www.', parámetros, fragmento, sufijo /amp ni barra final; %XX decodificado. Sirve para deduplicar."""
    p = urllib.parse.urlsplit(str(url).strip())
    host = p.netloc.lower()
    host = host[4:] if host.startswith("www.") else host
    path = urllib.parse.unquote(p.path)
    path = re.sub(r"/amp/?$", "/", path).rstrip("/")
    return host + path


def ruta(url):
    p = urllib.parse.urlsplit(str(url).strip())
    return re.sub(r"/amp/?$", "/", urllib.parse.unquote(p.path))


def slug(url):
    return ruta(url).rstrip("/").split("/")[-1]


def texto(url, titulo, modo="v10"):
    """Ruta de la URL más titular, normalizados (interfaz de la batería). v10: ruta decodificada, sin parámetros ni fragmento."""
    if modo == "v9": return texto_v9(url, titulo)
    return " " + norm_v10(ruta(url).replace("-", " ").replace("_", " ").replace("/", " ") + " " + (titulo if isinstance(titulo, str) else "")) + " "


def texto_emparejable(url, titulo, modo="v10"):
    """Texto en que se buscan nombre, rol, violencia y lugar. v10 (INS-07): solo el slug y el titular, nunca las carpetas."""
    if modo == "v9": return texto_v9(url, titulo)
    s = slug(url).replace("-", " ").replace("_", " ")
    return " " + norm_v10(s + " " + (titulo if isinstance(titulo, str) else "")) + " "


def segmentos(url, titulo):
    """Slug y titular por separado (para la contigüidad del nombre)."""
    return [norm_v10(slug(url).replace("-", " ").replace("_", " ")), norm_v10(titulo if isinstance(titulo, str) else "")]


# ===================================================================================================== fechas (INS-16, INS-18, PRU-02, PRU-12)
RX_RUTA = re.compile(r"/(20\d\d)/(\d\d)/(\d\d)/")


def fecha_ruta(url):
    m = RX_RUTA.search(str(url))
    if not m: return ""
    try: return str(pd.Timestamp(f"{m.group(1)}-{m.group(2)}-{m.group(3)}").date())
    except Exception: return ""


def a_bogota(marca):
    """Día en hora de Colombia de una marca ISO. Con zona se convierte; sin hora se toma tal cual; sin zona se supone local."""
    s = str(marca or "").strip()
    if not s or s.lower() == "nan": return ""
    if len(s) <= 10: return s[:10]
    try:
        t = pd.Timestamp(s)
    except Exception:
        return s[:10]
    if t.tzinfo is not None:
        t = t.tz_convert("America/Bogota")
    return str(t.date())


def _parse_urlset_v9(body):  # copia v9 (02_bajar_medios.py líneas 18 a 30), solo para fecha_de_mapa en modo v9
    import html
    filas = []
    for blk in re.findall(r"<url>(.*?)</url>", body, flags=re.S):
        loc = re.search(r"<loc>\s*(.*?)\s*</loc>", blk, re.S)
        lm = re.search(r"<lastmod>\s*(.*?)\s*</lastmod>", blk, re.S)
        pd_ = re.search(r"<news:publication_date>\s*(.*?)\s*</news:publication_date>", blk, re.S)
        ti = re.search(r"<news:title>\s*(.*?)\s*</news:title>", blk, re.S)
        if not loc: continue
        t = ti.group(1) if ti else ""
        t = re.sub(r"^<!\[CDATA\[(.*)\]\]>$", r"\1", t, flags=re.S)
        filas.append({"url": html.unescape(loc.group(1)), "fecha": (pd_ or lm).group(1)[:10] if (pd_ or lm) else "", "titulo": html.unescape(t)})
    return filas


def fecha_de_mapa(bloque, modo="v10"):
    """Fecha (AAAA-MM-DD) de una entrada <url> de un mapa. v10: publicación en hora de Bogotá; si solo hay lastmod, la fecha de la
    ruta /AAAA/MM/DD/ y, si no, el lastmod en hora de Bogotá (la fuente queda marcada aparte por resolver_fecha)."""
    if modo == "v9":
        f = _parse_urlset_v9("<url>" + bloque + "</url>")
        return f[0]["fecha"] if f else ""
    loc = re.search(r"<loc>\s*(.*?)\s*</loc>", bloque, re.S)
    pub = re.search(r"<news:publication_date>\s*(.*?)\s*</news:publication_date>", bloque, re.S)
    lm = re.search(r"<lastmod>\s*(.*?)\s*</lastmod>", bloque, re.S)
    if pub: return a_bogota(pub.group(1))
    fr = fecha_ruta(loc.group(1)) if loc else ""
    if fr: return fr
    return a_bogota(lm.group(1)) if lm else ""


def resolver_fecha(medio, url, fecha_mapa, publicacion="", fuente_mapa="", pieza="", publicado_pagina=""):
    """Fecha de la nota en hora de Bogotá y su fuente, en este orden: datePublished de la página leída (INS-18), publicación del
    mapa con zona, fecha de la ruta /AAAA/MM/DD/ (Arc), día pedido del mapa diario, fecha del mapa tal como se guardó."""
    if publicado_pagina and len(str(publicado_pagina)) >= 10:
        f = a_bogota(publicado_pagina)
        if f: return f, "pagina_datePublished"
    if publicacion and len(str(publicacion)) > 10:
        f = a_bogota(publicacion)
        if f: return f, "mapa_publicacion_bogota"
    fr = fecha_ruta(url) if medio in RUTA_CON_FECHA else ""
    if fr: return fr, "ruta"
    if pieza and re.fullmatch(r"\d{4}-\d\d-\d\d", str(pieza)) and medio in DIARIOS:
        return str(pieza), "dia_pedido"
    f = str(fecha_mapa or "")[:10]
    fm = str(fuente_mapa or "")
    fuente = "mapa_feed_bogota" if "feed" in fm else ("mapa_lastmod" if fm.startswith("lastmod") else ("mapa_publicacion" if fm.startswith("public") else "mapa"))
    return f, fuente


# ===================================================================================================== léxicos v10
# Corrección 8 (INS-10, PRU-08): léxico de muerte ampliado; "ultim*" sin "última hora"; se agregan exequias y sepelio (la nota del
# sepelio es nota de la muerte). A cambio N es más estricto (nombre contiguo o segundo ancla).
VIOL10 = re.compile(r"\b(asesin\w*|homicid\w*|feminicid\w*|mataron|matan|mato|matar\w*|crimen\w*|sicari\w*|atentado\w*|disparo\w*|balea\w*|baleo|muert\w*|muere|mueren|murio|fallec\w*|masacre\w*|ultim(?!a hora|as noticias|o minuto|a noticia|o momento)\w*|acribill\w*|cadaver\w*|sin vida|quitaron la vida|hallan|encuentran|desaparec\w*|tiros|balas|bala|ataque\w*|atacad\w*|atacan|emboscad\w*|tortur\w*|sepult\w*|sepelio\w*|exequias|velorio\w*|funeral\w*|velaton\w*)\b")
# Corrección 7 (INS-08, PRU-06): rol núcleo frente a genérico; "lider" ya no toma el verbo; trampas quitadas antes de buscar.
NUCLEO = re.compile(r"\b(lider|lideres|lideresa|lideresas|liderazgo\w*|firmante\w*|excombatiente\w*|exguerriller\w*|desmovilizad\w*|reincorporad\w*|exfarc|defensor|defensora|defensores|defensoras|comuner\w*|comunal\w*|jac|indigena\w*|cabildo\w*|sindical\w*|campesin\w*|ambientalista\w*|activista\w*|reclamante\w*|mayor espiritual|medico tradicional|juez de paz|guardia indigena|guardia campesina|guardia cimarrona|gobernador\w* indigena|presidente\w* (?:de (?:la )?)?(?:junta|jac|asociacion|cabildo|consejo comunitario))\b")
GENERICO = re.compile(r"\b(presidente\w*|presidenta|social\w*|junta|docente\w*|profesor\w*|maestr\w*|pastor\w*|guardia|afro\w*|concejal\w*|exconcejal\w*|exalcalde\w*|edil\w*|gobernador\w*|dirigente\w*)\b")
TRAMPAS_ROL = [r"presidente\w* (?:gustavo )?petro", r"presidente\w* de la republica", r"presidente\w* electo", r"redes sociales",
               r"seguridad social", r"junta directiva", r"junta militar", r"desarrollo social", r"protesta social", r"estallido social",
               r"inversion social", r"pacto social", r"programas? sociales?", r"prosperidad social", r"lider\w* del (?:clan|eln|grupo|frente|cartel|bloque)",
               r"cabecilla\w*"]
RX_TRAMPAS_ROL = re.compile(r"\b(?:" + "|".join(TRAMPAS_ROL) + r")\b")
# Corrección 6 (INS-09, PRU-07): número de víctimas solo pegado a un sustantivo de víctima; cifras de 2 a 8; masacre vale 3.
PERS = (r"(?:lideres|lideresas|firmantes|excombatientes|personas|hombres|mujeres|jovenes|muertos|muertas|campesinos|indigenas|"
        r"comuneros|victimas|cuerpos|asesinatos|defensores|defensoras|integrantes|miembros|hermanos|menores|ninos|adolescentes|"
        r"ambientalistas|sindicalistas|dirigentes|reincorporados|desmovilizados|exguerrilleros|civiles|comunales|sociales)")
RX_NUM_PAL = {v: re.compile(rf" {k} (?:\w+ )?{PERS} ") for k, v in NUM.items()}
RX_NUM_DIG = re.compile(rf" ([2-8]) (?:\w+ )?{PERS} ")
RX_MASACRE = re.compile(r"\bmasacre\w*\b")
PLURAL10 = re.compile(r"\b(lideres|lideresas|firmantes|excombatientes|comuneros|indigenas|campesinos|defensores|defensoras|ambientalistas)\b")
# Palabras comunes o lugares que, como apellido, no bastan sin contigüidad (PRU-03; lista de m02_impacto.py ampliada).
COMUNES = set("""paz cruz leon montana rosa flor luz campo blanco franco pena victoria sierra vega mora rico bueno alegria castillo torres duque
guerra valle rojas santos reyes rios montes prado nieves cordoba mosquera garzon toledo morales caceres suarez caldas bolivar sucre narino
marin ramos rey real leal salazar herrera parra rivera molina rocha pinto rubio""".split())
EXTRA_GIVEN = set("""alfonso yeison edgar julian ferney israel james didier robinson steven darwin emerson fredy freddy jhony johny yesid
yeferson jeferson jefferson wilmar arnulfo eliecer libardo hermes aldemar argemiro jose maria""".split())
PALABRAS_ALIAS = {"alias", "apodo", "conocido", "conocida"}


def _cargar_tablas():
    t = pd.read_csv(AQUI / "municipios_v10.csv", dtype=str, keep_default_na=False)
    pila = set()
    f = AQUI / "nombres_pila_v10.txt"
    if f.exists():
        pila = {l.strip() for l in f.read_text(encoding="utf-8").splitlines() if l.strip()}
    return t, pila


MUNICIPIOS, _PILA = _cargar_tablas()
GIVEN10 = GIVEN | EXTRA_GIVEN | _PILA
GIVENK10 = {key(g) for g in GIVEN10}
DEPS = sorted(set(MUNICIPIOS.dep_n))
MUN_DEPS = MUNICIPIOS.groupby("mun_n").dep_n.apply(set).to_dict()          # nombre -> departamentos donde existe
HOMONIMOS = {m for m, d in MUN_DEPS.items() if len(d) > 1}
LUGARES1 = {m for m in MUN_DEPS if " " not in m} | {d for d in DEPS if " " not in d}
COMUNESK = {key(w) for w in COMUNES | LUGARES1}
DEP_CANON = {"guajira": "la guajira", "la guiajira": "la guajira", "utumayo": "putumayo", "canton putumayo": "putumayo", "valle": "valle del cauca",
             "valle delcauca": "valle del cauca", "san andres isla": "san andres", "san andres y providencia": "san andres"}
# Formas de prensa (INS-14, PRU-04): nombre oficial, usual, pegado o separado.
PRENSA = {"san andres de tumaco": ["tumaco"], "tumaco": ["san andres de tumaco"], "san jose de cucuta": ["cucuta"], "santiago de cali": ["cali"],
          "bogota d c": ["bogota"], "bogota": ["bogota d c"], "san juan de pasto": ["pasto"], "cartagena de indias": ["cartagena"],
          "el carmen de bolivar": ["carmen de bolivar"], "carmen de bolivar": ["el carmen de bolivar"], "santa barbara de iscuande": ["iscuande"],
          "santa barbara iscuande": ["iscuande"], "el litoral del san juan": ["litoral del san juan", "litoral de san juan"],
          "litoral del san juan": ["litoral de san juan"], "vistahermosa": ["vista hermosa"], "vista hermosa": ["vistahermosa"],
          "villagarzon": ["villa garzon"], "villa garzon": ["villagarzon"], "valle del guamuez": ["la hormiga"], "san vicente del caguan": ["caguan"],
          "santander de quilichao": ["quilichao"], "puerto leguizamo": ["leguizamo"], "guadalajara de buga": ["buga"],
          "san sebastian de mariquita": ["mariquita"], "magui": ["magui payan"], "magui payan": ["magui"], "carmen del darien": ["el carmen del darien"],
          "el carmen del darien": ["carmen del darien"], "la jagua de ibirico": ["jagua de ibirico"], "santa cruz de mompox": ["mompox", "mompos"],
          "mompos": ["mompox"], "santiago de tolu": ["tolu"], "tolu": ["santiago de tolu"], "lopez de micay": ["lopez micay"], "lopez": ["lopez de micay"],
          "el charco": [], "olaya herrera": ["satinga"], "roberto payan": ["roberto payan"], "medio atrato": ["bete"], "alto baudo": ["pie de pato"],
          "mosquera": ["mosquera"], "puerto asis": [], "uribia": [], "san jose del guaviare": ["san jose del guaviare"]}
# Frases que contienen el nombre de un municipio sin ser ese municipio (PRU-04).
TRAMPAS_MUN = {"la union": ["union patriotica"], "bolivar": ["ciudad bolivar", "simon bolivar"], "buenos aires": ["buenos aires argentina"],
               "cordoba": ["cordoba argentina"], "la plata": ["rio de la plata"], "granada": ["granada espana"], "armenia": ["armenia quindio"]}
# Departamentos (corrección 5, INS-07, PRU-04): frases que los contienen sin serlo, y contexto exigido a los que son nombres o palabras.
DEP_TRAMPA = {"santander": ["norte de santander", "santander de quilichao"], "magdalena": ["magdalena medio", "rio magdalena", "maria magdalena"],
              "bolivar": ["ciudad bolivar", "simon bolivar", "el carmen de bolivar", "carmen de bolivar"],
              "cauca": ["valle del cauca", "bajo cauca", "rio cauca", "cauca antioqueno"], "narino": ["puerto narino", "antonio narino"],
              "sucre": ["antonio jose de sucre", "mariscal sucre"], "cordoba": ["cordoba argentina"], "caldas": ["francisco jose de caldas"],
              "cesar": ["san juan del cesar"], "antioquia": ["santa fe de antioquia"], "guaviare": [], "arauca": [], "meta": [], "choco": []}
DEP_CONTEXTO = {"meta": r" (?:departamento del|en el|del|el) meta ", "cesar": r" (?:departamento del|en el|del|el|en) cesar ",
                "cordoba": r" (?:departamento de|en|de|sur de|norte de) cordoba ", "caldas": r" (?:departamento de|en|de) caldas ",
                "sucre": r" (?:departamento de|en|de) sucre ", "bolivar": r" (?:departamento de|en|de|sur de|sur del) bolivar ",
                "valle del cauca": r" valle del cauca | vallecaucan\w* "}
GENTILICIO = {"antioquia": r" antioquen\w* ", "narino": r" narinense\w* ", "huila": r" huilense\w* ", "tolima": r" tolimense\w* ",
              "choco": r" chocoan\w* ", "putumayo": r" putumayense\w* ", "caqueta": r" caqueten\w* ", "casanare": r" casanaren\w* ",
              "arauca": r" araucan\w* ", "cauca": r" caucan[oa]s? "}
DEP_ES_MUNICIPIO = sorted(d for d in DEPS if d in MUN_DEPS and len(MUN_DEPS[d] - {d}) > 0)   # bolivar, sucre, cordoba, caldas, narino...
_RX_DEP_MUN = {d: re.compile(rf" {d} (?=(?:{'|'.join(re.escape(x) for x in DEPS if x != d)}) )") for d in DEP_ES_MUNICIPIO}
_RX_MUN_DEP = {d: re.compile(rf" (?:{'|'.join(re.escape(m) for m in sorted(MUNICIPIOS[MUNICIPIOS.dep_n == d].mun_n, key=len, reverse=True))}) {d} ")
               for d in DEP_CONTEXTO if d in DEPS and (MUNICIPIOS.dep_n == d).any()}
# Subregiones con varios departamentos (PRU-05), listas normalizadas.
SUBREG10 = {
    "catatumbo": [("norte de santander", "tibu teorama el tarra convencion hacari san calixto sardinata abrego ocana el carmen la playa")],
    "uraba": [("antioquia", "apartado turbo chigorodo carepa necocli arboletes san juan de uraba san pedro de uraba mutata"),
              ("choco", "acandi unguia riosucio carmen del darien belen de bajira")],
    "bajo cauca": [("antioquia", "caucasia el bagre zaragoza caceres nechi taraza")],
    "nordeste antioqueno": [("antioquia", "segovia remedios amalfi anori vegachi yali yolombo cisneros san roque santo domingo")],
    "norte de antioquia": [("antioquia", "ituango briceno valdivia toledo san andres de cuerquia yarumal campamento angostura")],
    "norte del cauca": [("cauca", "santander de quilichao caloto corinto toribio miranda jambalo suarez buenos aires caldono padilla puerto tejada villa rica guachene")],
    "sur del cauca": [("cauca", "argelia balboa patia mercaderes bolivar florencia sucre la vega almaguer")],
    "oriente del cauca": [("cauca", "inza paez totoro silvia")],
    "sur de bolivar": [("bolivar", "santa rosa del sur simiti morales arenal montecristo tiquisio san pablo cantagallo")],
    "montes de maria": [("bolivar", "el carmen de bolivar carmen de bolivar san jacinto maria la baja cordoba zambrano san juan nepomuceno"),
                        ("sucre", "ovejas chalan coloso morroa los palmitos san onofre toluviejo")],
    "norte del tolima": [("tolima", "herveo fresno mariquita libano falan casabianca villahermosa armero")],
    "sur del tolima": [("tolima", "chaparral planadas rioblanco ataco")],
    "magdalena medio": [("santander", "barrancabermeja puerto wilches sabana de torres cimitarra puerto parra landazuri"),
                        ("antioquia", "yondo puerto berrio puerto nare puerto triunfo"), ("bolivar", "cantagallo san pablo simiti")],
    "pacifico narinense": [("narino", "tumaco barbacoas el charco la tola magui roberto payan olaya herrera mosquera francisco pizarro santa barbara")],
    "bajo putumayo": [("putumayo", "puerto asis orito valle del guamuez san miguel puerto caicedo puerto guzman puerto leguizamo")],
}
# Hechos colectivos que la prensa cubre como crisis (revisión metodológica 2.a e I4). Atributo del hecho, no regla.
CRISIS = [{"id": "catatumbo_2025", "deps": {"norte de santander"}, "desde": "2025-01-15", "hasta": "2025-02-28"}]


def canon_dep(d):
    d = norm_v10(d)
    if d.startswith("bogota"): return "bogota"
    return DEP_CANON.get(d, d)


def subregs(mun, dep, modo="v10"):
    if modo == "v9":  # copia v9 (líneas 66 y 67)
        return [k for k, (d, lst) in SUBREG.items() if d == dep and f" {mun} " in f" {lst} "]
    return [k for k, pares in SUBREG10.items() if any(d == dep and f" {mun} " in f" {norm_v10(lst)} " for d, lst in pares)]


def dep_en(tx, dep):  # copia v9 (líneas 75 a 79)
    if dep == "cauca": tx = tx.replace(" valle del cauca ", " ").replace(" bajo cauca ", " ")
    if dep == "valle del cauca": return " valle del cauca " in tx or " valle " in tx
    if dep == "la guajira": return " guajira " in tx
    return f" {dep} " in tx


def deps_en(tx):
    """Departamentos que la nota nombra (v10): frases sin solapamiento, contexto para los que son también nombres o palabras,
    y el patrón 'municipio, departamento'."""
    t = tx
    for d in DEP_ES_MUNICIPIO:   # "Bolívar, Cauca": el municipio de otro departamento no es el departamento
        t = _RX_DEP_MUN[d].sub(" ", t)
    out = set()
    for d in DEPS:
        u = t
        for f in DEP_TRAMPA.get(d, []):
            u = u.replace(f" {f} ", " ")
        if d == "la guajira":
            ok = " guajira " in u
        elif d in DEP_CONTEXTO:
            ok = bool(re.search(DEP_CONTEXTO[d], u)) or (d in _RX_MUN_DEP and bool(_RX_MUN_DEP[d].search(u)))
        else:
            ok = f" {d} " in u
        if not ok and d in GENTILICIO:
            ok = bool(re.search(GENTILICIO[d], u))
        if ok: out.add(d)
    return out


def quitar(tx, frases):
    for f in frases:
        if f" {f} " in tx: tx = tx.replace(f" {f} ", " ")
    return tx


# ===================================================================================================== víctimas
def formas_municipio(mun_n, modo="v10"):
    if modo == "v9": return [mun_n] + ALIAS.get(mun_n, [])
    fs = [mun_n] + ALIAS.get(mun_n, []) + PRENSA.get(mun_n, [])
    fs += [k for d in (ALIAS, PRENSA) for k, vs in d.items() if mun_n in vs]   # forma oficial cuando la lista trae la usual
    p = mun_n.split()
    if len(p) >= 3 and p[0] in ("el", "la", "los", "las"): fs.append(" ".join(p[1:]))
    return list(dict.fromkeys(f for f in fs if f))


def trampas_municipio(formas):
    """Nombres de otros municipios (o frases) que contienen alguna forma del de la víctima: se quitan antes de buscarla."""
    out = set()
    for f in formas:
        out.update(TRAMPAS_MUN.get(f, []))
        for m in MUN_DEPS:
            if m not in formas and f" {f} " in f" {m} " and m != f:
                out.add(m)
        for k, vs in PRENSA.items():
            for v in [k] + vs:
                if v not in formas and f" {f} " in f" {v} ": out.add(v)
    return sorted(out, key=len, reverse=True)


def tokens_nombre(nombre, modo="v10"):
    if modo == "v9":
        return [key(t) for t in norm_v9(nombre).split() if t not in PART and len(t) >= 3]
    return [key(t) for t in norm_v10(nombre).split() if t not in PART and len(t) >= 3 and t not in PALABRAS_ALIAS]


def crisis_de(dep_n, fecha):
    for c in CRISIS:
        if dep_n in c["deps"] and pd.Timestamp(c["desde"]) <= fecha <= pd.Timestamp(c["hasta"]): return c["id"]
    return ""


def grupos_espacio_tiempo(dep, fechas, dias=3):
    """Agrupamiento simple: mismo departamento y a lo sumo `dias` entre víctimas consecutivas (I4 de la revisión metodológica)."""
    g = np.empty(len(dep), dtype=object)
    df = pd.DataFrame({"dep": dep, "f": pd.to_datetime(fechas)}).reset_index()
    for d, s in df.sort_values("f").groupby("dep"):
        k, prev = 0, None
        for i, f in zip(s["index"], s.f):
            if prev is not None and (f - prev).days > dias: k += 1
            g[i] = f"{d}|{k}"; prev = f
    return list(g)


def preparar_casos(casos, modo="v10"):
    """casos: DataFrame con nombre, municipio, departamento, fecha (y, si hay, id_caso, id_hecho). No modifica la entrada.
    Devuelve un objeto con la tabla preparada, las fechas en días y la lista de casos (CL) que usa el emparejamiento."""
    c = casos.copy().reset_index(drop=True)
    c["fecha"] = pd.to_datetime(c["fecha"])
    if "id_caso" not in c: c["id_caso"] = [f"c{i}" for i in range(len(c))]
    if modo == "v9":  # copia v9 (líneas 64 a 70)
        c["mun_n"] = c.municipio.map(norm_v9); c["dep_n"] = c.departamento.map(norm_v9)
        c.loc[c.dep_n.str.startswith("bogota"), "dep_n"] = "bogota"
        c["subreg"] = [subregs(m, d, "v9") for m, d in zip(c.mun_n, c.dep_n)]
        c["nomk"] = [tokens_nombre(n, "v9") for n in c.nombre]
        CL = [NS(nomk=a, mun_n=b, dep_n=c_, subreg=d_, fecha=e_) for a, b, c_, d_, e_ in zip(c.nomk, c.mun_n, c.dep_n, c.subreg, c.fecha)]
        return NS(casos=c, fechas_c=c.fecha.values.astype("datetime64[D]"), CL=CL, modo=modo)
    c["mun_n"] = c.municipio.map(norm_v10); c["dep_n"] = c.departamento.map(canon_dep)
    c["subreg"] = [subregs(m, d) for m, d in zip(c.mun_n, c.dep_n)]
    c["nomk"] = [tokens_nombre(n) for n in c.nombre]
    c["formas"] = [formas_municipio(m) for m in c.mun_n]
    c["trampas"] = [trampas_municipio(f) for f in c.formas]
    c["homonimo"] = [bool(set(f) & HOMONIMOS) or (m in DEPS and m != d) for f, m, d in zip(c.formas, c.mun_n, c.dep_n)]
    if "id_hecho" in c and c.id_hecho.notna().all():
        c["hecho"] = c.id_hecho.astype(str)
    else:
        c["hecho"] = [f"{f.date()}|{m}|{d}" for f, m, d in zip(c.fecha, c.mun_n, c.dep_n)]
    c["crisis"] = [crisis_de(d, f) for d, f in zip(c.dep_n, c.fecha)]
    c["detalle"] = [[norm_v10(x) for x in str(v).split(";") if norm_v10(x)] if isinstance(v, str) else [] for v in
                    (c["lugar_detalle"] if "lugar_detalle" in c else [None] * len(c))]   # barrio, vereda o corregimiento, si la lista lo trae
    c["grupo_et"] = grupos_espacio_tiempo(c.dep_n.values, c.fecha.values)
    c["tam_grupo_et"] = c.groupby("grupo_et").id_caso.transform("size")
    CL = [NS(i=i, nomk=r.nomk, nomset=set(r.nomk), fuertes=set(r.nomk) - GIVENK10, mun_n=r.mun_n, dep_n=r.dep_n, subreg=r.subreg,
             formas=r.formas, trampas=r.trampas, homonimo=r.homonimo, hecho=r.hecho, fecha=r.fecha, detalle=r.detalle) for i, r in enumerate(c.itertuples())]
    return NS(casos=c, fechas_c=c.fecha.values.astype("datetime64[D]"), CL=CL, modo=modo)


def info_caso(prep, i):
    c = prep.CL[i]
    return {"nomk": list(c.nomk), "mun_n": c.mun_n, "dep_n": c.dep_n, "subreg": list(c.subreg)}


# ===================================================================================================== reglas v10 sobre una nota
def _corridas(segs, nomset):
    """Corridas de tokens contiguos (sin partículas ni tokens de menos de 3 letras) que son tokens del nombre."""
    out = []
    for s in segs:
        run = []
        for w in s.split():
            if w in PART or len(w) < 3: continue
            k = key(w)
            if k in nomset: run.append(k)
            else:
                if run: out.append(run)
                run = []
        if run: out.append(run)
    return out


def municipio_en(tx, c):
    t = quitar(tx, c.trampas)
    return any(f" {f} " in t for f in c.formas)


def regla_nombre_v10(c, toks, segs, tx, nucleo):
    """Corrección 8 y PRU-03: dos tokens distintos del nombre, uno que no sea de pila, y además el nombre escrito como secuencia
    (contiguo en el slug o el titular) o un segundo ancla (rol núcleo o municipio de la víctima) con un apellido que no sea
    palabra común ni lugar."""
    mt = {t for t in c.nomk if t in toks}
    if len(mt) < 2 or not (mt - GIVENK10): return False
    for run in _corridas(segs, c.nomset):
        if len(set(run)) >= 2 and set(run) - GIVENK10: return True
    if (mt - GIVENK10) <= COMUNESK: return False
    return bool(nucleo) or municipio_en(tx, c)


def lugar_v10(tx, c, deps):
    """P o R con su motivo de duda (corrección 5): '' cierta por lugar; 'otro_departamento'; 'homonimo_sin_departamento'."""
    t = quitar(tx, c.trampas)
    if any(f" {f} " in t for f in c.formas):
        if deps and c.dep_n not in deps: return "P", "otro_departamento"
        if c.homonimo and c.dep_n not in deps: return "P", "homonimo_sin_departamento"
        return "P", ""
    if c.dep_n in deps or any(f" {s} " in tx for s in c.subreg):
        return "R", ""
    return "", ""


def numero_victimas(tx, modo="v10"):
    if modo == "v9":
        return max([v for k_, v in NUM.items() if f" {k_} " in tx] + [1 if not PLURAL.search(tx) else 2])
    ns = [v for v, rx in RX_NUM_PAL.items() if rx.search(tx)] + [int(x) for x in RX_NUM_DIG.findall(tx)]
    if RX_MASACRE.search(tx): ns.append(3)
    return max(ns + [2 if PLURAL10.search(tx) else 1])


def apellido_raro(c, toks, frec, umbral):
    """Corrección 11 (INS-15): un solo token fuerte del nombre, raro en los mapas del año (frecuencia documental < umbral)."""
    if frec is None: return False
    f = [t for t in c.fuertes if t in toks and t not in COMUNESK]
    return len(f) == 1 and len({t for t in c.nomk if t in toks}) == 1 and frec.get(f[0], 0) < umbral


# ===================================================================================================== emparejamiento
def _nota_v9(r, fechas_c, CL, hits):  # copia v9 (líneas 93 a 121; los dos `continue` pasan a `return`)
        tx = r.tx; d = np.datetime64(r.fecha.date(), "D")
        cand = np.flatnonzero((fechas_c >= d - 21) & (fechas_c <= d + 3))
        if len(cand) == 0: return
        toks = {key(t) for t in tx.split()}
        rol = bool(ROL.search(tx))
        loc = {}
        for i in cand:
            c = CL[i]
            mt = [t for t in c.nomk if t in toks]
            if len(set(mt)) >= 2 and any(t not in GIVENK for t in mt):
                hits.setdefault(i, []).append(("N", True, r.url, r.titulo, int((r.fecha - c.fecha).days))); continue
            if not rol: continue
            if any(f" {a} " in tx for a in [c.mun_n] + ALIAS.get(c.mun_n, [])):
                loc[i] = "P"
            elif dep_en(tx, c.dep_n) or any(f" {s} " in tx for s in c.subreg):
                loc[i] = "R"
        if not loc: return
        for regla in ("P", "R"):
            grp = [i for i, g in loc.items() if g == regla]
            if not grp: continue
            if regla == "R":
                grp_all = [i for i in loc]
            else:
                grp_all = grp
            nnum = max([v for k_, v in NUM.items() if f" {k_} " in tx] + [1 if not PLURAL.search(tx) else 2])
            cierta = len(grp_all) == 1 or (len(grp_all) <= nnum)
            for i in grp:
                hits.setdefault(i, []).append((regla, cierta, r.url, r.titulo, int((r.fecha - CL[i].fecha).days)))


def _nota_v10(r, prep, out, vent, extras, frec, umbral_raro, margen, margen_antes=0):
    tx = r.tx; d = np.datetime64(r.fecha.date(), "D"); fc = prep.fechas_c; CL = prep.CL
    cand = np.flatnonzero((fc >= d - vent[1]) & (fc <= d - vent[0]))
    prev = np.flatnonzero((fc >= d - VENT_PREVIA[1]) & (fc <= d - VENT_PREVIA[0])) if extras else []
    tarde = np.flatnonzero((fc >= d - vent[1] - margen) & (fc < d - vent[1])) if margen > 0 else []
    if margen_antes > 0:   # fecha a un día (UTC o día pedido): la nota pudo caer en t-3 aunque el mapa diga t-4
        tarde = np.concatenate([tarde, np.flatnonzero((fc > d - vent[0]) & (fc <= d - vent[0] + margen_antes))]).astype(int)
    if len(cand) == 0 and len(prev) == 0 and len(tarde) == 0: return
    segs = segmentos(r.url, r.titulo)
    toks = {key(t) for t in tx.split()}
    txr = RX_TRAMPAS_ROL.sub(" ", tx)
    nucleo = NUCLEO.search(txr); gen = GENERICO.search(txr)
    deps = None
    extra = dict(url=r.url, titulo=r.titulo, url_c=r.url_c, fecha=r.fecha, fuente_fecha=r.fuente_fecha)

    def dem(i): return int((r.fecha - CL[i].fecha).days)
    for i in prev:
        if regla_nombre_v10(CL[i], toks, segs, tx, nucleo):
            out["previas"].append(dict(extra, i=i, motivo="N_cobertura_previa", demora=dem(i)))
    for i in tarde:   # fecha poco fiable justo fuera de la ventana: la nota pudo publicarse dentro (INS-16, INS-18)
        c = CL[i]
        if regla_nombre_v10(c, toks, segs, tx, nucleo) or ((nucleo or gen) and municipio_en(tx, c)):
            out["extras"].append(dict(extra, i=i, motivo="fecha_por_confirmar", demora=dem(i)))
    loc, nset = {}, []
    for i in cand:
        c = CL[i]
        if regla_nombre_v10(c, toks, segs, tx, nucleo):
            out["hits"].setdefault(i, []).append(NS(regla="N", cierta=True, motivo="", url=r.url, titulo=r.titulo, demora=dem(i), url_c=r.url_c,
                                                    fuente_fecha=r.fuente_fecha, rol="nucleo" if nucleo else ("generico" if gen else "")))
            nset.append(i); continue
        if deps is None: deps = deps_en(tx)
        if not (nucleo or gen):
            if extras and municipio_en(tx, c) and not (deps and c.dep_n not in deps):
                out["extras"].append(dict(extra, i=i, motivo="violencia_municipio_sin_rol", demora=dem(i)))
            continue
        g, mot = lugar_v10(tx, c, deps)
        if g:
            if not nucleo: mot = mot or "rol_generico"
            loc[i] = (g, mot)
        elif extras and apellido_raro(c, toks, frec, umbral_raro):
            out["extras"].append(dict(extra, i=i, motivo="apellido_raro_rol_violencia", demora=dem(i)))
    if not loc: return
    nnum = numero_victimas(tx)
    hechos_n = {CL[j].hecho for j in nset}
    comp = {i for i in loc if CL[i].hecho in hechos_n}     # compañeros de hecho de una víctima nombrada
    for regla in ("P", "R"):
        grp = [i for i, (g, _) in loc.items() if g == regla]
        if not grp: continue
        base = list(loc) if regla == "R" else grp
        grupo = [i for i in base if i not in comp] + nset   # corrección 6 (INS-06): las nombradas cuentan en la ambigüedad
        for i in grp:
            mot = loc[i][1]
            if i in comp:
                cierta = mot == ""
            else:
                cierta = mot == "" and (len(grupo) == 1 or len(grupo) <= nnum)
                if not cierta and not mot: mot = "nombra_a_otra_victima" if nset else "varias_victimas"
            out["hits"].setdefault(i, []).append(NS(regla=regla, cierta=cierta, motivo=mot, url=r.url, titulo=r.titulo, demora=dem(i),
                                                    url_c=r.url_c, fuente_fecha=r.fuente_fecha, rol="nucleo" if nucleo else "generico"))


def preparar_notas(notas, modo="v10", filtro_violencia=True):
    """notas: DataFrame con url, fecha y titulo (y, si hay, fuente_fecha). Deduplica (v9 por URL exacta; v10 por URL canónica,
    con la fecha más antigua), calcula el texto y aplica el filtro de violencia."""
    m = notas.copy()
    if modo == "v9":
        m = m.drop_duplicates("url")
        m["fecha"] = pd.to_datetime(m.fecha, errors="coerce"); m = m.dropna(subset=["fecha"]).reset_index(drop=True)
        if len(m) == 0: return m.assign(tx=pd.Series(dtype=object))
        m["tx"] = [texto_v9(u, t) for u, t in zip(m.url, m.titulo)]
        return m[m.tx.str.contains(VIOL)].reset_index(drop=True) if filtro_violencia else m
    m["fecha"] = pd.to_datetime(m.fecha, errors="coerce"); m = m.dropna(subset=["fecha"])
    if "fuente_fecha" not in m: m["fuente_fecha"] = ""
    m["url_c"] = [url_canonica(u) for u in m.url]
    m = m.sort_values("fecha", kind="stable").drop_duplicates("url_c").reset_index(drop=True)
    if len(m) == 0: return m.assign(tx=pd.Series(dtype=object))
    m["tx"] = [texto_emparejable(u, t) for u, t in zip(m.url, m.titulo)]
    return m[m.tx.str.contains(VIOL10)].reset_index(drop=True) if filtro_violencia else m


def emparejar_medio(notas, prep, vent=VENT, extras=False, frec=None, umbral_raro=0.0, margen_lastmod=0, ya_preparadas=False):
    """Recorre las notas de un medio. v9: devuelve {i: [(regla, cierta, url, titulo, demora)]}. v10: devuelve un dict con
    'hits' {i: [NS]}, 'extras' (candidatas a lectura que no son coincidencias) y 'previas' (cobertura previa al deceso)."""
    m = notas if ya_preparadas else preparar_notas(notas, prep.modo)
    if prep.modo == "v9":
        hits = {}
        for r in m.itertuples():
            _nota_v9(r, prep.fechas_c, prep.CL, hits)
        return hits
    out = {"hits": {}, "extras": [], "previas": []}
    margenes = m["margen"].values if "margen" in m else np.full(len(m), margen_lastmod)
    antes = m["margen_antes"].values if "margen_antes" in m else np.zeros(len(m))
    for r, mg, ma in zip(m.itertuples(), margenes, antes):
        _nota_v10(r, prep, out, vent, extras, frec, umbral_raro, int(mg), int(ma))
    return out


def emparejar(notas, prep, filtro_violencia=True):
    """Interfaz de la batería: {i: [(regla, cierta, url, titulo, demora)]}."""
    m = preparar_notas(notas, prep.modo, filtro_violencia)
    if len(m) == 0: return {}
    r = emparejar_medio(m, prep, ya_preparadas=True)
    if prep.modo == "v9": return r
    return {i: [(h.regla, h.cierta, h.url, h.titulo, h.demora) for h in hs] for i, hs in r["hits"].items()}


# ===================================================================================================== celda y estados
def _celda_v9(h, c, dias_ok, id_caso="", medio="", tipo=""):  # copia v9 (líneas 125 a 129)
        y = int(any(x[1] for x in h)); inc = int(bool(h) and not y)
        best = next((g for g in ("N", "P", "R") if any(x[0] == g and x[1] for x in h)), (h[0][0] if h else ""))
        obs = 1 if dias_ok is None else int(all((c.fecha + pd.Timedelta(days=k)) in dias_ok for k in range(VENT[0], VENT[1] + 1)))
        dem = [x[4] for x in h if x[1]]
        return {"id_caso": id_caso, "medio": medio, "tipo_medio": tipo, "observada": obs, "y": y, "incierta": inc,
                "regla": best, "n_notas": sum(x[1] for x in h), "demora_min": min(dem) if dem else np.nan}


def resumir_celda(h, fecha_caso, dias_ok=None, modo="v10", id_caso="", medio="", tipo=""):
    """h: coincidencias de una víctima en un medio (tuplas o NS). Devuelve y, incierta, regla, n_notas, demora_min, observada y,
    en v10, y_np (cierta por N o P), solo_R y n_candidatas (URL canónicas distintas)."""
    h = [(x.regla, x.cierta, x.url, x.titulo, x.demora) if isinstance(x, NS) else tuple(x) for x in h]
    c = NS(fecha=pd.Timestamp(fecha_caso))
    if modo == "v9": return _celda_v9(h, c, dias_ok, id_caso, medio, tipo)
    ciertas = [x for x in h if x[1]]
    y = int(bool(ciertas)); inc = int(bool(h) and not y)
    best = next((g for g in ("N", "P", "R") if any(x[0] == g for x in ciertas)), (h[0][0] if h else ""))
    obs = 1 if dias_ok is None else int(all((c.fecha + pd.Timedelta(days=k)) in dias_ok for k in range(VENT[0], VENT[1] + 1)))
    dem = [x[4] for x in ciertas]
    y_np = int(any(x[0] in "NP" for x in ciertas))
    return {"id_caso": id_caso, "medio": medio, "tipo_medio": tipo, "observada": obs, "y": y, "incierta": inc, "regla": best,
            "n_notas": len({url_canonica(x[2]) for x in ciertas}), "demora_min": min(dem) if dem else np.nan,
            "y_np": y_np, "solo_R": int(y == 1 and y_np == 0), "n_candidatas": len({url_canonica(x[2]) for x in h})}


def estado_celda(obs_estricta, y, incierta, solo_R=False):
    """Estado del instrumento. Los seis primeros son los de la v9 (a03 y V8 01). v10 (corrección 7): una celda cuyo único positivo es
    de la regla R es 'positivo R por leer', no 'nota localizada'."""
    if not obs_estricta: return "nota en ventana incompleta" if y == 1 else "ventana no observada"
    if y == 1: return "positivo R por leer" if solo_R else "nota localizada"
    if incierta == 1: return "lectura ambigua"
    return "ausencia en ventana cubierta"


def ventana_cubierta(ok, t, a=VENT[0], b=VENT[1]):
    """ok: Serie booleana por día. Copia de la lógica de a03 y V8 01 (días fuera del periodo cuentan como no cubiertos)."""
    t = pd.Timestamp(t)
    return bool(all(ok.get(x, False) for x in pd.date_range(t + pd.Timedelta(days=a), t + pd.Timedelta(days=b))))


def estado_laultima(y, incierta, cubierta_ventana=True, modo="v10"):
    if modo == "v9":  # copia v9 (a13b línea 27): no mira la cobertura
        return "nota localizada" if y == 1 else "lectura ambigua" if incierta == 1 else "ausencia en ventana cubierta"
    return estado_celda(cubierta_ventana, y, incierta)   # PRU-12


# ===================================================================================================== cobertura del archivo
def cobertura(medio, fechas, DIAS, dias_df=None, modo="v10", variante="a03", inicio_listado=None, dias_fallidos=()):
    """Días cubiertos por el archivo de un medio. fechas: fechas (una por URL distinta) del mapa. dias_df: dia, code, n (diarios).
    modo v9, variante 'a03' (2024) o 'v8' (2025): reglas copiadas. modo v10 (corrección 9, INS-19): hueco por volumen contra la
    mediana del mismo día de la semana; listados completos exentos de la regla de volumen (un día sin notas en un medio que publica
    poco no es un hueco), cubiertos desde `inicio_listado` (inicio de lo pedido) salvo los `dias_fallidos` (piezas sin respuesta 200)."""
    f = pd.to_datetime(pd.Series(fechas), errors="coerce")
    cnt = f.value_counts().reindex(DIAS, fill_value=0)
    ok = pd.Series(True, index=DIAS)
    if medio in DIARIOS and dias_df is not None:
        dd = dias_df.drop_duplicates("dia", keep="last").copy(); dd["dia"] = pd.to_datetime(dd.dia); s = dd.set_index("dia")
        ok = pd.Series([(x in s.index) and str(s.loc[x, "code"]) == "200" and s.loc[x, "n"] > 0 for x in DIAS], index=DIAS)
    if modo == "v9" and variante == "v8" and medio in LISTADOS_COMPLETOS:
        ok &= DIAS >= pd.Timestamp("2025-01-01")
    hueco = pd.Series(False, index=DIAS)
    if modo == "v9":
        med = cnt.rolling(29, center=True, min_periods=10).median()
        if cnt.median() >= 10:
            hueco = (cnt < 0.2 * med) & (med >= 10)
    elif medio not in LISTADOS_COMPLETOS:
        medw = pd.Series(np.nan, index=DIAS)
        for w in range(7):
            s = cnt[cnt.index.dayofweek == w]
            medw[s.index] = s.rolling(9, center=True, min_periods=4).median().values
        if cnt.median() >= 10:
            hueco = (cnt < 0.2 * medw) & (medw >= 10)
    else:
        if inicio_listado is not None: ok &= DIAS >= pd.Timestamp(inicio_listado)
        if len(dias_fallidos): ok &= ~DIAS.isin(pd.to_datetime(list(dias_fallidos)))
    ok &= ~hueco
    if modo == "v9" and variante == "v8":
        if medio == "pulzo": ok[:] = False
    else:
        por_mes = f[(f >= DIAS[0]) & (f <= DIAS[-1])].dt.to_period("M").value_counts()
        topado = medio == "pulzo" and (len(por_mes) == 0 or por_mes.max() <= 125 or cnt.median() < 10)
        if topado or len(f) == 0: ok[:] = False
    return ok, hueco, cnt


# ===================================================================================================== búsqueda ampliada (v10)
# regla del protocolo tras la validación empírica (VAL-02, VAL-04): para cada celda, notas del medio en la ventana
# con una palabra de muerte o violencia ampliada en el slug o el titular Y un ancla de la víctima, sin exigir rol. No son
# coincidencias del instrumento ni dan y: son candidatas a leer, y la víctima solo cuenta si su nombre está en el CUERPO
# (confirmar_por_cuerpo). Anclas, de más a menos específica (prioridad): 1 apellido de la víctima; 2 municipio, o barrio, vereda o
# corregimiento si la lista lo trae (columna lugar_detalle); 3 rol núcleo sin ningún lugar nombrado; 4 otro oficio de la lista ampliada
# (periodista, funcionario, consejero, comerciante...) sin ningún lugar nombrado; 5 departamento o subregión sin otro municipio
# nombrado. Una nota que nombra otro departamento y no el de la víctima no es candidata.
VIOL_AMPLIA = re.compile(VIOL10.pattern[:-3] + r"|impact\w*|hallad\w*|cuerpo\w*|armas? de fuego|quien era|in memoriam|homenaje\w*|luto|victima\w*)\b")
OFICIOS = re.compile(r"\b(periodista\w*|locutor\w*|comunicador\w*|reporter\w*|funcionari\w*|consejer\w*|rector\w*|voluntari\w*|comerciante\w*|"
                     r"docente\w*|profesor\w*|maestr[oa]s?|concejal\w*|exconcejal\w*|edil\w*|alcalde\w*|exalcalde\w*|personer\w*|inspector\w*|"
                     r"presidente\w*|presidenta|gobernador\w*|pastor\w*|sacerdote\w*|medico\w*|enfermer\w*|abogad\w*|guia\w*|mototaxista\w*|"
                     r"conductor\w*|transportador\w*|tendero\w*|agricultor\w*|minero\w*|pescador\w*|artista\w*|musico\w*|deportista\w*|"
                     r"estudiante\w*|trabajador\w*|contratista\w*|gestor\w*|promotor\w*|veedor\w*|sindicalista\w*|lider\w*|firmante\w*|"
                     r"excombatiente\w*|indigena\w*|campesin\w*|comuner\w*|comunal\w*|defensor\w*|activista\w*|ambientalista\w*|dirigente\w*)\b")
_MUN_COMUNES = {"colombia", "la paz", "granada", "florida", "la union", "la victoria", "providencia", "palestina", "candelaria", "santiago",
                "belen", "venecia", "armenia", "concordia", "cerrito", "libano", "union", "esperanza", "la esperanza", "porvenir", "el retorno",
                "betania", "nueva granada", "san juan", "san pedro", "san jose", "san luis", "san martin", "san carlos", "san antonio", "santa maria",
                "la vega", "la plata", "el banco", "buenos aires", "la merced", "el paso", "puerto rico", "agua de dios", "valle", "ricaurte"}
_MUN_TODOS = sorted({m for m in MUN_DEPS if m not in _MUN_COMUNES and len(m) >= 4 and m not in GIVEN10}, key=len, reverse=True)
RX_MUNICIPIOS = re.compile(r" (" + "|".join(re.escape(m) for m in _MUN_TODOS) + r") ")


def municipios_en(tx):
    """Municipios (de la tabla) nombrados en el texto, sin los que son palabras comunes."""
    out, pos = set(), 0
    while True:
        m = RX_MUNICIPIOS.search(tx, pos)
        if not m: return out
        out.add(m.group(1)); pos = m.end() - 1


def anclas_ampliada(tx, c, deps, muns, toks):
    """Anclas de la víctima c en una nota (slug y titular normalizados). Devuelve lista de (prioridad, ancla)."""
    if deps and c.dep_n not in deps: return []
    out = []
    if [t for t in c.fuertes if t in toks and t not in COMUNESK and len(t) >= 4]: out.append((1, "apellido"))
    t = quitar(tx, c.trampas)
    propio = any(f" {f} " in t for f in c.formas)
    if propio: out.append((2, "municipio"))
    if [d for d in getattr(c, "detalle", []) if d and f" {d} " in tx]: out.append((2, "lugar_detalle"))
    otros = {m for m in muns if m not in c.formas and m not in deps and not any(f" {m} " in f" {f} " for f in c.formas)}
    if not propio and not otros:
        txr = RX_TRAMPAS_ROL.sub(" ", tx)
        if NUCLEO.search(txr): out.append((3, "rol_nucleo"))
        if any(not NUCLEO.search(f" {m.group(1)} ") for m in OFICIOS.finditer(txr)): out.append((4, "oficio"))
        if c.dep_n in deps or any(f" {s} " in tx for s in c.subreg): out.append((5, "departamento_o_subregion"))
    return out


def buscar_ampliada(notas, prep, vent=VENT, ya=None):
    """notas: salida de preparar_notas(..., filtro_violencia=False). ya: {(i, url_canonica)} ya candidatas en la primera pasada.
    Devuelve una lista de dicts (i, url, url_c, titulo, fecha, fuente_fecha, demora, prioridad, anclas, ventana_corta)."""
    ya = ya or set(); out = []; fc = prep.fechas_c; CL = prep.CL
    m = notas[notas.tx.str.contains(VIOL_AMPLIA)] if len(notas) else notas
    for r in m.itertuples():
        d = np.datetime64(r.fecha.date(), "D")
        cand = np.flatnonzero((fc >= d - vent[1]) & (fc <= d - vent[0]))
        if len(cand) == 0: continue
        tx = r.tx; toks = {key(w) for w in tx.split()}
        deps = deps_en(tx); muns = municipios_en(tx)
        for i in cand:
            if (i, r.url_c) in ya: continue
            a = anclas_ampliada(tx, CL[i], deps, muns, toks)
            if a:
                dem = int((r.fecha - CL[i].fecha).days)
                out.append(dict(i=i, url=r.url, url_c=r.url_c, titulo=r.titulo, fecha=r.fecha, fuente_fecha=r.fuente_fecha, demora=dem,
                                prioridad=min(p for p, _ in a), anclas=";".join(sorted({x for _, x in a})), ventana_corta=int(-1 <= dem <= 5)))
    return out


def confirmar_por_cuerpo(cuerpo, nombre, municipio="", rol_palabras=None, fecha_hecho=None, fecha_nota=None, umbral=85):
    """Triaje automático del cuerpo de una candidata (no es verdad: la verdad la da la lectura codificada).
    'nombre': dos tokens distintos del nombre (uno que no sea de pila) en el cuerpo, con coincidencia aproximada por token (misma clave
    fonética o razón de rapidfuzz >= umbral entre claves) y a no más de cuatro palabras uno de otro: sugerencia '1' para el codificador.
    'identifica_sin_nombre': municipio, fecha de la nota a -1..+3 días del hecho y palabra de rol, sin nombre: sugerencia 'X' (nunca 1
    sin nombre). 'no': sugerencia '0'."""
    from rapidfuzz import fuzz
    pal = norm_v10(cuerpo).split()
    nom = list(dict.fromkeys(t for t in norm_v10(nombre).split() if t not in PART and len(t) >= 3 and t not in PALABRAS_ALIAS))
    pos = {}; kn = {t: key(t) for t in nom}
    for k, w in enumerate(pal):
        if len(w) < 3: continue
        kw = key(w)
        for t in nom:
            if w == t or kw == kn[t] or (abs(len(w) - len(t)) <= 2 and fuzz.ratio(kw, kn[t]) >= umbral):
                pos.setdefault(t, []).append(k)
    hallados = [t for t in nom if t in pos]
    for f in [t for t in hallados if key(t) not in GIVENK10]:
        for k in pos[f]:
            cerca = [j for t in hallados if t != f for j in pos[t] if abs(k - j) <= 4]
            if cerca:
                return {"resultado": "nombre", "sugerencia": "1", "forma": " ".join(pal[min(cerca + [k]):max(cerca + [k]) + 1])}
    tx = " " + " ".join(pal) + " "
    mun = norm_v10(municipio)
    lugar = bool(mun) and f" {mun} " in tx
    rol = bool(NUCLEO.search(tx) or (rol_palabras and any(f" {norm_v10(p)} " in tx for p in rol_palabras)))
    fecha_ok = True
    if fecha_hecho is not None and fecha_nota is not None:
        fecha_ok = -1 <= (pd.Timestamp(fecha_nota) - pd.Timestamp(fecha_hecho)).days <= 3
    if lugar and rol and fecha_ok:
        return {"resultado": "identifica_sin_nombre", "sugerencia": "X", "forma": ""}
    return {"resultado": "no", "sugerencia": "0", "forma": ""}


# ===================================================================================================== contrato de salida
COLS_CELDAS = ["id_caso", "medio", "tipo_medio", "anio", "y", "y_np", "solo_R", "incierta", "regla", "n_notas", "n_candidatas_instrumento",
               "n_candidatas_extra", "n_candidatas", "n_ampliadas", "n_ampliadas_p12", "n_previas", "extra_sin_rol_saturada", "demora_min", "obs_estricta", "estado_instrumento", "usable_instrumento",
               "hecho", "crisis", "grupo_et", "tam_grupo_et", "fecha_confiable_medio", "modo"]
COLS_EVIDENCIA = ["id_caso", "medio", "anio", "url", "url_canonica", "regla", "cierta", "motivo", "rol", "tipo", "fecha", "fuente_fecha",
                  "demora_dias", "prioridad_ampliada", "ventana_corta", "titulo"]
