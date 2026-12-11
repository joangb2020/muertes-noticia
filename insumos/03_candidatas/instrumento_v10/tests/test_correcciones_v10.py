# test_correcciones_v10.py: una o más pruebas por corrección del instrumento v10 (lista del informe del instrumento, 1 a 11).
# Sintéticas (sin datos reales salvo donde se dice). Víctimas y notas inventadas.
import sys, pathlib
import numpy as np, pandas as pd
import pytest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import instrumento as I


def V(nombre="Jhon Fredy Ficticio Inventado", municipio="Tumaco", departamento="Nariño", fecha="2025-03-01", **kw):
    return dict(nombre=nombre, municipio=municipio, departamento=departamento, fecha=pd.Timestamp(fecha), **kw)


def N(titulo="", fecha="2025-03-02", url=None):
    if url is None: url = "https://medio.example/n/" + str(abs(hash((titulo, fecha))))
    return dict(url=url, fecha=fecha, titulo=titulo)


def correr(victimas, notas, modo="v10", **kw):
    prep = I.preparar_casos(pd.DataFrame(victimas), modo)
    m = I.preparar_notas(pd.DataFrame(notas), modo)
    if "margen" in kw: m["margen"] = kw.pop("margen")
    if "margen_antes" in kw: m["margen_antes"] = kw.pop("margen_antes")
    return prep, I.emparejar_medio(m, prep, ya_preparadas=True, **kw)


def celda(victimas, notas, k=0, **kw):
    prep, r = correr(victimas, notas, **kw)
    return I.resumir_celda(r["hits"].get(k, []), victimas[k]["fecha"], None, "v10"), r


# ------------------------------------------------------------------ 1. un solo módulo parametrizado
def test_1_la_ventana_es_un_parametro():
    v = [V()]; n = [N("Asesinan a Jhon Fredy Ficticio Inventado", fecha="2025-03-10")]
    assert celda(v, n)[0]["y"] == 1
    assert celda(v, n, vent=(-1, 7))[0]["y"] == 0


def test_1_el_modo_v9_y_el_v10_salen_del_mismo_modulo():
    v = [V(municipio="Argelia", departamento="Cauca")]; n = [N("Asesinan a líder social en Argelia, Antioquia")]
    prep9 = I.preparar_casos(pd.DataFrame(v), "v9")
    assert I.emparejar(pd.DataFrame(n), prep9)[0][0][:2] == ("P", True)       # la v9 la daba cierta
    assert celda(v, n)[0]["y"] == 0                                           # la v10 no


# ------------------------------------------------------------------ 4. fechas en hora de Bogotá
@pytest.mark.parametrize("marca, dia", [("2025-03-05T02:00:00Z", "2025-03-04"), ("2025-03-05T04:59:59+00:00", "2025-03-04"),
                                        ("2025-03-05T05:00:00Z", "2025-03-05"), ("2025-03-04T21:00:00-05:00", "2025-03-04"),
                                        ("2025-03-04", "2025-03-04"), ("", "")])
def test_4_a_bogota(marca, dia):
    assert I.a_bogota(marca) == dia


def test_4_la_fecha_de_la_pagina_manda_sobre_el_mapa():
    f, fu = I.resolver_fecha("blu", "https://www.bluradio.com/x/y", "2025-05-20", "", "lastmod", "", "2025-05-01T23:30:00Z")
    assert (f, fu) == ("2025-05-01", "pagina_datePublished")


def test_4_orden_de_fuentes_sin_pagina():
    assert I.resolver_fecha("infobae", "https://www.infobae.com/colombia/2025/03/04/nota-ficticia-de-ejemplo/", "2025-03-05", "2025-03-05T02:00:00Z", "publicacion")[1] == "mapa_publicacion_bogota"
    assert I.resolver_fecha("infobae", "https://www.infobae.com/colombia/2025/03/04/nota-ficticia-de-ejemplo/", "2025-03-05")  == ("2025-03-04", "ruta")
    assert I.resolver_fecha("espectador", "https://www.elespectador.com/x/", "2025-04-01", "", "lastmod", "2025-03-04") == ("2025-03-04", "dia_pedido")
    assert I.resolver_fecha("blu", "https://www.bluradio.com/x", "2025-04-01", "", "lastmod")[1] == "mapa_lastmod"


def test_4_nota_con_fecha_poco_fiable_despues_de_la_ventana_queda_por_confirmar_y_no_es_coincidencia():
    v = [V()]; n = [N("Asesinan a Jhon Fredy Ficticio Inventado", fecha="2025-03-30")]   # t+29 por lastmod
    c, r = celda(v, n, margen=30, extras=True)
    assert c["y"] == 0 and [e["motivo"] for e in r["extras"]] == ["fecha_por_confirmar"]


def test_4_fecha_a_un_dia_del_borde_inicial_queda_por_confirmar():
    v = [V()]; n = [N("Asesinan a Jhon Fredy Ficticio Inventado", fecha="2025-02-25")]   # t-4
    c, r = celda(v, n, margen=1, margen_antes=1, extras=True)
    assert c["y"] == 0 and r["extras"][0]["motivo"] == "fecha_por_confirmar"


# ------------------------------------------------------------------ 5. lugar: slug y titular, departamentos, homónimos, DIVIPOLA
def test_5_el_departamento_en_las_carpetas_de_la_url_no_cuenta():
    v = [V(municipio="Valledupar", departamento="Cesar")]
    n = [N("", url="https://www.medio.co/cesar/judicial/asesinan-a-lider-social/")]
    assert celda(v, n)[0]["y"] == 0


def test_5_el_departamento_en_el_slug_si_cuenta():
    v = [V(municipio="Valledupar", departamento="Cesar")]
    n = [N("", url="https://www.medio.co/judicial/asesinan-a-lider-social-en-el-cesar/")]
    assert (celda(v, n)[0]["y"], celda(v, n)[0]["regla"]) == (1, "R")


def test_5_P_con_otro_departamento_queda_ambigua_y_no_se_descarta():
    v = [V(municipio="Rionegro", departamento="Antioquia")]
    c, r = celda(v, [N("Asesinan a líder comunal en Rionegro, Santander")])
    assert (c["y"], c["incierta"]) == (0, 1) and r["hits"][0][0].motivo == "otro_departamento"


def test_5_municipio_homonimo_sin_departamento_queda_ambiguo():
    v = [V(municipio="Argelia", departamento="Cauca")]
    c, r = celda(v, [N("Asesinan a líder campesino en Argelia")])
    assert (c["y"], c["incierta"]) == (0, 1) and r["hits"][0][0].motivo == "homonimo_sin_departamento"


def test_5_municipio_homonimo_con_su_departamento_es_cierto():
    v = [V(municipio="Argelia", departamento="Cauca")]
    assert celda(v, [N("Asesinan a líder campesino en Argelia, Cauca")])[0]["y"] == 1


@pytest.mark.parametrize("municipio, departamento, titular", [
    ("Vistahermosa", "Meta", "Asesinan a líder campesino en Vista Hermosa, Meta"),
    ("Vista Hermosa", "Meta", "Asesinan a líder campesino en Vistahermosa"),
    ("Santa Bárbara de Iscuandé", "Nariño", "Asesinan a líder social en Iscuandé"),
    ("El Litoral del San Juan", "Chocó", "Asesinan a líder indígena en el Litoral del San Juan"),
    ("Villagarzón", "Putumayo", "Asesinan a líder social en Villa Garzón"),
])
def test_5_formas_de_prensa_del_municipio(municipio, departamento, titular):
    assert celda([V(municipio=municipio, departamento=departamento)], [N(titular)])[0]["regla"] == "P"


def test_5_tabla_de_municipios_trae_divipola_y_homonimos():
    assert len(I.MUNICIPIOS) > 1100 and (I.MUNICIPIOS.divipola != "").sum() > 200
    assert {"argelia", "la union", "san pablo", "bolivar"} <= I.HOMONIMOS


# ------------------------------------------------------------------ 6. ambigüedad y número de víctimas
def test_6_victima_nombrada_entra_al_grupo_de_ambiguedad():
    vs = [V("Jhon Fredy Ficticio Inventado", fecha="2025-03-01"), V("Ana Prueba Ejemplo", fecha="2025-03-10")]
    prep, r = correr(vs, [N("Capturan al asesino de Jhon Fredy Pérez, líder social de Tumaco", fecha="2025-03-11")])
    assert r["hits"][1][0].cierta is False and r["hits"][1][0].motivo == "nombra_a_otra_victima"


def test_6_companera_de_hecho_de_una_victima_nombrada_es_cierta():
    vs = [V("Jhon Fredy Ficticio Inventado", id_hecho="h1"), V("Ana Prueba Ejemplo", id_hecho="h1")]
    prep, r = correr(vs, [N("Asesinan a Jhon Fredy Pérez y a una lideresa social en Tumaco")])
    assert r["hits"][1][0].cierta is True


@pytest.mark.parametrize("tx, n", [(" asesinan a tres lideres en tumaco ", 3), (" asesinan a 4 firmantes ", 4), (" masacre en tumaco ", 3),
                                   (" dos dias despues asesinan a lider ", 1), (" un muerto y cinco mas heridos ", 1),
                                   (" van 101 lideres asesinados ", 2), (" cinco muertos en una nueva masacre dos lideres comunales ", 5)])
def test_6_numero_de_victimas(tx, n):
    assert I.numero_victimas(tx) == n


# ------------------------------------------------------------------ 7. rol núcleo y genérico; R nunca arista
def test_7_rol_generico_deja_la_coincidencia_ambigua():
    c, r = celda([V()], [N("Asesinan a docente en Tumaco, Nariño")])
    assert (c["y"], c["incierta"]) == (0, 1) and r["hits"][0][0].motivo == "rol_generico"


def test_7_presidente_de_junta_es_rol_nucleo():
    assert celda([V()], [N("Asesinan al presidente de la junta de Tumaco, Nariño")])[0]["y"] == 1


def test_7_R_solo_da_candidata_por_leer():
    c, _ = celda([V(municipio="Ipiales")], [N("Asesinan a líder social en Nariño")])
    assert (c["y"], c["y_np"], c["solo_R"]) == (1, 0, 1)
    assert I.estado_celda(True, c["y"], c["incierta"], c["solo_R"]) == "positivo R por leer"


# ------------------------------------------------------------------ 8. léxico de muerte y N más estricto
@pytest.mark.parametrize("titular", ["Fallece Jhon Fredy Pérez, líder social", "Feminicidio de Ana Prueba Ejemplo en Tumaco",
                                     "Sepultan a Jhon Fredy Ficticio Inventado", "Lo citaron para matarlo: Jhon Fredy Pérez"])
def test_8_lexico_de_muerte_ampliado(titular):
    nombre = "Ana Prueba Ejemplo" if "Ana" in titular else "Jhon Fredy Ficticio Inventado"
    assert celda([V(nombre)], [N(titular)])[0]["regla"] == "N"


def test_8_ultima_hora_no_es_palabra_de_muerte():
    assert not I.VIOL10.search(" ultima hora jhon fredy ficticio inventado gana premio ")


def test_8_N_sin_contiguidad_ni_segundo_ancla_no_basta():
    c, _ = celda([V("Jhon Fredy Ficticio Inventado")], [N("Muere Gómez, el actor; Jhon habló con Pérez")])
    assert c["y"] == 0


def test_8_N_sin_contiguidad_con_rol_nucleo_y_apellido_no_comun():
    c, _ = celda([V("Yeison Andrés Quiñones Caicedo")], [N("Quiñones, líder comunal: asesinan a Yeison en zona rural")])
    assert c["regla"] == "N"


def test_8_nombres_de_pila_ampliados():
    assert {I.key(w) for w in ("ferney", "james", "edgar", "julian")} <= I.GIVENK10


# ------------------------------------------------------------------ 9. huecos contra el mismo día de la semana
def _serie(DIAS, entre_semana=40, fin=6):
    return [d for d in DIAS for _ in range(fin if d.dayofweek >= 5 else entre_semana)]


def test_9_fines_de_semana_flojos_no_son_huecos_en_v10():
    DIAS = pd.date_range("2025-01-01", "2025-03-31")
    f = _serie(DIAS)
    ok9, h9, _ = I.cobertura("lasilla", f, DIAS, None, "v9", "a03")
    ok10, h10, _ = I.cobertura("lasilla", f, DIAS, None, "v10")
    assert h9.sum() > 20 and h10.sum() == 0


def test_9_un_dia_caido_si_es_hueco():
    DIAS = pd.date_range("2025-01-01", "2025-03-31")
    f = [d for d in _serie(DIAS) if d != pd.Timestamp("2025-02-12")]
    _, h10, _ = I.cobertura("lasilla", f, DIAS, None, "v10")
    assert list(h10[h10].index) == [pd.Timestamp("2025-02-12")]


def test_9_listado_completo_exento_de_volumen_y_acotado_a_lo_pedido():
    DIAS = pd.date_range("2024-12-29", "2025-03-31")
    f = [d for d in _serie(DIAS, 2, 0) if d >= pd.Timestamp("2025-01-05")]
    ok, h, _ = I.cobertura("las2orillas", f, DIAS, None, "v10", inicio_listado="2025-01-01", dias_fallidos=["2025-02-10"])
    assert h.sum() == 0 and not ok[pd.Timestamp("2024-12-30")] and ok[pd.Timestamp("2025-01-02")] and ok[pd.Timestamp("2025-01-11")]
    assert not ok[pd.Timestamp("2025-02-10")]


# ------------------------------------------------------------------ 10. hecho y crisis como atributos
def test_10_crisis_del_catatumbo_y_grupo_espacio_tiempo():
    vs = [V("Ana Prueba Ejemplo", "Tibú", "Norte de Santander", "2025-01-17"), V("Luz Mery Rentería", "Teorama", "Norte de Santander", "2025-01-19"),
          V("Omar Quiñones Caicedo", "Tumaco", "Nariño", "2025-01-18")]
    c = I.preparar_casos(pd.DataFrame(vs)).casos
    assert list(c.crisis) == ["catatumbo_2025", "catatumbo_2025", ""]
    assert c.grupo_et[0] == c.grupo_et[1] != c.grupo_et[2] and list(c.tam_grupo_et) == [2, 2, 1]


# ------------------------------------------------------------------ 11. candidatas extra a lectura
def test_11_N_antes_de_t_menos_3_es_cobertura_previa_y_no_coincidencia():
    c, r = celda([V()], [N("Atentado contra Jhon Fredy Ficticio Inventado", fecha="2025-02-15")], extras=True)
    assert c["y"] == 0 and [(p["motivo"], p["demora"]) for p in r["previas"]] == [("N_cobertura_previa", -14)]


def test_11_violencia_y_municipio_sin_rol():
    c, r = celda([V(municipio="Argelia", departamento="Cauca")], [N("Asesinan a un hombre en Argelia, Cauca")], extras=True)
    assert c["y"] == 0 and r["extras"][0]["motivo"] == "violencia_municipio_sin_rol"


def test_11_apellido_raro_con_rol_y_violencia():
    v = [V("Jhon Fredy Dovigama Gómez", municipio="Ipiales")]
    frec = {I.key("dovigama"): 1}
    c, r = celda(v, [N("Asesinan a líder Dovigama en zona rural")], extras=True, frec=frec, umbral_raro=10)
    assert c["y"] == 0 and r["extras"][0]["motivo"] == "apellido_raro_rol_violencia"


# ------------------------------------------------------------------ URL canónica (PRU-11)
def test_url_canonica():
    a = I.url_canonica("https://www.medio.co/judicial/asesinan-a-lider/?utm=x#y")
    assert a == I.url_canonica("http://medio.co/judicial/asesinan-a-lider/amp/") == "medio.co/judicial/asesinan-a-lider"
    assert "nariño" in I.url_canonica("https://m.co/lider-en-nari%C3%B1o/")
