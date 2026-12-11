# reglas_v9.py: reglas de derivacion de la v9 copiadas sin cambios (para no importar scripts que corren al importarse ni
# comun.py de la v9, que carga torch). Origen de cada bloque:
#   sector, FEM, MAS, EXC_M, sexo, dep_code, coord (base), hav, capitales: propuestas/pruebas_v6/noticia/ronda2/scripts/01_casos.py
#   REGION, grp, norm: propuestas/pruebas_v9/A/scripts/comun.py
#   inic: propuestas/pruebas_v9/A/scripts/05_exportar_base.py y ext2024/scripts/a07_apilar.py
#   ventana electoral 2026 (2025-11-08 a 2026-06-21) y figura publica ("Uribe Turbay"): 01_casos.py y 05_exportar_base.py
# Lo unico nuevo esta marcado con "NUEVO (fase 1)": un segundo paso de geocodificacion con alias, solo para filas que la regla
# de la v9 no ubica, y la generalizacion de la ventana electoral a 2018 y 2022.
import re, io, math, zipfile, difflib, unicodedata
import numpy as np, pandas as pd


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", s)).strip()


REGION = {"cauca": "Suroccidente", "narino": "Suroccidente", "valle del cauca": "Suroccidente",
          "antioquia": "Antioquia y Chocó", "choco": "Antioquia y Chocó",
          "norte de santander": "Nororiente", "santander": "Nororiente", "arauca": "Nororiente",
          "bolivar": "Caribe", "atlantico": "Caribe", "magdalena": "Caribe", "la guajira": "Caribe", "sucre": "Caribe",
          "cesar": "Caribe", "cordoba": "Caribe"}  # el resto: "Centro, sur y oriente"


def grp(s):
    return {"comunal": "comunal", "comunitario": "comunal", "indigena": "indigena", "campesino": "campesino_amb",
            "ambiental": "campesino_amb", "politico": "politico", "sindical": "sindical", "firmante": "firmante"}.get(s, "otros")


def sector(s):
    s = norm(s)
    if s == "firmante": return "firmante"
    for k, v in [("indigena", "indigena"), ("afro", "afro"), ("campesin", "campesino"), ("reclamante", "campesino"),
                 ("agrari", "campesino"), ("comunal", "comunal"), ("comunitari", "comunitario"), ("sindical", "sindical"),
                 ("ambient", "ambiental"), ("lgbt", "lgbtiq"), ("mujer", "mujer"), ("genero", "mujer"), ("politic", "politico"),
                 ("victim", "victimas"), ("juvenil", "juvenil"), ("joven", "juvenil"), ("cultur", "cultural"), ("deport", "cultural"),
                 ("religio", "religioso")]:
        if k in s: return v
    return "otro"


FEM = set("maria ana luz rosa luisa carmen sandra nancy edna elizabeth gloria martha marta blanca diana yolanda claudia sonia esperanza miriam mirian ruth leidy leydi yaneth janeth yanet ingrid olga lucia patricia adriana beatriz alba aura carolina paola angela erika jenny jennifer karen marisol maribel nelly omaira dora fanny flor isabel ines judith lilia ligia magaly marleny mercedes nidia nubia piedad rocio sara viviana yesenia yuli yuly zulma deisy daisy dayana jessica katherine sol astrid amparo edilma emilce enith ermelinda gladys herminia irma lida liliana luz mayerli milena norma rubiela stella teresa graciela".split())
MAS = set("jose juan luis carlos jorge pedro miguel william jhon john jhonny edwin edwar edward oscar hector ruben diomedes yeison wilson nelson fabio alexander alejandro andres hernan hernando jaime javier jesus julio manuel mario nestor ramon raul ricardo roberto rodrigo victor wilmer alfredo alberto alvaro antonio arley arnulfo cesar cristian daniel david dario diego eduardo efren elkin elver emilio enrique ernesto esteban felipe fernando francisco gabriel german gilberto gonzalo guillermo gustavo henry hugo ivan jair jairo jefferson jhonatan jonathan leonardo libardo marco mauricio milton orlando pablo rafael reinaldo rene samuel sebastian sergio luis gregorio rhonald brinert miyer elieced giovanny eliecer franklin harold humberto ismael jader joaquin leider leiner nilson omar ovidio plinio segundo silvio teofilo uber ulises yesid yimmy yovany".split())
EXC_M = {"luca", "nicola", "garcia", "isaia", "jeremia", "josue"}


def sexo(nombre):
    p = norm(nombre).split()
    if not p: return np.nan
    f = p[0]
    if f in FEM: return "F"
    if f in MAS: return "M"
    if f.endswith("a") and f not in EXC_M and len(f) > 3: return "F"
    if f.endswith("o") and len(f) > 3: return "M"
    return np.nan


def inic(n):
    return "".join(t[0].upper() for t in str(n).split() if t[0].isalpha() and t.lower() not in ("de", "del", "la", "los"))


def hav(la1, lo1, la2, lo2):
    r = math.radians
    d = math.sin(r(la2 - la1) / 2) ** 2 + math.cos(r(la1)) * math.cos(r(la2)) * math.sin(r(lo2 - lo1) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(d))


def ventana_2026(f):
    return (f >= pd.Timestamp("2025-11-08")) & (f <= pd.Timestamp("2026-06-21"))


# NUEVO (fase 1): la misma ventana para los dos ciclos nacionales anteriores (desde cuatro meses antes de la eleccion de
# Congreso hasta la segunda vuelta presidencial): 2017-11-11 a 2018-06-17 y 2021-11-13 a 2022-06-19.
VENTANAS = [("2017-11-11", "2018-06-17"), ("2021-11-13", "2022-06-19"), ("2025-11-08", "2026-06-21")]


def ventana_electoral(f):
    out = pd.Series(False, index=f.index)
    for a, b in VENTANAS:
        out |= (f >= pd.Timestamp(a)) & (f <= pd.Timestamp(b))
    return out


class Geo:
    """Geocodificacion de la v6/v9 con GeoNames (ADM2 y, si no, lugares poblados), mas un segundo paso con alias (NUEVO)."""
    cols = ["geonameid", "name", "asciiname", "alternatenames", "lat", "lon", "fclass", "fcode", "cc", "cc2", "a1", "a2", "a3", "a4",
            "pop", "elev", "dem", "tz", "mod"]
    # nombres canonicos en espanol de los departamentos por codigo admin1 de GeoNames (los de GeoNames vienen en ingles)
    DEP = {"01": "Amazonas", "02": "Antioquia", "03": "Arauca", "04": "Atlántico", "08": "Caquetá", "09": "Cauca", "10": "Cesar",
           "11": "Chocó", "12": "Córdoba", "14": "Guaviare", "15": "Guainía", "16": "Huila", "17": "La Guajira", "38": "Magdalena",
           "19": "Meta", "20": "Nariño", "21": "Norte de Santander", "22": "Putumayo", "23": "Quindío", "24": "Risaralda",
           "25": "San Andrés y Providencia", "26": "Santander", "27": "Sucre", "28": "Tolima", "29": "Valle del Cauca", "30": "Vaupés",
           "31": "Vichada", "32": "Casanare", "33": "Cundinamarca", "34": "Bogotá D. C.", "35": "Bolívar", "36": "Boyacá", "37": "Caldas"}

    def __init__(self, carpeta):
        z = zipfile.ZipFile(carpeta / "CO.zip")
        g = pd.read_csv(io.TextIOWrapper(z.open("CO.txt"), encoding="utf-8"), sep="\t", names=self.cols, low_memory=False, quoting=3,
                        dtype={"a1": str, "a2": str})
        a1 = pd.read_csv(carpeta / "admin1CodesASCII.txt", sep="\t", names=["code", "name", "ascii", "id"], quoting=3, dtype=str)
        a1 = a1[a1.code.str.startswith("CO.")].assign(a1=lambda x: x.code.str[3:])
        self.dep_nombres = {norm(r.ascii).replace(" department", "").replace(" d c", ""): r.a1 for r in a1.itertuples()}
        self.adm2 = g[g.fcode == "ADM2"].copy(); self.adm2["nn"] = self.adm2.asciiname.map(norm).str.replace("municipio de ", "", regex=False)
        self.ppl = g[(g.fclass == "P")].copy(); self.ppl["nn"] = self.ppl.asciiname.map(norm)
        self.cap = g[g.fcode.isin(["PPLA", "PPLC"])].sort_values("pop", ascending=False).drop_duplicates("a1").set_index("a1")
        # nombre del municipio (ADM2) por codigo DIVIPOLA (a2 de GeoNames en Colombia)
        self.mpio = self.adm2.drop_duplicates("a2").set_index("a2").name.to_dict()
        # NUEVO (fase 1, auditoria G1 y M8): cabecera municipal por codigo DIVIPOLA. Primero el lugar poblado que GeoNames
        # marca como sede de gobierno (PPLC Bogota, PPLA capital de departamento, PPLA2 cabecera municipal); si no hay, el
        # lugar poblado del mismo codigo con el mismo nombre del municipio (el de mas poblacion); si tampoco, el punto ADM2.
        pri = {"PPLC": 0, "PPLA": 1, "PPLA2": 2}
        sede = g[g.fcode.isin(list(pri))].assign(p=lambda x: x.fcode.map(pri)).sort_values(["p", "pop"], ascending=[True, False])
        self.cabecera = {a2: (r.lat, r.lon, "cabecera_" + r.fcode) for a2, r in sede.drop_duplicates("a2").set_index("a2").iterrows()
                         if isinstance(a2, str) and len(a2) == 5}
        adm2_nn = self.adm2.drop_duplicates("a2").set_index("a2").nn.to_dict()
        pp = self.ppl[self.ppl.a2.isin([k for k in adm2_nn if k not in self.cabecera])].sort_values("pop", ascending=False)
        for a2, gg in pp.groupby("a2"):
            hit = gg[gg.nn == adm2_nn[a2]]
            if not hit.empty:
                self.cabecera[a2] = (hit.iloc[0].lat, hit.iloc[0].lon, "cabecera_PPL_mismo_nombre")
        for a2, r in self.adm2.drop_duplicates("a2").set_index("a2").iterrows():
            self.cabecera.setdefault(a2, (r.lat, r.lon, "punto_ADM2"))
        b = self.cabecera["11001"]
        self.bogota = (b[0], b[1])   # Bogota (PPLC de GeoNames); la v9 usaba (4,711; -74,0721)

    # Las 32 capitales de departamento y Bogota por codigo DIVIPOLA del DANE (todas terminan en 001; Cundinamarca no tiene
    # capital propia: 25001 es Agua de Dios, y su capital es Bogota, 11001)
    CAPITALES = {"05001", "08001", "11001", "13001", "15001", "17001", "18001", "19001", "20001", "23001", "27001", "41001", "44001",
                 "47001", "50001", "52001", "54001", "63001", "66001", "68001", "70001", "73001", "76001", "81001", "85001", "86001",
                 "88001", "91001", "94001", "95001", "97001", "99001"}
    CAPITAL_DE = {"25": "11001"}   # departamento -> capital cuando no es DD001

    @classmethod
    def es_capital(cls, divipola):
        return isinstance(divipola, str) and divipola in cls.CAPITALES

    @classmethod
    def capital_del_dep(cls, divipola):
        if not isinstance(divipola, str) or len(divipola) != 5:
            return None
        return cls.CAPITAL_DE.get(divipola[:2], divipola[:2] + "001")

    def dep_code(self, d):
        n = norm(d).replace("d c", "").strip()
        alias = {"bogota": "bogota", "valle": "valle del cauca", "san andres": "san andres y providencia",
                 "guajira": "la guajira", "narino": "narino"}
        n = alias.get(n, n)
        m = difflib.get_close_matches(n, list(self.dep_nombres), n=1, cutoff=0.6)
        return self.dep_nombres[m[0]] if m else None

    def coord(self, mun, a1c, n=None):
        """Regla de la v6/v9; devuelve tambien la fila de GeoNames que caso (para el codigo DIVIPOLA)."""
        n = norm(mun) if n is None else n
        n = {"buga": "guadalajara de buga", "santiago de cali": "cali", "san luis de cubarral": "cubarral",
             "santa barbara iscuande": "santa barbara"}.get(n, n)
        for base in (self.adm2, self.ppl):
            sub = base[base.a1 == a1c] if a1c else base
            if sub.empty: continue
            hit = sub[sub.nn == n]
            if hit.empty:
                m = difflib.get_close_matches(n, sub.nn.tolist(), n=1, cutoff=0.85)
                if m: hit = sub[sub.nn == m[0]]
            if not hit.empty:
                h = hit.sort_values("pop", ascending=False).iloc[0]
                return h.lat, h.lon, "adm2" if base is self.adm2 else "ppl", h
        return np.nan, np.nan, "sin_match", None

    # NUEVO (fase 1): alias de grafias de las listas viejas (mayusculas, sin tildes, nombres de corregimientos o de la
    # cabecera). Solo se aplican cuando la regla de la v9 no ubica el municipio, de modo que 2024 y 2025 no cambian.
    ALIAS = {"santa barbara izcuande": "santa barbara", "tierra alta": "tierralta", "el yopal": "yopal", "circacia": "circasia",
             "colon y genova": "colon", "paezbelalcazar": "paez", "paez belalcazar": "paez", "copey": "el copey",
             "belen de bajira": "riosucio", "nuevo belen de bajira": "riosucio", "dovio": "el dovio", "yocoto": "yotoco",
             "tolu": "santiago de tolu", "codazzi": "agustin codazzi", "playa de belen": "la playa",
             "san jose de apartado": "apartado", "jiguamiando": "carmen del darien", "san andres isla": "san andres",
             "san jose de toluviejo": "toluviejo", "macayepo": "el carmen de bolivar", "puerto leguisamo": "puerto leguizamo",
             "magui payan": "magui", "la uribe": "uribe"}
    # municipios que la aproximacion casaria mal (no existen en el departamento declarado): quedan sin ubicar
    NO_UBICAR = {("02", "puerto rico")}
    # municipio de nombre corto que en la lista aparece sin su complemento, solo dentro de su departamento (codigo admin1)
    ALIAS_DEP = {("09", "santander"): "santander de quilichao", ("38", "san sebastian"): "san sebastian de buenavista"}

    def coord2(self, mun, a1c):
        """Segundo paso (NUEVO): alias, cabecera entre parentesis, sin prefijos y con corte 0,8 en ADM2 del departamento."""
        n = norm(mun)
        if (a1c, n) in self.NO_UBICAR:
            return np.nan, np.nan, "sin_match", None
        cands = [self.ALIAS_DEP.get((a1c, n), self.ALIAS.get(n, n))]
        m = re.match(r"(.+?) \((.+)\)$", str(mun).strip())
        if m:
            cands += [norm(m.group(1)), norm(m.group(2))]
        partes = re.split(r"\s+[-–/]\s+", str(mun).strip())   # "OCAÑA - CONVENCION": se toma el primero
        if len(partes) > 1:
            cands += [norm(partes[0])]
        cands += [re.sub(r"^(municipio de|corregimiento de|vereda) ", "", n)]
        for c in cands:
            la, lo, f, h = self.coord(mun, a1c, n=c)
            if f != "sin_match":
                return la, lo, f + "_alias", h
        sub = self.adm2[self.adm2.a1 == a1c] if a1c else self.adm2
        m = difflib.get_close_matches(n, sub.nn.tolist(), n=1, cutoff=0.8)
        if m:
            h = sub[sub.nn == m[0]].sort_values("pop", ascending=False).iloc[0]
            return h.lat, h.lon, "adm2_aprox", h
        return np.nan, np.nan, "sin_match", None
