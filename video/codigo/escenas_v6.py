"""Escenas del video v6. Una clase por escena; los tiempos salen de guion_v6.json (ver estilo_v6.py).
Datos: ..\\datos\\agregados_v6.json (datos_v6.py, desde el repositorio y su registro de cifras) y
..\\datos\\red_anonima_LOCAL.json (418 filas anónimas por 11 medios: 1 nota, 0 cero, -1 sin observar; régimen de la base).
Las escenas siguen el orden y las figuras del artículo corto: matriz de tres estados (Figura 1), la cifra y su intervalo,
su sensibilidad (Figura 4), el NODF en el ejemplo (Figura 2), el nulo y la escalera (Figuras 2c y 5a), lo que queda por
encima, la corrección de Holm (Figura 5b), la cercanía regional, la logística mixta (Figura 6a) y la captura y recaptura
(Figura 6b). Ningún identificador: el orden de las víctimas está barajado.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from estilo_v6 import *

AG = json.load(open(os.path.join(DATOS, "agregados_v6.json"), encoding="utf-8"))
C = AG["cif"]
R = json.load(open(os.path.join(DATOS, "red_anonima_LOCAL.json"), encoding="utf-8"))
MAT = np.array(R["M"], dtype=int)
NV, NM = MAT.shape
GRADO = (MAT == 1).sum(1)
NNA = (MAT == -1).sum(1)
SIN = GRADO == 0
ORDEN_MEDIOS = ["Caracol Radio", "Infobae", "Blu Radio", "El Espectador", "Vanguardia", "El Heraldo", "Colombia Informa",
                "La Silla Vacía", "Cambio", "Las2orillas", "Verdad Abierta"]          # filas de la Figura 1
FILAS = [R["medios"].index(m) for m in ORDEN_MEDIOS]
_rng = np.random.default_rng(11)
_baraja = _rng.permutation(NV)
# columnas: grado de mayor a menor (como la Figura 1); entre las sin nota, primero las que tienen todo observado
_clave = np.array([(-GRADO[i], NNA[i] > 0 if SIN[i] else 0, k) for k, i in enumerate(_baraja)],
                  dtype=[("g", int), ("na", int), ("k", int)])
COLS = _baraja[np.argsort(_clave, order=["g", "na", "k"])]
assert SIN.sum() == int(C["nSinNota"]) and (SIN & (NNA == 0)).sum() == int(C["nCotaInf"])
assert (MAT == 1).sum() == int(C["nUnos"]) and (MAT == 0).sum() == int(C["nCeros"]) and (MAT == -1).sum() == int(C["nNA"])

GRIS0 = "#3a424d"                 # cero, visible sobre el fondo oscuro
PX = 135                           # píxeles por unidad a 1080p


def coma(x, d=1):
    return f"{x:.{d}f}".replace(".", ",")


def miles(n):
    return f"{int(n):,}".replace(",", " ")


def rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


COLOR_ESTADO = {1: rgb(TEAL), 0: rgb(GRIS0), -1: rgb(AMBER)}


def img_matriz(M, ancho, alto_fila, gap, mapa=None):
    """matriz filas x columnas como imagen nítida (cada celda un bloque de color; huecos transparentes entre filas)"""
    mapa = mapa or COLOR_ESTADO
    nf, nc = M.shape
    W = max(nc, int(round(ancho * PX)))
    hr, g = int(round(alto_fila * PX)), int(round(gap * PX))
    H = nf * hr + (nf - 1) * g
    arr = np.zeros((H, W, 4), np.uint8)
    xe = np.round(np.linspace(0, W, nc + 1)).astype(int)
    for r in range(nf):
        y0 = r * (hr + g)
        for c in range(nc):
            arr[y0:y0 + hr, xe[c]:xe[c + 1], :3] = mapa[M[r, c]]
            arr[y0:y0 + hr, xe[c]:xe[c + 1], 3] = 255
    im = ImageMobject(arr)
    im.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
    im.width = ancho
    im.stretch_to_fit_height(nf * alto_fila + (nf - 1) * gap)
    return im


def rayado(x0, x1, y, h, color=INK2, paso=0.13, ancho=1.6):
    """barra hueca rayada (escenario de medición, como en la Figura 4)"""
    g = VGroup(Rectangle(width=x1 - x0, height=h, color=color, stroke_width=2).move_to([(x0 + x1) / 2, y, 0]))
    yb, yt = y - h / 2, y + h / 2
    s = x0 - h
    while s < x1:
        a, b = [s, yb], [s + h, yt]
        if a[0] < x0:
            a = [x0, yb + (x0 - s)]
        if b[0] > x1:
            b = [x1, yb + (x1 - s)]
        if b[0] > a[0] + 1e-3:
            g.add(Line([*a, 0], [*b, 0], color=color, stroke_width=ancho))
        s += paso
    return g


class EscenaV6(Escena):
    def fin(self, i):
        return self.e["frases"][i]["fin"]

    def en(self, i, x):
        """momento a la fracción x de la frase i"""
        fr = self.e["frases"][i]
        return fr["t"] + x * (fr["fin"] - 0.2 - fr["t"])


# ====================================================================== 01 la pregunta
_cx = np.linspace(-5.55, 5.55, 38)
_cy = np.linspace(0.95, -1.75, 11)
POS_REJ = np.array([[x, y] for y in _cy for x in _cx])[_rng.permutation(NV)]


class E01Pregunta(EscenaV6):
    clave = "e01"

    def construir(self):
        tit = N("¿Qué muertes son noticia?", 98, INK)
        sub = T("una red de víctimas y medios", 30, TEAL)
        cab = VGroup(tit, sub).arrange(DOWN, buff=0.35).move_to([0, 0.35, 0])
        self.play(FadeIn(tit, shift=UP * 0.25, run_time=1.2), FadeIn(sub, shift=UP * 0.15, run_time=1.2))
        self.hasta(2.4)
        self.play(FadeOut(cab, shift=UP * 0.35, run_time=0.7))
        dots = VGroup(*[Dot([p[0], p[1], 0], radius=0.045, color=INK2) for p in POS_REJ])
        for d in dots:
            d.set_opacity(0)
        self.add(dots)
        vt = ValueTracker(0)
        cont = always_redraw(lambda: N(str(int(round(vt.get_value()))), 112, INK).move_to([0, 2.35, 0]))
        orden = np.argsort(_rng.random(NV) + POS_REJ[:, 0] * 0.02)
        pos_orden = np.empty(NV); pos_orden[orden] = np.arange(NV) / NV

        def enc(m, alpha):
            for k, d in enumerate(m):
                d.set_opacity(np.clip((alpha - pos_orden[k] * 0.75) / 0.25, 0, 1))
        self.add(cont)
        self.play(UpdateFromAlphaFunc(dots, enc), vt.animate.set_value(C["nVic"]), run_time=2.4, rate_func=linear)
        cont.clear_updaters()
        info = VGroup(T("víctimas en 2024 y 2025", 26, INK2),
                      MK(f'<span foreground="{INK}">{int(C["cifLideres"])}</span> líderes sociales  ·  '
                         f'<span foreground="{INK}">{int(C["cifFirmantes"])}</span> firmantes de paz', 22, MUTED)
                      ).arrange(DOWN, buff=0.14).next_to(cont, DOWN, buff=0.12)
        self.play(FadeIn(info, shift=UP * 0.1), run_time=0.6)
        self.hasta(self.f(2) - 0.2)
        nota = T("La lista se elabora en parte con prensa: todo lo que sigue es relativo a ella.", 25, INK2).move_to([0, -2.3, 0])
        self.play(FadeIn(nota, shift=UP * 0.08), run_time=0.6)
        self.hasta(self.e["dur"] - 0.45)
        self.play(FadeOut(VGroup(info, nota, cont)), run_time=0.4)


# ====================================================================== 02 la matriz de tres estados (Figura 1)
MX0, MX1, MTOP, MFILA, MGAP = -4.25, 6.45, 2.2, 0.26, 0.05
MALTO = NM * MFILA + (NM - 1) * MGAP


def matriz_completa():
    M = MAT[COLS][:, FILAS].T
    im = img_matriz(M, MX1 - MX0, MFILA, MGAP)
    im.move_to([(MX0 + MX1) / 2, MTOP - MALTO / 2, 0])
    etq = VGroup(*[T(ORDEN_MEDIOS[r], 19, INK2).move_to([MX0 - 0.15, MTOP - MFILA / 2 - r * (MFILA + MGAP), 0], aligned_edge=RIGHT)
                   for r in range(NM)])
    return im, etq


def leyenda_estados(y=-1.75):
    items = [(TEAL, "con nota localizada", C["nUnos"]), (GRIS0, "en cero", C["nCeros"]), (AMBER, "sin observar", C["nNA"])]
    g = VGroup()
    for col, txt, n in items:
        g.add(VGroup(Square(0.26, stroke_width=0).set_fill(col, 1), T(txt, 22, INK2), N(miles(n), 34, INK)).arrange(RIGHT, buff=0.16))
    g.arrange(RIGHT, buff=0.7).move_to([0.6, y, 0])
    return g


class E02Matriz(EscenaV6):
    clave = "e02"

    def construir(self):
        im, etq = matriz_completa()
        cab = MK(f'<span foreground="{TEAL}">Base del recuento</span>:  <span foreground="{INK}">{int(C["nVic"])}</span> víctimas × <span foreground="{INK}">{int(C["cifMedios"])}</span> medios = '
                 f'<span foreground="{INK}">{miles(C["nCeldas"])}</span> celdas', 26, INK2).move_to([1.1, 2.75, 0])
        pie = T("víctimas en columnas, de más medios con nota a ninguno; sin identificadores", 18, MUTED).move_to([1.1, MTOP - MALTO - 0.25, 0])
        self.play(LaggedStart(*[FadeIn(e, shift=RIGHT * 0.1) for e in etq], lag_ratio=0.06), run_time=1.0)
        self.play(FadeIn(im), FadeIn(pie), run_time=1.4)
        self.play(FadeIn(cab, shift=DOWN * 0.08), run_time=0.6)
        self.hasta(self.f(1) - 0.1)
        ley = leyenda_estados()
        for k, it in enumerate(ley):
            self.play(FadeIn(it, shift=UP * 0.08), run_time=0.45)
            self.hasta(self.en(1, 0.22 * (k + 1)))
        faltante = T("sin observar: el archivo no cubre esas fechas o la lectura no alcanzó a decidir;\nes un dato faltante, no un cero",
                     22, AMBER, line_spacing=0.9).move_to([0.6, -2.28, 0])
        self.play(Indicate(ley[2], color=AMBER, scale_factor=1.08), FadeIn(faltante), run_time=0.8)
        self.hasta(self.e["dur"] - 0.05)


# ====================================================================== 03 la cifra y su intervalo
class E03Cifra(EscenaV6):
    clave = "e03"

    def construir(self):
        im, etq = matriz_completa()
        ley = leyenda_estados()
        self.add(im, etq, ley)
        # llave sobre las 64 columnas de la derecha
        x64 = MX1 - (MX1 - MX0) * C["nSinNota"] / NV
        llave = BraceBetweenPoints([x64, MTOP + 0.06, 0], [MX1, MTOP + 0.06, 0], direction=UP, color=AMBER)
        lt = T(f'{int(C["nSinNota"])} sin nota localizada', 22, AMBER).next_to(llave, UP, buff=0.08)
        self.play(GrowFromCenter(llave), FadeIn(lt), run_time=0.7)
        self.play(FadeOut(ley), run_time=0.3)
        # el bloque de las 64 se amplía: 28 con todo observado y 36 con algún medio sin observar
        s = [i for i in COLS if SIN[i]]
        obs = [i for i in s if NNA[i] == 0]
        noo = [i for i in s if NNA[i] > 0]
        assert len(obs) == int(C["nCotaInf"]) and len(noo) == int(C["cifSinNotaConSinObservar"])
        w = 0.15
        ia = img_matriz(MAT[obs][:, FILAS].T, len(obs) * w, 0.15, 0.03)
        ib = img_matriz(MAT[noo][:, FILAS].T, len(noo) * w, 0.15, 0.03)
        Mv = MAT[noo][:, FILAS].T.copy(); Mv[Mv == -1] = 1
        ibv = img_matriz(Mv, len(noo) * w, 0.15, 0.03)
        xa0 = -(ia.width + ib.width + 0.5) / 2
        ia.move_to([xa0 + ia.width / 2, 0.9, 0]); ib.move_to([xa0 + ia.width + 0.5 + ib.width / 2, 0.9, 0]); ibv.move_to(ib)
        num = N(str(int(C["nSinNota"])), 110, AMBER).move_to([-1.3, 2.45, 0])
        lab = VGroup(T("sin nota localizada", 26, INK2), T(f'el {coma(C["pSinNota"])} % de {int(C["nVic"])}', 22, MUTED)).arrange(DOWN, buff=0.08, aligned_edge=LEFT)
        lab.next_to(num, RIGHT, buff=0.35)
        self.play(FadeOut(im), FadeOut(etq), FadeOut(llave), FadeOut(lt), FadeIn(ia), FadeIn(ib), run_time=1.0)
        self.play(FadeIn(num, shift=UP * 0.1), FadeIn(lab, shift=UP * 0.1), run_time=0.6)
        self.hasta(self.f(1) - 0.1)
        ba = BraceBetweenPoints(ia.get_corner(DL) + DOWN * 0.05, ia.get_corner(DR) + DOWN * 0.05, direction=DOWN, color=INK2)
        bb = BraceBetweenPoints(ib.get_corner(DL) + DOWN * 0.05, ib.get_corner(DR) + DOWN * 0.05, direction=DOWN, color=AMBER)
        ta = VGroup(N(str(len(obs)), 44, INK), T("once celdas observadas", 19, INK2)).arrange(DOWN, buff=0.04).next_to(ba, DOWN, buff=0.06)
        tb = VGroup(N(str(len(noo)), 44, AMBER), T("con al menos una celda sin observar", 19, INK2)).arrange(DOWN, buff=0.04).next_to(bb, DOWN, buff=0.06)
        self.play(GrowFromCenter(bb), FadeIn(tb), run_time=0.6)
        self.play(GrowFromCenter(ba), FadeIn(ta), run_time=0.5)
        self.hasta(self.f(2) - 0.1)
        # si cada celda faltante fuera nota, esas 36 dejan de estar sin nota: quedan 28
        vt = ValueTracker(C["nSinNota"])
        num2 = always_redraw(lambda: N(str(int(round(vt.get_value()))), 110, AMBER).move_to(num))
        self.remove(num); self.add(num2)
        cond = T("si apareciera una nota para cada una", 20, TEAL).next_to(ib, UP, buff=0.1)
        self.play(FadeIn(ibv), FadeIn(cond), run_time=0.8)
        self.remove(ib)
        self.play(ibv.animate.set_opacity(0.25), bb.animate.set_opacity(0.3), tb.animate.set_opacity(0.3),
                  vt.animate.set_value(C["nCotaInf"]), run_time=1.0)
        num2.clear_updaters()
        self.hasta(self.f(3) - 0.15)
        # el intervalo de identificación en un eje de víctimas
        x0, x1, y = -4.2, 4.6, -1.95
        esc = lambda v: x0 + (x1 - x0) * v / 80
        eje = VGroup(Line([x0, y, 0], [x1, y, 0], color=LINE, stroke_width=2.5),
                     *[VGroup(Line([esc(v), y - 0.06, 0], [esc(v), y + 0.06, 0], color=MUTED, stroke_width=2),
                              T(str(v), 17, MUTED).move_to([esc(v), y - 0.26, 0])) for v in range(0, 81, 10)])
        barra = Rectangle(width=esc(C["nSinNota"]) - esc(C["nCotaInf"]), height=0.3, stroke_width=0).set_fill(TEAL, 0.38)
        barra.move_to([(esc(C["nSinNota"]) + esc(C["nCotaInf"])) / 2, y + 0.3, 0])
        p64 = Dot([esc(C["nSinNota"]), y + 0.3, 0], radius=0.11, color=TEAL)
        n28 = N(str(int(C["nCotaInf"])), 34, INK).next_to(barra, LEFT, buff=0.12)
        n64 = N(str(int(C["nSinNota"])), 34, TEAL).next_to(p64, RIGHT, buff=0.12)
        et = VGroup(T("intervalo de identificación", 22, INK), T("sin nivel de confianza", 23, INK2)).arrange(DOWN, buff=0.04, aligned_edge=LEFT)
        et.next_to(n64, RIGHT, buff=0.35)
        self.play(ibv.animate.set_opacity(0), bb.animate.set_opacity(1), tb.animate.set_opacity(1), FadeIn(ib), FadeOut(cond),
                  num2.animate.become(N(str(int(C["nSinNota"])), 110, AMBER).move_to(num)), run_time=0.6)
        self.play(Create(eje), run_time=0.5)
        self.play(GrowFromEdge(barra, RIGHT), FadeIn(p64), FadeIn(n28), FadeIn(n64), run_time=0.8)
        self.play(FadeIn(et, shift=LEFT * 0.08), run_time=0.5)
        self.hasta(self.e["dur"] - 0.45)
        self.play(FadeOut(Group(ia, ib, ibv, ba, bb, ta, tb, num2, lab, eje, barra, p64, n28, n64, et)), run_time=0.4)


# ====================================================================== 04 cuánto puede moverse (Figura 4)
class E04Sensibilidad(EscenaV6):
    clave = "e04"

    def construir(self):
        # dictamen: solo las tres primeras franjas de la Figura 4 (sin 24, 61, 53 con cota 17 ni 38)
        F = AG["fig04"]
        x0, x1 = -1.9, 6.3
        esc = lambda v: x0 + (x1 - x0) * v / 80
        ys = [1.9, 0.85, -0.2]
        yeje = -0.95

        def rot(y, txt):
            return T(txt, 22, INK2, line_spacing=0.8).move_to([x0 - 0.3, y, 0], aligned_edge=RIGHT)
        eje = VGroup(Line([x0, yeje, 0], [x1, yeje, 0], color=LINE, stroke_width=2),
                     *[T(str(v), 19, MUTED).move_to([esc(v), yeje - 0.22, 0]) for v in range(0, 81, 10)],
                     *[DashedLine([esc(v), yeje, 0], [esc(v), ys[0] + 0.4, 0], color=LINE, stroke_width=1, dash_length=0.05)
                       for v in range(10, 81, 10)])
        linea64 = DashedLine([esc(64), yeje, 0], [esc(64), ys[0] + 0.35, 0], color=TEAL, stroke_width=2, dash_length=0.06)
        f1 = VGroup(rot(ys[0], "Recuento; al completar los\ndatos faltantes, entre 28 y 64"),
                    Rectangle(width=esc(64) - esc(28), height=0.34, stroke_width=0).set_fill(TEAL, 0.35).move_to([(esc(64) + esc(28)) / 2, ys[0], 0]),
                    Dot([esc(64), ys[0], 0], radius=0.11, color=TEAL),
                    N(f'64 ({coma(F["cifSinNotaPct"])} %)', 32, TEAL).move_to([esc(64) + 1.0, ys[0], 0]),
                    N("28", 28, INK2).move_to([esc(28) - 0.32, ys[0], 0]))
        f2 = VGroup(rot(ys[1], "Reglas de lectura"), rayado(esc(F["cifEscenarioAbajoMin"]), esc(F["cifEscenarioArribaMax"]), ys[1], 0.32),
                    Dot([esc(64), ys[1], 0], radius=0.08, color=TEAL),
                    N("53", 28, INK2).move_to([esc(53) - 0.33, ys[1], 0]), N("68", 28, INK2).move_to([esc(68) + 0.33, ys[1], 0]))
        f3 = VGroup(rot(ys[2], "Reglas de lectura\ny datos faltantes"), rayado(esc(F["senEscenarioMinimo"]), esc(F["cifEscenarioArribaMax"]), ys[2], 0.32),
                    Dot([esc(64), ys[2], 0], radius=0.08, color=TEAL),
                    N("23", 28, INK2).move_to([esc(23) - 0.33, ys[2], 0]), N("68", 28, INK2).move_to([esc(68) + 0.33, ys[2], 0]))
        tope = T("víctimas de la lista (418) sin nota localizada bajo el protocolo", 20, INK2).move_to([(x0 + x1) / 2, yeje - 0.55, 0])
        self.play(Create(eje), FadeIn(tope), run_time=0.5)
        self.play(FadeIn(f1), Create(linea64), run_time=0.6)
        self.hasta(self.en(0, 0.35))
        self.play(FadeIn(f2[0]), Create(f2[1]), FadeIn(f2[2:]), run_time=0.8)
        self.hasta(self.f(1) - 0.1)
        self.play(FadeIn(f3[0]), Create(f3[1]), FadeIn(f3[2:]), run_time=0.8)
        self.hasta(self.e["dur"] - 0.45)
        self.play(FadeOut(VGroup(eje, linea64, f1, f2, f3, tope)), run_time=0.4)


# ====================================================================== 05 el anidamiento: el NODF en el ejemplo (Figura 2)
JU = AG["juguete"]
JM = np.array(JU["M"])           # medios A a D por víctimas 1 a 8
CW, CX0, CY0 = 0.5, -4.85, 1.55   # celda, x de la víctima 1, y del medio A


def celda_pos(r, c):
    return np.array([CX0 + c * (CW + 0.08), CY0 - r * (CW + 0.08), 0])


def juguete(op=1.0):
    celdas = VGroup()
    for r in range(4):
        for c in range(8):
            celdas.add(Square(CW, stroke_width=0).set_fill(TEAL if JM[r, c] else GRIS0, op).move_to(celda_pos(r, c)))
    vic = VGroup(*[T(str(c + 1), 21, INK2).move_to(celda_pos(0, c) + UP * 0.5) for c in range(8)])
    vt = T("víctima", 19, MUTED).next_to(vic, LEFT, buff=0.25)
    med = VGroup(*[T("medio " + JU["medios"][r], 20, INK2).move_to(celda_pos(r, 0) + LEFT * 0.42, aligned_edge=RIGHT) for r in range(4)])
    mt = VGroup()
    gv = VGroup(*[T(str(int(JM[:, c].sum())), 21, INK).move_to(celda_pos(3, c) + DOWN * 0.52) for c in range(8)])
    gvt = T("grado", 19, MUTED).next_to(gv, LEFT, buff=0.25)
    gm = VGroup(*[T(str(int(JM[r].sum())), 21, INK).move_to(celda_pos(r, 7) + RIGHT * 0.55) for r in range(4)])
    return VGroup(celdas, vic, vt, med, mt, gv, gvt, gm)


def caja_col(c, color=ORANGE):
    return Rectangle(width=CW + 0.06, height=4 * CW + 3 * 0.08 + 0.06, color=color, stroke_width=3.5).move_to(
        (celda_pos(0, c) + celda_pos(3, c)) / 2)


class E05Nodf(EscenaV6):
    clave = "e05"

    def construir(self):
        jg = juguete()
        celdas = jg[0]
        self.play(FadeIn(jg[1:]), LaggedStart(*[FadeIn(s_) for s_ in celdas], lag_ratio=0.01), run_time=1.2)
        # el grado cuenta conexiones
        self.play(Indicate(jg[5], color=TEAL, scale_factor=1.12), Indicate(jg[7], color=TEAL, scale_factor=1.12), run_time=0.8)
        self.hasta(self.en(0, 0.5))
        # anidado: las víctimas del medio D están entre las del medio A
        fa = SurroundingRectangle(VGroup(*[celdas[0 * 8 + c] for c in range(8)]), color=INK2, buff=0.04, stroke_width=2)
        fd = SurroundingRectangle(VGroup(*[celdas[3 * 8 + c] for c in range(8)]), color=INK2, buff=0.04, stroke_width=2)
        txt = T("las víctimas de D están entre las de A", 23, INK2).move_to([0.6, CY0 + 0.75, 0], aligned_edge=LEFT)
        self.play(Create(fa), Create(fd), FadeIn(txt), run_time=0.8)
        self.hasta(self.f(1) - 0.1)
        preg = T("¿qué fracción de la lista más corta\nestá en la más larga?", 26, INK, line_spacing=0.9).move_to([0.6, 0.9, 0], aligned_edge=LEFT)
        self.play(FadeIn(preg, shift=UP * 0.08), run_time=0.6)
        self.hasta(self.f(2) - 0.2)
        self.play(FadeOut(fa), FadeOut(fd), FadeOut(txt), FadeOut(preg), run_time=0.3)
        # el par de víctimas 1 y 2: la cuenta queda en 2/2 = 1; el 100 se aplica solo al final
        b1, b2 = caja_col(0), caja_col(1)
        expl = VGroup(MK(f'víctima 2: <span foreground="{INK}">A y B</span> (grado 2)', 25, INK2),
                      MK(f'víctima 1: <span foreground="{INK}">A, B y C</span> (grado 3)', 25, INK2),
                      MK(f'comparten 2 de 2:  <span foreground="{ORANGE}">2/2 = 1</span>', 34, INK)).arrange(DOWN, buff=0.16, aligned_edge=LEFT)
        expl.move_to([0.6, 1.25, 0], aligned_edge=LEFT)
        self.play(Create(b1), Create(b2), run_time=0.6)
        self.play(FadeIn(expl[0]), FadeIn(expl[1]), run_time=0.6)
        self.hasta(self.en(2, 0.72))
        self.play(FadeIn(expl[2], shift=UP * 0.08), run_time=0.5)
        self.hasta(self.f(3) - 0.1)
        # empates y nodo aislado
        b3 = caja_col(2, MUTED)
        emp = MK(f'víctimas 2 y 3: grado 2 y grado 2, aportan <span foreground="{INK}">0</span>', 23, INK2)
        sin8 = T("la víctima 8 no tiene nota: nodo aislado, se excluye", 21, MUTED)
        tacha = Line(celda_pos(0, 7) + UP * 0.32, celda_pos(3, 7) + DOWN * 0.32, color=MUTED, stroke_width=2.5)
        self.play(FadeOut(expl), FadeOut(b1), b2.animate.set_color(MUTED), Create(b3), run_time=0.5)
        emp.move_to([0.6, 2.2, 0], aligned_edge=LEFT)
        self.play(FadeIn(emp), run_time=0.4)
        self.play(celdas[7].animate.set_opacity(0.3), celdas[15].animate.set_opacity(0.3), celdas[23].animate.set_opacity(0.3),
                  celdas[31].animate.set_opacity(0.3), Create(tacha), FadeIn(sin8.next_to(emp, DOWN, buff=0.14, aligned_edge=LEFT)), run_time=0.5)
        self.hasta(self.f(4) - 0.1)
        # la cuenta completa: los 27 pares y, al final, por 100
        cuenta = VGroup(MK(f'{JU["pares_medios"]} pares de medios suman <span foreground="{INK}">{coma(JU["aporte_medios"], 2)}</span>', 23, INK2),
                        MK(f'{JU["pares_victimas"]} pares de víctimas suman <span foreground="{INK}">{coma(JU["aporte_victimas"], 1)}</span>', 23, INK2),
                        MK(f'NODF total = 100 × {coma(JU["aporte_medios"] + JU["aporte_victimas"], 2)} / {JU["pares_medios"] + JU["pares_victimas"]}'
                           f' = <span foreground="{TEAL}">{coma(JU["nodf_total"], 2)}</span>', 30, INK)).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        cuenta.move_to([0.6, 0.95, 0], aligned_edge=LEFT)
        self.play(LaggedStart(*[FadeIn(x, shift=UP * 0.06) for x in cuenta], lag_ratio=0.35), run_time=1.3)
        self.hasta(self.f(5) - 0.6)
        # las 188 matrices con los mismos grados
        self.play(FadeOut(emp), FadeOut(sin8), FadeOut(b2), FadeOut(b3), cuenta.animate.scale(0.85).move_to([0.6, 2.4, 0], aligned_edge=LEFT), run_time=0.5)
        hx0, hx1, hy0, kh = 0.75, 6.35, -1.95, 2.0 / 40
        lo, hi = 44.0, 61.5
        ex = lambda v: hx0 + (hx1 - hx0) * (v - lo) / (hi - lo)
        base = Line([hx0, hy0, 0], [hx1, hy0, 0], color=LINE, stroke_width=2)
        tic = VGroup(*[T(str(v), 18, MUTED).move_to([ex(v), hy0 - 0.22, 0]) for v in (45, 50, 55, 60)])
        barras = VGroup()
        for v, n in JU["hist"]:
            col = TEAL if v >= JU["nodf_total"] - 1e-6 else "#8a929a"
            barras.add(Rectangle(width=0.07, height=n * kh, stroke_width=0).set_fill(col, 1).move_to([ex(v), hy0 + n * kh / 2, 0]))
        media = DashedLine([ex(JU["media"]), hy0, 0], [ex(JU["media"]), hy0 + 2.05, 0], color=INK2, stroke_width=2, dash_length=0.06)
        mt = T(f'media {coma(JU["media"], 2)}', 18, INK2).next_to(media, UP, buff=0.05)
        tit = MK(f'las <span foreground="{INK}">{JU["matrices"]}</span> matrices con esos grados (NODF total)', 20, INK2).move_to([(hx0 + hx1) / 2, hy0 - 0.5, 0])
        lleg = MK(f'<span foreground="{TEAL}">{JU["llegan"]}</span> de {JU["matrices"]} llegan a {coma(JU["nodf_total"], 2)}', 32, INK)
        lleg.move_to([ex(52.5), 0.9, 0])
        self.play(Create(base), FadeIn(tic), FadeIn(tit), LaggedStart(*[GrowFromEdge(b, DOWN) for b in barras], lag_ratio=0.03), run_time=1.3)
        self.play(Create(media), FadeIn(mt), FadeIn(lleg, scale=1.1), run_time=0.7)
        self.hasta(self.e["dur"] - 0.45)
        self.play(FadeOut(VGroup(jg, tacha, cuenta, base, tic, barras, media, mt, tit, lleg)), run_time=0.4)


# ====================================================================== 06 lo que producen los grados (Figuras 5a y 2c)
class E06Grados(EscenaV6):
    clave = "e06"

    def construir(self):
        # el nulo en el ejemplo: un volteo de un ciclo alternado conserva los grados
        jg = juguete().scale(0.8).move_to([-2.6, 0.55, 0])
        celdas = jg[0]
        idx = [0 * 8 + 4, 0 * 8 + 5, 1 * 8 + 4, 1 * 8 + 5]          # A5, A6, B5, B6
        caja = SurroundingRectangle(VGroup(*[celdas[i] for i in idx]), color=ORANGE, buff=0.05, stroke_width=3)
        expl = VGroup(T("un volteo: A5 y B6 pasan a A6 y B5", 22, INK2),
                      T("cada víctima y cada medio conserva su grado", 22, INK),
                      T("las celdas sin observar nunca reciben arista", 20, AMBER)).arrange(DOWN, buff=0.14, aligned_edge=LEFT)
        expl.move_to([1.2, 0.5, 0], aligned_edge=LEFT)
        mascara = T(f'Para la red se excluye el tramo incompleto de El Heraldo: quedan {miles(C["aristasMascaraRed"])} enlaces '
                    f'y {int(C["celdasSinObservarMascaraRed"])} celdas sin observar.', 21, INK2).move_to([0, -2.3, 0])
        self.play(FadeIn(jg), FadeIn(mascara), run_time=0.6)
        self.play(Create(caja), FadeIn(expl[0]), run_time=0.5)
        self.play(celdas[idx[0]].animate.set_fill(GRIS0), celdas[idx[1]].animate.set_fill(TEAL),
                  celdas[idx[2]].animate.set_fill(TEAL), celdas[idx[3]].animate.set_fill(GRIS0), run_time=0.7)
        self.play(FadeIn(expl[1]), Indicate(jg[5], color=TEAL, scale_factor=1.06), Indicate(jg[7], color=TEAL, scale_factor=1.06), run_time=0.7)
        self.play(FadeIn(expl[2]), run_time=0.4)
        self.hasta(self.f(1) - 0.25)
        self.play(FadeOut(VGroup(jg, caja, expl, mascara)), run_time=0.35)
        # escalera: NODF entre víctimas según qué se fija (nombres de los peldaños del dictamen)
        E_ = AG["escalera"]
        x0, x1, lo, hi = -2.9, -0.15, 20, 62
        ex = lambda v: x0 + (x1 - x0) * (v - lo) / (hi - lo)
        nombres = ["total de enlaces", "grados de los\nmedios por año", "grados de\nlas víctimas", "ambos"]
        ys = [1.75, 0.95, 0.15, -0.65]
        o = E_["0"]["observado"]
        cab = VGroup(T("NODF entre víctimas", 22, INK), MK(f'observado <span foreground="{TEAL}">{coma(o, 2)}</span>', 20, INK2)).arrange(DOWN, buff=0.06)
        cab.move_to([(x0 + x1) / 2, 2.6, 0])
        filas = VGroup()
        for k in range(4):
            d = E_[str(k)]
            et = T(nombres[k], 20, INK2, line_spacing=0.8).move_to([x0 - 0.25, ys[k], 0], aligned_edge=RIGHT)
            banda = Rectangle(width=max(ex(d["q975"]) - ex(d["q025"]), 0.05), height=0.4, stroke_width=0).set_fill("#5c646d", 0.85)
            banda.move_to([(ex(d["q975"]) + ex(d["q025"])) / 2, ys[k], 0])
            med = Line([ex(d["media"]), ys[k] - 0.2, 0], [ex(d["media"]), ys[k] + 0.2, 0], color=INK, stroke_width=2.5)
            filas.add(VGroup(et, banda, med))
        fija = T("se fija:", 18, MUTED).move_to([x0 - 0.25, 2.25, 0], aligned_edge=RIGHT)
        eje = VGroup(Line([x0, -1.15, 0], [x1, -1.15, 0], color=LINE, stroke_width=2),
                     *[T(str(v), 18, MUTED).move_to([ex(v), -1.37, 0]) for v in (20, 30, 40, 50, 60)])
        lobs = Line([ex(o), -1.15, 0], [ex(o), 2.1, 0], color=TEAL, stroke_width=3)
        pie = T("banda: 95 % central del nulo; raya: su media", 21, INK2).move_to([(x0 + x1) / 2 - 1.0, -1.8, 0])
        self.play(FadeIn(cab), FadeIn(fija), Create(eje), Create(lobs), FadeIn(pie), run_time=0.6)
        self.play(LaggedStart(*[FadeIn(f_) for f_ in filas[:3]], lag_ratio=0.3), run_time=1.2)
        self.hasta(self.f(2) - 0.2)
        self.play(FadeIn(filas[3]), run_time=0.5)
        self.play(filas[3][0].animate.set_color(TEAL), run_time=0.3)
        self.hasta(self.f(3) - 0.3)
        # el NODF total de las 20 000 redes del nulo de márgenes fijos
        Nn = AG["nulo_nodf_total"]
        hx0, hx1, hy0 = 0.75, 6.35, -1.15
        lo2, hi2 = Nn["bordes"][0], Nn["bordes"][-1]
        lo2 = min(lo2, Nn["obs"] - 0.1)
        ex2 = lambda v: hx0 + (hx1 - hx0) * (v - lo2) / (hi2 - lo2)
        kh = 2.6 / max(Nn["hist"])
        banda = Rectangle(width=ex2(Nn["q975"]) - ex2(Nn["q025"]), height=2.75, stroke_width=0).set_fill("#5c646d", 0.35)
        banda.move_to([(ex2(Nn["q975"]) + ex2(Nn["q025"])) / 2, hy0 + 1.375, 0])
        bars = VGroup(*[Rectangle(width=(hx1 - hx0) / len(Nn["hist"]) * 0.92, height=max(n * kh, 0.003), stroke_width=0).set_fill("#8a929a", 1)
                        .move_to([ex2((a + b) / 2), hy0 + n * kh / 2, 0]) for n, a, b in zip(Nn["hist"], Nn["bordes"][:-1], Nn["bordes"][1:])])
        base = Line([hx0, hy0, 0], [hx1, hy0, 0], color=LINE, stroke_width=2)
        tic = VGroup(*[T(coma(v, 1), 18, MUTED).move_to([ex2(v), hy0 - 0.22, 0]) for v in (56.0, 56.5, 57.0, 57.5) if lo2 <= v <= hi2])
        lm = Line([ex2(Nn["media"]), hy0, 0], [ex2(Nn["media"]), hy0 + 2.9, 0], color=INK, stroke_width=2)
        tm = T(f'media {coma(Nn["media"], 2)}', 18, INK2).next_to(lm, UP, buff=0.05).shift(RIGHT * 0.45)
        lo_ = Line([ex2(Nn["obs"]), hy0, 0], [ex2(Nn["obs"]), hy0 + 2.9, 0], color=TEAL, stroke_width=3.5)
        to_ = T(f'observado {coma(Nn["obs"], 2)}', 18, TEAL).next_to(lo_, UP, buff=0.05).shift(LEFT * 0.55)
        tit = T(f'NODF total de {miles(Nn["B"])} redes con ambos grados fijos', 19, INK2).move_to([(hx0 + hx1) / 2, 2.6, 0])
        H = AG["nodf_total_holm"]
        pr = T(f'p bilateral ≈ {coma(H["p"], 4)}  ·  p de Holm ≈ {coma(H["p_holm"], 3)}', 22, INK).move_to([(hx0 + hx1) / 2, -1.8, 0])
        self.play(FadeIn(tit), Create(base), FadeIn(tic), FadeIn(banda), LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.01), run_time=1.1)
        self.play(Create(lm), FadeIn(tm), Create(lo_), FadeIn(to_), run_time=0.6)
        self.hasta(self.f(4) - 0.2)
        self.play(FadeIn(pr, shift=UP * 0.06), run_time=0.5)
        self.hasta(self.e["dur"] - 0.45)
        self.play(FadeOut(VGroup(cab, fija, eje, lobs, pie, filas, tit, base, tic, banda, bars, lm, tm, lo_, to_, pr)), run_time=0.4)


# ====================================================================== 07 por encima de los grados
class E07Encima(EscenaV6):
    clave = "e07"

    def construir(self):
        ys = [1.55, 0.1, -1.35]
        filas_d = [("Cobertura conjunta dentro del hecho", "homofilia por hecho, por mil", 1000 * C["anioNucleoHomHecho"], 1000 * C["anioNucleoHomHechoMedia"], 2, C["vdZHecho"],
                    f'descansa en {int(C["cifHechosVariasVictimas"])} hechos con varias víctimas'),
                   ("Homofilia por región", "fracción de la cobertura conjunta", C["anioNucleoHomRegion"], C["anioNucleoHomRegionMedia"], 3, C["vdZRegion"], None),
                   ("Cercanía regional", "aristas de los dos diarios a su región", C["anioNucleoCercania"], C["anioNucleoCercaniaMedia"], 1, C["vdZCercania"], None)]
        xb, L = -1.4, 2.6
        filas, zs, tams = [], [], []
        for (nom, sub, obs, nul, dec, z, nota), y in zip(filas_d, ys):
            et = VGroup(T(nom, 25, INK), T(sub, 18, MUTED)).arrange(DOWN, buff=0.06, aligned_edge=LEFT).move_to([-6.6, y, 0], aligned_edge=LEFT)
            if nota:
                et.add(T(nota, 17, MUTED).next_to(et, DOWN, buff=0.05, aligned_edge=LEFT))
            bn = Rectangle(width=L, height=0.34, stroke_width=0).set_fill("#5c646d", 1).move_to([xb + L / 2, y - 0.22, 0])
            bo = Rectangle(width=L * obs / nul, height=0.34, stroke_width=0).set_fill(TEAL, 1).move_to([xb + L * obs / nul / 2, y + 0.22, 0])
            nn = T(f"nulo {coma(nul, dec)}", 19, INK2).next_to(bn, RIGHT, buff=0.12)
            no = N(str(int(obs)) if nom.startswith("Cercan") else coma(obs, dec), 30, TEAL).next_to(bo, RIGHT, buff=0.12)
            zc = VGroup(N(f"z = {coma(z, 1)}", 32, INK), T(f"0 de {miles(C['nulB'])}", 18, MUTED)).arrange(DOWN, buff=0.04).move_to([5.6, y, 0])
            filas.append(VGroup(et, bn, bo, nn, no)); zs.append(zc)
        self.play(LaggedStart(*[FadeIn(f_[0]) for f_ in filas], lag_ratio=0.25), run_time=1.0)
        self.play(LaggedStart(*[AnimationGroup(GrowFromEdge(f_[1], LEFT), GrowFromEdge(f_[2], LEFT), FadeIn(f_[3]), FadeIn(f_[4])) for f_ in filas], lag_ratio=0.25), run_time=1.4)
        self.play(LaggedStart(*[FadeIn(z_, shift=LEFT * 0.08) for z_ in zs], lag_ratio=0.2), run_time=0.8)
        nota = T("Cada fila se compara con su propia media simulada", 22, INK2).move_to([-1.0, -2.3, 0])
        self.play(FadeIn(nota), run_time=0.5)
        self.hasta(self.f(2) - 0.1)
        # z con contraste pleno: distancia en desviaciones estándar, no tamaño
        nz = T("z: distancia al nulo en desviaciones estándar, no tamaño del efecto", 20, INK2).move_to([3.3, 2.45, 0])
        self.play(*[Indicate(z_, color=INK, scale_factor=1.08) for z_ in zs], FadeIn(nz), run_time=0.8)
        self.hasta(self.f(3) - 0.1)
        dob = T("cercanía: más del doble de lo esperado", 21, TEAL).move_to([-1.4, -1.98, 0], aligned_edge=LEFT)
        self.play(Indicate(filas[2][2], color=TEAL, scale_factor=1.04), FadeIn(dob), run_time=0.8)
        self.hasta(self.e["dur"] - 0.45)
        self.play(FadeOut(VGroup(*filas, *zs, nz, nota, dob)), run_time=0.4)


# ====================================================================== 08 comparaciones múltiples: la escalera de Holm (Figura 5b)
class E08Holm(EscenaV6):
    clave = "e08"

    def construir(self):
        AZUL = "#6aa9f2"                       # azul con más contraste sobre el fondo oscuro
        Fm = AG["familia"][:4]                 # dictamen: solo cuatro filas
        m = int(C["famN"])
        x0, x1 = -1.0, 6.3
        lmin, lmax = -4.4, -1.6
        ex = lambda p: x0 + (x1 - x0) * (np.log10(p) - lmin) / (lmax - lmin)
        ys = [1.95 - 0.55 * k for k in range(4)]
        yeje = ys[-1] - 0.45
        cab = MK(f'<span foreground="{INK}">{m}</span> pruebas exploratorias', 26, INK2).move_to([-0.6, 2.75, 0])
        eje = VGroup(Line([x0, yeje, 0], [x1, yeje, 0], color=LINE, stroke_width=2),
                     *[VGroup(Line([ex(p), yeje - 0.05, 0], [ex(p), yeje + 0.05, 0], color=MUTED, stroke_width=2),
                              T(t, 18, MUTED).move_to([ex(p), yeje - 0.22, 0])) for p, t in [(1e-4, "0,0001"), (1e-3, "0,001"), (1e-2, "0,01")]],
                     T("valor p · escala logarítmica", 20, INK2).move_to([(x0 + x1) / 2, yeje - 0.5, 0]))
        rot = VGroup(*[T(d["nombre"], 20, INK2).move_to([x0 - 0.25, y, 0], aligned_edge=RIGHT) for d, y in zip(Fm, ys)])
        puntos = VGroup()
        for d, y in zip(Fm, ys):
            g = VGroup(Dot([ex(d["p"]), y, 0], radius=0.08, color=INK2))
            if d["rango"] > 3:
                g.add(Line([ex(d["inf"]), y, 0], [ex(d["sup"]), y, 0], color=INK2, stroke_width=2))
            puntos.add(g)
        mas = T(f"y {m - 4} pruebas más, con valores p mayores", 18, MUTED).move_to([x0 - 0.25, yeje + 0.02, 0], aligned_edge=RIGHT)
        self.play(FadeIn(cab), Create(eje), run_time=0.5)
        self.play(LaggedStart(*[AnimationGroup(FadeIn(r_), FadeIn(p_)) for r_, p_ in zip(rot, puntos)], lag_ratio=0.15), FadeIn(mas), run_time=1.4)
        self.hasta(self.f(1) - 0.1)
        # Bonferroni: un límite común
        bon = DashedLine([ex(0.05 / m), ys[-1] - 0.3, 0], [ex(0.05 / m), ys[0] + 0.3, 0], color=INK, stroke_width=2.5, dash_length=0.07)
        bont = T(f"Bonferroni: 0,05/{m} = {coma(0.05 / m, 3)}", 22, INK).move_to([ex(0.05 / m) + 0.1, ys[0] + 0.62, 0], aligned_edge=LEFT)
        self.play(Create(bon), FadeIn(bont), run_time=0.6)
        self.play(Indicate(bont, color=INK, scale_factor=1.08), run_time=0.6)
        self.hasta(self.f(2) - 0.1)
        # Holm: ordena de menor a mayor valor p
        rangos = VGroup(*[N(str(k + 1), 24, ORANGE).move_to([x0 - 0.25 - rot[k].width - 0.35, ys[k], 0]) for k in range(4)])
        self.play(LaggedStart(*[FadeIn(r_, shift=RIGHT * 0.06) for r_ in rangos], lag_ratio=0.2), run_time=0.8)
        self.hasta(self.f(3) - 0.1)
        # umbrales de Holm, uno por uno: muesca encima de la fila para no tapar el punto
        umbrales = VGroup()
        for k, (d, y) in enumerate(zip(Fm, ys)):
            u = d["umbral"]
            umbrales.add(VGroup(Line([ex(u), y + 0.13, 0], [ex(u), y + 0.38, 0], color=ORANGE, stroke_width=4),
                                T(f"0,05/{m - k}", 18, ORANGE).move_to([ex(u) + 0.12, y + 0.3, 0], aligned_edge=LEFT)))
        for k in range(4):
            self.play(FadeIn(umbrales[k]), Indicate(rot[k], color=ORANGE, scale_factor=1.04), run_time=0.5)
        alto = T("se detiene al primer fallo", 20, ORANGE).move_to([ex(0.05 / 22) + 0.3, ys[3] - 0.32, 0], aligned_edge=LEFT)
        self.play(FadeIn(alto), run_time=0.4)
        self.hasta(self.f(4) - 0.1)
        # los tres primeros pasan ambos ajustes
        chk = VGroup(*[T("pasa", 20, AZUL, weight=BOLD).move_to([5.75, ys[k], 0]) for k in range(3)])
        self.play(*[rot[k].animate.set_color(AZUL) for k in range(3)], *[puntos[k].animate.set_color(AZUL) for k in range(3)], FadeIn(chk), run_time=0.6)
        self.hasta(self.en(4, 0.45))
        # el cuarto, en detalle lineal: depende del método de simulación
        self.play(rot[3].animate.set_color(ORANGE), FadeOut(VGroup(mas, eje, alto)), run_time=0.5)
        lx0, lx1, ly = 0.3, 5.9, -1.35
        lin = lambda p: lx0 + (lx1 - lx0) * (p - 0.0019) / (0.0025 - 0.0019)
        zoom = VGroup(Line([lx0, ly, 0], [lx1, ly, 0], color=LINE, stroke_width=2),
                      *[T(coma(v, 4), 17, MUTED).move_to([lin(v), ly - 0.22, 0]) for v in (0.0020, 0.0022, 0.0024)],
                      T("detalle lineal", 20, INK2).move_to([lx0 - 0.3, ly, 0], aligned_edge=RIGHT))
        um = VGroup(Line([lin(C["famHolmCuarto"]), ly + 0.12, 0], [lin(C["famHolmCuarto"]), ly + 0.5, 0], color=ORANGE, stroke_width=4),
                    T(f'umbral 0,05/{int(C["famHolmDenom"])} ≈ {coma(C["famHolmCuarto"], 5)}', 19, ORANGE).move_to([lin(C["famHolmCuarto"]), ly + 0.68, 0]))
        pa = VGroup(Dot([lin(C["vdPSinRegMin"]), ly, 0], radius=0.09, color=AZUL),
                    T(f'{coma(C["vdPSinRegMin"], 4)}, otra corrida del nulo: pasa', 18, AZUL).move_to([lin(C["vdPSinRegMin"]) + 0.15, ly - 0.52, 0], aligned_edge=RIGHT))
        pb = VGroup(Dot([lin(C["vdPSinRegMax"]), ly, 0], radius=0.09, color=ORANGE),
                    T(f'{coma(C["vdPSinRegMax"], 4)}, cadena de ciclos: no pasa', 18, ORANGE).move_to([lin(C["vdPSinRegMax"]) - 0.15, ly - 0.52, 0], aligned_edge=LEFT))
        zt = T("región sin los dos diarios regionales", 19, INK2).move_to([(lx0 + lx1) / 2, ly + 1.02, 0])
        self.play(Create(zoom), FadeIn(zt), FadeIn(um), run_time=0.7)
        self.play(FadeIn(pa, shift=UP * 0.06), run_time=0.4)
        self.play(FadeIn(pb, shift=UP * 0.06), run_time=0.4)
        self.hasta(self.f(5) - 0.1)
        tag = T("al borde: no es hallazgo", 19, ORANGE, weight=BOLD).move_to([x0 - 0.25, ys[3] - 0.34, 0], aligned_edge=RIGHT)
        fam = T("familia elegida al explorar estos datos: los ajustes son una referencia exploratoria", 20, INK2).move_to([0.4, -2.42, 0])
        self.play(FadeIn(tag), FadeIn(fam), run_time=0.6)
        self.hasta(self.e["dur"] - 0.45)
        self.play(FadeOut(VGroup(cab, *rot, *puntos, rangos, *umbrales, bon, bont, chk, zoom, um, pa, pb, zt, tag, fam)), run_time=0.4)


# ====================================================================== 09 cercanía regional
class E09Cercania(EscenaV6):
    clave = "e09"

    def construir(self):
        # primero, sin voz (pausa «lead»), el panel de proporciones; luego, con la voz, la razón de odds
        na, ns = int(C["cifCercAristas"]), int(C["cifCercAristasSuRegion"])
        rng = np.random.default_rng(18)
        on = np.zeros(na, bool); on[rng.choice(na, ns, replace=False)] = True
        pos = [[-6.2 + 0.33 * (k % 13), 1.75 - 0.33 * (k // 13)] for k in range(na)]
        dots = VGroup(*[Dot([*p, 0], radius=0.08, color=INK2, fill_opacity=0.55) for p in pos])
        cab = VGroup(T("Dos diarios · proporciones", 26, INK), T("El Heraldo y Vanguardia; cada punto, una arista con nota", 18, INK2)).arrange(DOWN, buff=0.08)
        cab.move_to([-4.22, 2.6, 0])
        self.play(FadeIn(cab), LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.004), run_time=1.0)
        self.play(*[dots[k].animate.set_color(TEAL).set_opacity(1) for k in range(na) if on[k]], run_time=0.5)
        lab = MK(f'<span foreground="{TEAL}">{ns}</span> de {na} van a víctimas de su región', 21, INK2).move_to([-4.22, -2.3, 0])
        self.play(FadeIn(lab), run_time=0.3)
        x0, w = 0.4, 4.3 / 35

        def barra(y, v, c, texto):
            b = Rectangle(width=v * w, height=0.5, stroke_width=0).set_fill(c, 1).move_to([x0 + v * w / 2, y, 0])
            n = N(f"{coma(v)} %", 40, c if c != "#5c646d" else INK2).next_to(b, RIGHT, buff=0.15)
            t = T(texto, 19, INK2).next_to(b, UP, buff=0.08, aligned_edge=LEFT)
            return VGroup(b, n, t)
        b1 = barra(2.0, C["cifCercPctAristas"], TEAL, "observado")
        b2 = barra(0.8, C["cifCercPctAristasNulo"], "#5c646d", f"con los mismos grados ({miles(C['nulB'])} redes)")
        self.play(GrowFromEdge(b1[0], LEFT), FadeIn(b1[1:]), run_time=0.6)
        self.play(GrowFromEdge(b2[0], LEFT), FadeIn(b2[1:]), run_time=0.6)
        self.hasta(self.f(0) - 0.2)
        # once medios: razón de odds ajustada, en escala logarítmica, con su intervalo por remuestreo de hechos
        lx0, lx1, ly = 0.4, 6.2, -1.25
        el = lambda v: lx0 + (lx1 - lx0) * np.log10(v) / np.log10(25)
        eje = VGroup(Line([lx0, ly - 0.35, 0], [lx1, ly - 0.35, 0], color=LINE, stroke_width=2),
                     *[T(str(v), 18, MUTED).move_to([el(v), ly - 0.57, 0]) for v in (1, 2, 5, 10, 20)])
        ref = DashedLine([el(1), ly - 0.35, 0], [el(1), ly + 0.45, 0], color=INK2, stroke_width=2, dash_length=0.06)
        reft = T("1: igualdad", 18, INK2).next_to(ref, UP, buff=0.04)
        p = Dot([el(C["cifCercOR"]), ly, 0], radius=0.11, color=TEAL)
        pt = MK(f'razón de odds <span foreground="{TEAL}">{coma(C["cifCercOR"])}</span>', 22, INK2).move_to([el(C["cifCercOR"]), ly + 0.45, 0])
        tt = T("Once medios · razón de odds ajustada", 24, INK).move_to([(lx0 + lx1) / 2, ly + 0.95, 0])
        self.play(VGroup(dots, b1, b2).animate.set_opacity(0.35), lab.animate.set_opacity(0.5),
                  Create(eje), Create(ref), FadeIn(reft), FadeIn(tt), run_time=0.6)
        self.hasta(self.f(1) - 0.1)
        self.play(FadeIn(p, scale=1.5), FadeIn(pt), run_time=0.6)
        self.hasta(self.f(2) - 0.1)
        nota = T(f"Medios fijos · {miles(C['cercBoot'])} reajustes · percentiles 2,5 y 97,5", 21, INK2).move_to([(lx0 + lx1) / 2, ly - 1.0, 0])
        self.play(FadeIn(nota), run_time=0.5)
        self.hasta(self.f(3) - 0.1)
        ic = VGroup(Line([el(C["cercORInfHechos"]), ly, 0], [el(C["cifCercORsupHechos"]), ly, 0], color=TEAL, stroke_width=3),
                    *[Line([el(v), ly - 0.12, 0], [el(v), ly + 0.12, 0], color=TEAL, stroke_width=3) for v in (C["cercORInfHechos"], C["cifCercORsupHechos"])])
        ict = VGroup(N(coma(C["cercORInfHechos"]), 24, INK2).next_to(ic[1], LEFT, buff=0.1),
                     N(coma(C["cifCercORsupHechos"]), 24, INK2).next_to(ic[2], RIGHT, buff=0.1))
        self.play(Create(ic), FadeIn(ict), run_time=0.7)
        self.hasta(self.e["dur"] - 0.45)
        self.play(FadeOut(VGroup(cab, dots, lab, b1, b2, eje, ref, reft, p, pt, tt, ic, ict, nota)), run_time=0.4)


# ====================================================================== 10 la logística mixta (Figura 6a)
class E10Mixta(EscenaV6):
    clave = "e10"

    def construir(self):
        # dictamen: solo L0 y Lσ, sin la fórmula ni el pie de la ganancia predictiva; dos columnas
        Gf = AG["gof"]
        modelos = [("M1", "L<sub>0</sub>", "sin diferencias\nentre víctimas"), ("M2", "L<sub>σ</sub>", "con diferencias\nentre víctimas")]
        ys = [0.75, -0.45]
        et = VGroup(*[VGroup(MK(s, 30, INK, font=SERIF), T(t, 21, INK2, line_spacing=0.85)).arrange(RIGHT, buff=0.18).move_to([-6.6, y, 0], aligned_edge=LEFT)
                      for (_, s, t), y in zip(modelos, ys)])
        paneles = [("sin_nota", "víctimas sin nota localizada", 0, 95, [0, 20, 40, 60, 80], lambda v: str(int(v))),
                   ("coincidencia_hecho", "coincidencia dentro del hecho", 0, 1.05, [0, 0.5, 1.0], lambda v: coma(v, 1))]
        xs = [(-2.6, 2.0), (2.7, 6.4)]
        grupos = []
        for (est, tit, lo, hi, tics, fmt), (a, b) in zip(paneles, xs):
            ex = (lambda a_, b_, lo_, hi_: (lambda v: a_ + (b_ - a_) * (v - lo_) / (hi_ - lo_)))(a, b, lo, hi)
            o = Gf[est]["obs"]
            cab = VGroup(T(tit, 20, INK2), N(f"observado {fmt(o) if est != 'coincidencia_hecho' else coma(o, 2)}", 24, TEAL)).arrange(DOWN, buff=0.05).move_to([(a + b) / 2, 1.85, 0])
            eje = VGroup(Line([a, -1.1, 0], [b, -1.1, 0], color=LINE, stroke_width=2), *[T(fmt(v), 18, MUTED).move_to([ex(v), -1.3, 0]) for v in tics])
            lobs = Line([ex(o), -1.1, 0], [ex(o), 1.35, 0], color=TEAL, stroke_width=3)
            bandas = VGroup()
            for (mod, _, _), y in zip(modelos, ys):
                q1, med, q2 = Gf[est][mod]
                dentro = q1 <= o <= q2
                bnd = Rectangle(width=max(ex(q2) - ex(q1), 0.04), height=0.42, stroke_width=1.5 if not dentro else 0,
                                color=ORANGE).set_fill(ORANGE if not dentro else "#5c646d", 0.45 if not dentro else 0.85)
                bnd.move_to([(ex(q1) + ex(q2)) / 2, y, 0])
                bandas.add(VGroup(bnd, Line([ex(med), y - 0.21, 0], [ex(med), y + 0.21, 0], color=INK, stroke_width=2.5)))
            grupos.append(VGroup(cab, eje, lobs, bandas))
        g = grupos[0]
        self.play(FadeIn(et[0]), FadeIn(g[0]), Create(g[1]), Create(g[2]), FadeIn(g[3][0]), run_time=1.0)
        self.hasta(self.f(1) - 0.1)
        self.play(FadeIn(et[1]), FadeIn(g[3][1]), run_time=0.6)
        self.hasta(self.f(2) - 0.1)
        a, b = xs[0]
        exs = lambda v: a + (b - a) * v / 95
        rango = T(f'{coma(C["gofMdosSinNotaLo"])} a {coma(C["gofMdosSinNotaHi"])} frente a {int(C["nSinNota"])}', 20, INK).move_to(
            [exs(C["nSinNota"]) + 0.15, ys[1] - 0.42, 0], aligned_edge=LEFT)
        pie1 = T(f"bandas: 95 % central de {int(C['gofB'])} redes, parámetros fijos, sin reajuste; naranja si no contienen lo observado", 20, INK2).move_to([0, -2.05, 0])
        self.play(FadeIn(rango), FadeIn(pie1), run_time=0.6)
        self.hasta(self.f(3) - 0.1)
        g = grupos[1]
        self.play(FadeIn(g[0]), Create(g[1]), Create(g[2]), LaggedStart(*[FadeIn(b_) for b_ in g[3]], lag_ratio=0.2), run_time=1.0)
        n42 = T(f'Coinciden los medios en {int(C["cifCoincidenciaFilaIgual"])} de {int(C["cifParesVictimasMismoHecho"])} pares. '
                f'Proporción observada {coma(Gf["coincidencia_hecho"]["obs"], 2)}, simulada {coma(Gf["coincidencia_hecho"]["M2"][1], 2)}', 20, INK2)
        n42.move_to([0, -2.42, 0])
        self.play(FadeIn(n42), run_time=0.5)
        self.hasta(self.e["dur"] - 0.45)
        self.play(FadeOut(VGroup(et, *grupos, rango, pie1, n42)), run_time=0.4)


# ====================================================================== 11 captura y recaptura (Figura 6b)
class E11Captura(EscenaV6):
    clave = "e11"

    def construir(self):
        cap = AG["captura"]
        x0, x1, hi = -1.6, 6.2, 165
        ex = lambda v: x0 + (x1 - x0) * v / hi
        ys = [1.6 - 0.52 * k for k in range(7)]
        yeje = ys[-1] - 0.42
        cab = MK(f'Ilustración · <span foreground="{INK}">{int(C["nConNota"])}</span> con hallazgo en '
                 f'<span foreground="{INK}">{int(C["cifMedios"])}</span> listas · faltantes como no capturas', 24, INK2).move_to([0.4, 2.5, 0])
        band = Rectangle(width=ex(C["nSinNota"]) - ex(C["nCotaInf"]), height=ys[0] - ys[-1] + 0.55, stroke_width=0).set_fill(TEAL, 0.16)
        band.move_to([(ex(C["nSinNota"]) + ex(C["nCotaInf"])) / 2, (ys[0] + ys[-1]) / 2, 0])
        l64 = Line([ex(C["nSinNota"]), yeje, 0], [ex(C["nSinNota"]), ys[0] + 0.35, 0], color=TEAL, stroke_width=3)
        t64 = T("recuento: 64 (identificación de 28 a 64)", 17, TEAL).move_to([ex(C["nSinNota"]) + 0.1, ys[0] + 0.5, 0], aligned_edge=LEFT)
        eje = VGroup(Line([x0, yeje, 0], [x1, yeje, 0], color=LINE, stroke_width=2),
                     *[T(str(v), 18, MUTED).move_to([ex(v), yeje - 0.22, 0]) for v in range(0, 161, 20)],
                     T("Estimación de víctimas sin nota localizada bajo el protocolo", 20, INK2).move_to([(x0 + x1) / 2, yeje - 0.48, 0]))
        self.play(FadeIn(cab), run_time=0.6)
        self.play(Create(eje), FadeIn(band), Create(l64), FadeIn(t64), run_time=0.7)
        self.hasta(self.f(2) - 0.6)
        filas = VGroup()
        for d, y in zip(cap, ys):
            dentro = d["lo"] <= C["nSinNota"] <= d["hi"]
            col = BLUE if dentro else "#8a929a"
            filas.add(VGroup(T(d["nombre"], 19, INK2).move_to([x0 - 0.2, y, 0], aligned_edge=RIGHT),
                             Line([ex(d["lo"]), y, 0], [ex(d["hi"]), y, 0], color=col, stroke_width=3),
                             Dot([ex(d["est"]), y, 0], radius=0.08, color=col),
                             T(str(int(d["est"])) if "latentes" in d["nombre"] else coma(d["est"], 1), 18, col).move_to([ex(d["est"]) + 0.06, y + 0.22, 0], aligned_edge=LEFT)))
        self.play(LaggedStart(*[FadeIn(f_) for f_ in filas], lag_ratio=0.15), run_time=1.6)
        self.hasta(self.f(3) - 0.1)
        assert AG['captura_contienen'] == 4
        cuatro = T("Cuatro de siete intervalos incluyen 64", 22, "#6aa9f2").move_to([ex(118), ys[1], 0])
        self.play(*[Indicate(filas[k][1], color=BLUE, scale_factor=1.0) for k in range(7) if cap[k]["lo"] <= C["nSinNota"] <= cap[k]["hi"]], FadeIn(cuatro), run_time=0.8)
        self.hasta(self.e["dur"] - 0.45)
        self.play(FadeOut(VGroup(cab, band, l64, t64, eje, filas, cuatro)), run_time=0.4)


# ====================================================================== 12 lo que se sostiene
class E12Cierre(EscenaV6):
    clave = "e12"

    def construir(self):
        # dictamen: tres tarjetas de una oración, sin título repetido ni «decide»; pie con el siguiente paso
        filas = [("1", "Recuento", f'{int(C["nSinNota"])} de {int(C["nVic"])} víctimas ({coma(C["pSinNota"])} %) sin nota localizada bajo el protocolo; '
                                    f'con los faltantes, entre {int(C["nCotaInf"])} y {int(C["nSinNota"])}.'),
                 ("2", "Red", "La cercanía regional destaca por su magnitud incluso al fijar los grados."),
                 ("3", "Modelos", "En captura y recaptura, la estimación depende de cómo se modelan las diferencias entre víctimas.")]
        gs = []
        for k, (n, cab, txt) in enumerate(filas):
            y = 1.75 - k * 1.42
            caja = RoundedRectangle(width=12.8, height=1.2, corner_radius=0.12, stroke_width=0).set_fill(SURF, 1).move_to([0, y, 0])
            barra = Rectangle(width=0.07, height=1.2, stroke_width=0).set_fill(TEAL, 1).move_to([-6.37, y, 0])
            num = N(n, 56, TEAL).move_to([-5.85, y, 0])
            et = T(cab, 27, INK, weight=BOLD).move_to([-5.45, y, 0], aligned_edge=LEFT)
            cu = T(txt, 24, INK2)
            if cu.width > 9.3:
                cu.scale_to_fit_width(9.3)
            cu.move_to([-3.35 + cu.width / 2, y, 0])
            gs.append(VGroup(caja, barra, num, et, cu))
        pie = T("Se propone validar una muestra con lectura independiente.", 24, INK2).move_to([0, -2.3, 0])
        self.play(FadeIn(gs[0], shift=RIGHT * 0.2), run_time=0.7)
        self.hasta(self.f(1) - 0.2)
        self.play(FadeIn(gs[1], shift=RIGHT * 0.2), run_time=0.7)
        self.hasta(self.f(2) - 0.2)
        self.play(FadeIn(gs[2], shift=RIGHT * 0.2), run_time=0.7)
        self.hasta(self.en(2, 0.5))
        self.play(FadeIn(pie), run_time=0.5)
        self.hasta(self.e["dur"] - 0.5)
        self.play(FadeOut(VGroup(*gs, pie)), run_time=0.45)


# ====================================================================== 13 tarjeta final
class E13Final(EscenaV6):
    clave = "e13"

    def construir(self):
        tit = N("¿Qué muertes son noticia?", 84, INK)
        au = T("Joan Gabriel Bofill Barrera, MSc", 30, AMBER)
        inst = T("Maestría en Ciencias - Estadística  ·  Universidad Nacional de Colombia", 23, INK2)
        fe = T("Diciembre de 2026", 21, MUTED)
        g = VGroup(tit, au, inst, fe).arrange(DOWN, buff=0.28).move_to([0, 0.35, 0])
        ln = Line([-1.2, 0, 0], [1.2, 0, 0], color=TEAL, stroke_width=2.5).next_to(tit, DOWN, buff=0.2)
        tit.set_x(0); ln.set_x(0)
        au.shift(DOWN * 0.12); inst.shift(DOWN * 0.12); fe.shift(DOWN * 0.12)
        datos = T("Datos: lista pública de Indepaz, 2024 y 2025, y once medios digitales. Visualizaciones sin identificadores directos.", 20, MUTED).move_to([0, -2.55, 0])
        self.play(FadeIn(tit, shift=UP * 0.1), Create(ln), run_time=0.9)
        self.play(FadeIn(VGroup(au, inst, fe), shift=UP * 0.08), FadeIn(datos), run_time=0.8)
        self.hasta(self.e["dur"] - 0.9)
        self.play(FadeOut(VGroup(tit, ln, au, inst, fe, datos)), run_time=0.8)
