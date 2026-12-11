# test_instrumento.py: pruebas del instrumento (instrumento.py). Se corren con pytest o, si pytest no carga (en la maquina
# falta pygments), con: python -I test_instrumento.py
# Las pruebas unitarias fijan el comportamiento de la v9 (incluidos sus defectos conocidos, marcados como "v9"): si la
# revision corrige una regla, la prueba correspondiente debe cambiar a proposito y quedar en el informe de diferencias.
# test_reproduce_v9_2024 es la prueba de regresion: con las entradas de la v9, el modulo debe dar las mismas tablas.
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import instrumento as ins


def test_norm():
    assert ins.norm("Líder  ASESINADO en Tumaco-Nariño!") == "lider asesinado en tumaco narino"


def test_key_fonetica():
    assert ins.key("darly") == ins.key("darlis") == "darli"      # Darly ~ Darlis
    assert ins.key("giovanny") == ins.key("giovanni")
    assert ins.key("marcos") == ins.key("marco")
    assert ins.key("chavez") == "chabe"                           # la h despues de c se conserva; la s final se cae


def test_texto_usa_ruta_y_titular():
    tx = ins.texto("https://www.ejemplo.com/judicial/asesinan-lider-en-tibu/", "Título")
    assert tx == " judicial asesinan lider en tibu titulo "
    assert ins.texto("https://x.co/a-b", float("nan")) == " a b "


def test_regla_nombre():
    nomk = ins.tokens_nombre("José Antonio Ficticio Inventado")
    assert ins.regla_nombre(nomk, {ins.key(t) for t in "asesinan a jose ficticio".split()})
    assert not ins.regla_nombre(nomk, {ins.key(t) for t in "asesinan a jose antonio".split()})   # solo nombres de pila comunes
    assert not ins.regla_nombre(nomk, {ins.key(t) for t in "asesinan a ficticio".split()})           # un solo token


def test_regla_lugar():
    assert ins.regla_lugar(" lider asesinado en tibu ", "tibu", "norte de santander", ["catatumbo"]) == "P"
    assert ins.regla_lugar(" lider asesinado en el catatumbo ", "tibu", "norte de santander", ["catatumbo"]) == "R"
    assert ins.regla_lugar(" lider asesinado en norte de santander ", "tibu", "norte de santander", []) == "R"
    assert ins.regla_lugar(" lider asesinado en valle del cauca ", "suarez", "cauca", []) == ""   # Valle del Cauca no es Cauca
    assert ins.regla_lugar(" lider asesinado en quilichao ", "santander de quilichao", "cauca", []) == "P"   # alias


def test_numero_victimas():
    assert ins.numero_victimas(" asesinan a lider ") == 1
    assert ins.numero_victimas(" asesinan a dos lideres ") == 2
    assert ins.numero_victimas(" masacre de cinco campesinos ") == 5
    assert ins.numero_victimas(" asesinan a lideres ") == 2


def test_ventana():
    f = np.array(["2024-01-10", "2024-01-31", "2024-02-02"], dtype="datetime64[D]")
    # nota del 2024-01-31: entra la victima del 10 (t+21) y la del 31 (t), y la del 2 de febrero (t-2)
    assert list(ins.en_ventana(pd.Timestamp("2024-01-31").date(), f)) == [0, 1, 2]
    assert list(ins.en_ventana(pd.Timestamp("2024-02-01").date(), f)) == [1, 2]       # t+22 para la del 10: fuera
    assert list(ins.en_ventana(pd.Timestamp("2024-01-06").date(), f)) == []          # t-4 para la del 10: fuera


def test_estado():
    assert ins.estado(False, 1, 0) == "nota en ventana incompleta"
    assert ins.estado(False, 0, 1) == "ventana no observada"
    assert ins.estado(True, 1, 0) == "nota localizada"
    assert ins.estado(True, 0, 1) == "lectura ambigua"
    assert ins.estado(True, 0, 0) == "ausencia en ventana cubierta"


def test_ambiguedad_y_colectiva():
    casos = ins.preparar_casos(pd.DataFrame({
        "id_caso": ["A", "B"], "nombre": ["Ana Ruiz Toro", "Luis Pardo Mesa"], "fecha": pd.to_datetime(["2024-03-01", "2024-03-02"]),
        "municipio": ["Tibú", "Tibú"], "departamento": ["Norte de Santander", "Norte de Santander"]}))
    def una(url):
        notas = ins.notas_violencia(pd.DataFrame({"url": [url], "fecha": ["2024-03-03"], "titulo": [""]}), "2024-01-01", "2024-12-31")
        return ins.coincidencias(notas, casos)
    h = una("https://x.co/asesinan-a-lider-en-tibu")             # una victima, dos casos posibles: incierta
    assert {i: [x[:2] for x in v] for i, v in h.items()} == {0: [("P", False)], 1: [("P", False)]}
    h = una("https://x.co/asesinan-a-dos-lideres-en-tibu")       # nota colectiva que cubre a las dos: cierta
    assert {i: [x[:2] for x in v] for i, v in h.items()} == {0: [("P", True)], 1: [("P", True)]}
    # defecto de la v9: la nota nombra a A (regla N) y por eso A sale del grupo de lugar; B queda sola en el grupo P y la
    # nota se le asigna como CIERTA aunque es de A. Esta prueba fija el comportamiento v9; la v10 deberia cambiarla.
    h = una("https://x.co/asesinan-a-lider-ana-ruiz-en-tibu")
    assert {i: [x[:2] for x in v] for i, v in h.items()} == {0: [("N", True)], 1: [("P", True)]}


def test_reproduce_v9_2024():
    """Regresion: con los casos del piloto y los mapas de ext2024, el modulo reproduce exactamente las tablas de la v9."""
    from comun_nac import PIL, EXT24, PERIODOS
    import n02_emparejar as w
    ini, fin = PERIODOS[2024]
    cp = ins.preparar_casos(w.casos_piloto(2024))
    mapas, dias = w.leer_mapas(EXT24 / "datos" / "sitemaps")
    cel, ev, _ = ins.emparejar(cp, mapas, dias, ini, fin)
    norm_csv = lambda t: t.replace("\r\n", "\n")
    assert norm_csv(cel.to_csv(index=False)) == norm_csv((EXT24 / "resultados" / "celdas_2024.csv").read_text(encoding="utf-8"))
    assert norm_csv(ev.to_csv(index=False)) == norm_csv((EXT24 / "resultados" / "evidencia_urls_2024.csv").read_text(encoding="utf-8"))
    DIAS = pd.date_range(str(ini), str(fin))
    cubre = {m: ins.cobertura_medio(m, mapas[m], dias[m], DIAS)[0] for m in ins.MEDIOS}
    tres = ins.estados(pd.read_csv(EXT24 / "resultados" / "celdas_2024.csv"), cp.set_index("id_caso").fecha, cubre)
    assert norm_csv(tres.to_csv(index=False)) == norm_csv((EXT24 / "resultados" / "celdas_tres_estados_2024.csv").read_text(encoding="utf-8"))


if __name__ == "__main__":
    fallas = 0
    for nombre, f in list(globals().items()):
        if nombre.startswith("test_") and callable(f):
            try:
                f(); print("ok   ", nombre)
            except AssertionError as e:
                fallas += 1; print("FALLA", nombre, e)
    print("fallas:", fallas)
    sys.exit(1 if fallas else 0)
