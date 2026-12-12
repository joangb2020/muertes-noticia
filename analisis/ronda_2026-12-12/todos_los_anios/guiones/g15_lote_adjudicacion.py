# G2, paso g15: arma el lote de adjudicación de un año (desacuerdos binarios entre A y B), ciego a cuál lector dio qué:
# los códigos se muestran como P y Q en orden aleatorio estable (semilla 20261212). Imprime en pantalla y escribe
# datos_LOCAL/anteriores/<anio>/lote_adjudicacion_LOCAL.md (ficha y párrafos con alguna palabra del nombre o del
# municipio, más titular; datos por víctima: no sale de la carpeta) y la clave P/Q en clave_adjudicacion_LOCAL.csv. Sin red.
import sys, pathlib, random
MN = pathlib.Path(r"<raiz_de_trabajo>")
G2 = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MN / "articulo_2026-12/fuentes_externas/cruce/marco_ampliado_2026-12-11"))
import ma_comun as M  # noqa: E402
import pandas as pd  # noqa: E402
# misma corrección de extracción de Vanguardia que g13 (contenido Arc): se toma el bloque de g13 tal cual
_src = (pathlib.Path(__file__).resolve().parent / "g13_bajar_leer.py").read_text(encoding="utf-8")
exec(_src[_src.index("_nota_base = M.nota_de_html"):_src.index("M.nota_de_html = nota_de_html")])
M.nota_de_html = nota_de_html
anio = int(sys.argv[1]); AQ = G2 / "datos_LOCAL" / "anteriores" / str(anio)
D = pd.read_csv(AQ / "por_adjudicar_LOCAL.csv", dtype=str, keep_default_na=False)
V = M.cargar_victimas(); rnd = random.Random(20261212 + anio)
out, clave = [], []
for k, r in enumerate(D.itertuples(), 1):
    v = V.loc[r.id_victima]; n = M.nota_de_html(r.url, r.medio)
    p, q = (r.codigo_A, r.codigo_B) if rnd.random() < 0.5 else (r.codigo_B, r.codigo_A)
    clave.append({"par": k, "id_nota": r.id_nota, "id_victima": r.id_victima, "P": p, "Q": q})
    toks = [t for t in M.norm(v["nombre"]).split() if len(t) > 3] + [M.norm(v["municipio"])]
    out += [f"## Par {k}: P = {p}, Q = {q}", f"Ficha: {v['nombre']} ({v['seudonimo'] if isinstance(v['seudonimo'], str) else ''}); {v['rol']}; "
            f"{v['municipio']}, {v['departamento']}; {str(v['fecha'])[:10]}", f"[0] {n['titulo']} | {n['descripcion']}"]
    for i, pr in enumerate(n["parrafos"], 1):
        t = M.norm(pr["t"])
        if any(x and x in t for x in toks) or i <= 2: out.append(f"[{i}] {pr['t'][:700]}")
    out.append("")
(AQ / "lote_adjudicacion_LOCAL.md").write_text("\n".join(out), encoding="utf-8")
pd.DataFrame(clave).to_csv(AQ / "clave_adjudicacion_LOCAL.csv", index=False)
print("\n".join(out))
