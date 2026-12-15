"""Estilo común de las figuras: paleta, tipografía, tamaños, coma decimal y los siete glifos de la gramática.

Gramática (la misma de la Tabla 1 del documento):
  punto lleno ............ conteo u observado
  barra ancha clara ...... intervalo de identificación
  barra hueca rayada ..... escenario de medición
  línea fina con remates . remuestreo del proceso (95 %)
  bigote corto ........... error de Monte Carlo
  banda gris ............. 95 % central del nulo (no es un intervalo de confianza)
  rombo .................. otro estimando

Tamaño de impresión: ancho de texto A4 con márgenes de 2,5 cm = 16 cm. Ningún texto menor de 8 pt a ese tamaño.
"""
import csv
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

CM = 1 / 2.54
ANCHO = 16 * CM          # ancho de texto en pulgadas
ANCHO_MEDIO = 7.8 * CM   # media columna

# Paleta (la de la exposición). Todas se distinguen en gris por luminosidad.
VERDE = "#0c7466"        # nota / observado / la cifra
GRIS_CERO = "#e9ecee"    # cero
BORDE_CERO = "#b9bec2"
AMBAR = "#e0a63a"        # sin observar
AZUL = "#2a6fc0"         # contraste 1
NARANJA = "#c8741a"      # contraste 2
GRIS_NULO = "#cfd3d6"    # banda del nulo
GRIS_MEDIO = "#8d959b"   # elementos nulos o secundarios
TINTA = "#1d2327"
TINTA_SUAVE = "#545c62"
VERDE_CLARO = "#a9d3cb"  # barra de identificación (verde aclarado)
AZUL_CLARO = "#b4cdea"

T_BASE = 8.5   # pt
T_CHICO = 8.0  # pt, mínimo absoluto
T_TITULO = 9.0

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Segoe UI", "DejaVu Sans"],
    "font.size": T_BASE,
    "axes.titlesize": T_TITULO,
    "axes.labelsize": T_BASE,
    "xtick.labelsize": T_CHICO,
    "ytick.labelsize": T_BASE,
    "legend.fontsize": T_CHICO,
    "axes.edgecolor": "#9aa1a6",
    "axes.labelcolor": TINTA,
    "xtick.color": TINTA_SUAVE,
    "ytick.color": TINTA,
    "text.color": TINTA,
    "axes.linewidth": 0.6,
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "xtick.major.size": 2.5,
    "ytick.major.size": 2.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titlelocation": "left",
    "axes.titleweight": "bold",
    "axes.titlepad": 4,
    "pdf.fonttype": 42,   # fuentes TrueType incrustadas
    "ps.fonttype": 42,
    "figure.facecolor": "white",
    "savefig.facecolor": "white",
    "axes.formatter.use_mathtext": False,
    "mathtext.fontset": "custom",
    "mathtext.rm": "Segoe UI",
    "mathtext.it": "Segoe UI:italic",
    "mathtext.bf": "Segoe UI:bold",
    "mathtext.sf": "Segoe UI",
    "axes.unicode_minus": True,
})


# ---------------------------------------------------------------- números
def num(x, d=0):
    """Número con coma decimal y espacio de miles (21 477; 56,21)."""
    s = f"{x:,.{d}f}".replace(",", "\u00a0").replace(".", ",")
    return "\u2212" + s[1:] if s.startswith("-") else s


def casilla(n):
    """Regla de privacidad: los conteos de víctimas de 1 a 4 se escriben «<5»."""
    return "<5" if 1 <= int(n) <= 4 else num(n)


def pct(x, d=1):
    return num(x, d) + " %"


def formato_coma(d=None):
    """Formateador de ejes con coma decimal."""
    def f(v, _pos):
        if d is None:
            s = f"{v:g}"
            if "e" in s:
                s = f"{v:.4f}".rstrip("0").rstrip(".")
        else:
            s = f"{v:.{d}f}"
        if s.startswith("-"):
            s = "−" + s[1:]
        return s.replace(".", ",")
    return FuncFormatter(f)


def formato_miles():
    """Formateador de ejes para conteos: 1 250, 20 000."""
    return FuncFormatter(lambda v, _pos: num(v, 0))


# ---------------------------------------------------------------- los siete glifos
def conteo(ax, x, y, color=VERDE, s=26, z=5, **kw):
    """Punto lleno: conteo u observado."""
    return ax.scatter([x], [y], s=s, color=color, edgecolor="white", linewidth=0.6, zorder=z, **kw)


def identificacion(ax, y, lo, hi, color=VERDE_CLARO, alto=0.34, z=2):
    """Barra ancha clara: intervalo de identificación."""
    return ax.add_patch(Rectangle((lo, y - alto / 2), hi - lo, alto, facecolor=color, edgecolor="none", zorder=z))


def escenario(ax, y, lo, hi, color=TINTA_SUAVE, alto=0.30, z=3):
    """Barra hueca rayada: escenario de medición."""
    return ax.add_patch(Rectangle((lo, y - alto / 2), hi - lo, alto, facecolor="white", edgecolor=color,
                                  hatch="//////", linewidth=0.7, zorder=z))


def remuestreo(ax, y, lo, hi, color=TINTA, remate=0.12, lw=1.0, z=4, vertical=False):
    """Línea fina con remates: intervalo de remuestreo del proceso (95 %)."""
    if vertical:
        ax.plot([y, y], [lo, hi], color=color, lw=lw, zorder=z, solid_capstyle="butt")
        for v in (lo, hi):
            ax.plot([y - remate, y + remate], [v, v], color=color, lw=lw, zorder=z)
    else:
        ax.plot([lo, hi], [y, y], color=color, lw=lw, zorder=z, solid_capstyle="butt")
        for v in (lo, hi):
            ax.plot([v, v], [y - remate, y + remate], color=color, lw=lw, zorder=z)


def bigote_mc(ax, x, lo, hi, color=TINTA, remate=0.18, lw=0.8, z=4, vertical=True):
    """Bigote corto: error de Monte Carlo (sin remates largos: dos topes pequeños)."""
    if vertical:
        ax.plot([x, x], [lo, hi], color=color, lw=lw, zorder=z)
        for v in (lo, hi):
            ax.plot([x - remate, x + remate], [v, v], color=color, lw=lw, zorder=z)
    else:
        ax.plot([lo, hi], [x, x], color=color, lw=lw, zorder=z)
        for v in (lo, hi):
            ax.plot([v, v], [x - remate, x + remate], color=color, lw=lw, zorder=z)


def banda_nulo(ax, y, lo, hi, alto=0.5, color=GRIS_NULO, z=1):
    """Banda gris: 95 % central del nulo (no es un intervalo de confianza)."""
    return ax.add_patch(Rectangle((lo, y - alto / 2), hi - lo, alto, facecolor=color, edgecolor="none", zorder=z))


def otro_estimando(ax, x, y, color=AZUL, s=30, z=5):
    """Rombo: otro estimando (otra lista de medios u otra búsqueda)."""
    return ax.scatter([x], [y], s=s, marker="D", color=color, edgecolor="white", linewidth=0.6, zorder=z)


# ---------------------------------------------------------------- salida
def salida_dir():
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "salida")
    os.makedirs(d, exist_ok=True)
    return d


def guardar(fig, nombre, filas=None, filas_por_archivo=None):
    """Escribe nombre.pdf (vectorial, fuentes incrustadas), nombre.png (300 ppp) y nombre_datos.csv."""
    d = salida_dir()
    # tamaño exacto (sin recorte automático): el ancho del PDF es el de impresión, así 8 pt siguen siendo 8 pt
    fig.savefig(os.path.join(d, nombre + ".pdf"))
    fig.savefig(os.path.join(d, nombre + ".png"), dpi=300)
    plt.close(fig)
    try:
        import pymupdf
        with pymupdf.open(os.path.join(d, nombre + ".pdf")) as doc:
            ancho_cm = doc[0].rect.width / 72 * 2.54
        if ancho_cm > 16.05:
            print(f"AVISO {nombre}: el PDF mide {ancho_cm:.2f} cm de ancho (más de 16 cm)")
    except ImportError:
        pass
    lotes = dict(filas_por_archivo or {})
    if filas is not None:
        lotes[nombre] = filas
    for nom, fl in lotes.items():
        with open(os.path.join(d, nom + "_datos.csv"), "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["clave", "valor_dibujado", "nota"])
            for r in fl:
                w.writerow(r)


def limpiar_ejes(ax, izquierda=True, abajo=True):
    ax.spines["left"].set_visible(izquierda)
    ax.spines["bottom"].set_visible(abajo)
