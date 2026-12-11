"""Escenas del video. Una clase por escena; los tiempos salen de guion.json (ver estilo.py).
Datos: ..\\datos\\agregados.json y ..\\datos\\red_anonima_LOCAL.json (los escribe datos_video.py).
Todos los puntos son anónimos: el orden de las víctimas está barajado y no hay ningún identificador.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from estilo import *

A = json.load(open(os.path.join(DATOS, "agregados.json"), encoding="utf-8"))
R = json.load(open(os.path.join(DATOS, "red_anonima_LOCAL.json"), encoding="utf-8"))
MAT = np.array(R["M"], dtype=int)
NOTA = MAT == 1
GRADO = NOTA.sum(1)
SIN = GRADO == 0
OBS_TODO = (MAT != -1).all(1)
MEDIOS = R["medios"]
GM = NOTA.sum(0)
NV, NM = MAT.shape

# ------------------------------------------------------------------ disposición compartida por las escenas 1 a 3
_rng = np.random.default_rng(11)
# rejilla de la lista: 38 x 11 = 418
_cx = np.linspace(-5.55, 5.55, 38)
_cy = np.linspace(0.95, -1.75, 11)
_slots = np.array([[x, y] for y in _cy for x in _cx])
POS_REJ = _slots[_rng.permutation(NV)]

# red: medios en columna a la izquierda (de más a menos notas, de arriba abajo); víctimas a la derecha,
# más cerca de los medios cuantos más medios las cubren; las 64 sin nota quedan en la columna de la derecha
ORD_M = np.argsort(-GM, kind="stable")
MY = np.zeros(NM)
MY[ORD_M] = np.linspace(2.45, -2.05, NM)
MX = -4.55
POS_M = np.array([[MX, y] for y in MY])
# víctimas en siete bandas según cuántos medios las cubren (6 o más, 5, ..., 1, 0), de izquierda a derecha;
# dentro de cada banda, en rejilla, ordenadas por la altura media de sus medios (las aristas quedan más ordenadas)
CLASES = ["6+", "5", "4", "3", "2", "1", "0"]
CLASE_V = np.array([CLASES.index("6+") if g >= 6 else CLASES.index(str(g)) for g in GRADO])
BX = np.linspace(-2.75, 3.6, 7)
_sp = 0.125
_bary = np.array([MY[NOTA[i]].mean() if GRADO[i] > 0 else _rng.uniform(-2, 2.4) for i in range(NV)])
POS_V = np.zeros((NV, 2))
for c in range(7):
    ids = np.where(CLASE_V == c)[0]
    ids = ids[np.argsort(-_bary[ids])]
    ncol = int(np.ceil(len(ids) / 36))
    nfil = int(np.ceil(len(ids) / ncol))
    for k, i in enumerate(ids):
        r_, c_ = divmod(k, ncol)
        POS_V[i] = [BX[c] + (c_ - (ncol - 1) / 2) * _sp, 0.2 + ((nfil - 1) / 2 - r_) * _sp]
assert POS_V[:, 1].max() < 2.5 and POS_V[:, 1].min() > -2.1
EDGES = np.argwhere(NOTA)                      # (víctima, medio)
EDGES = EDGES[_rng.permutation(len(EDGES))]
R_V = 0.042


def radio_medio(g):
    return 0.06 + 0.13 * np.sqrt(g / GM.max())


def rotulos_bandas():
    g = VGroup(*[T(c, 22, AMBER if c == "0" else INK2).move_to([BX[k], -2.28, 0]) for k, c in enumerate(CLASES)])
    t = T("medios con nota localizada", 19, MUTED).move_to([(BX[0] + BX[-1]) / 2, -2.6, 0])
    return VGroup(g, t)


def p3(xy):
    return np.array([xy[0], xy[1], 0.0])


def puntos(pos, color=INK2, r=R_V, op=1.0):
    return VGroup(*[Dot(p3(p), radius=r, color=color, fill_opacity=op) for p in pos])


def etiqueta_medio(i):
    return T(MEDIOS[i], 21, INK2).next_to(p3(POS_M[i]), LEFT, buff=0.32)


def panel_cifra(num, linea1, linea2=None, color=INK, x=5.35, y=0.55, px=118):
    g = VGroup(N(num, px, color))
    g.add(T(linea1, 25, INK2))
    if linea2:
        g.add(T(linea2, 22, MUTED))
    g.arrange(DOWN, buff=0.16)
    g.move_to([x, y, 0])
    return g


# ====================================================================== 01 la pregunta
class E01Pregunta(Escena):
    clave = "e01"

    def construir(self):
        tit = N("¿Qué muertes son noticia?", 98, INK)
        sub = T("una red de víctimas y medios", 30, TEAL)
        cab = VGroup(tit, sub).arrange(DOWN, buff=0.35).move_to([0, 0.35, 0])
        self.play(FadeIn(tit, shift=UP * 0.25, run_time=1.4), FadeIn(sub, shift=UP * 0.15, run_time=1.4, rate_func=lambda t: smooth(max(0, t * 1.6 - 0.6))))
        self.hasta(4.3)
        self.play(FadeOut(cab, shift=UP * 0.35, run_time=0.8))
        # 418 puntos que se encienden, con contador
        dots = puntos(POS_REJ, INK2, 0.045)
        for d in dots:
            d.set_opacity(0)
        self.add(dots)
        vt = ValueTracker(0)
        cont = always_redraw(lambda: N(str(int(round(vt.get_value()))), 112, INK).move_to([0, 2.35, 0]))
        orden = np.argsort(_rng.random(NV) + POS_REJ[:, 0] * 0.02)
        pos_orden = np.empty(NV); pos_orden[orden] = np.arange(NV) / NV

        def enc(m, alpha):
            for k, d in enumerate(m):
                a = np.clip((alpha - pos_orden[k] * 0.75) / 0.25, 0, 1)
                d.set_opacity(a)
        self.add(cont)
        self.play(UpdateFromAlphaFunc(dots, enc), vt.animate.set_value(418), run_time=2.6, rate_func=linear)
        cont.clear_updaters()
        info = VGroup(T("víctimas en 2024 y 2025", 26, INK2),
                      MK(f'<span foreground="{INK}">348</span> líderes sociales  ·  <span foreground="{INK}">70</span> firmantes de paz', 22, MUTED)
                      ).arrange(DOWN, buff=0.14).next_to(cont, DOWN, buff=0.12)
        self.play(FadeIn(info, shift=UP * 0.1), run_time=0.7)
        self.hasta(self.e["dur"] - 0.05)


# ====================================================================== 02 la red
class E02Red(Escena):
    clave = "e02"

    def construir(self):
        # estado inicial = final de la escena 1
        dots = puntos(POS_REJ, INK2, 0.045)
        cont = N("418", 112, INK).move_to([0, 2.35, 0])
        info = VGroup(T("víctimas en 2024 y 2025", 26, INK2),
                      MK(f'<span foreground="{INK}">348</span> líderes sociales  ·  <span foreground="{INK}">70</span> firmantes de paz', 22, MUTED)
                      ).arrange(DOWN, buff=0.14).next_to(cont, DOWN, buff=0.12)
        self.add(dots, cont, info)
        # los puntos pasan a la red; aparecen los medios
        nodos = VGroup(*[Circle(radius=0.06, color=TEAL, stroke_width=2).set_fill(TEAL_D, 1).move_to(p3(POS_M[j])) for j in range(NM)])
        etqs = VGroup(*[etiqueta_medio(j) for j in range(NM)])
        self.play(FadeOut(cont), FadeOut(info),
                  *[d.animate.move_to(p3(POS_V[i])).scale(R_V / 0.045) for i, d in enumerate(dots)],
                  run_time=1.9, rate_func=smooth)
        self.play(LaggedStart(*[AnimationGroup(GrowFromCenter(nodos[j]), FadeIn(etqs[j], shift=RIGHT * 0.1)) for j in ORD_M], lag_ratio=0.12),
                  run_time=1.8)
        self.hasta(self.f(1))
        # una celda: una víctima frente a los once medios
        self.add(nodos)
        cand = [i for i in range(NV) if GRADO[i] == 3 and abs(POS_V[i][1] - 0.4) < 0.3]
        v = cand[0]
        foco = Circle(radius=0.13, color=INK, stroke_width=2.5).move_to(p3(POS_V[v]))
        lineas = VGroup(*[DashedLine(p3(POS_V[v]), p3(POS_M[j]), dash_length=0.06, color=INK2, stroke_width=1.6, stroke_opacity=0.8)
                          for j in range(NM)])
        nota11 = T("una víctima: 11 celdas", 23, INK2).move_to([5.45, 1.95, 0])
        self.play(Create(foco), dots[v].animate.set_color(INK).scale(1.4), run_time=0.5)
        self.play(LaggedStart(*[Create(l) for l in lineas], lag_ratio=0.06), FadeIn(nota11), run_time=1.3)
        vt = ValueTracker(11)
        celdas = always_redraw(lambda: N(miles(int(round(vt.get_value()))), 92, INK).move_to([5.45, 1.25, 0]))
        lc = T("celdas víctima por medio", 23, INK2).move_to([5.45, 0.55, 0])
        lc2 = T("418 × 11", 21, MUTED).move_to([5.45, 0.15, 0])
        self.add(celdas)
        self.play(vt.animate.set_value(4598), FadeIn(lc), FadeIn(lc2), FadeOut(nota11), run_time=1.6, rate_func=rush_from)
        celdas.clear_updaters()
        self.hasta(self.f(2) - 0.4)
        self.play(FadeOut(lineas), FadeOut(foco), dots[v].animate.set_color(INK2).scale(1 / 1.4), run_time=0.5)
        # las 1 075 aristas, con el tamaño de cada medio creciendo con sus notas
        aris = VGroup(*[Line(p3(POS_M[j]), p3(POS_V[i]), stroke_width=1.1, color=TEAL, stroke_opacity=0) for i, j in EDGES])
        aris.set_z_index(-5)
        self.add(aris)
        rango = np.arange(len(EDGES)) / len(EDGES)
        vt2 = ValueTracker(0)

        def subir(m):
            a = vt2.get_value()
            for k, l in enumerate(m):
                l.set_stroke(opacity=0.20 * float(np.clip((a - rango[k] * 0.85) / 0.15, 0, 1)))
        aris.add_updater(subir)
        cuenta = np.zeros(NM)

        def crecer(m):
            a = vt2.get_value()
            hasta_k = int(np.clip(a / 0.92, 0, 1) * len(EDGES))
            c = np.bincount(EDGES[:hasta_k, 1], minlength=NM)
            for j, nd in enumerate(m):
                r = radio_medio(c[j]) if c[j] > 0 else 0.06
                nd.set_width(2 * r)
                nd.move_to(p3(POS_M[j]))
        nodos.add_updater(crecer)
        vt3 = ValueTracker(0)
        n1075 = always_redraw(lambda: N(miles(int(round(vt3.get_value()))), 92, TEAL).move_to([5.45, -0.75, 0]))
        l1075 = T("aristas: con nota localizada", 23, INK2).move_to([5.45, -1.45, 0])
        self.add(n1075)
        bandas = rotulos_bandas()
        self.play(vt2.animate.set_value(1), vt3.animate.set_value(1075), FadeIn(l1075), FadeIn(bandas, run_time=1.0), run_time=3.2, rate_func=linear)
        aris.clear_updaters(); nodos.clear_updaters(); n1075.clear_updaters()
        dens = MK(f'densidad <span foreground="{INK}">0,248</span>', 22, MUTED).move_to([5.45, -1.85, 0])
        self.play(FadeIn(dens, shift=UP * 0.08), run_time=0.6)
        self.hasta(self.e["dur"] - 0.05)


def estado_red(scene):
    """reconstruye el final de la escena 2"""
    dots = puntos(POS_V, INK2, R_V)
    nodos = VGroup(*[Circle(radius=radio_medio(GM[j]), color=TEAL, stroke_width=2).set_fill(TEAL_D, 1).move_to(p3(POS_M[j])) for j in range(NM)])
    etqs = VGroup(*[etiqueta_medio(j) for j in range(NM)])
    aris = VGroup(*[Line(p3(POS_M[j]), p3(POS_V[i]), stroke_width=1.1, color=TEAL, stroke_opacity=0.20) for i, j in EDGES]).set_z_index(-5)
    celdas = VGroup(N("4 598", 92, INK).move_to([5.45, 1.25, 0]), T("celdas víctima por medio", 23, INK2).move_to([5.45, 0.55, 0]),
                    T("418 × 11", 21, MUTED).move_to([5.45, 0.15, 0]))
    n1075 = VGroup(N("1 075", 92, TEAL).move_to([5.45, -0.75, 0]), T("aristas: con nota localizada", 23, INK2).move_to([5.45, -1.45, 0]),
                   MK(f'densidad <span foreground="{INK}">0,248</span>', 22, MUTED).move_to([5.45, -1.85, 0]))
    bandas = rotulos_bandas()
    scene.add(aris, dots, nodos, etqs, celdas, n1075, bandas)
    return dots, nodos, etqs, aris, celdas, n1075, bandas


# ====================================================================== 03 la cifra
class E03Cifra(Escena):
    clave = "e03"

    def construir(self):
        dots, nodos, etqs, aris, celdas, n1075, bandas = estado_red(self)
        s = np.where(SIN)[0]
        halos = VGroup(*[Dot(p3(POS_V[i]), radius=0.11, color=AMBER, fill_opacity=0.16) for i in s])
        p64 = panel_cifra("64", "víctimas sin nota localizada", "15,3 % de las 418", AMBER, y=0.35, px=150)
        self.play(aris.animate.set_stroke(opacity=0.06),
                  *[dots[i].animate.set_color(AMBER).scale(1.35) for i in s],
                  *[dots[i].animate.set_opacity(0.35) for i in range(NV) if not SIN[i]],
                  FadeIn(halos), FadeOut(celdas), FadeOut(n1075), run_time=1.4)
        self.play(FadeIn(p64, shift=UP * 0.15), run_time=0.8)
        self.hasta(self.f(1) - 0.1)
        # las 64 salen de la red y se separan: 28 con los once medios observados y 36 con algún archivo sin observar
        obs = [i for i in s if OBS_TODO[i]]
        noo = [i for i in s if not OBS_TODO[i]]
        assert len(obs) == 28 and len(noo) == 36
        bl_a = [[-3.35 + 0.38 * (k % 7), 0.95 - 0.38 * (k // 7)] for k in range(28)]
        bl_b = [[1.55 + 0.38 * (k % 9), 0.95 - 0.38 * (k // 9)] for k in range(36)]
        resto = [d for i, d in enumerate(dots) if not SIN[i]]
        anims = [FadeOut(VGroup(*resto)), FadeOut(aris), FadeOut(nodos), FadeOut(etqs), FadeOut(halos), FadeOut(p64), FadeOut(bandas)]
        for k, i in enumerate(obs):
            anims.append(dots[i].animate.move_to([*bl_a[k], 0]).set_width(0.2))
        for k, i in enumerate(noo):
            anims.append(dots[i].animate.move_to([*bl_b[k], 0]).set_width(0.2))
        self.play(*anims, run_time=1.6, rate_func=smooth)
        huecos = VGroup(*[dots[i] for i in noo])
        self.play(*[d.animate.set_fill(BG, 1).set_stroke(AMBER, 2.2, 1) for d in huecos], run_time=0.6)
        ga = VGroup(N("28", 84, AMBER), T("con los once medios observados", 23, INK2)).arrange(DOWN, buff=0.12)
        gb = VGroup(N("36", 84, INK2), T("con algún archivo sin observar", 23, INK2)).arrange(DOWN, buff=0.12)
        ga.move_to([-2.21, 2.25, 0]); gb.move_to([3.07, 2.25, 0])
        self.play(FadeIn(ga, shift=DOWN * 0.1), FadeIn(gb, shift=DOWN * 0.1), run_time=0.7)
        self.hasta(self.f(2) - 0.1)
        # las dos cotas sobre una escala de 0 % a 20 %
        x0, x1 = -4.6, 4.6
        esc = lambda p: x0 + (x1 - x0) * p / 20
        y = -1.55
        eje = Line([x0, y, 0], [x1, y, 0], color=LINE, stroke_width=3)
        marcas = VGroup(*[VGroup(Line([esc(p), y - 0.07, 0], [esc(p), y + 0.07, 0], color=MUTED, stroke_width=2),
                                 T(f"{p} %", 19, MUTED).move_to([esc(p), y - 0.32, 0])) for p in (0, 5, 10, 15, 20)])
        tramo = Line([esc(6.7), y, 0], [esc(15.3), y, 0], color=AMBER, stroke_width=12)
        ca = VGroup(Dot([esc(6.7), y, 0], radius=0.09, color=AMBER), N("6,7 %", 40, AMBER).move_to([esc(6.7), y + 0.5, 0]))
        cb = VGroup(Dot([esc(15.3), y, 0], radius=0.09, color=AMBER), N("15,3 %", 40, AMBER).move_to([esc(15.3), y + 0.5, 0]))
        lab = MK(f'entre <span foreground="{AMBER}">28</span> y <span foreground="{AMBER}">64</span> de las 418 víctimas', 26, INK2).move_to([0, y - 0.78, 0])
        self.play(Create(eje), FadeIn(marcas), run_time=0.6)
        self.play(Create(tramo), FadeIn(ca), FadeIn(cb), run_time=1.0)
        self.play(FadeIn(lab, shift=UP * 0.08), run_time=0.5)
        self.hasta(self.e["dur"] - 0.45)
        sesenta = VGroup(*[dots[i] for i in s])
        self.play(*[FadeOut(m) for m in [sesenta, ga, gb, eje, marcas, tramo, ca, cb, lab]], run_time=0.4)


# ====================================================================== 04 la escalera
class E04Escalera(Escena):
    clave = "e04"

    def construir(self):
        esc = A["v41"]["escalera"]                        # 64, 63, 47, 43, 40, 38 (marco ampliado)
        vals = [77, 65, 64] + esc[1:]
        rot = ["lectura\ncon tope", "lectura\ndirigida", "lectura\ncompleta",
               "archivo de\nEl Heraldo", "catálogo\nexterno", "corpus\ntemático", "capa regional\nde la base", "archivo web y\nmedios locales"]
        xs = [-5.55, -4.35, -3.15, -1.05, 0.35, 1.75, 3.15, 4.55]
        y0, k = -1.75, 3.9 / 80
        col = [MUTED, MUTED, TEAL] + [AMBER] * 5
        base = Line([-6.2, y0, 0], [5.4, y0, 0], color=LINE, stroke_width=2.5)
        g1 = VGroup(T("LEER MÁS A FONDO", 19, MUTED, weight=BOLD), T("los mismos once medios", 19, MUTED)).arrange(DOWN, buff=0.06).move_to([-4.35, 2.95, 0])
        g2 = VGroup(T("SUMAR MEDIOS", 19, AMBER, weight=BOLD), T("marcos cada vez más amplios, mismo protocolo", 19, MUTED)).arrange(DOWN, buff=0.06).move_to([1.75, 2.95, 0])
        sep = DashedLine([-2.1, y0 - 0.1, 0], [-2.1, 2.0, 0], color=LINE, stroke_width=2, dash_length=0.08)
        barras, nums, rots = [], [], []
        for x, v, r, c in zip(xs, vals, rot, col):
            b = Rectangle(width=0.95, height=v * k, stroke_width=0).set_fill(c, 0.9 if c != MUTED else 0.55)
            b.move_to([x, y0 + v * k / 2, 0])
            barras.append(b)
            nums.append(N(str(v), 52, INK if c != MUTED else INK2).next_to(b, UP, buff=0.12))
            rots.append(T(r, 18, INK2 if c != MUTED else MUTED, line_spacing=0.8).move_to([x, y0 - 0.42, 0]))
        self.play(Create(base), FadeIn(g1), run_time=0.6)
        for i in range(3):
            self.play(GrowFromEdge(barras[i], DOWN), FadeIn(nums[i], shift=UP * 0.1), FadeIn(rots[i]), run_time=0.75)
        # el primer paso de lectura sí mueve la cifra (77 a 65: 12 menos); el último casi no (65 a 64)
        flecha0 = CurvedArrow(nums[0].get_right() + RIGHT * 0.05, nums[1].get_top() + UP * 0.06, angle=-0.7, color=INK2, stroke_width=2, tip_length=0.14)
        doce = T("12 menos", 20, INK2).next_to(flecha0, UP, buff=0.04)
        flecha1 = CurvedArrow(nums[1].get_right() + RIGHT * 0.05, nums[2].get_top() + UP * 0.06, angle=-0.7, color=MUTED, stroke_width=2, tip_length=0.14)
        casi1 = T("casi no se mueve", 20, MUTED).next_to(flecha1, UP, buff=0.04)
        casi = VGroup(flecha0, doce, casi1)
        self.play(Create(flecha0), FadeIn(doce), run_time=0.4)
        self.play(Create(flecha1), FadeIn(casi1), run_time=0.4)
        self.hasta(self.f(1))
        self.play(Create(sep), FadeIn(g2), run_time=0.5)
        for i in range(3, 8):
            self.play(GrowFromEdge(barras[i], DOWN), FadeIn(nums[i], shift=UP * 0.1), FadeIn(rots[i]), run_time=0.55)
        pct = N("9,1 %", 34, AMBER).next_to(nums[7], RIGHT, buff=0.14).align_to(nums[7], DOWN)
        self.play(FadeIn(pct, shift=LEFT * 0.1), Indicate(barras[7], color=AMBER, scale_factor=1.04), run_time=0.6)
        self.hasta(self.f(2) - 0.1)
        expl = VGroup(T("ampliar el marco cambia lo que se mide", 22, AMBER, weight=BOLD),
                      T("de las 26 que ganan nota: 11 por regionales, 8 por nacionales fuera del marco, 6 por locales pequeños", 17, INK2)
                      ).arrange(DOWN, buff=0.08)
        expl.move_to([1.75, 2.38, 0])
        self.play(FadeIn(expl, shift=DOWN * 0.08), run_time=0.8)
        self.hasta(self.e["dur"] - 0.45)
        self.play(*[FadeOut(m) for m in [base, g1, g2, sep, flecha1, casi, pct, expl, *barras, *nums, *rots]], run_time=0.4)


# ====================================================================== 05 límites
class E05Limites(Escena):
    clave = "e05"

    def construir(self):
        # izquierda: un tercio de las notas nombra a Indepaz
        c = np.array([-3.45, 0.05, 0])
        fondo_aro = Circle(radius=1.75, color=LINE, stroke_width=28).move_to(c)
        aro = Arc(radius=1.75, start_angle=PI / 2, angle=-0.348 * TAU, arc_center=c, color=AMBER, stroke_width=28)
        num = N("34,8 %", 84, AMBER).move_to(c + UP * 0.15)
        lab = T("de las notas\nnombra a Indepaz", 25, INK2, line_spacing=0.85).move_to(c + DOWN * 0.68)
        tit1 = T("Prensa y lista no son independientes", 28, INK).move_to([-3.45, 2.6, 0])
        self.play(FadeIn(tit1), Create(fondo_aro), run_time=0.7)
        self.play(Create(aro), FadeIn(num), FadeIn(lab), run_time=1.3)
        expl1 = T("la lista se arma en parte con prensa", 23, MUTED).move_to([-3.45, -2.25, 0])
        self.play(FadeIn(expl1, shift=UP * 0.08), run_time=0.5)
        self.hasta(self.f(1) - 0.2)
        # derecha: los ceros se revisan y se suman medios
        tit2 = T("Puede haber notas que no se hallaron", 28, INK).move_to([3.3, 2.6, 0])
        filas, colus, pa = 9, 14, 0.3
        x0_, y0_ = 1.2, 1.75
        rng = np.random.default_rng(5)
        celdas = VGroup()
        for r_ in range(filas):
            for c_ in range(colus):
                es1 = rng.random() < 0.25
                sq = Square(side_length=0.23, stroke_width=0).set_fill(TEAL if es1 else "#3a424d", 0.9 if es1 else 0.8)
                sq.move_to([x0_ + c_ * pa, y0_ - r_ * pa, 0])
                celdas.add(sq)
        lente = VGroup(Circle(radius=0.55, color=INK, stroke_width=3.5).set_fill(INK, 0.07),
                       Line([0.39, -0.39, 0], [0.85, -0.85, 0], color=INK, stroke_width=7))
        lente.move_to([1.8, 1.2, 0])
        self.play(FadeIn(tit2), LaggedStart(*[FadeIn(s_) for s_ in celdas], lag_ratio=0.004), run_time=0.9)
        self.play(FadeIn(lente), run_time=0.3)
        ruta = VMobject().set_points_smoothly([[1.8, 1.2, 0], [3.6, 0.7, 0], [5.0, 1.3, 0], [4.5, -0.2, 0], [2.5, -0.1, 0]])
        chip1 = MK(f'<span foreground="{INK}">3 268</span> ceros: se revisan', 26, INK2).move_to([3.3, -1.3, 0])
        chip3 = MK(f'una revisión halló <span foreground="{INK}">22</span> que eran nota (0,67 %): 64 bajaría a 61', 19, MUTED).move_to([3.3, -1.72, 0])
        nueva = VGroup(*[Square(side_length=0.23, stroke_width=0).set_fill(AMBER, 0.9).move_to([x0_ + colus * pa + 0.12, y0_ - r_ * pa, 0]) for r_ in range(filas)])
        chip2 = T("y se suman medios", 26, AMBER).move_to([3.3, -2.2, 0])
        self.play(MoveAlongPath(lente, ruta), FadeIn(chip1, rate_func=lambda t: smooth(np.clip(t * 2 - 0.4, 0, 1))), run_time=2.3, rate_func=smooth)
        self.play(FadeIn(chip3, shift=UP * 0.06), run_time=0.4)
        self.play(LaggedStart(*[GrowFromCenter(s_) for s_ in nueva], lag_ratio=0.08), FadeIn(chip2), run_time=0.9)
        self.hasta(self.e["dur"] - 0.45)
        self.play(*[FadeOut(m) for m in [tit1, fondo_aro, aro, num, lab, expl1, tit2, celdas, lente, chip1, chip3, nueva, chip2]], run_time=0.4)


# ====================================================================== 06 frente al azar
class E06Azar(Escena):
    clave = "e06"

    def construir(self):
        cats = ["0", "1", "2", "3", "4", "5", "6+"]
        obs = [A["hist_grado"][c] for c in cats]
        er = [A["hist_grado_una_probabilidad"][c] for c in cats]
        x0, dx, y0, k = -4.3, 1.35, -1.8, 4.1 / 120
        xs = [x0 + i * dx for i in range(7)]
        base = Line([x0 - 0.8, y0, 0], [xs[-1] + 0.8, y0, 0], color=LINE, stroke_width=2.5)
        ejx = VGroup(*[T(c, 24, INK2).move_to([x, y0 - 0.3, 0]) for x, c in zip(xs, cats)])
        tx = T("medios con nota localizada por víctima", 21, MUTED).move_to([(xs[0] + xs[-1]) / 2, y0 - 0.72, 0])
        bars = [Rectangle(width=0.9, height=max(v * k, 0.01), stroke_width=0).set_fill(TEAL, 0.85).move_to([x, y0 + v * k / 2, 0]) for x, v in zip(xs, obs)]
        ley1 = VGroup(Square(0.22, stroke_width=0).set_fill(TEAL, 0.85), T("observado", 22, INK2)).arrange(RIGHT, buff=0.15)
        ley1.move_to([4.9, 2.55, 0]).align_to([3.85, 0, 0], LEFT)
        self.play(Create(base), FadeIn(ejx), FadeIn(tx), run_time=0.6)
        self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.12), FadeIn(ley1), run_time=1.6)
        self.hasta(self.f(1))
        fantas = [DashedVMobject(Rectangle(width=0.9, height=v * k, color=INK, stroke_width=2.2), num_dashes=max(8, int(v * k * 9))).move_to([x, y0 + v * k / 2, 0])
                  for x, v in zip(xs, er)]
        ley2 = VGroup(DashedVMobject(Square(0.22, color=INK, stroke_width=2), num_dashes=8), T("al azar, una sola probabilidad", 22, INK2)).arrange(RIGHT, buff=0.15)
        ley2.next_to(ley1, DOWN, buff=0.2, aligned_edge=LEFT)
        ley3 = T("media de 2 000 redes simuladas", 18, MUTED).next_to(ley2, DOWN, buff=0.1, aligned_edge=LEFT).shift(RIGHT * 0.37)
        self.play(LaggedStart(*[Create(f) for f in fantas], lag_ratio=0.1), FadeIn(ley2), FadeIn(ley3), run_time=1.6)
        e0 = N("22", 44, INK).next_to(fantas[0], UP, buff=0.12)
        e6 = N("10", 44, INK).next_to(fantas[6], UP, buff=0.12)
        self.play(FadeIn(e0, shift=UP * 0.1), FadeIn(e6, shift=UP * 0.1), run_time=0.6)
        self.hasta(self.f(2))
        o0 = N("64", 60, AMBER).next_to(bars[0], UP, buff=0.12)
        o6 = N("43", 60, AMBER).next_to(bars[6], UP, buff=0.12)
        self.play(bars[0].animate.set_fill(AMBER, 0.95), bars[6].animate.set_fill(AMBER, 0.95),
                  FadeIn(o0, shift=UP * 0.1), FadeIn(o6, shift=UP * 0.1), run_time=0.9)
        sin_t = T("sin nota", 20, AMBER).next_to(ejx[0], DOWN, buff=0.06).shift(DOWN * 0.0)
        muy = T("muy cubiertas", 20, AMBER).next_to(ejx[6], DOWN, buff=0.06)
        tx.generate_target(); tx.target.shift(DOWN * 0.05)
        self.play(FadeIn(sin_t), FadeIn(muy), run_time=0.5)
        self.hasta(self.f(3) - 0.2)
        # conclusión de red (reanálisis con 20 000 redes que conservan los grados)
        grafico = VGroup(base, ejx, tx, *bars, *fantas, ley1, ley2, ley3, e0, e6, o0, o6, sin_t, muy)
        izq = VGroup(T("LO EXPLICAN LOS GRADOS", 22, MUTED, weight=BOLD),
                     T("el anidamiento", 34, INK2), T("la asortatividad", 34, INK2)).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        der = VGroup(T("PASAN LA CORRECCIÓN POR COMPARACIONES MÚLTIPLES", 22, TEAL, weight=BOLD),
                     MK(f'<span foreground="{TEAL}">1</span>  las víctimas de un mismo hecho se cubren juntas', 34, INK),
                     MK(f'<span foreground="{TEAL}">2</span>  los diarios regionales cubren más a su región', 34, INK)).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        izq.move_to([-6.3, 0.45, 0], aligned_edge=LEFT)
        der.move_to([-2.25, 0.45, 0], aligned_edge=LEFT)
        lin = Line([-2.75, -0.75, 0], [-2.75, 1.65, 0], color=LINE, stroke_width=2)
        pie = T("20 000 redes barajadas que conservan los grados de víctimas y medios", 22, MUTED).move_to([0, -1.75, 0])
        self.play(FadeOut(grafico), run_time=0.5)
        self.play(FadeIn(izq, shift=RIGHT * 0.1), Create(lin), run_time=0.6)
        self.play(FadeIn(der, shift=RIGHT * 0.1), FadeIn(pie), run_time=0.7)
        self.hasta(self.e["dur"] - 0.45)
        self.play(*[FadeOut(m) for m in [izq, der, lin, pie]], run_time=0.4)


# ====================================================================== 07 cercanía
class E07Cercania(Escena):
    clave = "e07"

    def construir(self):
        C = A["v41"]["cercania"]
        na, ns = int(C["cercAristas"]), int(C["cercAristasSuRegion"])           # 156 y 44
        rng = np.random.default_rng(18)
        on = np.zeros(na, bool); on[rng.choice(na, ns, replace=False)] = True
        pos = [[-6.0 + 0.36 * (k % 13), 1.65 - 0.33 * (k // 13)] for k in range(na)]
        dots = VGroup(*[Dot([*p, 0], radius=0.085, color=INK2, fill_opacity=0.55) for p in pos])
        cab = VGroup(T("El Heraldo y Vanguardia", 26, INK), T("cada punto es una arista: una víctima con nota en uno de los dos", 20, MUTED)).arrange(DOWN, buff=0.1)
        cab.move_to([-3.84, 2.55, 0])
        self.play(FadeIn(cab), LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.006), run_time=1.6)
        self.hasta(self.f(1))
        self.play(*[dots[k].animate.set_color(TEAL).set_opacity(1) for k in range(na) if on[k]], run_time=0.9)
        lab = MK(f'<span foreground="{TEAL}">{ns}</span> de {na} aristas van a víctimas de su región', 24, INK2).move_to([-3.84, -2.4, 0])
        self.play(FadeIn(lab, shift=UP * 0.08), run_time=0.5)
        # barras: observado frente a redes barajadas con los mismos grados
        x0, w = 0.9, 4.3 / 35
        def barra(y, v, c, texto, op):
            b = Rectangle(width=v * w, height=0.62, stroke_width=0).set_fill(c, op)
            b.move_to([x0 + v * w / 2, y, 0])
            n = N(f"{v:.1f} %".replace(".", ","), 50, c if c != "#4a525c" else INK2).next_to(b, RIGHT, buff=0.2)
            t = T(texto, 21, INK2).next_to(b, UP, buff=0.12, aligned_edge=LEFT)
            return b, n, t
        b1, n1, t1 = barra(1.0, C["cercPctAristas"], TEAL, "observado", 1.0)
        b2, n2, t2 = barra(-0.55, C["cercPctAristasNulo"], "#4a525c", "esperado con los mismos grados (20 000 redes)", 1.0)
        self.play(GrowFromEdge(b1, LEFT), FadeIn(t1), run_time=0.8)
        self.play(FadeIn(n1, shift=LEFT * 0.1), run_time=0.4)
        self.play(GrowFromEdge(b2, LEFT), FadeIn(t2), run_time=0.8)
        self.play(FadeIn(n2, shift=LEFT * 0.1), run_time=0.4)
        nota = VGroup(T("ninguna de las 20 000 llega al valor observado", 21, INK2),
                      MK(f'razón de odds <span foreground="{INK}">9,1</span> (5,0 a 17,6)', 21, MUTED)).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        nota.move_to([0.9, -1.65, 0], aligned_edge=LEFT)
        self.play(FadeIn(nota, shift=UP * 0.08), run_time=0.6)
        self.hasta(self.e["dur"] - 0.45)
        self.play(*[FadeOut(m) for m in [cab, dots, lab, b1, n1, t1, b2, n2, t2, nota]], run_time=0.4)


# ====================================================================== 08 el texto como red
COLC = ["#6f8fb3", TEAL, "#c9b27c", ORANGE, "#9aa3ad", "#9b87d6"]   # comunidades: policial, liderazgo, comunidad, conflicto, hallazgo, ataque


class E08Palabras(Escena):
    clave = "e08"

    def construir(self):
        Tn = A["terminos"]
        # --- un esquema: tres notas y sus palabras
        def nota(x, y, pals, ancho=3.3):
            caja = RoundedRectangle(width=ancho, height=2.05, corner_radius=0.12, stroke_color=LINE, stroke_width=1.5).set_fill(SURF, 1)
            caja.move_to([x, y, 0])
            enc = T("nota", 17, MUTED).move_to(caja.get_corner(UL) + np.array([0.36, -0.22, 0]))
            lineas = VGroup()
            chips = {}
            yy = y + 0.45
            fila = [("", 0.9), (pals[0], 0), ("", 0.5), ("", 1.0), (pals[1], 0), ("", 0.4), (pals[2], 0), ("", 1.1)]
            xx = x - ancho / 2 + 0.25
            for txt, wd in fila:
                if txt:
                    c = T(txt, 19, INK)
                    fondo_c = RoundedRectangle(width=c.width + 0.2, height=0.3, corner_radius=0.08, stroke_width=0).set_fill("#2c3440", 1)
                    g = VGroup(fondo_c, c)
                    wd_ = g.width
                else:
                    g = RoundedRectangle(width=wd, height=0.09, corner_radius=0.04, stroke_width=0).set_fill("#3a424d", 1)
                    wd_ = wd
                if xx + wd_ > x + ancho / 2 - 0.2:
                    xx = x - ancho / 2 + 0.25; yy -= 0.42
                g.move_to([xx + wd_ / 2, yy, 0]); xx += wd_ + 0.12
                if txt:
                    chips[txt] = g
                lineas.add(g)
            return VGroup(caja, enc, lineas), chips
        n1, c1 = nota(-4.6, 1.3, ["grupos armados", "comunidad", "FARC"])
        n2, c2 = nota(-4.6, -1.0, ["FARC", "Ejército", "grupos armados"])
        n3, c3 = nota(-1.0, 0.15, ["comunidad", "líder social", "vida"])
        self.play(LaggedStart(FadeIn(n1, shift=UP * 0.1), FadeIn(n2, shift=UP * 0.1), FadeIn(n3, shift=UP * 0.1), lag_ratio=0.25), run_time=1.3)
        # las palabras se vuelven nodos
        npos = {"grupos armados": [3.0, 1.45], "FARC": [5.3, 0.55], "comunidad": [2.6, -0.6], "líder social": [4.9, -1.55], "Ejército": [5.6, 2.2], "vida": [2.2, -2.0]}
        ncol = {"grupos armados": ORANGE, "FARC": ORANGE, "Ejército": ORANGE, "comunidad": "#c9b27c", "líder social": TEAL, "vida": "#c9b27c"}
        nodos = {}
        for w, p in npos.items():
            d = Dot([*p, 0], radius=0.14, color=ncol[w])
            t = T(w, 21, INK).next_to(d, UP, buff=0.1)
            nodos[w] = VGroup(d, t)
        resalta = [c1["grupos armados"], c1["FARC"], c2["FARC"], c2["grupos armados"], c1["comunidad"], c3["comunidad"]]
        self.play(*[ch[0].animate.set_fill(TEAL_D, 1) for ch in resalta], run_time=0.5)
        self.play(*[TransformFromCopy(c1[w] if w in c1 else (c2[w] if w in c2 else c3[w]), nodos[w]) for w in npos], run_time=1.2)
        self.hasta(self.f(1))
        # aristas: juntas en más notas de lo esperado
        def arista(a, b, c=INK2, w=3):
            return Line(nodos[a][0].get_center(), nodos[b][0].get_center(), color=c, stroke_width=w, buff=0.16)
        e1 = arista("grupos armados", "FARC", ORANGE, 5)
        e2 = arista("comunidad", "líder social", INK2, 3)
        e3 = arista("FARC", "Ejército", ORANGE, 3)
        e4 = arista("comunidad", "vida", "#c9b27c", 3)
        for e in (e1, e2, e3, e4):
            e.set_z_index(-1)
        guia = T("juntas en 2 de las 3 notas", 21, ORANGE).move_to([3.55, 0.45, 0])
        self.play(Create(e1), FadeIn(guia), *[Indicate(c1["grupos armados"], color=ORANGE, scale_factor=1.06), Indicate(c2["grupos armados"], color=ORANGE, scale_factor=1.06)], run_time=1.2)
        self.play(LaggedStart(Create(e3), Create(e2), Create(e4), lag_ratio=0.3), run_time=1.3)
        esquema = T("esquema", 17, MUTED).move_to([6.15, -2.5, 0])
        regla = T("arista: juntas en más notas de las que dictan sus frecuencias", 21, INK2).move_to([3.0, 2.95, 0])
        self.play(FadeIn(esquema), FadeIn(regla), run_time=0.5)
        self.hasta(self.f(2) - 0.5)
        ejemplo = VGroup(n1, n2, n3, *nodos.values(), e1, e2, e3, e4, guia, esquema, regla)
        self.play(FadeOut(ejemplo), run_time=0.5)
        # --- la red de palabras con sus datos: 148 términos, 828 aristas, seis comunidades
        P = np.array([[n[3], n[4]] for n in Tn["nodos"]])
        P = (P - P.min(0)) / (P.max(0) - P.min(0))
        X = -6.2 + P[:, 0] * 7.6
        Y = 2.75 - P[:, 1] * 5.25
        com = [n[2] for n in Tn["nodos"]]
        tam = np.array([n[1] for n in Tn["nodos"]], float)
        rad = 0.035 + 0.085 * np.sqrt(tam / tam.max())
        aris = VGroup()
        for a, b, w in Tn["aristas"]:
            mismo = com[a] == com[b]
            aris.add(Line([X[a], Y[a], 0], [X[b], Y[b], 0], color=COLC[com[a]] if mismo else "#5a636e",
                          stroke_width=0.9 + 0.5 * w, stroke_opacity=0.32 if mismo else 0.13))
        aris.set_z_index(-3)
        nds = VGroup(*[Dot([X[i], Y[i], 0], radius=rad[i], color=COLC[com[i]]) for i in range(len(X))])
        nombres = [c[0] for c in Tn["comunidades"]]
        cortos = ["Crónica policial", "Liderazgo social y cifras", "Comunidad y territorio", "Conflicto armado y grupos", "Hallazgo del cuerpo", "El ataque"]
        ley = VGroup()
        for ci in range(6):
            ley.add(VGroup(Dot(radius=0.09, color=COLC[ci]), T(cortos[ci], 21, INK2), T(str(Tn["comunidades"][ci][1]), 18, MUTED)).arrange(RIGHT, buff=0.16))
        ley.arrange(DOWN, buff=0.2, aligned_edge=LEFT).move_to([4.55, 0.85, 0], aligned_edge=LEFT).align_to([2.35, 0, 0], LEFT)
        ley_t = T("seis comunidades · términos", 19, MUTED).next_to(ley, UP, buff=0.22, aligned_edge=LEFT)
        mod = VGroup(MK(f'modularidad <span foreground="{INK}">0,482</span>', 22, INK2),
                     T("en redes recableadas, hasta 0,271", 19, MUTED)).arrange(DOWN, buff=0.08, aligned_edge=LEFT)
        mod.next_to(ley, DOWN, buff=0.4, aligned_edge=LEFT)
        cifra = T("148 términos · 828 aristas", 19, MUTED).next_to(mod, DOWN, buff=0.22, aligned_edge=LEFT)
        orden = np.argsort(-tam)
        self.play(LaggedStart(*[GrowFromCenter(nds[i]) for i in orden], lag_ratio=0.008), run_time=1.3)
        self.play(Create(aris, lag_ratio=0.002), FadeIn(ley_t), LaggedStart(*[FadeIn(l, shift=RIGHT * 0.1) for l in ley], lag_ratio=0.12), run_time=1.6)
        self.play(FadeIn(mod), FadeIn(cifra), run_time=0.5)
        # rótulos de algunos términos grandes (solo palabras comunes, sin nombres de lugares)
        rotular = ["líder social", "comunidad", "policía", "grupos armados", "FARC", "Indepaz", "ataque", "cuerpo"]
        idx = {n[0]: i for i, n in enumerate(Tn["nodos"])}
        rot = VGroup(*[T(w, 18, INK).next_to(nds[idx[w]], UP, buff=0.05) for w in rotular if w in idx])
        for r_ in rot:
            r_.add_background_rectangle(color=BG, opacity=0.55, buff=0.03)
        self.play(FadeIn(rot), run_time=0.5)
        self.hasta(self.f(3) - 0.2)
        # el vocabulario del conflicto armado: firmantes frente a líderes
        cc = 3
        self.play(*[nds[i].animate.set_opacity(0.15) for i in range(len(X)) if com[i] != cc],
                  *[aris[k].animate.set_stroke(opacity=0.03) for k, (a, b, w) in enumerate(Tn["aristas"]) if not (com[a] == cc and com[b] == cc)],
                  *[aris[k].animate.set_stroke(opacity=0.6) for k, (a, b, w) in enumerate(Tn["aristas"]) if com[a] == cc and com[b] == cc],
                  FadeOut(ley), FadeOut(ley_t), FadeOut(mod), FadeOut(cifra), FadeOut(rot), run_time=0.9)
        rot2 = VGroup(*[T(w, 19, INK).next_to(nds[idx[w]], UP, buff=0.05) for w in ["grupos armados", "FARC", "disidencias", "ELN", "firmante de paz", "Ejército"] if w in idx])
        for r_ in rot2:
            r_.add_background_rectangle(color=BG, opacity=0.6, buff=0.03)
        uf = Tn["comunidades"][cc][2] * 100; ul = Tn["comunidades"][cc][3] * 100
        tit = VGroup(T("vocabulario del conflicto armado", 23, ORANGE), T("uso medio por nota", 19, MUTED)).arrange(DOWN, buff=0.08, aligned_edge=LEFT)
        tit.move_to([2.35, 1.9, 0], aligned_edge=LEFT)
        w = 3.6 / 40
        bf = Rectangle(width=uf * w, height=0.55, stroke_width=0).set_fill(ORANGE, 1).move_to([2.35 + uf * w / 2, 0.75, 0])
        bl = Rectangle(width=ul * w, height=0.55, stroke_width=0).set_fill("#4a525c", 1).move_to([2.35 + ul * w / 2, -0.55, 0])
        tf = T("notas de firmantes", 21, INK2).next_to(bf, UP, buff=0.1, aligned_edge=LEFT)
        tl = T("notas de líderes", 21, INK2).next_to(bl, UP, buff=0.1, aligned_edge=LEFT)
        nf = N(f"{uf:.0f} %", 46, ORANGE).next_to(bf, RIGHT, buff=0.18)
        nl = N(f"{ul:.0f} %", 46, INK2).next_to(bl, RIGHT, buff=0.18)
        self.play(FadeIn(rot2), FadeIn(tit), run_time=0.5)
        self.play(GrowFromEdge(bf, LEFT), FadeIn(tf), GrowFromEdge(bl, LEFT), FadeIn(tl), run_time=0.9)
        self.play(FadeIn(nf, shift=LEFT * 0.1), FadeIn(nl, shift=LEFT * 0.1), run_time=0.4)
        self.hasta(self.e["dur"] - 0.45)
        self.play(*[FadeOut(m) for m in [nds, aris, rot2, tit, bf, bl, tf, tl, nf, nl]], run_time=0.4)


# ====================================================================== 09 el hecho manda
class E09Notas(Escena):
    clave = "e09"

    def construir(self):
        Mp = A["mapa"]
        P = np.array([[p[0], p[1]] for p in Mp["puntos"]])
        lo, hi = np.percentile(P, 1.5, axis=0), np.percentile(P, 98.5, axis=0)
        P = np.clip((P - lo) / (hi - lo), -0.04, 1.04)          # escala robusta: las pocas notas sueltas quedan al borde
        X = -5.95 + P[:, 0] * 7.0
        Y = -2.3 + P[:, 1] * 4.95
        fam = [p[2] for p in Mp["puntos"]]
        dots = VGroup(*[Dot([X[i], Y[i], 0], radius=0.032, color=INK2, fill_opacity=0.6) for i in range(len(X))])
        cab = VGroup(T("1 142 notas", 26, INK), T("cada punto es una nota; cerca, si usan palabras parecidas", 20, MUTED)).arrange(DOWN, buff=0.08, aligned_edge=LEFT)
        cab.move_to([2.35, 2.55, 0], aligned_edge=LEFT)
        self.play(LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.0008), FadeIn(cab), run_time=1.5)
        # una nota y sus diez vecinos más parecidos (ilustración en el plano)
        c = np.array([np.median(X), np.median(Y)])
        i0 = int(np.argmin((X - c[0] + 1.0) ** 2 + (Y - c[1] - 0.4) ** 2))
        d2 = (X - X[i0]) ** 2 + (Y - Y[i0]) ** 2
        vec = np.argsort(d2)[1:11]
        foco = Dot([X[i0], Y[i0], 0], radius=0.09, color=INK)
        anillo = Circle(radius=0.42, color=INK, stroke_width=2.5).move_to(foco)
        lineas = VGroup(*[Line([X[i0], Y[i0], 0], [X[j], Y[j], 0], color=TEAL, stroke_width=3) for j in vec])
        vdots = VGroup(*[Dot([X[j], Y[j], 0], radius=0.055, color=TEAL) for j in vec])
        self.play(FadeIn(foco, scale=2), Create(anillo), run_time=0.6)
        self.play(LaggedStart(*[Create(l) for l in lineas], lag_ratio=0.1), FadeIn(vdots), run_time=1.0)
        etq = T("sus 10 vecinos más parecidos", 20, INK).next_to(anillo, DOWN, buff=0.2)
        etq.add_background_rectangle(color=BG, opacity=0.7, buff=0.05)
        self.play(FadeIn(etq), run_time=0.4)
        self.hasta(self.f(1))
        # barras: del mismo hecho frente al azar
        w = 3.6 / 45
        o, z = Mp["vecinos_mismo_hecho"] * 100, Mp["vecinos_mismo_hecho_azar"] * 100
        tt = T("vecinos que cuentan el mismo hecho", 22, INK).move_to([2.35, 1.35, 0], aligned_edge=LEFT)
        b1 = Rectangle(width=o * w, height=0.55, stroke_width=0).set_fill(TEAL, 1).move_to([2.35 + o * w / 2, 0.45, 0])
        b2 = Rectangle(width=max(z * w, 0.04), height=0.55, stroke_width=0).set_fill("#4a525c", 1).move_to([2.35 + max(z * w, 0.04) / 2, -0.75, 0])
        t1 = T("observado", 20, INK2).next_to(b1, DOWN, buff=0.08, aligned_edge=LEFT)
        t2 = T("etiquetas al azar", 20, INK2).next_to(b2, DOWN, buff=0.08, aligned_edge=LEFT)
        n1 = N(f"{o:.1f} %".replace(".", ","), 46, TEAL).next_to(b1, RIGHT, buff=0.18)
        n2 = N(f"{z:.1f} %".replace(".", ","), 46, INK2).next_to(b2, RIGHT, buff=0.18)
        self.play(FadeIn(tt), GrowFromEdge(b1, LEFT), FadeIn(t1), run_time=0.8)
        self.play(FadeIn(n1, shift=LEFT * 0.1), GrowFromEdge(b2, LEFT), FadeIn(t2), FadeIn(n2, shift=LEFT * 0.1), run_time=0.8)
        self.hasta(self.f(2) - 0.1)
        # el medio casi no las separa: color por tipo de medio
        colf = {"Nacional comercial": INK2, "Regional": AMBER, "Alternativo": BLUE}
        self.play(FadeOut(lineas), FadeOut(vdots), FadeOut(foco), FadeOut(anillo), FadeOut(etq),
                  *[dots[i].animate.set_color(colf[fam[i]]).set_opacity(0.85 if fam[i] != "Nacional comercial" else 0.45) for i in range(len(X))], run_time=0.9)
        ley = VGroup(*[VGroup(Dot(radius=0.07, color=colf[k_]), T(t_, 19, INK2)).arrange(RIGHT, buff=0.12)
                       for k_, t_ in [("Nacional comercial", "nacionales"), ("Regional", "regionales"), ("Alternativo", "alternativos")]]).arrange(RIGHT, buff=0.35)
        ley.move_to([2.35, -1.95, 0], aligned_edge=LEFT)
        lt = T("color: tipo de medio", 19, MUTED).next_to(ley, UP, buff=0.12, aligned_edge=LEFT)
        self.play(FadeIn(ley), FadeIn(lt), run_time=0.4)
        self.hasta(self.e["dur"] - 0.45)
        self.play(*[FadeOut(m) for m in [dots, cab, tt, b1, b2, t1, t2, n1, n2, ley, lt]], run_time=0.4)


# ====================================================================== 10 lo que sigue
class E10Sigue(Escena):
    clave = "e10"

    def construir(self):
        def cen(s, px, color):
            return VGroup(*[T(l, px, color) for l in s.split("\n")]).arrange(DOWN, buff=0.1)

        def tarjeta(x, icono, titulo, cuerpo, dato=None, pie=None):
            caja = RoundedRectangle(width=4.15, height=4.85, corner_radius=0.16, stroke_color=LINE, stroke_width=1.5).set_fill(SURF, 1)
            caja.move_to([x, 0.05, 0])
            icono.move_to([x, 1.75, 0])
            ti = N(titulo, 46, INK).move_to([x, 0.92, 0])
            cu = cen(cuerpo, 24, INK2).next_to(ti, DOWN, buff=0.26)
            g = VGroup(caja, icono, ti, cu)
            if dato:
                dato.next_to(cu, DOWN, buff=0.32); g.add(dato)
            if pie:
                p = cen(pie, 19, MUTED).move_to([x, -1.85, 0]); g.add(p)
            return g
        # iconos dibujados aquí
        ic1 = VGroup(*[Dot([0.22 * np.cos(a), 0.22 * np.sin(a), 0], radius=0.09, color=AMBER) for a in np.linspace(0, TAU, 6)[:-1]], Dot(radius=0.09, color=AMBER))
        ic2 = VGroup(Square(0.26, color=TEAL, stroke_width=3), Circle(radius=0.13, color=INK2, stroke_width=3).shift(RIGHT * 0.7),
                     Triangle(color=ORANGE, stroke_width=3).scale(0.17).shift(RIGHT * 1.4))
        ic2.add(Line(ic2[0].get_right(), ic2[1].get_left(), color=MUTED, stroke_width=2), Line(ic2[1].get_right(), ic2[2].get_left() + RIGHT * 0.03, color=MUTED, stroke_width=2))
        ic3 = VGroup(RoundedRectangle(width=0.5, height=0.66, corner_radius=0.05, color=INK2, stroke_width=3),
                     *[Line([-0.14, 0.14 - 0.13 * k, 0], [0.14, 0.14 - 0.13 * k, 0], color=INK2, stroke_width=2) for k in range(3)])
        d1 = VGroup(N("4,8  frente a  2,5", 44, AMBER), T("medios por víctima", 21, MUTED)).arrange(DOWN, buff=0.08)
        t1 = tarjeta(-4.45, ic1, "Masacres", "22 de las 418 víctimas\nmurieron en una masacre", d1, "cruce por municipio y fecha;\ndescriptivo")
        t2 = tarjeta(0, ic2, "Grupos armados", "tercer modo de la red:\nmedios, víctimas y grupos", cen("¿se cubre menos donde\nhay más control armado?", 24, TEAL),
                     "presencia en el municipio\nno es autoría")
        t3 = tarjeta(4.45, ic3, "Registro oficial", "una lista que nace del\ncertificado de defunción,\nno de una noticia", None, "contraste para la dependencia\nentre prensa y lista")
        cab = T("Lo que sigue: la misma red con otras listas", 28, INK).move_to([0, 2.95, 0])
        self.play(FadeIn(cab), FadeIn(t1, shift=UP * 0.15), run_time=0.8)
        self.hasta(self.f(1))
        self.play(FadeIn(t2, shift=UP * 0.15), run_time=0.7)
        self.hasta(self.f(2))
        self.play(FadeIn(t3, shift=UP * 0.15), run_time=0.7)
        self.hasta(self.e["dur"] - 0.45)
        self.play(FadeOut(VGroup(cab, t1, t2, t3)), run_time=0.4)


# ====================================================================== 11 cierre
class E11Cierre(Escena):
    clave = "e11"

    def construir(self):
        tit = N("Tres cosas se sostienen", 66, INK).move_to([0, 2.65, 0])
        filas = [("1", "Selección", "Entre 6,7 % y 15,3 % de las víctimas no tiene nota localizada en once medios.\nCon marcos de medios más amplios baja a 38 (9,1 %)."),
                 ("2", "Red", "Los grados explican el anidamiento y la asortatividad. Por encima, dos dependencias firmes:\nel mismo hecho se cubre junto y los regionales cubren su región (28,2 % frente a 13,4 %)."),
                 ("3", "Texto", "La prensa repite a Indepaz y comparte poco texto.\nLo que más acerca a dos notas es el hecho que cuentan, no el medio.")]
        gs = []
        for k, (n, cab, txt) in enumerate(filas):
            y = 1.25 - k * 1.45
            caja = RoundedRectangle(width=12.6, height=1.22, corner_radius=0.12, stroke_width=0).set_fill(SURF, 1).move_to([0, y, 0])
            barra = Rectangle(width=0.07, height=1.22, stroke_width=0).set_fill(TEAL, 1).move_to([-6.27, y, 0])
            num = N(n, 60, TEAL).move_to([-5.7, y, 0])
            et = T(cab, 29, INK, weight=BOLD).move_to([-4.3, y, 0])
            cu = T(txt, 26, INK2, line_spacing=0.9).move_to([1.25, y, 0])
            if cu.width > 9.2:
                cu.scale_to_fit_width(9.2)
            cu.move_to([-3.15 + cu.width / 2, y, 0])
            gs.append(VGroup(caja, barra, num, et, cu))
        pie = T("Las cotas cubren lo que no se pudo observar; no corrigen las notas que el instrumento no halla.", 22, MUTED).move_to([0, -2.52, 0])
        self.play(FadeIn(tit, shift=DOWN * 0.1), run_time=0.8)
        self.hasta(1.0)
        self.play(FadeIn(gs[0], shift=RIGHT * 0.2), run_time=0.7)
        self.hasta(4.2)
        self.play(FadeIn(gs[1], shift=RIGHT * 0.2), run_time=0.7)
        self.hasta(7.8)
        self.play(FadeIn(gs[2], shift=RIGHT * 0.2), run_time=0.7)
        self.hasta(10.2)
        self.play(FadeIn(pie), run_time=0.6)
        self.hasta(self.e["dur"] - 0.5)
        self.play(FadeOut(VGroup(tit, *gs, pie)), run_time=0.45)


# ====================================================================== 12 tarjeta final
class E12Final(Escena):
    clave = "e12"

    def construir(self):
        tit = N("¿Qué muertes son noticia?", 84, INK)
        au = T("Joan Gabriel Bofill Barrera, MSc", 30, AMBER)
        inst = T("Maestría en Ciencias - Estadística  ·  Universidad Nacional de Colombia", 23, INK2)
        fe = T("Diciembre de 2026", 21, MUTED)
        g = VGroup(tit, au, inst, fe).arrange(DOWN, buff=0.28).move_to([0, 0.35, 0])
        ln = Line([-1.2, 0, 0], [1.2, 0, 0], color=TEAL, stroke_width=2.5).next_to(tit, DOWN, buff=0.2)
        tit.set_x(0); ln.set_x(0)
        au.shift(DOWN * 0.12); inst.shift(DOWN * 0.12); fe.shift(DOWN * 0.12)
        datos = T("Datos: lista pública de Indepaz y once medios digitales, 2024 y 2025. Solo agregados; ninguna víctima identificable.", 20, MUTED).move_to([0, -2.55, 0])
        self.play(FadeIn(tit, shift=UP * 0.1), Create(ln), run_time=0.9)
        self.play(FadeIn(VGroup(au, inst, fe), shift=UP * 0.08), FadeIn(datos), run_time=0.8)
        self.hasta(self.e["dur"] - 0.9)
        self.play(FadeOut(VGroup(tit, ln, au, inst, fe, datos)), run_time=0.8)
