# c03_codificador_A.py: codificador A (reglas de texto) rehecho SOLO como triage (revision COD-01 y COD-02).
# Cambios frente a la v9 (pruebas_v9\A\scripts\04_codificador_reglas.py):
#   - sin la via municipio como 1: municipio + rol + muerte sin nombre solo levanta la bandera A_sin_nombre_rol_lugar;
#   - nombre con distancia de edicion por token (rapidfuzz, razon >= 85 en tokens de 5 o mas letras; clave fonetica en los cortos),
#     tokens repetidos contados por posicion (un apellido doble cuenta dos veces);
#   - lista de nombres de pila del instrumento (unos 170) mas los que faltaban (james, ferney, edgar, yeison...);
#   - lexico de muerte ampliado (murio, fallecio, le quitaron la vida, impactos de bala, cadaver, fosa...); sin regla de comas;
#   - devuelve campos (forma del nombre, parrafo, termino de muerte, otras victimas de la lista nombradas) y un codigo de
#     triage (1, M, X, 0) que nunca es verdad: solo sirve para comparar con B y mandar desacuerdos al adjudicador.
# Numeracion de parrafos igual a la de B: 0 = titular y entradilla; i + 1 = parrafo i del texto limpio (cuerpo o pie).
# Uso: python -I c03_codificador_A.py <pares.csv con id_nota,id_victima> <salida.csv>
import sys, re, collections
sys.path.insert(0, __import__("pathlib").Path(__file__).resolve().parent.as_posix())
import pandas as pd
from rapidfuzz import fuzz
from cv_comun import norm, leer_texto, cargar_victimas

PART = {"de", "del", "la", "los", "las", "y", "san", "da"}
GIVEN = set("""maria ana luz rosa luisa carmen sandra nancy edna elizabeth gloria martha marta blanca diana yolanda claudia sonia esperanza
miriam ruth leidy yaneth janeth olga lucia patricia adriana beatriz alba aura carolina paola angela erika jenny karen marisol maribel nelly
omaira dora fanny flor isabel ines judith lilia ligia marleny mercedes nidia nubia piedad rocio sara viviana jose juan luis carlos jorge
pedro miguel william jhon john edwin edwar oscar hector ruben wilson nelson fabio alexander alejandro andres hernan hernando jaime javier
jesus julio manuel mario nestor ramon raul ricardo roberto rodrigo victor wilmer alfredo alberto alvaro antonio arley cesar cristian
daniel david dario diego eduardo efren elkin emilio enrique ernesto esteban felipe fernando francisco gabriel german gilberto gonzalo
guillermo gustavo henry hugo ivan jair jairo jhonatan jonathan leonardo marco mauricio milton orlando pablo rafael reinaldo rene samuel
sebastian sergio humberto ismael omar camilo angel
james ferney edgar yeison jeison brayan kevin jhonny johnny yesid wilmar edison edinson yuli yuly yurany deiby duvan anderson harold
freddy fredy alirio aurelio adolfo alonso armando arturo segundo teofilo tulio uriel abel alexis faber fabian gerardo heriberto jhonier
libardo luciano moises nicolas octavio ovidio rigoberto rosendo saul yamid jhoan joan alex alexandra andrea natalia johana yohana
lina laura liliana ingrid estela stella teresa cecilia eliana""".split())
MUERTE = re.compile(r"asesin|homicid|mataron|matan|matar|mato\b|matado|muerte|muerto|muerta|murio|murieron|mueren|fallec|sin vida|"
                    r"atentado|ataque|sicari|disparo|disparar|baleado|balea|crimen|masacre|ultimad|acribill|le quitaron la vida|"
                    r"quitaron la vida|perdio la vida|cadaver|cuerpo sin|hallado muerto|hallada muerta|hallaron muert|fosa|sepel|"
                    r"velorio|exequias|homenaje postumo|degoll|torturad|desmembr|ejecutad|tiroteo|balacera|impactos de bala|"
                    r"arma de fuego|feminicid|violencia contra|lo mataron|la mataron")
ROL = re.compile(r"lider|lideresa|firmante|excombatiente|exguerriller|reincorporad|defensor de derechos|defensora de derechos|"
                 r"gobernador indigena|autoridad indigena|guardia indigena|comunal|accion comunal|presidente de la junta|"
                 r"sindical|ambientalista|campesin|consejo comunitario")


def key(t):
    t = t.replace("ll", "y"); t = re.sub(r"(?<!c)h", "", t); t = t.replace("v", "b").replace("z", "s").replace("y", "i")
    t = re.sub(r"c(?=[ei])", "s", t); t = re.sub(r"(.)\1+", r"\1", t)
    return t[:-1] if len(t) > 4 and t.endswith("s") else t


GK = {key(g) for g in GIVEN}


def tokens_nombre(nombre):
    """Tokens del nombre por posicion (con repeticiones), sin particulas."""
    return [t for t in norm(nombre).split() if t not in PART and len(t) >= 2]


def calza(tok, palabras, claves):
    """El token del nombre aparece en el bloque: clave fonetica igual o razon de Levenshtein >= 85 (tokens de 5 o mas letras)."""
    if key(tok) in claves:
        return True
    if len(tok) >= 5:
        return any(abs(len(w) - len(tok)) <= 2 and fuzz.ratio(tok, w) >= 85 for w in palabras if len(w) >= 4)
    return False


def bloques_de(nota):
    b = [(0, norm((nota.get("titulo") or "") + " " + (nota.get("descripcion") or "")))]
    for i, p in enumerate(nota.get("parrafos", [])):
        if p.get("papel") in ("cuerpo", "pie"):
            b.append((i + 1, norm(p["t"])))
    return b


class Otras:
    """Claves fuertes de todas las victimas, para saber si la nota nombra a otra victima de la lista."""
    def __init__(self, V):
        self.k = {}
        for i, n in zip(V.id, V.nombre):
            ks = {key(t) for t in tokens_nombre(n) if key(t) not in GK and len(t) >= 4}
            if len(ks) >= 2:
                self.k[i] = (ks, V.loc[i, "anio"])

    def en(self, bloques, excluir, anio):
        claves = [set(key(w) for w in b.split()) for _, b in bloques]
        out = []
        for i, (ks, a) in self.k.items():
            if i == excluir or abs(int(a) - int(anio)) > 1:
                continue
            if any(len(ks & c) >= 2 for c in claves):
                out.append(i)
        return out


def codificar_A(nota, vic, otras=None):
    bloques = bloques_de(nota)
    nom = tokens_nombre(vic["nombre"])
    alias = norm(vic["seudonimo"]) if isinstance(vic.get("seudonimo"), str) and vic["seudonimo"].strip() else ""
    mun = norm(vic["municipio"])
    mejor = {"pos": 0, "fuertes": 0, "i": -1, "muerte": "", "pos_total": len(nom)}
    puntaje = lambda c: (c["fuertes"] > 0, c["pos"] >= 2, bool(c["muerte"]), c["pos"])
    m_tit = MUERTE.search(bloques[0][1]) if bloques else None
    for i, b in bloques:
        pal = b.split(); cl = {key(w) for w in pal}
        hit = [t for t in nom if calza(t, pal, cl)]                 # por posicion: un apellido doble cuenta dos veces
        if alias and f" {alias} " in f" {b} ":
            hit += ["__alias__", "__alias__"]
        fuertes = [t for t in hit if t == "__alias__" or key(t) not in GK]
        m = MUERTE.search(b) or m_tit                                 # termino de muerte en el mismo bloque o en el titular
        cand = {"pos": len(hit), "fuertes": len(fuertes), "i": i, "muerte": m.group(0) if m else "", "pos_total": len(nom)}
        if puntaje(cand) > puntaje(mejor):
            mejor = cand
    texto = " ".join(b for _, b in bloques)
    cab = " ".join(b for _, b in bloques[:3])
    mun_txt = int(bool(mun) and f" {mun} " in f" {texto} ")
    sin_nombre = int(mejor["fuertes"] == 0 and bool(mun) and f" {mun} " in f" {cab} " and bool(ROL.search(cab)) and bool(MUERTE.search(cab)))
    if mejor["pos"] >= 2 and mejor["fuertes"] >= 1:
        cod = "1" if mejor["muerte"] else "M"
        forma = "completo" if mejor["pos"] >= mejor["pos_total"] else "parcial"
    elif mejor["fuertes"] == 1 and mun_txt:
        cod, forma = "X", "un_token"
    else:
        cod, forma = "0", ("un_token" if mejor["fuertes"] == 1 else "no")
    ot = otras.en(bloques, vic["id"], vic["anio"]) if otras is not None else []
    return {"codigo_A": cod, "A_forma_nombre": forma, "A_posiciones": mejor["pos"], "A_posiciones_total": len(nom),
            "A_tokens_fuertes": mejor["fuertes"], "A_parrafo": mejor["i"], "A_termino_muerte": mejor["muerte"],
            "A_municipio_en_texto": mun_txt, "A_sin_nombre_rol_lugar": sin_nombre, "A_otras_victimas": len(ot),
            "A_otras_ids": ";".join(ot)}


if __name__ == "__main__":
    entrada, salida = sys.argv[1], sys.argv[2]
    import c04_codificador_B as c04                      # mismo texto que B (v10 o, con --texto v9, el de la cache de la v9)
    c04.PREFERIR_V9 = "--texto" in sys.argv and sys.argv[sys.argv.index("--texto") + 1] == "v9"
    P = pd.read_csv(entrada, dtype=str)
    V = cargar_victimas(); O = Otras(V)
    filas, sin_texto = [], 0
    for r in P.drop_duplicates(["id_nota", "id_victima"]).itertuples():
        nota = c04.texto_nota(r.id_nota)
        if nota is None or r.id_victima not in V.index:
            sin_texto += 1
            filas.append({"id_nota": r.id_nota, "id_victima": r.id_victima, "codigo_A": "", "A_sin_texto": 1}); continue
        filas.append({"id_nota": r.id_nota, "id_victima": r.id_victima, **codificar_A(nota, V.loc[r.id_victima], O), "A_sin_texto": 0})
    A = pd.DataFrame(filas); A.to_csv(salida, index=False)
    print("pares", len(A), "sin texto", sin_texto); print(A.codigo_A.value_counts().to_dict())
