# n03_candidatas_extra.py <anio> [...]: candidatas que agregan las correcciones del instrumento v10 propuestas por la revision
# (00_revision/construccion/instrumento/hallazgos.md), solo para bajar su cuerpo; NO cambian celdas ni estados (el v10 lo
# integra otro frente). Dos fuentes, cada una frente a la evidencia con reglas v9 del mismo anio:
#   viol_ampliada (INS-10): el modulo de referencia emparejador.py con viol_ampliada=True (fallec*, feminicid*, mueren, disparo,
#       ataque*, atac*, ejecut*, cuerpo, emboscad*, tortur*; sin "ultima hora").
#   grafias (INS-14): instrumento.py con la URL decodificada (unquote) antes de normalizar, el filtro de violencia ampliado y mas
#       formas de cada municipio: nombre de la lista y nombre DIVIPOLA (municipio_norm), sin articulo inicial, pegado
#       ("vista hermosa" -> "vistahermosa") y separado ("villagarzon" -> "villa garzon"), y el nombre tras "de" o "del" cuando no
#       es departamento ni subregion ("santa barbara de iscuande" -> "iscuande"); mas tres formas de prensa medidas en la revision.
# Salida: intermedios/medios_nacionales/candidatas_extra_<anio>.csv (id_caso, medio, regla, cierta, url, titulo, demora_dias, origen).
import sys, re, pathlib, urllib.parse
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
from comun_nac import MAPAS, INTER, PERIODOS, RAIZ, DATOS
import instrumento as ins
import n02_emparejar as w

REF = RAIZ / "00_revision" / "construccion" / "instrumento" / "scripts"
sys.path.insert(0, str(REF))
import comun_ins, emparejador   # noqa: E402

DEPTOS = {ins.norm(x) for x in pd.read_csv(DATOS / "intermedios" / "victimas_2016_2026.csv").departamento.dropna().unique()} | {"bolivar", "santander"}
PRENSA = {"santa barbara": ["iscuande"], "el litoral del san juan": ["litoral del san juan"], "litoral san juan": ["litoral del san juan"]}
PEGABLES = ("villa", "vista", "monte", "buena", "bella", "puerto", "santa", "alto", "nueva", "nuevo")


def formas(nombres):
    out = set()
    for n in nombres:
        n = ins.norm(n) if isinstance(n, str) else ""
        if not n or n == "nan":
            continue
        out.add(n)
        sin = re.sub(r"^(el|la|los|las) ", "", n); out.add(sin)
        t = sin.split()
        if len(t) == 2:
            out.add("".join(t))
        if len(t) == 1:
            for p in PEGABLES:
                if sin.startswith(p) and len(sin) > len(p) + 3:
                    out.add(p + " " + sin[len(p):])
        m = re.match(r".+? (de|del) (.+)$", sin)
        if m and m.group(2) not in DEPTOS and m.group(2) not in ins.SUBREG and len(m.group(2)) >= 5:
            out.add(m.group(2))
        out.update(PRENSA.get(n, []))
    return out


_TEXTO_V9 = ins.texto


def texto_unquote(url, titulo):
    return _TEXTO_V9(urllib.parse.unquote(str(url)), titulo)


for anio in [int(a) for a in sys.argv[1:]]:
    ini, fin = PERIODOS[anio]
    casos = w.casos_nuevos(anio)
    cp = ins.preparar_casos(casos)
    medios = [m for m in ins.MEDIOS if (MAPAS / str(anio) / f"{m}.csv").exists()]
    mapas, dias = w.leer_mapas(MAPAS / str(anio))
    # base v9
    _, base, _ = ins.emparejar(cp, mapas, dias, ini, fin, medios={m: ins.MEDIOS[m] for m in medios})
    # (1) viol_ampliada con el modulo de referencia
    comun_ins.SM[anio] = MAPAS / str(anio); comun_ins.RANGO[anio] = (str(ini), str(fin))
    _, e1 = emparejador.emparejar(anio, casos=cp, medios=medios, viol_ampliada=True)
    # (2) grafias de municipio + URL decodificada + violencia ampliada, con el instrumento (se restauran los globales al final)
    viejo = (ins.VIOL, dict(ins.ALIAS), ins.texto)
    try:
        ins.VIOL = emparejador.VIOL2
        for mun, mun2 in zip(casos.municipio, casos.get("municipio_norm", casos.municipio)):
            k = ins.norm(mun)
            extra = sorted(formas([mun, mun2]) - {k})
            if extra:
                ins.ALIAS[k] = sorted(set(ins.ALIAS.get(k, [])) | set(extra))
        ins.texto = texto_unquote
        # notas_violencia llama a texto() del modulo: con unquote la URL decodificada entra al texto
        _, e2, _ = ins.emparejar(cp, mapas, dias, ini, fin, medios={m: ins.MEDIOS[m] for m in medios})
    finally:
        ins.VIOL, ins.texto = viejo[0], viejo[2]
        ins.ALIAS.clear(); ins.ALIAS.update(viejo[1])
    vistos = set(base.url)
    x1 = e1[~e1.url.isin(vistos)].assign(origen="viol_ampliada")
    x2 = e2[~e2.url.isin(vistos)].assign(origen="grafias_y_viol_ampliada")
    extra = pd.concat([x1, x2]).drop_duplicates(["id_caso", "medio", "url"])
    extra.to_csv(INTER / f"candidatas_extra_{anio}.csv", index=False)
    print(anio, "evidencia v9:", len(base), "URL", base.url.nunique(), "| extra viol_ampliada URL:", x1.url.nunique(),
          "| extra grafias URL:", x2.url.nunique(), "| union URL nuevas:", extra.url.nunique(),
          "por regla:", extra.drop_duplicates("url").regla.value_counts().to_dict(),
          "por medio:", extra.drop_duplicates("url").medio.value_counts().to_dict(), flush=True)
