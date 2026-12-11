# m01_migrar_ids.py: migracion unica (27-nov-2026) del id de nota de la primera version (sha1 de url_canonica_v0) al id
# vigente (sha1 de la URL canonica del instrumento v10). Renombra los archivos de las cachés locales de este frente y
# actualiza urls_corpus.csv. No toca nada fuera de corpus_v10 y codificacion_v10. Idempotente.
import sys, json, gzip
sys.path.insert(0, __import__("pathlib").Path(__file__).resolve().parent.as_posix())
import pandas as pd
from cv_comun import CORPUS, COD, TEXTO, url_canonica, id_nota, id_nota_v0, v9_cache

U = pd.read_csv(CORPUS / "urls_corpus.csv", dtype=str)
urls = set(U.url) | {x["url"] for _, _, x in v9_cache()}
mapa = {id_nota_v0(u): id_nota(u) for u in urls}
print("urls", len(urls), "ids viejos", len(mapa), "ids nuevos", len(set(mapa.values())))
U["url_canonica"] = U.url.map(url_canonica); U["id_nota"] = U.url.map(id_nota)
U.drop_duplicates(["id_nota", "origen"]).to_csv(CORPUS / "urls_corpus.csv", index=False)
n = 0
for base in (CORPUS / "extraccion_LOCAL", TEXTO):
    for f in list(base.glob("*/*.json.gz")):
        viejo = f.name.replace(".json.gz", "")
        if viejo in mapa and mapa[viejo] != viejo:
            nuevo = mapa[viejo]
            with gzip.open(f, "rt", encoding="utf-8") as g:
                d = json.load(g)
            if "meta" in d: d["meta"]["id_nota"] = nuevo
            if "id_nota" in d: d["id_nota"] = nuevo
            g2 = base / nuevo[:2] / f"{nuevo}.json.gz"; g2.parent.mkdir(exist_ok=True)
            with gzip.open(g2, "wt", encoding="utf-8") as g:
                json.dump(d, g, ensure_ascii=False)
            f.unlink(); n += 1
m16 = {k[:16]: v for k, v in mapa.items()}
for f in list((COD / "b_crudo_LOCAL").glob("*/*.json")):
    viejo16, idv = f.stem.split("_", 1)
    if viejo16 in m16 and m16[viejo16][:16] != viejo16:
        d = json.loads(f.read_text(encoding="utf-8"))
        d["entrada"]["id_nota"] = m16[viejo16]
        (f.parent / f"{m16[viejo16][:16]}_{idv}.json").write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        f.unlink(); n += 1
print("archivos migrados", n)
