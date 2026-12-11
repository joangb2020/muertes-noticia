# construir_municipios.py: tabla de municipios para el instrumento v10 (archivo de datos fijo que instrumento.py carga).
# Fuentes locales, sin red: GeoNames CO (entidades ADM2, CC BY 4.0, copia de propuestas\pruebas_v6\noticia\datos\geonames) y los
# codigos DIVIPOLA y nombres canonicos de 02_datos\intermedios\victimas_2016_2026.csv (frente Indepaz).
# Salidas: municipios_v10.csv (forma normalizada, departamento normalizado, divipola si se conoce, origen), una fila por forma; y
# nombres_pila_v10.txt (INS-13: nombres de pila de las listas de Indepaz 2016 a 2026: primer token que aparece al menos dos veces como
# primero y más veces primero que último, y segundo token de los nombres de cuatro o más tokens). Solo nombres de pila, sin apellidos.
# Uso: python -I construir_municipios.py
import sys, pathlib, zipfile, re, unicodedata
import pandas as pd

AQUI = pathlib.Path(__file__).resolve().parent
GEO = pathlib.Path(r"D:\Maestria2024\Clases\Redes\Proyecto\propuestas\pruebas_v6\noticia\datos\geonames")
VIC = AQUI.parents[1] / "intermedios" / "victimas_2016_2026.csv"


def norm(s):
    s = unicodedata.normalize("NFKD", str(s))
    s = "".join(ch if ord(ch) < 128 else ("" if unicodedata.combining(ch) else " ") for ch in s).lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", s)).strip()


def dep_canon(s):
    d = norm(re.sub(r"\s*Department$", "", s))
    if d.startswith("bogota"): return "bogota"
    return {"san andres y providencia": "san andres", "san andres isla": "san andres", "guajira": "la guajira", "la guiajira": "la guajira",
            "utumayo": "putumayo", "canton putumayo": "putumayo", "valle": "valle del cauca", "valle delcauca": "valle del cauca"}.get(d, d)


def main():
    adm1 = {}
    for l in (GEO / "admin1CodesASCII.txt").read_text(encoding="utf-8").splitlines():
        p = l.split("\t")
        if p[0].startswith("CO."): adm1[p[0][3:]] = dep_canon(p[1])
    z = zipfile.ZipFile(GEO / "CO.zip")
    g = pd.read_csv(z.open("CO.txt"), sep="\t", header=None, dtype=str, keep_default_na=False, quoting=3, encoding="utf-8")
    g = g[g[7] == "ADM2"]
    filas = [{"mun_n": norm(n), "dep_n": adm1.get(a, ""), "divipola": "", "origen": "geonames_adm2"} for n, a in zip(g[1], g[10])]
    v = pd.read_csv(VIC, dtype={"divipola_mpio": str})
    for c in ("municipio", "municipio_norm"):
        for m, d, dv in zip(v[c], v.departamento_norm.fillna(v.departamento), v.divipola_mpio):
            dn = dep_canon(str(d))
            filas.append({"mun_n": norm(m), "dep_n": dn, "divipola": dv if isinstance(dv, str) else "", "origen": f"indepaz_{c}"})
    t = pd.DataFrame(filas)
    t = t[(t.mun_n != "") & (t.dep_n != "")]
    t.loc[t.mun_n.str.startswith("bogota"), "dep_n"] = "bogota"
    t = t.sort_values(["mun_n", "dep_n", "divipola"], ascending=[True, True, False]).drop_duplicates(["mun_n", "dep_n"])
    t.to_csv(AQUI / "municipios_v10.csv", index=False)
    print(len(t), "formas;", t.mun_n.nunique(), "nombres;", int((t.groupby("mun_n").dep_n.nunique() > 1).sum()), "nombres en varios departamentos")


def nombres_pila():
    n = pd.read_csv(AQUI.parents[1] / "intermedios" / "victimas_nombres_LOCAL.csv")
    PART = {"de", "del", "la", "las", "los", "y", "san", "e"}
    toks = [[t for t in norm(re.sub(r"\(.*?\)", " ", str(x))).split() if t not in PART and len(t) >= 3] for x in n.nombre]
    pri = pd.Series([t[0] for t in toks if len(t) >= 2]).value_counts()
    ult = pd.Series([t[-1] for t in toks if len(t) >= 2]).value_counts()
    seg = pd.Series([t[1] for t in toks if len(t) >= 4]).value_counts()
    pila = {t for t, k in pri.items() if k >= 2 and k > ult.get(t, 0)} | {t for t, k in seg.items() if k >= 2 and k > ult.get(t, 0)}
    (AQUI / "nombres_pila_v10.txt").write_text("\n".join(sorted(pila)) + "\n", encoding="utf-8")
    print(len(pila), "nombres de pila")


if __name__ == "__main__":
    main()
    nombres_pila()
