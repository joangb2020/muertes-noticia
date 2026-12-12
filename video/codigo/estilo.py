"""Estilo común de las escenas del video v4 («¿Qué muertes son noticia?»).

Paleta y tipografías de la exposición oscura: fondo #0f1216, superficie #191d24, tinta #edf0f1, gris #848d93,
verde azulado #3cb5a3, ámbar #d99a2b; Cambria para cifras y títulos, Segoe UI para texto.

Composición (1920 x 1080; marco Manim de 14,22 x 8 unidades, 1 unidad = 135 px):
- franja de subtítulos: y < -2.80 (abajo); nada de la gráfica entra ahí;
- rótulo de capítulo arriba a la izquierda; barra de avance de todo el video en el borde inferior;
- márgenes laterales de 0,45 unidades.
Cada escena dura exactamente lo que dice guion.json; self.hasta(t) espera al segundo t de la escena y self.f(i)
es el inicio de la frase i. Los subtítulos los dibuja la propia escena con un actualizador (entran y salen con fundido).
Render: python -m manim render -qh --media_dir <MN_VIDEO_TMP>/media escenas.py <Clase>
"""
from manim import *
import json, os
import numpy as np

if os.environ.get("MN_PREVIA"):              # previa rápida: misma composición, menos píxeles y cuadros
    config.pixel_width, config.pixel_height, config.frame_rate = 960, 540, 15
else:
    config.pixel_width, config.pixel_height, config.frame_rate = 1920, 1080, 30
BG = "#0f1216"
config.background_color = BG

AQUI = os.path.dirname(os.path.abspath(__file__))
DATOS = os.path.join(AQUI, "..", "datos")
TMP = __import__("os").environ.get("MN_VIDEO_TMP", __import__("os").path.join(__import__("tempfile").gettempdir(), "muertes_noticia_video")).replace(chr(92), "/")
G = json.load(open(os.path.join(AQUI, "guion.json"), encoding="utf-8"))
ESC = {e["clave"]: e for e in G["escenas"]}
TOTAL = sum(e["dur"] for e in G["escenas"])
INICIO = {}
_t = 0.0
for _e in G["escenas"]:
    INICIO[_e["clave"]] = _t
    _t += _e["dur"]

SURF, SURF2, INK, INK2, MUTED, LINE = "#191d24", "#222833", "#edf0f1", "#c3c9ce", "#848d93", "#2a3038"
TEAL, AMBER, TEAL_D, AMBER_D = "#3cb5a3", "#d99a2b", "#1d5f56", "#7a5719"
BLUE, ORANGE = "#3987e5", "#d95926"
SANS, SERIF = "Segoe UI", "Cambria"
K = 0.535                                   # tamaño en px de 1080p -> font_size de Manim (calibrado: font_size 100 = 131 px de mayúscula)
SUB_Y = -2.80                               # techo de la franja de subtítulos
XL, XR = -7.11 + 0.45, 7.11 - 0.45


def T(s, px=30, color=INK, font=SANS, weight=NORMAL, **kw):
    return Text(s, font=font, font_size=px * K, color=color, weight=weight, **kw)


def N(s, px=60, color=INK, weight=NORMAL, **kw):
    """cifra o título en Cambria"""
    return Text(s, font=SERIF, font_size=px * K, color=color, weight=weight, **kw)


def MK(markup, px=30, color=INK, font=SANS, **kw):
    return MarkupText(markup, font=font, font_size=px * K, color=color, **kw)


def fondo():
    """degradado radial suave (más claro arriba al centro, viñeta en los bordes y abajo), como imagen de fondo"""
    p = os.path.join(TMP, "fondo_v4.png")
    if not os.path.exists(p):
        from PIL import Image
        os.makedirs(TMP, exist_ok=True)
        h, w = 1080, 1920
        y, x = np.mgrid[0:h, 0:w]
        r = np.sqrt(((x - w * 0.5) / (w * 0.62)) ** 2 + ((y - h * 0.40) / (h * 0.70)) ** 2)
        base = np.array([15, 18, 22], float)
        luz = np.array([27, 33, 40], float)
        k = np.clip(1 - r, 0, 1) ** 1.6
        img = base[None, None, :] * (1 - k[..., None]) + luz[None, None, :] * k[..., None]
        img *= (1 - 0.30 * np.clip((y - h * 0.80) / (h * 0.20), 0, 1))[..., None]   # franja de subtítulos algo más oscura
        rng = np.random.default_rng(3)
        img += rng.normal(0, 0.6, img.shape)                                          # grano muy leve contra el bandeado
        Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(p)
    im = ImageMobject(p)
    im.height = config.frame_height
    im.set_z_index(-100)
    return im


def bloques(txt, ancho=62):
    """parte un subtítulo en dos renglones equilibrados si pasa de 'ancho' caracteres"""
    if len(txt) <= ancho:
        return [txt]
    import re as _re
    txt = _re.sub(r"(\d) (%|\d{3}\b)", "\\1\u00a0\\2", txt)      # «10,0 %» y «4 598» no se parten entre renglones
    pal = txt.split(" ")
    mejor, dif = None, 10 ** 9
    for i in range(1, len(pal)):
        a, b = " ".join(pal[:i]), " ".join(pal[i:])
        d = abs(len(a) - len(b))
        if max(len(a), len(b)) <= ancho + 12 and d < dif:
            mejor, dif = [a, b], d
    return mejor or [txt]


class Escena(Scene):
    clave = None

    @property
    def e(self):
        return ESC[self.clave]

    def f(self, i):
        return self.e["frases"][i]["t"]

    @property
    def reloj(self):
        """tiempo de la escena = cuadros ya escritos / cuadros por segundo"""
        return self.renderer.time

    def ahora(self):
        return self.reloj

    def hasta(self, t):
        dt = t - self.reloj
        if dt > 0.5 / config.frame_rate:
            self.wait(dt)

    def setup(self):
        self.add(fondo())
        # un mobject invisible con actualizador dependiente del tiempo: obliga a dibujar cada cuadro también en wait()
        self._marca = Dot(radius=0.001, fill_opacity=0).move_to([0, 10, 0])

        def tic(m, dt):
            pass
        self._marca.add_updater(tic)
        self.add(self._marca)
        # subtítulos
        self._subs = []
        for fr in self.e.get("frases", []):
            ren = bloques(fr["texto"])
            g = VGroup(*[T(r, 40, INK) for r in ren]).arrange(DOWN, buff=0.16)
            g.move_to([0, -3.36 if len(ren) == 2 else -3.42, 0])
            g.set_opacity(0)
            g.set_z_index(50)
            self._subs.append((fr["t"], fr["fin"], g))
            self.add(g)

        def subs(m, dt):
            t = self.reloj
            for a, b, g in self._subs:
                op = min(1.0, max(0.0, (t - a) / 0.25), max(0.0, (b - t) / 0.25))
                op = max(0.0, op) if a <= t <= b else 0.0
                g.set_opacity(op)
        self._subs_upd = VGroup()
        self._subs_upd.add_updater(subs)
        self.add(self._subs_upd)
        # rótulo del capítulo
        if self.e.get("rotulo"):
            num = T(self.e.get("num", ""), 20, TEAL, weight=BOLD)
            rot = T(self.e["rotulo"].upper(), 20, INK2, weight=BOLD)
            cab = VGroup(num, rot).arrange(RIGHT, buff=0.22)
            cab.to_corner(UL, buff=0.5)
            ln = Line(cab.get_corner(DL) + DOWN * 0.14, cab.get_corner(DL) + DOWN * 0.14 + RIGHT * 0.9, color=TEAL, stroke_width=2.5)
            self.cabecera = VGroup(cab, ln).set_z_index(40)
            self.add(self.cabecera)
        # barra de avance de todo el video
        t0 = INICIO[self.clave]
        x0 = -config.frame_width / 2
        base = Line([x0, -3.985, 0], [-x0, -3.985, 0], color=LINE, stroke_width=3)
        barra = Line([x0, -3.985, 0], [x0 + 0.001, -3.985, 0], color=TEAL, stroke_width=3)

        def avance(m, dt):
            fr = (t0 + self.reloj) / TOTAL
            m.put_start_and_end_on([x0, -3.985, 0], [x0 + max(0.002, fr * config.frame_width), -3.985, 0])
        barra.add_updater(avance)
        self.add(base, barra.set_z_index(45))

    def construct(self):
        self.construir()
        self.hasta(self.e["dur"])
        # si las animaciones no caben en la ventana de la voz, la escena dura lo que piden las animaciones:
        # se anota la duración real y ajusta_duraciones.py alarga la escena en el guion (y corre la voz siguiente)
        p = os.path.join(TMP, "duraciones_reales.json")
        d = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
        d[self.clave] = round(self.reloj, 3)
        json.dump(d, open(p, "w", encoding="utf-8"))
        assert self.reloj >= self.e["dur"] - 0.06, f"{self.clave}: dura {self.reloj:.2f} s y debía durar {self.e['dur']} s"

    def construir(self):
        raise NotImplementedError


def contador(valor_fin, px=120, color=INK, fmt=None):
    """número que cuenta con un ValueTracker; devuelve (tracker, mobject)"""
    fmt = fmt or (lambda v: f"{int(round(v)):,}".replace(",", " "))
    vt = ValueTracker(0)
    m = always_redraw(lambda: N(fmt(vt.get_value()), px, color))
    return vt, m


def miles(n):
    return f"{n:,}".replace(",", " ")
