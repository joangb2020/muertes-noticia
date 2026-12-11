# test_ampliada.py: búsqueda ampliada (VAL-02, VAL-04) y confirmación por el cuerpo. Sintéticas.
import sys, pathlib
import pandas as pd
import pytest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import instrumento as I


def V(nombre="Jhon Fredy Ficticio Inventado", municipio="Tumaco", departamento="Nariño", fecha="2025-03-01", **kw):
    return dict(nombre=nombre, municipio=municipio, departamento=departamento, fecha=pd.Timestamp(fecha), **kw)


def amp(victimas, titulos, fecha="2025-03-02", ya=None):
    prep = I.preparar_casos(pd.DataFrame(victimas))
    n = pd.DataFrame([dict(url=f"https://m.co/n/{k}", fecha=fecha, titulo=t) for k, t in enumerate(titulos)])
    return I.buscar_ampliada(I.preparar_notas(n, filtro_violencia=False), prep, ya=ya)


@pytest.mark.parametrize("titulo, prioridad, ancla", [
    ("Investigan la muerte de un funcionario de la alcaldía de Tumaco", 2, "municipio"),
    ("Asesinan a periodista y locutor en zona rural", 4, "oficio"),
    ("Asesinan a otro líder social en el país", 3, "rol_nucleo"),
    ("Hallan sin vida a un hombre en Nariño", 5, "departamento_o_subregion"),
    ("Sepultan a Gómez entre aplausos", 1, "apellido"),
    ("Comunera indígena es la víctima del ataque en la vereda El Pinal", 2, "lugar_detalle"),
])
def test_anclas(titulo, prioridad, ancla):
    r = amp([V(lugar_detalle="El Pinal")], [titulo])
    assert r and r[0]["prioridad"] == prioridad and ancla in r[0]["anclas"]


@pytest.mark.parametrize("titulo", ["Asesinan a periodista en Pasto", "Hallan sin vida a un hombre en el Cauca", "Gran fiesta en Tumaco"])
def test_sin_ancla_propia_o_sin_muerte_no_es_candidata(titulo):
    assert amp([V()], [titulo]) == []


def test_lo_ya_propuesto_no_se_repite():
    prep = I.preparar_casos(pd.DataFrame([V()]))
    n = I.preparar_notas(pd.DataFrame([dict(url="https://m.co/n/1", fecha="2025-03-02", titulo="Asesinan a un hombre en Tumaco")]), filtro_violencia=False)
    assert I.buscar_ampliada(n, prep, ya={(0, "m.co/n/1")}) == []


def test_ventana_corta_marcada():
    assert amp([V()], ["Asesinan a un hombre en Tumaco"], fecha="2025-03-10")[0]["ventana_corta"] == 0


def test_confirmar_por_cuerpo_con_grafia_distinta():
    r = I.confirmar_por_cuerpo("El líder Jhon Fredi Peres Gomes fue asesinado anoche en Tumaco.", "Jhon Fredy Ficticio Inventado")
    assert r["resultado"] == "nombre" and r["sugerencia"] == "1"


def test_confirmar_por_cuerpo_sin_nombre_nunca_da_1():
    r = I.confirmar_por_cuerpo("Un líder social fue asesinado en Tumaco este domingo.", "Jhon Fredy Ficticio Inventado", "Tumaco",
                               fecha_hecho="2025-03-01", fecha_nota="2025-03-02")
    assert r["sugerencia"] == "X"
    assert I.confirmar_por_cuerpo("Un comerciante murió en Pasto.", "Jhon Fredy Ficticio Inventado", "Tumaco")["sugerencia"] == "0"


def test_confirmar_por_cuerpo_nombres_de_pila_solos_no_bastan():
    assert I.confirmar_por_cuerpo("Jhon y Fredy jugaron fútbol en Tumaco.", "Jhon Fredy Ficticio Inventado")["resultado"] != "nombre"
