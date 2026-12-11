# f4_06b_recuperacion.py: diagnóstico de recuperación del instrumento de masacres. Sin red.
# Las notas con código 1 de las víctimas de la lista que murieron en una masacre tratan de esa muerte. ¿Por qué el piloto no
# las propuso o no las codificó 1? Solo conteos por motivo (sin titulares ni URL).
import sys, pathlib, collections
import pandas as pd
MN = pathlib.Path("<raiz_de_trabajo>")
AQUI = MN / "<carpeta_de_estudios>/masacres"
sys.path.insert(0, str(MN / "02_datos/scripts/instrumento_v10")); sys.path.insert(0, str(AQUI))
import instrumento as I, f4_lector as L

X = pd.read_csv(AQUI / "cruce_victimas_LOCAL.csv")
P = pd.read_csv(AQUI / "masacres_piloto_LOCAL.csv", parse_dates=["fecha"]).set_index("id_masacre")
PA = pd.read_csv(MN / "02_datos/base_v12_ampliada/pares_v10.csv", dtype=str, keep_default_na=False,
                 usecols=["id_nota", "id_victima", "medio", "anio", "capa", "codigo_final", "fuera_ventana", "fecha_publicacion"])
NO = pd.read_csv(MN / "02_datos/intermedios/corpus_v10/notas.csv", dtype=str, keep_default_na=False, usecols=["id_nota", "url", "titulo"]).set_index("id_nota")
E = pd.read_csv(AQUI / "candidatas_LOCAL.csv", keep_default_na=False)
Lc = pd.read_csv(AQUI / "lectura_LOCAL.csv", keep_default_na=False)
ONCE = {"espectador", "caracol", "infobae", "blu", "cambio", "heraldo", "vanguardia", "lasilla", "las2orillas", "colombiainforma", "verdadabierta"}
cnt = collections.Counter(); vistos = set()
for v in X.itertuples():
    ns = PA[(PA.id_victima == v.id_victima) & (PA.codigo_final == "1") & (PA.fuera_ventana != "1") & PA.medio.isin(ONCE)]
    for n in ns.itertuples():
        if (n.id_nota, v.id_masacre) in vistos: continue
        vistos.add((n.id_nota, v.id_masacre))
        e = E[(E.id_masacre == v.id_masacre) & (E.id_nota == n.id_nota)]
        l = Lc[(Lc.id_masacre == v.id_masacre) & (Lc.id_nota == n.id_nota)]
        if len(l):
            cnt[("candidata y leída", l.codigo.iloc[0], l.motivo.iloc[0])] += 1; continue
        if len(e):
            cnt[("candidata saturada o no leída", e.regla.iloc[0], "")] += 1; continue
        url = NO.url.get(n.id_nota, ""); tit = NO.titulo.get(n.id_nota, "")
        tx = I.texto_emparejable(url, tit) if url else ""
        c = I.preparar_casos(pd.DataFrame({"id_caso": [v.id_masacre], "nombre": [""], "municipio": [P.loc[v.id_masacre, "mun_n"]],
                                           "departamento": [P.loc[v.id_masacre, "dep_n"]], "fecha": [P.loc[v.id_masacre, "fecha"]]})).CL[0]
        rasgos = []
        if not url: rasgos.append("sin_url_en_corpus")
        else:
            rasgos.append("municipio" if I.municipio_en(tx, c) else "sin_municipio")
            rasgos.append("violencia" if I.VIOL10.search(tx) else "sin_violencia")
            rasgos.append("colectivo" if L.colectivo(tx) else "sin_colectivo")
            rasgos.append("departamento" if c.dep_n in I.deps_en(tx) else "sin_departamento")
        cnt[("no candidata", ";".join(rasgos), "")] += 1
print("pares nota-masacre distintos de notas 1 de víctimas en masacre:", len(vistos))
for k, n in sorted(cnt.items(), key=lambda x: -x[1]): print(f"  {n:4d}  {k}")
pd.DataFrame([{"tipo": k[0], "detalle": k[1], "motivo": k[2], "pares": n} for k, n in cnt.items()]).to_csv(AQUI / "recuperacion_diagnostico.csv", index=False)
