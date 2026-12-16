"""Auditoría de lo que contiene el repositorio antes de compartirlo.

Uso:
    python auditar.py --nombres RUTA_A_LISTA_DE_NOMBRES.csv [--detalle]

La lista de nombres no está en el repositorio: se pasa como argumento y solo se lee. Debe ser un CSV con una columna
cuyo nombre contenga «nombre». El guion recorre todos los archivos versionables (excluye .git y resultados/cache) y
cuenta, por tipo de hallazgo:

  nombres        combinaciones de tres palabras de un nombre de la lista (sin tildes, en minúscula) que aparecen
                 seguidas en el texto de un archivo
  url_nota       direcciones de los dominios de los medios con una ruta que parece de nota (no la raíz, ni robots.txt,
                 ni índices de mapas del sitio)
  correo         direcciones de correo electrónico
  clave          cadenas con forma de clave, token o contraseña
  ruta_usuario   rutas con la carpeta de usuario de Windows o rutas de máquina con letra de unidad
  local          archivos con LOCAL en el nombre
  palabra        palabras vetadas por la guía de estilo del repositorio
  modelo_id      identificadores de modelos de lenguaje fuera de los lugares permitidos
  robots_terceros  palabras de la lista o correos dentro de los robots.txt guardados: son texto de los sitios, que se
                 conserva tal cual con su huella; se cuentan aparte y no hacen fallar la auditoría

Sale con código 1 si hay algún hallazgo. Con --detalle imprime archivo, línea y tipo (nunca el texto del nombre).
"""
import argparse
import csv
import itertools
import pathlib
import re
import subprocess
import sys
import unicodedata

RAIZ = pathlib.Path(__file__).resolve().parent
EXCLUIR_DIRS = {".git", "__pycache__"}
EXCLUIR_RUTAS = {("resultados", "cache")}
BINARIOS = {".rds", ".png", ".pdf", ".jpg", ".jpeg", ".gif", ".zip", ".gz", ".pyc", ".xlsx", ".docx", ".parquet",
            ".mp4", ".mp3"}

DOMINIOS_MEDIOS = [
    "bluradio.com", "caracol.com.co", "elespectador.com", "elheraldo.co", "vanguardia.com", "cambiocolombia.com",
    "infobae.com", "lasillavacia.com", "las2orillas.co", "colombiainforma.info", "verdadabierta.com", "pulzo.com",
    "laopinion.com", "elcolombiano.com", "eltiempo.com", "semana.com", "elpais.com.co", "lapatria.com",
    "elnuevosiglo.com.co", "eluniversal.com.co", "noticiascaracol.com", "rcnradio.com", "wradio.com.co",
    "choco7dias.com", "laopinion.co", "elmeridiano.co", "diariodelsur.com.co", "elcolombiano.com", "hsbnoticias.com",
    "lanacion.com.co", "extra.com.co", "q-hubo.com", "teleantioquia.co", "canal1.com.co", "colombia.as.com",
]

PALABRAS = [
    r"claude", r"anthropic", r"fable", r"sonnet", r"haiku", r"kimi", r"chatgpt", r"gpt", r"codex", r"copilot",
    r"subagentes?", r"asistentes?", r"encargos?", r"rondas?", r"coordinaci[oó]n",
    r"(?<!iniciar )(?<!inicia )(?<!inicie )(?<!inicio de )(?<!galletas de )sesi[oó]n(es)?", r"talleres?", r"profesor(es|a)?(?!\\)", r"(?<!con )(?<!sin )(?<!lleva )(?<!ningún )agentes?(?! de usuario)(?!_de_usuario)(?! expl)",
    r"frentes?(?= de trabajo)", r"el curso", r"del curso", r"curso de redes",
]
PAL_RE = re.compile(r"(?<![A-Za-z0-9_áéíóúñ])(" + "|".join(PALABRAS) + r")(?![A-Za-z0-9_áéíóúñ])", re.I)
TANDA_RE = re.compile(r"(?<![A-Za-z0-9])(S\d{1,2}[AB]?(?![A-Za-z0-9_])|R[12](?![A-Za-z0-9])|S\d{1,2}_(?![0-9]))")
MODELO_ID_RE = re.compile(r"claude-(opus|fable|sonnet|haiku)-[0-9-]+", re.I)
CORREO_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
CLAVE_RE = re.compile(
    r"(api[_-]?key|secret|token|password|contrase[nñ]a|bearer)\s*[:=]\s*['\"][A-Za-z0-9_\-./+]{12,}['\"]"
    r"|sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|xox[bp]-[A-Za-z0-9-]{10,}", re.I)
# carpeta de usuario de Windows o ruta de máquina: letra de unidad seguida de Maestria, proyecto o escritorio
USUARIO_RE = re.compile(r"Users[/\\]+[A-Za-z]|(?<![A-Za-z])[A-Za-z]:[/\\]{1,2}(Maestria|proyecto|escritorio)", re.I)
URL_RE = re.compile(r"https?://[^\s\"'<>)\]}]+", re.I)

# lugares donde los identificadores de modelo están permitidos (ver METODO.md, sección del instrumento)
PERMITIDO_MODELO = {"METODO.md"}
PERMITIDO_MODELO_SUFIJOS = ("datos/base/pares_v10.csv",)
# la guía de estilo y este guion nombran las palabras vetadas para poder buscarlas
EXENTOS_PALABRA = {"auditar.py", "verificar_red.py", "construir_laboratorio_texto.py"}
# el rótulo de tanda se busca en la prosa, no en nombres de variable ni en tablas
PROSA = {".md", ".tex", ".txt"}
# documentos ya entregados, con huella propia: no se reescriben
CONGELADOS = ("articulo/anteriores/",)
# la declaración de cada documento (artículo y documento extendido) y el párrafo de la introducción del artículo que
# presenta a los lectores automáticos son los únicos lugares donde se nombran las herramientas de inteligencia
# artificial; las demás palabras vetadas siguen vetadas allí
DECLARACION = {"s5_declaraciones.tex", "p8_declaraciones.tex", "s1_introduccion.tex"}
PALABRAS_IA = {"claude", "anthropic", "fable", "codex", "kimi", "asistentes", "asistente", "chatgpt", "gpt"}
# correos de autores de terceros dentro de estilos bibliográficos
TERCEROS = {".bst"}


VACIAS = {"de", "del", "la", "las", "los", "el", "y", "san", "santa"}


def normaliza(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9ñ ]+", " ", s.lower())


def cargar_nombres(ruta):
    combos = set()
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        r = csv.DictReader(f)
        cols = [c for c in r.fieldnames if "nombre" in c.lower()]
        if not cols:
            sys.exit("la lista de nombres no tiene una columna con «nombre»")
        for fila in r:
            for c in cols:
                t = [w for w in normaliza(fila[c] or "").split() if len(w) > 1 and w not in VACIAS]
                if len(t) >= 3:
                    for cb in itertools.combinations(t, 3):
                        combos.add(" ".join(cb))
    return combos


# Única nota enlazada a propósito: un balance de cifras de Indepaz que no trata de una víctima en particular.
NOTAS_ADMITIDAS = {"https://www.lasillavacia.com/en-vivo/indepaz-45-lideres-sociales-asesinados-en-primeros-100-dias-de-abelardo"}


def url_de_nota(u):
    if u.rstrip("/") in NOTAS_ADMITIDAS:
        return False
    m = re.match(r"https?://(?:www\.|web\.archive\.org/web/[^/]+/(?:https?://)?(?:www\.)?)?([^/]+)(/.*)?", u, re.I)
    if not m:
        return False
    dom, ruta = m.group(1).lower(), (m.group(2) or "/")
    if "web.archive.org" in u.lower():
        inner = re.search(r"web\.archive\.org/web/[^/]+/(?:https?://)?(?:www\.)?([^/]+)(/.*)?", u, re.I)
        if inner:
            dom, ruta = inner.group(1).lower(), inner.group(2) or "/"
    if not any(dom == d or dom.endswith("." + d) for d in DOMINIOS_MEDIOS):
        return False
    ruta = ruta.split("?")[0].rstrip("/")
    if ruta in ("", "/robots.txt") or re.search(r"sitemap|\.xml(\.gz)?$|/feed/?$|/rss|outboundfeeds|ficticia|ejemplo", u, re.I):
        return False
    seg = [s for s in ruta.split("/") if s]
    if not seg:
        return False
    ult = seg[-1]
    return ult.count("-") >= 3 or bool(re.search(r"\d{5,}", ult)) or len(seg) >= 3


def versionables():
    """Archivos que git versionaría (seguidos o nuevos no ignorados); None si git no está disponible."""
    try:
        r = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=RAIZ,
                           capture_output=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return None
    return sorted({RAIZ / x for x in r.stdout.decode("utf-8").split("\0") if x})


def archivos():
    lista = versionables()
    for p in lista if lista is not None else sorted(RAIZ.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(RAIZ)
        if any(part in EXCLUIR_DIRS for part in rel.parts):
            continue
        if any(rel.parts[: len(e)] == e for e in EXCLUIR_RUTAS):
            continue
        yield p, rel


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nombres", required=True)
    ap.add_argument("--detalle", action="store_true")
    a = ap.parse_args()
    combos = cargar_nombres(a.nombres)
    cuenta = {k: 0 for k in ["nombres", "url_nota", "correo", "clave", "ruta_usuario", "local", "palabra",
                             "tanda_en_ruta", "modelo_id", "modelo_id_permitido", "robots_terceros"]}
    detalle = []
    n_arch = 0
    for p, rel in archivos():
        n_arch += 1
        srel = rel.as_posix()
        robots = "robots" in rel.parts
        if "LOCAL" in p.name:
            cuenta["local"] += 1
            detalle.append((srel, 0, "local"))
        for parte in rel.parts:
            if TANDA_RE.search(parte) or PAL_RE.search(parte):
                cuenta["tanda_en_ruta"] += 1
                detalle.append((srel, 0, "tanda_en_ruta"))
                break
        if p.suffix.lower() in BINARIOS:
            continue
        try:
            texto = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            texto = p.read_text(encoding="latin-1")
        for i, linea in enumerate(texto.splitlines(), 1):
            ln = normaliza(linea)
            if combos:
                toks = [w for w in ln.split() if w not in VACIAS]
                if len(toks) >= 3:
                    for j in range(len(toks) - 2):
                        if " ".join(toks[j:j + 3]) in combos:
                            cuenta["nombres"] += 1
                            detalle.append((srel, i, "nombres"))
                            break
            for u in URL_RE.findall(linea):
                if url_de_nota(u):
                    cuenta["url_nota"] += 1
                    detalle.append((srel, i, "url_nota"))
            for c in CORREO_RE.findall(linea):
                if not re.search(r"@(example|ejemplo)\.", c, re.I):
                    k = "robots_terceros" if (robots or p.suffix.lower() in TERCEROS) else "correo"
                    cuenta[k] += 1
                    detalle.append((srel, i, k))
            if CLAVE_RE.search(linea):
                cuenta["clave"] += 1
                detalle.append((srel, i, "clave"))
            if USUARIO_RE.search(linea):
                cuenta["ruta_usuario"] += 1
                detalle.append((srel, i, "ruta_usuario"))
            mids = MODELO_ID_RE.findall(linea)
            lin_sin_id = MODELO_ID_RE.sub(" ", linea)
            if mids:
                permitido = (p.name in PERMITIDO_MODELO or srel.endswith(PERMITIDO_MODELO_SUFIJOS)
                             or "--modelo" in linea or "modelo_adjudicador" in linea)
                k = "modelo_id_permitido" if permitido else "modelo_id"
                cuenta[k] += len(mids)
                detalle.append((srel, i, k))
            if p.name not in EXENTOS_PALABRA and not srel.startswith(CONGELADOS):
                for m in PAL_RE.finditer(lin_sin_id):
                    if p.name in DECLARACION and m.group(1).lower() in PALABRAS_IA:
                        continue
                    k = "robots_terceros" if robots else "palabra"
                    cuenta[k] += 1
                    detalle.append((srel, i, k + ":" + m.group(1).lower()))
                if TANDA_RE.search(lin_sin_id) and p.suffix.lower() in PROSA:
                    cuenta["palabra"] += 1
                    detalle.append((srel, i, "palabra:rotulo_de_tanda"))
    print(f"archivos revisados: {n_arch}; combinaciones de nombres cargadas: {len(combos)}")
    for k, v in cuenta.items():
        print(f"{k:22s} {v}")
    if a.detalle:
        for d in detalle:
            print(*d, sep="\t")
    malos = sum(v for k, v in cuenta.items() if k not in ("modelo_id_permitido", "robots_terceros"))
    return 1 if malos else 0


if __name__ == "__main__":
    sys.exit(main())
