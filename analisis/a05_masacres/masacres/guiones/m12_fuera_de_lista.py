# m12_fuera_de_lista.py: ¿qué masacres cuenta la prensa que no están en la lista de Indepaz? Sin red, solo titulares.
# Recorre los catálogos de los diez medios con mapa (2022 a 2025) y toma las notas cuyo titular (o slug) tiene una marca de
# hecho colectivo (masacre, triple homicidio, número de víctimas de 3 o más) y nombra un municipio reconocido por el
# instrumento (con departamento compatible). Una nota queda «fuera de la lista» si ninguna masacre de la lista de ese
# municipio cae entre 21 días antes y 3 días después de su fecha. Las notas fuera de la lista se agrupan en episodios
# (mismo municipio, notas a 10 días o menos entre sí). Es un conteo por reglas sobre titulares, sin leer las notas: un
# episodio puede ser un hecho de otro país o de otro año (aniversarios), un hecho con menos de tres muertos o un error de
# municipio. Para medir eso se leyó con el lector A el texto que ya está en disco de esas notas.
# Principal: solo titulares con la palabra «masacre»; con --amplia, también la marca numérica (mucho ruido: heridos, capturas).
# Escribe tablas/m12_fuera_de_lista.csv (conteos por año) y datos_LOCAL/m12_episodios_LOCAL.csv.
import sys, pathlib, re, time
import numpy as np, pandas as pd
MN = pathlib.Path("<raiz_de_trabajo>")
AQUI = MN / "<carpeta_de_estudios>/masacres"
sys.path.insert(0, str(MN / "02_datos/scripts/instrumento_v10")); sys.path.insert(0, str(AQUI / "guiones"))
import instrumento as I, datos as D, correr as C
import m_texto as T

ONCE = ["espectador", "caracol", "infobae", "blu", "cambio", "heraldo", "vanguardia", "lasilla", "las2orillas", "colombiainforma", "verdadabierta"]
RX_COL = re.compile(r"\b(masacre\w*|triple\w* homicidio\w*|triple\w* asesinato\w*|triple crimen|cuadruple\w*|quintuple\w*)\b")
RX_NO = re.compile(r"\b(aniversario|anos de la masacre|conmemora\w*|homenaje|memoria|jep|juicio|condena\w*|sentencia\w*|imputa\w*|captura\w*|acusa\w*|fiscal\w*|carcel|preso\w*|detenid\w*|libertad|responsable\w*|sobreviviente\w*|supervivientes|tras|giro|investiga\w*|tiktok|reviven|desaparecidos|no fue)\b")
# además el episodio queda «en la lista» si hay una masacre de la lista (2020 a 2026) en ese municipio a 60 días o menos
P = pd.read_csv(AQUI / "datos_LOCAL/masacres_LOCAL.csv", parse_dates=["fecha"])
M = pd.read_csv(MN / "articulo_2026-12/datos_nuevos/<carpeta_masacres_indepaz>/masacres_2020_2026.csv")
listadas = {}
M["fecha"] = pd.to_datetime(M.fecha); M["mun_n"] = M.mun.map(I.norm_v10)
for r in M.itertuples(): listadas.setdefault(r.mun_n, []).append(r.fecha)
for r in P.itertuples(): listadas.setdefault(r.mun_n, []).append(r.fecha)
pag = D.paginas_leidas()
filas = []
for anio in (2022, 2023, 2024, 2025):
    ini, fin = pd.Timestamp(f"{anio}-01-01"), pd.Timestamp(f"{anio}-12-31")
    for medio in ONCE:
        m = C.notas_resueltas(anio, medio, pag)
        if m is None: continue
        m["fecha_dt"] = pd.to_datetime(m.fecha, errors="coerce")
        m = m[(m.fecha_dt >= ini) & (m.fecha_dt <= fin)]
        notas = I.preparar_notas(m[["url", "fecha", "titulo", "fuente_fecha"]], "v10", filtro_violencia=True)
        for r in notas.itertuples():
            tx = r.tx
            if not (RX_COL.search(tx) or I.numero_victimas(tx) >= 3): continue
            muns = [x for x in I.municipios_en(tx) if len(x) >= 4 and x not in I._MUN_COMUNES]
            if not muns: continue
            mun = muns[0]
            f = r.fecha.normalize()
            en = any(-60 <= (f - t).days <= 60 for x in muns for t in listadas.get(x, []))
            filas.append({"anio": anio, "medio": medio, "mun": mun, "fecha": f, "en_lista": int(en), "retrospectiva": int(bool(RX_NO.search(tx))), "palabra_masacre": int(bool(I.RX_MASACRE.search(tx))),
                          "url": r.url, "url_c": r.url_c, "id_nota": __import__("hashlib").sha1(I.url_canonica(r.url).encode()).hexdigest()})
        print(anio, medio, len(filas), flush=True)
F = pd.DataFrame(filas)
import sys as _s
ESTRICTA = "--amplia" not in _s.argv     # principal: solo titulares con la palabra «masacre» (la marca numérica trae ruido)
if ESTRICTA: F = F[F.palabra_masacre == 1]
# hecho reciente en el titular (no seguimiento) y municipio que no se llama como un departamento ni como una persona conocida
RX_HECHO = re.compile(r"\b(nueva masacre|otra masacre|masacre en|asesin\w*|mataron|matan|dej\w+ \w* ?(muertos|victimas)|perpetra\w*|ataque\w*)\b")
DEPN = {I.canon_dep(x) for x in M.dep.dropna()} | {"uribe", "jurado", "risaralda", "santander", "narino", "arauca", "cordoba", "sucre", "bolivar", "caldas", "guaviare", "putumayo"}
F["hecho_reciente"] = [int(bool(RX_HECHO.search(" " + I.norm_v10(I.slug(u).replace("-", " ")) + " "))) and m not in DEPN for u, m in zip(F.url, F.mun)]
fu = F[(F.en_lista == 0) & (F.retrospectiva == 0) & (F.hecho_reciente == 1)].sort_values(["mun", "fecha"]).copy()
ep, last, k = [], {}, 0
for r in fu.itertuples():
    if r.mun in last and (r.fecha - last[r.mun][1]).days <= 10:
        e = last[r.mun][0]
    else:
        k += 1; e = k
    last[r.mun] = (e, r.fecha); ep.append(e)
fu["episodio"] = ep
# lectura de lo que ya tiene texto: ¿el cuerpo dice tres o más muertos en ese municipio y en Colombia?
txt = []
for r in fu.drop_duplicates("url_c").itertuples():
    t = T.texto(r.url, r.id_nota, r.medio) if T.tiene_texto(r.url, r.id_nota) else None
    if t is None: txt.append((r.url_c, "")); continue
    cu = " " + I.norm_v10(t["titulo"] + " " + " ".join(t["cuerpo"][:4])) + " "
    n = I.numero_victimas(cu)
    txt.append((r.url_c, "3 o más" if (n >= 3 or RX_COL.search(cu)) else "menos de 3"))
fu = fu.merge(pd.DataFrame(txt, columns=["url_c", "lectura_entrada"]), on="url_c", how="left")
fu.to_csv(AQUI / "datos_LOCAL/m12_episodios_LOCAL.csv", index=False)
E = fu.groupby("episodio").agg(anio=("anio", "min"), medios=("medio", "nunique"), notas=("url_c", "nunique"),
                                con_texto=("lectura_entrada", lambda s: int((s != "").sum())), tres=("lectura_entrada", lambda s: int((s == "3 o más").sum())))
res = []
for a, g in F.groupby("anio"):
    e = E[E.anio == a]
    res.append({"anio": a, "notas_titular_colectivo_con_municipio": len(g), "en_la_lista": int(g.en_lista.sum()),
                "retrospectivas_fuera": int(((g.en_lista == 0) & (g.retrospectiva == 1)).sum()),
                "fuera_de_la_lista": int(((g.en_lista == 0) & (g.retrospectiva == 0)).sum()), "episodios_fuera": len(e),
                "episodios_fuera_dos_medios_o_mas": int((e.medios >= 2).sum()),
                "episodios_con_texto": int((e.con_texto > 0).sum()), "episodios_con_texto_tres_o_mas": int((e.tres > 0).sum()),
                "masacres_en_la_lista": int((P.anio == a).sum())})
R = pd.DataFrame(res); R.to_csv(AQUI / "datos_LOCAL/m12_fuera_de_lista_LOCAL.csv", index=False)
# público: cuatro años juntos y con «<5» (los conteos por año son pequeños)
sys.path.insert(0, str(AQUI / "guiones")); import m_privacidad as PV
tot = R.drop(columns="anio").sum().to_frame().T
tot.insert(0, "periodo", "2022-2025")
tot = tot.map(lambda v: "<5" if PV.pequeno(v) else v)
tot.to_csv(AQUI / "tablas/m12_fuera_de_lista.csv", index=False); print(tot.to_string(index=False))
