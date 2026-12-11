# instrumento.py: el instrumento de emparejamiento victima por medio de la v9, como modulo importable de funciones puras.
#
# Origen (copia literal de reglas y constantes, sin cambios de criterio):
#   - emparejamiento: propuestas/pruebas_v6/noticia/ronda2/scripts/03_emparejar_v2.py (piloto 2025), del que
#     pruebas_v9/A/ext2024/scripts/a02_generar.py genero a02_emparejar_2024.py cambiando solo rutas, anio y fechas;
#   - cobertura del archivo y tres estados: pruebas_v9/A/ext2024/scripts/a03_estados_2024.py.
# Ninguna funcion lee ni escribe archivos ni hace peticiones: los envoltorios (n02_emparejar.py, n03_estados.py) cargan las
# tablas, llaman a estas funciones y escriben las salidas. Asi se le pueden aplicar correcciones ("instrumento v10") y pruebas.
#
# Ventana de la nota: [t-3, t+21] dias. Solo se consideran notas con palabra de violencia en slug o titular.
# Reglas (de mas a menos especifica):
#   N (nombre): >= 2 tokens del nombre (clave fonetica: Darly~Darlis, Giovanny~Giovanni, Marco~Marcos) en slug o titular,
#       con al menos uno que no sea un nombre de pila comun (la palabra de violencia ya la exige el filtro previo).
#   P (municipio): municipio (o alias) + palabra de rol ampliada + violencia.
#   R (region): departamento o subregion (Catatumbo, norte del Cauca, Uraba, ...) + rol + violencia.
# Ambiguedad: una nota P o R que calza con varios casos (otras victimas del mismo lugar con la nota dentro de su ventana)
#   se asigna como CIERTA solo si la nota es colectiva y el numero que dice cubre a todos; si no, la celda queda INCIERTA.
# Celda: y=1 (alguna coincidencia cierta), y=0, incierta=1 (solo coincidencias ambiguas). observada: todos los dias de la
#   ventana bajados (solo medios con mapa diario).
import re, unicodedata, warnings
from types import SimpleNamespace as NS
import numpy as np, pandas as pd

warnings.filterwarnings("ignore", message="This pattern is interpreted as a regular expression")   # str.contains(VIOL) con grupos
VERSION = "v9 (piloto 03_emparejar_v2.py y a03_estados_2024.py, sin cambios)"
VENT = (-3, 21)
MEDIOS = {"espectador": "nacional", "caracol": "nacional", "infobae": "nacional", "blu": "nacional", "cambio": "nacional",
          "pulzo": "nacional", "heraldo": "regional", "vanguardia": "regional", "lasilla": "independiente",
          "las2orillas": "independiente", "colombiainforma": "alternativo", "verdadabierta": "alternativo"}
DIARIOS = {"espectador", "caracol", "infobae", "heraldo", "vanguardia"}
PART = {"de", "del", "la", "las", "los", "y", "san", "e"}
ROL = re.compile(r"\b(lider\w*|firmante\w*|excombatiente\w*|exguerriller\w*|desmovilizad\w*|reincorporad\w*|exfarc|defensor\w*|comuner\w*|comunal\w*|jac|indigena\w*|gobernador\w*|cabildo\w*|guardia|sindical\w*|campesin\w*|concejal\w*|exconcejal\w*|exalcalde\w*|edil\w*|junta|presidente\w*|presidenta|ambientalista\w*|docente\w*|profesor\w*|maestr\w*|pastor\w*|activista\w*|dirigente\w*|afro\w*|social\w*|reclamante\w*|mayor espiritual|medico tradicional|juez de paz)\b")
VIOL = re.compile(r"\b(asesin\w*|homicid\w*|mataron|matan|mato|crimen\w*|sicari\w*|atentado\w*|disparos|balea\w*|baleo|muert\w*|muere|murio|masacre\w*|ultim\w*|acribill\w*|cadaver|sin vida|hallan|encuentran|desaparec\w*|tiros|balas)\b")
PLURAL = re.compile(r"\b(lideres|lideresas|firmantes|excombatientes|comuneros|indigenas|campesinos|masacre\w*)\b")
NUM = {"dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7, "ocho": 8}
SUBREG = {  # subregiones citadas en titulares (municipio normalizado -> frases)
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


# ---------------------------------------------------------------- normalizacion
def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9 ]", " ", s); return re.sub(r"\s+", " ", s).strip()


def key(t):
    """Clave fonetica de un token normalizado."""
    t = t.replace("ll", "y"); t = re.sub(r"(?<!c)h", "", t); t = t.replace("v", "b").replace("z", "s").replace("y", "i")
    t = re.sub(r"c(?=[ei])", "s", t); t = re.sub(r"(.)\1+", r"\1", t)
    return t[:-1] if len(t) > 4 and t.endswith("s") else t


def texto(url, titulo):
    """Texto emparejable de una nota: ruta de la URL (sin dominio) mas titular, normalizado y con espacios en los bordes."""
    path = re.sub(r"^https?://[^/]+", "", str(url))
    return " " + norm(path.replace("-", " ").replace("_", " ").replace("/", " ") + " " + (titulo if isinstance(titulo, str) else "")) + " "


GIVENK = {key(g) for g in GIVEN}


def subregs(mun, dep):
    return [k for k, (d, lst) in SUBREG.items() if d == dep and f" {mun} " in f" {lst} "]


def tokens_nombre(nombre):
    return [key(t) for t in norm(nombre).split() if t not in PART and len(t) >= 3]


def dep_en(tx, dep):
    if dep == "cauca": tx = tx.replace(" valle del cauca ", " ").replace(" bajo cauca ", " ")
    if dep == "valle del cauca": return " valle del cauca " in tx or " valle " in tx
    if dep == "la guajira": return " guajira " in tx
    return f" {dep} " in tx


# ---------------------------------------------------------------- reglas sobre una nota
def regla_nombre(nomk, toks):
    """Regla N: al menos dos tokens distintos del nombre en la nota y al menos uno que no sea nombre de pila comun."""
    mt = [t for t in nomk if t in toks]
    return len(set(mt)) >= 2 and any(t not in GIVENK for t in mt)


def regla_lugar(tx, mun_n, dep_n, subreg):
    """Regla P (municipio o alias) o R (departamento o subregion); '' si no calza. Se aplica solo si la nota tiene rol."""
    if any(f" {a} " in tx for a in [mun_n] + ALIAS.get(mun_n, [])):
        return "P"
    if dep_en(tx, dep_n) or any(f" {s} " in tx for s in subreg):
        return "R"
    return ""


def numero_victimas(tx):
    """Numero de victimas que la nota dice cubrir: el mayor numeral escrito (dos a ocho), 2 si es plural colectivo, si no 1."""
    return max([v for k_, v in NUM.items() if f" {k_} " in tx] + [1 if not PLURAL.search(tx) else 2])


def en_ventana(fecha_nota, fechas_casos, vent=VENT):
    """Indices de casos cuya ventana [t+vent0, t+vent1] contiene la fecha de la nota (fechas en datetime64[D])."""
    d = np.datetime64(fecha_nota, "D")
    return np.flatnonzero((fechas_casos >= d - vent[1]) & (fechas_casos <= d - vent[0]))


# ---------------------------------------------------------------- casos y notas
def preparar_casos(casos):
    """casos: DataFrame con id_caso, nombre, fecha (datetime), municipio, departamento (ya filtrado al anio y sin duplicados).
    Devuelve una copia con mun_n, dep_n, subreg y nomk."""
    casos = casos.reset_index(drop=True).copy()
    casos["mun_n"] = casos.municipio.map(norm); casos["dep_n"] = casos.departamento.map(norm)
    casos.loc[casos.dep_n.str.startswith("bogota"), "dep_n"] = "bogota"
    casos["subreg"] = [subregs(m, d) for m, d in zip(casos.mun_n, casos.dep_n)]
    casos["nomk"] = [tokens_nombre(n) for n in casos.nombre]
    return casos


def notas_violencia(mapa, ini, fin):
    """Notas del mapa de un medio en [ini, fin] con palabra de violencia en ruta o titular (columnas url, fecha, titulo, tx)."""
    m = mapa.drop_duplicates("url").copy()
    m["fecha"] = pd.to_datetime(m.fecha, errors="coerce"); m = m.dropna(subset=["fecha"])
    m = m[(m.fecha >= str(ini)) & (m.fecha <= str(fin))].reset_index(drop=True)
    m["tx"] = [texto(u, t) for u, t in zip(m.url, m.titulo)]
    if len(m) == 0:   # mapa vacio (medio sin archivo en el periodo)
        return m.assign(tx=pd.Series(dtype=object))
    return m[m.tx.str.contains(VIOL)].reset_index(drop=True)


def dias_ok_de(dias_df):
    """Dias con mapa bajado (ultima peticion del dia con 200) de un medio diario; dias_df con columnas dia, code, n."""
    dd_ = dias_df.drop_duplicates("dia", keep="last")
    return set(pd.to_datetime(dd_[dd_.code.astype(str) == "200"].dia))


def coincidencias(notas, casos, vent=VENT):
    """Recorre las notas de un medio y devuelve {indice de caso: [(regla, cierta, url, titulo, demora_dias), ...]}."""
    fechas_c = casos.fecha.values.astype("datetime64[D]")
    CL = [NS(nomk=a, mun_n=b, dep_n=c_, subreg=d_, fecha=e_) for a, b, c_, d_, e_ in zip(casos.nomk, casos.mun_n, casos.dep_n, casos.subreg, casos.fecha)]
    hits = {}
    for r in notas.itertuples():
        tx = r.tx
        cand = en_ventana(r.fecha.date(), fechas_c, vent)
        if len(cand) == 0: continue
        toks = {key(t) for t in tx.split()}
        rol = bool(ROL.search(tx))
        loc = {}
        for i in cand:
            c = CL[i]
            if regla_nombre(c.nomk, toks):
                hits.setdefault(i, []).append(("N", True, r.url, r.titulo, int((r.fecha - c.fecha).days))); continue
            if not rol: continue
            g = regla_lugar(tx, c.mun_n, c.dep_n, c.subreg)
            if g:
                loc[i] = g
        if not loc: continue
        # ambiguedad: casos que calzan por lugar con la misma nota
        for regla in ("P", "R"):
            grp = [i for i, g in loc.items() if g == regla]
            if not grp: continue
            grp_all = [i for i in loc] if regla == "R" else grp   # una nota regional tambien puede ser de un caso que calza por municipio
            nnum = numero_victimas(tx)
            cierta = len(grp_all) == 1 or (len(grp_all) <= nnum)
            for i in grp:
                hits.setdefault(i, []).append((regla, cierta, r.url, r.titulo, int((r.fecha - CL[i].fecha).days)))
    return hits


def celdas_medio(casos, hits, medio, tipo, dias_ok=None, vent=VENT):
    """Celdas (una por caso) y evidencia (una por coincidencia) de un medio, con el formato de la v9."""
    celdas, evid = [], []
    for i, c in casos.iterrows():
        h = hits.get(i, [])
        y = int(any(x[1] for x in h)); inc = int(bool(h) and not y)
        best = next((g for g in ("N", "P", "R") if any(x[0] == g and x[1] for x in h)), (h[0][0] if h else ""))
        obs = 1 if dias_ok is None else int(all((c.fecha + pd.Timedelta(days=k)) in dias_ok for k in range(vent[0], vent[1] + 1)))
        dem = [x[4] for x in h if x[1]]
        celdas.append({"id_caso": c.id_caso, "medio": medio, "tipo_medio": tipo, "observada": obs, "y": y, "incierta": inc,
                       "regla": best, "n_notas": sum(x[1] for x in h), "demora_min": min(dem) if dem else np.nan})
        for x in h:
            evid.append({"id_caso": c.id_caso, "medio": medio, "regla": x[0], "cierta": int(x[1]), "url": x[2],
                         "titulo": x[3] if isinstance(x[3], str) else "", "demora_dias": x[4]})
    return celdas, evid


def emparejar(casos, mapas, dias, ini, fin, medios=MEDIOS, vent=VENT):
    """casos: salida de preparar_casos. mapas: {medio: DataFrame url, fecha, titulo}. dias: {medio: DataFrame dia, code, n}
    (solo medios diarios). Devuelve (celdas, evidencia, resumen por medio)."""
    celdas, evid, resumen = [], [], []
    for medio, tipo in medios.items():
        m = notas_violencia(mapas[medio], ini, fin)
        dias_ok = dias_ok_de(dias[medio]) if dias.get(medio) is not None else None
        hits = coincidencias(m, casos, vent)
        c, e = celdas_medio(casos, hits, medio, tipo, dias_ok, vent)
        celdas += c; evid += e
        resumen.append({"medio": medio, "notas_violencia": len(m), "celdas_y1": sum(x["y"] for x in c)})
    return pd.DataFrame(celdas), pd.DataFrame(evid), pd.DataFrame(resumen)


# ---------------------------------------------------------------- cobertura del archivo y tres estados (a03)
def cobertura_medio(medio, mapa, dias_df, DIAS):
    """Dias cubiertos por el archivo de un medio (reglas de a03_estados_2024.py):
    - mapas diarios: el dia cuenta si la ultima peticion dio 200 y trajo URL;
    - medios de alto volumen (mediana diaria >= 10): hueco si el dia tiene menos del 20 % de la mediana movil de 29 dias;
    - Pulzo: si su mapa mensual sigue truncado (125 URL o menos por mes, o mediana diaria menor que 10), nada cubierto;
    - mapa vacio: nada cubierto.
    Devuelve (ok, hueco, cnt) como Series indexadas por DIAS y una fila de resumen."""
    d = mapa.drop_duplicates("url"); f = pd.to_datetime(d.fecha, errors="coerce")
    cnt = f.value_counts().reindex(DIAS, fill_value=0)
    ok = pd.Series(True, index=DIAS)
    if medio in DIARIOS:
        dd = dias_df.drop_duplicates("dia", keep="last").copy()
        dd["dia"] = pd.to_datetime(dd.dia); s = dd.set_index("dia")
        ok = pd.Series([(x in s.index) and str(s.loc[x, "code"]) == "200" and s.loc[x, "n"] > 0 for x in DIAS], index=DIAS)
    med = cnt.rolling(29, center=True, min_periods=10).median()
    hueco = pd.Series(False, index=DIAS)
    if cnt.median() >= 10:
        hueco = (cnt < 0.2 * med) & (med >= 10)
    ok &= ~hueco
    por_mes = f[(f >= DIAS[0]) & (f <= DIAS[-1])].dt.to_period("M").value_counts()
    topado = medio == "pulzo" and (len(por_mes) == 0 or por_mes.max() <= 125 or cnt.median() < 10)
    if topado or len(d) == 0: ok[:] = False
    fila = {"medio": medio, "url_en_periodo": int(((f >= DIAS[0]) & (f <= DIAS[-1])).sum()), "url_mediana_diaria": float(cnt.median()),
            "primer_dia_cubierto": str(ok[ok].index.min().date()) if ok.any() else "", "ultimo_dia_cubierto": str(ok[ok].index.max().date()) if ok.any() else "",
            "dias_cubiertos": int(ok.sum()), "dias_periodo": len(DIAS), "dias_hueco_por_volumen": int(hueco.sum()),
            "url_con_fecha_posterior_al_periodo": int((f > DIAS[-1]).sum()), "max_url_por_mes": int(por_mes.max()) if len(por_mes) else 0}
    return ok, hueco, cnt, fila


def ventana_cubierta(ok, t, vent=VENT):
    """True si todos los dias de [t+vent0, t+vent1] estan cubiertos (dias fuera del periodo cuentan como no cubiertos)."""
    return bool(all(ok.get(x, False) for x in pd.date_range(t + pd.Timedelta(days=vent[0]), t + pd.Timedelta(days=vent[1]))))


def estado(obs_estricta, y, incierta):
    if not obs_estricta: return "nota en ventana incompleta" if y == 1 else "ventana no observada"
    if y == 1: return "nota localizada"
    if incierta == 1: return "lectura ambigua"
    return "ausencia en ventana cubierta"


def estados(cel, fechas, cubre, vent=VENT):
    """cel: celdas de emparejar(); fechas: Series id_caso -> fecha; cubre: {medio: Series ok}. Devuelve la tabla de tres
    estados con las columnas y el orden de celdas_tres_estados_2024.csv."""
    cel = cel.copy()
    cel["obs_estricta"] = [ventana_cubierta(cubre[m], fechas.loc[i], vent) for i, m in zip(cel.id_caso, cel.medio)]
    cel["estado"] = [estado(o, y, inc) for o, y, inc in zip(cel.obs_estricta, cel.y, cel.incierta)]
    cel["usable"] = cel.estado.isin(["nota localizada", "ausencia en ventana cubierta"]).astype(int)
    return cel[["id_caso", "medio", "tipo_medio", "y", "incierta", "regla", "observada", "obs_estricta", "estado", "usable", "n_notas", "demora_min"]]
