#!/usr/bin/env python3
"""Genera los diagramas didácticos del taller en img/.

Dependencia de desarrollo (no está en requirements.txt): matplotlib.
Este script no forma parte de la ejecución del taller ni del flujo de CI;
solo se usa al regenerar las figuras.

Instalación: pip install matplotlib

Uso (desde la raíz del repositorio):

    python scripts/generar_diagramas.py

Los PNG y SVG se escriben en img/. El script es determinista: misma entrada,
mismos archivos. Si están instaladas las fuentes Source Sans Pro, se usan;
si no, se recurre a DejaVu Sans (incluida con matplotlib).
Las consultas se dibujan en DejaVu Sans Mono.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
matplotlib.rcParams["svg.hashsalt"] = "sql101-diagramas"

import matplotlib.font_manager as font_manager
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, FancyArrowPatch, PathPatch
from matplotlib.path import Path as MplPath


# ---------------------------------------------------------------------------
# Estilo (colores tomados de la figura de referencia de cláusulas)
# ---------------------------------------------------------------------------

NAVY = "#3465A4"
NAVY_DARK = "#2A6099"
CRIMSON = "#BF0041"
GREEN = "#AFD095"
BLUE = "#B4C7DC"
YELLOW = "#E8F2A1"
WHITE = "#FFFFFF"
TEXT = "#1A1A1A"
LIGHT_GREY = "#F7F8FA"
SOURCE_FILL = "#EEF1F4"  # encabezado de tablas de origen (entradas)
SOURCE_EDGE = "#8C98A6"  # borde neutro de tablas de origen
DIM_MIX = 0.55  # proporción de blanco al atenuar filas descartadas
PALE_RED = "#F8D7DA"  # resultado inflado
NOTE_GREY = "#6B7280"
FAINT = "#B8C0C9"
PROD_HDR_W = 0.72  # encabezado «productos», más ancho que la celda de datos

FONT_CANDIDATES = [
    Path("/usr/share/fonts/truetype/sand-box/custom/Source Sans Pro"),
    Path("/usr/share/fonts/truetype/source-sans-pro"),
    Path("/usr/share/fonts/opentype/source-sans-pro"),
]

FAMILY = "DejaVu Sans"
FONT_REGULAR = font_manager.FontProperties(family="DejaVu Sans")
FONT_BOLD = font_manager.FontProperties(family="DejaVu Sans", weight="bold")
FONT_MONO = font_manager.FontProperties(family="DejaVu Sans Mono")
FONT_MONO_BOLD = font_manager.FontProperties(family="DejaVu Sans Mono", weight="bold")
MONO_PATH = Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf")
MONO_BOLD_PATH = Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf")
if MONO_PATH.is_file():
    font_manager.fontManager.addfont(str(MONO_PATH))
    FONT_MONO = font_manager.FontProperties(fname=str(MONO_PATH))
if MONO_BOLD_PATH.is_file():
    font_manager.fontManager.addfont(str(MONO_BOLD_PATH))
    FONT_MONO_BOLD = font_manager.FontProperties(fname=str(MONO_BOLD_PATH))


def _register_fonts() -> None:
    global FAMILY, FONT_REGULAR, FONT_BOLD
    for folder in FONT_CANDIDATES:
        regular = folder / "SourceSansPro-Regular.ttf"
        bold = folder / "SourceSansPro-Bold.ttf"
        if regular.is_file() and bold.is_file():
            font_manager.fontManager.addfont(str(regular))
            font_manager.fontManager.addfont(str(bold))
            FAMILY = font_manager.FontProperties(fname=str(regular)).get_name()
            FONT_REGULAR = font_manager.FontProperties(fname=str(regular))
            FONT_BOLD = font_manager.FontProperties(fname=str(bold))
            return


_register_fonts()

plt.rcParams.update(
    {
        "font.family": FAMILY,
        "text.color": TEXT,
        "svg.fonttype": "path",
        "axes.linewidth": 0,
        "figure.facecolor": WHITE,
        "savefig.facecolor": WHITE,
        "savefig.edgecolor": "none",
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.18,
        "savefig.dpi": 200,
    }
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "img"

# Tamaños en pulgadas del sistema de coordenadas (1 unidad = 1 pulgada).
CELL = 0.42
GAP = 0.09
HEAD_H = 0.78
RADIUS = 0.11
LW = 1.45
LW_HEAD = 1.55


# ---------------------------------------------------------------------------
# Primitivas de dibujo
# ---------------------------------------------------------------------------

def new_canvas(width: float, height: float):
    fig, ax = plt.subplots(figsize=(width, height), dpi=200)
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor(WHITE)
    ax.set_facecolor(WHITE)
    return fig, ax


def rounded(ax, x, y, w, h, facecolor, edgecolor=NAVY, lw=LW, ls="-", zorder=2, radius=None):
    """Rectángulo redondeado; (x, y) es la esquina inferior izquierda."""
    r = RADIUS if radius is None else radius
    # rounding_size is in data coords; pad=0 so (x,y,w,h) is the outer box.
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        facecolor=facecolor,
        edgecolor=edgecolor,
        linewidth=lw,
        linestyle=ls,
        mutation_aspect=1,
        zorder=zorder,
        joinstyle="round",
        capstyle="round",
    )
    ax.add_patch(patch)
    return patch


def cell(ax, cx, cy, text, fill=WHITE, edge=NAVY, lw=LW, size=None, fontsize=11, font=None, zorder=3):
    """Celda cuadrada centrada en (cx, cy) (centro)."""
    s = CELL if size is None else size
    rounded(ax, cx - s / 2, cy - s / 2, s, s, fill, edge, lw=lw, zorder=zorder)
    if text is not None and text != "":
        ax.text(
            cx,
            cy,
            str(text),
            ha="center",
            va="center",
            fontsize=fontsize,
            fontproperties=font or FONT_BOLD,
            color=TEXT,
            zorder=zorder + 1,
            clip_on=False,
        )


def header_box(ax, x, y, w, h, title, icons=None, fontsize=10.5):
    """Caja de cláusula. icons: lista de dicts {text, fill, edge} dibujados a la derecha, dentro de la caja."""
    rounded(ax, x, y, w, h, WHITE, NAVY, lw=LW_HEAD, radius=0.14, zorder=2)
    icons = icons or []
    icon_s = 0.20
    icon_gap = 0.045
    pad = 0.12
    stack = bool(icons) and (len(icons) >= 3 or any(ic.get("stack") for ic in icons))
    if stack:
        icons_w = icon_s
    elif icons:
        icons_w = len(icons) * icon_s + max(0, len(icons) - 1) * icon_gap
    else:
        icons_w = 0
    if icons:
        title_left = x + pad
        title_right = x + w - pad - icons_w - 0.08
        ax.text(
            (title_left + title_right) / 2,
            y + h / 2,
            title,
            ha="center",
            va="center",
            fontsize=fontsize,
            fontproperties=FONT_BOLD,
            color=TEXT,
            zorder=4,
            linespacing=1.05,
        )
        ix_right = x + w - pad - icon_s / 2
        if stack:
            total_h = len(icons) * icon_s + (len(icons) - 1) * 0.04
            iy = y + h / 2 + total_h / 2 - icon_s / 2
            for ic in icons:
                cell(
                    ax,
                    ix_right,
                    iy,
                    ic.get("text"),
                    fill=ic.get("fill", WHITE),
                    edge=ic.get("edge", NAVY),
                    lw=1.05,
                    size=icon_s,
                    fontsize=6.8,
                    zorder=4,
                )
                iy -= icon_s + 0.04
        else:
            ix = x + w - pad - icons_w + icon_s / 2
            for ic in icons:
                cell(
                    ax,
                    ix,
                    y + h / 2,
                    ic.get("text"),
                    fill=ic.get("fill", WHITE),
                    edge=ic.get("edge", NAVY),
                    lw=1.05,
                    size=icon_s,
                    fontsize=6.8,
                    zorder=4,
                )
                ix += icon_s + icon_gap
    else:
        ax.text(
            x + w / 2,
            y + h / 2,
            title,
            ha="center",
            va="center",
            fontsize=fontsize,
            fontproperties=FONT_BOLD,
            color=TEXT,
            zorder=4,
            linespacing=1.05,
        )


def dashed_box(ax, x, y, w, h, radius=0.14):
    rounded(ax, x, y, w, h, "none", NAVY, lw=1.35, ls=(0, (3.2, 2.2)), radius=radius, zorder=1.5)


def curly_brace(ax, x, y0, y1, depth=0.16, color=NAVY, lw=1.7, zorder=4):
    """Llave vertical que apunta a la derecha; el lomo está en x, la punta en x+depth."""
    if y1 < y0:
        y0, y1 = y1, y0
    ym = (y0 + y1) / 2
    d = depth
    # Cuatro cúbicas: gancho superior, curva hacia la punta, curva de salida, gancho inferior.
    tip_gap = min(0.08, (y1 - y0) / 6)
    verts = [
        (x, y1),
        (x + d * 0.15, y1),
        (x + d * 0.55, y1),
        (x + d * 0.55, y1 - tip_gap),
        (x + d * 0.55, ym + tip_gap * 0.7),
        (x + d * 0.55, ym),
        (x + d, ym),
        (x + d * 0.55, ym),
        (x + d * 0.55, ym - tip_gap * 0.7),
        (x + d * 0.55, y0 + tip_gap),
        (x + d * 0.55, y0),
        (x + d * 0.15, y0),
        (x, y0),
    ]
    codes = [
        MplPath.MOVETO,
        MplPath.CURVE4,
        MplPath.CURVE4,
        MplPath.CURVE4,
        MplPath.CURVE4,
        MplPath.CURVE4,
        MplPath.CURVE4,
        MplPath.CURVE4,
        MplPath.CURVE4,
        MplPath.CURVE4,
        MplPath.CURVE4,
        MplPath.CURVE4,
        MplPath.CURVE4,
    ]
    ax.add_patch(
        PathPatch(
            MplPath(verts, codes),
            facecolor="none",
            edgecolor=color,
            lw=lw,
            capstyle="round",
            joinstyle="round",
            zorder=zorder,
            clip_on=False,
        )
    )
    return x + d, ym


def caption(ax, x, y, text, fontsize=8.5, ha="center", style="normal", color=TEXT):
    ax.text(
        x,
        y,
        text,
        ha=ha,
        va="top",
        fontsize=fontsize,
        fontproperties=FONT_REGULAR if style == "normal" else FONT_BOLD,
        color=color,
        zorder=5,
        clip_on=False,
        linespacing=1.15,
    )


def sql_banner(ax, x, y, text, fontsize=8.2, ha="left"):
    ax.text(
        x,
        y,
        text,
        ha=ha,
        va="top",
        fontsize=fontsize,
        fontproperties=FONT_REGULAR,
        color=NAVY_DARK,
        zorder=5,
        clip_on=False,
        linespacing=1.35,
    )


def save(fig, stem: str, pad: float = 0.18) -> list[Path]:
    OUT.mkdir(parents=True, exist_ok=True)
    paths = []
    for ext in ("png", "svg"):
        path = OUT / f"{stem}.{ext}"
        fig.savefig(path, dpi=200, facecolor=WHITE, edgecolor="none", bbox_inches="tight", pad_inches=pad)
        paths.append(path)
    plt.close(fig)
    return paths


GREY_BOX = "#EEF1F4"
GREY_EDGE = "#C5CDD6"
PILL_H = 0.36
PILL_GAP = 0.075


def pill(ax, cx, cy, text, fill=WHITE, edge=NAVY, w=None, h=None, fontsize=8.5, lw=LW, zorder=3):
    """Célula redondeada de ancho variable, centrada en (cx, cy)."""
    h = PILL_H if h is None else h
    if w is None:
        w = max(CELL, 0.62 * (fontsize / 72) * max(1, len(str(text))) + 0.22)
    rounded(ax, cx - w / 2, cy - h / 2, w, h, fill, edge, lw=lw, zorder=zorder, radius=min(RADIUS, h * 0.30))
    if text is not None and text != "":
        ax.text(
            cx,
            cy,
            str(text),
            ha="center",
            va="center",
            fontsize=fontsize,
            fontproperties=FONT_BOLD,
            color=TEXT,
            zorder=zorder + 1,
            clip_on=False,
        )
    return w


def stack_y(top, n, size=PILL_H, gap=PILL_GAP):
    """Centros y (de arriba hacia abajo) de n pastillas."""
    ys = []
    y = top - size / 2
    for _ in range(n):
        ys.append(y)
        y -= size + gap
    return ys


def code_block(ax, x, y_top, lines, fontsize=8.6, pad_x=0.16, pad_y=0.12, line_h=0.205):
    """Caja gris redondeada con la consulta en monoespaciado. Devuelve (ancho, alto, y_inferior)."""
    char_w = 0.0122 * fontsize  # DejaVu Sans Mono (holgado, para que no se recorte)
    max_chars = max(len(line) for line in lines)
    w = pad_x * 2 + max_chars * char_w + 0.06
    h = pad_y * 2 + len(lines) * line_h
    y = y_top - h
    rounded(ax, x, y, w, h, GREY_BOX, GREY_EDGE, lw=1.0, radius=0.10, zorder=2)
    ty = y_top - pad_y - line_h * 0.55
    for line in lines:
        ax.text(
            x + pad_x,
            ty,
            line,
            ha="left",
            va="center",
            fontsize=fontsize,
            fontproperties=FONT_MONO,
            color=TEXT,
            zorder=5,
            clip_on=False,
        )
        ty -= line_h
    return w, h, y


def orden_evaluacion(ax, x0, x1, y, with_arrow=True):
    """Etiqueta «Orden de evaluación» y, opcionalmente, una flecha delgada de x0 a x1."""
    ax.text(
        (x0 + x1) / 2,
        y,
        "Orden de evaluación",
        ha="center",
        va="bottom",
        fontsize=11,
        fontproperties=FONT_BOLD,
        color=NAVY_DARK,
        zorder=5,
        clip_on=False,
    )
    if with_arrow and x1 - x0 > 0.8:
        ax.annotate(
            "",
            xy=(x1, y - 0.11),
            xytext=(x0, y - 0.11),
            arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.15, mutation_scale=10),
            zorder=4,
            clip_on=False,
        )


def tint(hex_color: str, amount: float = DIM_MIX) -> str:
    """Mezcla un color con blanco (amount = proporción de blanco)."""
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    mix = lambda c: round(c + (255 - c) * amount)
    return f"#{mix(r):02X}{mix(g):02X}{mix(b):02X}"


def source_header(ax, x, y, w, h, title, fontsize=10):
    """Encabezado de tabla de origen: relleno gris suave y borde neutro."""
    rounded(ax, x, y, w, h, SOURCE_FILL, SOURCE_EDGE, lw=LW_HEAD, radius=0.14, zorder=2)
    ax.text(
        x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=fontsize,
        fontproperties=FONT_BOLD, color=TEXT, zorder=4, linespacing=1.05,
    )


def title_text(ax, x, y, text, fontsize):
    """Frase inicial del diagrama: en negritas y 2-3 pt más grande."""
    ax.text(
        x, y, text, ha="left", va="top", fontsize=fontsize, fontproperties=FONT_BOLD,
        color=NAVY_DARK, zorder=5, clip_on=False,
    )


def short_arrow(ax, x0, x1, y, color=NAVY, lw=1.2):
    """Flecha horizontal corta (→) de x0 a x1."""
    ax.annotate(
        "", xy=(x1, y), xytext=(x0, y),
        arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, mutation_scale=9),
        zorder=3, clip_on=False,
    )


def ghost_pill(ax, cx, cy, w, mark="×"):
    """Contorno punteado tenue en el hueco de una fila descartada, con una × gris clara."""
    rounded(ax, cx - w / 2, cy - PILL_H / 2, w, PILL_H, "none", FAINT, lw=1.0,
            ls=(0, (2.2, 2.0)), radius=min(RADIUS, PILL_H * 0.30), zorder=2)
    ax.text(cx, cy, mark, ha="center", va="center", fontsize=9, fontproperties=FONT_REGULAR,
            color=FAINT, zorder=3, clip_on=False)


# ---------------------------------------------------------------------------
# Datos reales de TheLook (consultas ejecutadas contra data/thelook.duckdb,
# semilla 2026). Los conteos y filas dibujados coinciden con estas consultas.
# ---------------------------------------------------------------------------

# Consulta de la celda adyacente en «Agregaciones» (HAVING y orden lógico).
# HAVING COUNT(*) > 35 deja 8 marcas; Estuario (35) y Cobalto (32) no pasan.
# ORDER BY productos DESC, brand desempata de forma determinista (Hilo Fino
# antes que Marea; Bosque Norte antes que Quetzal).
QUERY_HAVING = [
    "SELECT brand, COUNT(*) AS productos",
    "FROM products",
    "WHERE department = 'Men'",
    "GROUP BY brand",
    "HAVING COUNT(*) > 35",
    "ORDER BY productos DESC, brand",
    "FETCH FIRST 5 ROWS ONLY;",
]
QUERY_ORDEN = QUERY_HAVING

# Filas de FROM que se muestran (hay más: se indica con «…»).
# (brand, department) tomados de products reales.
FROM_SAMPLE = [
    ("Quetzal", "Women"),
    ("Sierra Alta", "Women"),
    ("Valle Claro", "Women"),
    ("Roble", "Men"),
    ("Lince", "Men"),
    ("Estuario", "Men"),
    ("Cobalto", "Men"),
    ("Altamira", "Men"),
]
WHERE_SAMPLE = [(b, d) for b, d in FROM_SAMPLE if d == "Men"]

# Conteos exactos de products WHERE department = 'Men' GROUP BY brand.
# Se dibujan las 8 que pasan el HAVING, más Estuario y Cobalto (no pasan),
# y un «…» por el resto de marcas.
# GROUP BY no garantiza un orden: se muestran en un orden no ordenado
# para que ORDER BY (productos DESC) se vea con claridad.
GROUP_COUNTS = [
    ("Lince", 38),
    ("Roble", 43),
    ("Estuario", 35),
    ("Pampa", 37),
    ("Altamira", 41),
    ("Cobalto", 32),
    ("Quetzal", 36),
    ("Hilo Fino", 39),
    ("Bosque Norte", 36),
    ("Marea", 39),
]
# Resultado de ORDER BY productos DESC, brand (empate determinista).
ORDER_BY_COUNTS = [
    ("Roble", 43),
    ("Altamira", 41),
    ("Hilo Fino", 39),
    ("Marea", 39),
    ("Lince", 38),
    ("Pampa", 37),
    ("Bosque Norte", 36),
    ("Quetzal", 36),
]
FETCH_COUNTS = ORDER_BY_COUNTS[:5]

BRAND_FILL = {
    "Roble": GREEN,
    "Altamira": BLUE,
    "Hilo Fino": YELLOW,
    "Marea": "#F5C6AA",
    "Lince": "#D5C6E8",
    "Pampa": "#C5E4D4",
    "Quetzal": "#F5D0E0",
    "Bosque Norte": "#C9DCF0",
    "Estuario": "#E8E0C8",
    "Cobalto": "#D9D9D9",
    "Sierra Alta": "#F3F3F3",
    "Valle Claro": "#F3F3F3",
}


def brand_fill(name):
    return BRAND_FILL.get(name, "#F3F3F3")


# JOIN: orders 1 (2 artículos) y 2 (1 artículo). SUM(num_of_item) = 5; COUNT(*) = 3.
QUERY_JOIN = [
    "SELECT SUM(o.num_of_item) AS articulos,",
    "       COUNT(*) AS filas",
    "FROM orders AS o",
    "JOIN order_items AS oi",
    "  ON o.order_id = oi.order_id",
    "WHERE o.order_id IN (1, 2);",
]
ORDERS_ROWS = [(1, 2, "A"), (2, 1, "B")]
ITEMS_ROWS = [(1, "A"), (1, "A"), (2, "B")]
JOIN_ROWS = [(1, 2, "A"), (1, 2, "A"), (2, 1, "B")]
ORDER_FILL = {"A": GREEN, "B": BLUE}

# Ventana frente a GROUP BY: cuatro productos reales, dos categorías.
# Jeans: id 41 (173.11), 53 (165.82); Socks: id 30 (10.64), 49 (17.80).
QUERY_GROUP = [
    "SELECT category, COUNT(*) AS productos",
    "FROM products",
    "WHERE id IN (30, 41, 49, 53)",
    "GROUP BY category;",
]
QUERY_WINDOW = [
    "SELECT category, retail_price,",
    "       COUNT(*) OVER (PARTITION BY category) AS productos",
    "FROM products",
    "WHERE id IN (30, 41, 49, 53)",
    "ORDER BY category, id;",
]
WINDOW_ROWS = [
    ("Jeans", 173.11, 2),
    ("Jeans", 165.82, 2),
    ("Socks", 10.64, 2),
    ("Socks", 17.80, 2),
]
CAT_FILL = {"Jeans": GREEN, "Socks": BLUE}

# Álgebra: consulta sin alias, IN ni AND (aún no se han enseñado en «Introducción»).
# El resultado real tiene muchas filas; el diagrama muestra una muestra.
QUERY_ALGEBRA = [
    "SELECT users.id, users.traffic_source",
    "FROM users",
    "JOIN orders",
    "  ON users.id = orders.user_id",
    "WHERE users.traffic_source = 'Search';",
]
NOTE_ALGEBRA = "La sintaxis de JOIN se estudia en “Combinación de tablas y lógica condicional”."
USERS_ROWS = [(2, "Search", "A"), (3, "Search", "A"), (12, "Email", "B")]
ORDERS_ALG = [(1, 2, "A"), (2, 3, "A"), (16, 12, "B")]
JOIN_ALG = [(2, "Search", 1, "A"), (3, "Search", 2, "A"), (12, "Email", 16, "B")]
SELECT_ALG = [(2, "Search", "A"), (3, "Search", "A")]
SRC_FILL = {"A": GREEN, "B": BLUE}


# ===========================================================================
# 1. Orden lógico de ejecución
# ===========================================================================

def _draw_brand_dept_column(ax, x, w, y_hdr, y_data, rows, with_ellipsis=True):
    """Columna de dos pastillas (brand, department). Devuelve ys de las filas de datos."""
    n = len(rows) + (1 if with_ellipsis else 0)
    ys = stack_y(y_data, n)
    pill_w = (w - 0.10) / 2 - 0.04
    c1 = x + w / 2 - (pill_w + 0.05) / 2
    c2 = x + w / 2 + (pill_w + 0.05) / 2
    # nombres de columna en la fila de encabezado
    pill(ax, c1, y_hdr, "brand", fill=WHITE, w=pill_w, h=PILL_H, fontsize=7.4)
    pill(ax, c2, y_hdr, "department", fill=WHITE, edge=CRIMSON, w=pill_w, h=PILL_H, fontsize=7.4)
    data_ys = ys[:-1] if with_ellipsis else ys
    for (brand, dept), y in zip(rows, data_ys):
        pill(ax, c1, y, brand, fill=brand_fill(brand), w=pill_w, fontsize=7.6)
        pill(ax, c2, y, dept, fill=WHITE, edge=CRIMSON, w=pill_w, fontsize=7.6)
    if with_ellipsis:
        pill(ax, c1, ys[-1], "…", fill=WHITE, w=pill_w, fontsize=11)
        pill(ax, c2, ys[-1], "…", fill=WHITE, edge=CRIMSON, w=pill_w, fontsize=11)
    return ys, c1, c2, pill_w


def _draw_group_count_having(ax, xs, widths, y_data, show_select=False, select_xs=None, mark_discarded=False,
                            header_names=False, y_hdr=None):
    """Dibuja GROUP BY (marca), COUNT(*), HAVING y, si aplica, SELECT y ORDER BY."""
    n = len(GROUP_COUNTS) + 1  # + elipsis
    ys = stack_y(y_data, n)
    group_ys = ys[:-1]
    ell_y = ys[-1]
    cxg = xs[0] + widths[0] / 2
    cxc = xs[1] + widths[1] / 2
    cxh = xs[2] + widths[2] / 2
    pw = min(widths[0] - 0.12, 1.15)
    if header_names:
        pill(ax, cxg, y_hdr, "brand", fill=WHITE, w=pw, fontsize=7.4)
    for (brand, nprod), y in zip(GROUP_COUNTS, group_ys):
        pill(ax, cxg, y, brand, fill=brand_fill(brand), w=pw, fontsize=7.6)
        # flecha corta del grupo hacia su conteo
        pill(ax, cxc, y, nprod, fill=brand_fill(brand), w=CELL + 0.06, fontsize=9)
        short_arrow(ax, cxg + pw / 2 + 0.03, cxc - (CELL + 0.06) / 2 - 0.03, y)
        if nprod > 35:
            pill(ax, cxh, y, nprod, fill=brand_fill(brand), w=CELL + 0.06, fontsize=9)
        elif mark_discarded:
            ghost_pill(ax, cxh, y, CELL + 0.06)
    pill(ax, cxg, ell_y, "…", fill=WHITE, w=pw, fontsize=11)
    # SELECT se alinea con HAVING (aún sin ordenar). ORDER BY reordena.
    if show_select:
        xs_sel, ws_sel, xs_ord, ws_ord = select_xs[:4]
        fetch_spec = select_xs[4:] if len(select_xs) > 4 else None
        having_pairs = [(b, n, y) for (b, n), y in zip(GROUP_COUNTS, group_ys) if n > 35]
        pw2 = min((ws_sel - 0.10) / 2 + 0.02, 1.05)
        c1 = xs_sel + ws_sel / 2 - (pw2 + 0.05) / 2
        c2 = xs_sel + ws_sel / 2 + (pw2 + 0.05) / 2
        if header_names:
            pill(ax, c1, y_hdr, "brand", fill=WHITE, w=pw2, fontsize=7.4)
            pill(ax, c2, y_hdr, "productos", fill=WHITE, w=PROD_HDR_W, fontsize=6.8)
        for brand, nprod, y in having_pairs:
            pill(ax, c1, y, brand, fill=brand_fill(brand), w=pw2, fontsize=8.3)
            pill(ax, c2, y, nprod, fill=brand_fill(brand), w=CELL + 0.04, fontsize=9.2)
        # ORDER BY: orden productos DESC, compactado arriba para que el cambio se vea.
        ys_o = stack_y(having_pairs[0][2] + PILL_H / 2, len(ORDER_BY_COUNTS))
        c3 = xs_ord + ws_ord / 2 - (pw2 + 0.05) / 2
        c4 = xs_ord + ws_ord / 2 + (pw2 + 0.05) / 2
        if header_names:
            pill(ax, c3, y_hdr, "brand", fill=WHITE, w=pw2, fontsize=7.4)
            pill(ax, c4, y_hdr, "productos", fill=WHITE, w=PROD_HDR_W, fontsize=6.8)
        for k, ((brand, nprod), y) in enumerate(zip(ORDER_BY_COUNTS, ys_o)):
            kept = k < len(FETCH_COUNTS)
            fill = brand_fill(brand) if kept else tint(brand_fill(brand))
            pill(ax, c3, y, brand, fill=fill, w=pw2, fontsize=8.3)
            pill(ax, c4, y, nprod, fill=fill, w=CELL + 0.04, fontsize=9.2)
        ys_f = None
        if fetch_spec:
            xs_f, ws_f = fetch_spec
            ys_f = stack_y(ys_o[0] + PILL_H / 2, len(FETCH_COUNTS))
            c5 = xs_f + ws_f / 2 - (pw2 + 0.05) / 2
            c6 = xs_f + ws_f / 2 + (pw2 + 0.05) / 2
            if header_names:
                pill(ax, c5, y_hdr, "brand", fill=WHITE, w=pw2, fontsize=7.4)
                pill(ax, c6, y_hdr, "productos", fill=WHITE, w=PROD_HDR_W, fontsize=6.8)
            for (brand, nprod), y in zip(FETCH_COUNTS, ys_f):
                pill(ax, c5, y, brand, fill=brand_fill(brand), w=pw2, fontsize=8.3)
                pill(ax, c6, y, nprod, fill=brand_fill(brand), w=CELL + 0.04, fontsize=9.2)
        return ys, having_pairs, ys_o, ys_f
    return ys, None, None, None


def diagrama_orden_logico():
    # Consulta arriba a la izquierda (orden escrito). Columnas a la derecha: orden de evaluación.
    col_ws = [2.05, 2.05, 1.36, 0.85, 1.15, 1.95, 1.95, 1.95]
    gaps = [0.22, 0.22, 0.36, 0.22, 0.22, 0.22, 0.22]
    left_cols = 0.25
    n_rows = len(GROUP_COUNTS) + 1
    body_h = n_rows * PILL_H + (n_rows - 1) * PILL_GAP + PILL_H + 0.20
    cols_w = sum(col_ws) + sum(gaps)
    # espacio para el texto + caja de código
    top_text = 0.45
    code_est_h = 0.12 * 2 + 7 * 0.205
    mid_gap = 0.70  # etiqueta «Orden de evaluación» + flecha
    bot = 0.70
    width = left_cols + cols_w + 0.25
    height = 0.20 + top_text + code_est_h + mid_gap + HEAD_H + 0.14 + body_h + bot
    fig, ax = new_canvas(width, height)

    # Texto explicativo, separado de la consulta.
    title_text(
        ax, 0.25, height - 0.12,
        "Aunque se escribe primero  SELECT,  el motor evalúa las cláusulas en el orden de las columnas.",
        fontsize=11.7,
    )
    _, code_h, code_bot = code_block(ax, 0.25, height - 0.12 - top_text, QUERY_ORDEN)
    y_label = code_bot - 0.18
    xs = []
    x = left_cols
    for i, w in enumerate(col_ws):
        xs.append(x)
        x += w + (gaps[i] if i < len(gaps) else 0)
    orden_evaluacion(ax, xs[0], xs[-1] + col_ws[-1], y_label, with_arrow=True)

    y_head = y_label - 0.28 - HEAD_H
    y_hdr = y_head - 0.14 - PILL_H / 2
    y_data = y_hdr - PILL_H / 2 - PILL_GAP

    header_box(ax, xs[0], y_head, col_ws[0], HEAD_H, "FROM")
    ys_from, *_ = _draw_brand_dept_column(ax, xs[0], col_ws[0], y_hdr, y_data, FROM_SAMPLE)
    caption(ax, xs[0] + col_ws[0] / 2, ys_from[-1] - PILL_H / 2 - 0.10, "products\n(brand, department)\nalgunas filas")

    header_box(ax, xs[1], y_head, col_ws[1], HEAD_H, "WHERE")
    ys_w, *_ = _draw_brand_dept_column(ax, xs[1], col_ws[1], y_hdr, y_data, WHERE_SAMPLE)
    caption(ax, xs[1] + col_ws[1] / 2, ys_w[-1] - PILL_H / 2 - 0.10, "filtra filas\ndepartment = 'Men'")

    header_box(
        ax,
        xs[2],
        y_head,
        col_ws[2],
        HEAD_H,
        "GROUP\nBY",
        icons=[{"text": "", "fill": GREEN, "edge": NAVY, "stack": True},
               {"text": "", "fill": BLUE, "edge": NAVY, "stack": True},
               {"text": "", "fill": YELLOW, "edge": NAVY, "stack": True}],
        fontsize=10,
    )
    header_box(ax, xs[3], y_head, col_ws[3], HEAD_H, "COUNT(*)", fontsize=9.0)
    header_box(ax, xs[4], y_head, col_ws[4], HEAD_H, "HAVING\n> 35", fontsize=10)
    header_box(ax, xs[5], y_head, col_ws[5], HEAD_H, "SELECT", fontsize=10)
    header_box(ax, xs[6], y_head, col_ws[6], HEAD_H, "ORDER BY", fontsize=10)
    header_box(ax, xs[7], y_head, col_ws[7], HEAD_H, "FETCH\nFIRST", fontsize=10)

    ys_g, having_pairs, ys_o, ys_f = _draw_group_count_having(
        ax,
        [xs[2], xs[3], xs[4]],
        [col_ws[2], col_ws[3], col_ws[4]],
        y_data,
        show_select=True,
        select_xs=(xs[5], col_ws[5], xs[6], col_ws[6], xs[7], col_ws[7]),
        header_names=True,
        y_hdr=y_hdr,
    )
    caption(ax, xs[2] + col_ws[2] / 2, ys_g[-1] - PILL_H / 2 - 0.10, "una fila por marca\n(sin orden garantizado)")
    caption(ax, xs[4] + col_ws[4] / 2, ys_g[-1] - PILL_H / 2 - 0.10, "filtra grupos\nCOUNT(*) > 35")
    caption(ax, xs[5] + col_ws[5] / 2, ys_g[-1] - PILL_H / 2 - 0.10, "brand, productos")
    if ys_o:
        caption(ax, xs[6] + col_ws[6] / 2, ys_o[-1] - PILL_H / 2 - 0.10, "productos DESC,\nbrand")
    if ys_f:
        caption(ax, xs[7] + col_ws[7] / 2, ys_f[-1] - PILL_H / 2 - 0.10, "5 filas")

    return save(fig, "diagrama_orden_logico", pad=0.10)


# ===========================================================================
# 2. WHERE frente a HAVING
# ===========================================================================

def diagrama_where_having():
    col_ws = [2.05, 2.05, 1.32, 0.85, 1.15]
    gaps = [0.22, 0.22, 0.36, 0.22]
    left_cols = 0.25
    n_rows = len(GROUP_COUNTS) + 1
    body_h = n_rows * PILL_H + (n_rows - 1) * PILL_GAP + PILL_H + 0.20
    cols_w = sum(col_ws) + sum(gaps)
    top_text = 0.45
    code_est_h = 0.12 * 2 + 7 * 0.205
    mid_gap = 0.70
    bot = 0.70
    width = left_cols + cols_w + 0.25
    height = 0.20 + top_text + code_est_h + mid_gap + HEAD_H + 0.14 + body_h + bot
    fig, ax = new_canvas(width, height)

    title_text(
        ax, 0.25, height - 0.12,
        "WHERE  filtra filas antes de agrupar.    HAVING  filtra grupos después de agregar.",
        fontsize=11.7,
    )
    _, code_h, code_bot = code_block(ax, 0.25, height - 0.12 - top_text, QUERY_HAVING)
    y_label = code_bot - 0.46
    xs = []
    x = left_cols
    for i, w in enumerate(col_ws):
        xs.append(x)
        x += w + (gaps[i] if i < len(gaps) else 0)
    orden_evaluacion(ax, xs[0], xs[-1] + col_ws[-1], y_label, with_arrow=True)

    y_head = y_label - 0.28 - HEAD_H
    y_hdr = y_head - 0.14 - PILL_H / 2
    y_data = y_hdr - PILL_H / 2 - PILL_GAP

    header_box(ax, xs[0], y_head, col_ws[0], HEAD_H, "FROM")
    ys_from, *_ = _draw_brand_dept_column(ax, xs[0], col_ws[0], y_hdr, y_data, FROM_SAMPLE)
    caption(ax, xs[0] + col_ws[0] / 2, ys_from[-1] - PILL_H / 2 - 0.10, "products\n(brand, department)\nalgunas filas")

    header_box(ax, xs[1], y_head, col_ws[1], HEAD_H, "WHERE")
    ys_w, *_ = _draw_brand_dept_column(ax, xs[1], col_ws[1], y_hdr, y_data, WHERE_SAMPLE)
    caption(ax, xs[1] + col_ws[1] / 2, ys_w[-1] - PILL_H / 2 - 0.10, "filtra filas\n(se descartan las de Women)")

    header_box(
        ax,
        xs[2],
        y_head,
        col_ws[2],
        HEAD_H,
        "GROUP\nBY",
        icons=[{"text": "", "fill": GREEN, "edge": NAVY, "stack": True},
               {"text": "", "fill": BLUE, "edge": NAVY, "stack": True},
               {"text": "", "fill": YELLOW, "edge": NAVY, "stack": True}],
        fontsize=10,
    )
    header_box(ax, xs[3], y_head, col_ws[3], HEAD_H, "COUNT(*)", fontsize=9.0)
    header_box(ax, xs[4], y_head, col_ws[4], HEAD_H, "HAVING\n> 35", fontsize=10)
    ys_g, _, _, _ = _draw_group_count_having(
        ax, [xs[2], xs[3], xs[4]], [col_ws[2], col_ws[3], col_ws[4]], y_data, mark_discarded=True,
        header_names=True, y_hdr=y_hdr,
    )
    caption(ax, xs[2] + col_ws[2] / 2, ys_g[-1] - PILL_H / 2 - 0.10, "una fila por marca")
    caption(ax, xs[4] + col_ws[4] / 2, ys_g[-1] - PILL_H / 2 - 0.10, "filtra grupos\n(se descartan\nEstuario 35 y Cobalto 32)")

    return save(fig, "diagrama_where_having")


# ===========================================================================
# 3. JOIN y duplicación de filas
# ===========================================================================

def diagrama_join_duplicacion():
    two_w = 1.62
    join_w = 1.72
    agg_w = 1.55
    count_w = 0.95
    widths = [two_w, 1.30, join_w, agg_w, count_w]
    gaps = [0.50, 0.50, 0.40, 0.28]
    left_m, right_m = 0.25, 0.25
    body_h = 4 * PILL_H + 3 * PILL_GAP + 0.30
    cols_w = sum(widths) + sum(gaps)
    top_text = 0.42
    code_est_h = 0.12 * 2 + 6 * 0.205
    mid_gap = 0.62
    bot = 0.95
    width = left_m + cols_w + right_m
    height = 0.18 + top_text + code_est_h + mid_gap + HEAD_H + 0.14 + body_h + bot
    fig, ax = new_canvas(width, height)

    title_text(
        ax, left_m, height - 0.12,
        "Una relación 1:N  repite la fila de la izquierda.  SUM(num_of_item)  queda inflada.",
        fontsize=11.5,
    )
    _, _, code_bot = code_block(ax, left_m, height - 0.12 - top_text, QUERY_JOIN)

    y_label = code_bot - 0.16
    xs = []
    x = left_m
    for i, w in enumerate(widths):
        xs.append(x)
        x += w + (gaps[i] if i < len(gaps) else 0)
    # Los pasos de evaluación son el JOIN y las agregaciones sobre su resultado.
    orden_evaluacion(ax, xs[2], xs[-1] + widths[-1], y_label, with_arrow=True)

    y_head = y_label - 0.26 - HEAD_H
    y_hdr = y_head - 0.14 - PILL_H / 2
    y_data = y_hdr - PILL_H / 2 - PILL_GAP

    source_header(ax, xs[0], y_head, widths[0], HEAD_H, "orders")
    hw = 0.66
    c1 = xs[0] + widths[0] / 2 - (hw + GAP) / 2
    c2 = xs[0] + widths[0] / 2 + (hw + GAP) / 2
    pill(ax, c1, y_hdr, "order_id", fill=WHITE, w=hw, fontsize=6.8)
    pill(ax, c2 + 0.03, y_hdr, "num_of_item", fill=WHITE, edge=CRIMSON, w=hw + 0.12, fontsize=6.2)
    ys_o = stack_y(y_data, 2, size=CELL, gap=GAP + CELL + 0.15)
    for (oid, n, g), y in zip(ORDERS_ROWS, ys_o):
        cell(ax, c1, y, oid, fill=ORDER_FILL[g])
        cell(ax, c2, y, n, fill=WHITE, edge=CRIMSON)
    caption(ax, xs[0] + widths[0] / 2, ys_o[-1] - CELL / 2 - 0.10, "order_id, num_of_item\nuna fila por orden")

    source_header(ax, xs[1], y_head, widths[1], HEAD_H, "order_items", fontsize=9.0)
    cxi = xs[1] + widths[1] / 2
    pill(ax, cxi, y_hdr, "order_id", fill=WHITE, w=hw, fontsize=6.8)
    ys_i = stack_y(y_data, 3, size=CELL, gap=GAP)
    for (oid, g), y in zip(ITEMS_ROWS, ys_i):
        cell(ax, cxi, y, oid, fill=ORDER_FILL[g])
    caption(ax, xs[1] + widths[1] / 2, ys_i[-1] - CELL / 2 - 0.10, "order_id\nuna fila por artículo")

    header_box(ax, xs[2], y_head, widths[2], HEAD_H, "JOIN")
    cxj1 = xs[2] + widths[2] / 2 - (CELL + GAP) / 2
    cxj2 = xs[2] + widths[2] / 2 + (CELL + GAP) / 2
    pill(ax, xs[2] + widths[2] / 2 - (hw + GAP) / 2, y_hdr, "order_id", fill=WHITE, w=hw, fontsize=6.8)
    pill(ax, xs[2] + widths[2] / 2 + (hw + GAP) / 2 + 0.03, y_hdr, "num_of_item", fill=WHITE, edge=CRIMSON, w=hw + 0.12, fontsize=6.2)
    ys_j = stack_y(y_data, 3, size=CELL, gap=GAP)
    for (oid, n, g), y in zip(JOIN_ROWS, ys_j):
        cell(ax, cxj1, y, oid, fill=ORDER_FILL[g])
        cell(ax, cxj2, y, n, fill=WHITE, edge=CRIMSON)
    y_top_edge = ys_j[0] + CELL / 2 + 0.06
    y_bot_edge = ys_j[1] - CELL / 2 - 0.06
    pad_x = 0.10
    dashed_box(
        ax,
        cxj1 - CELL / 2 - pad_x,
        y_bot_edge,
        (cxj2 + CELL / 2 + pad_x) - (cxj1 - CELL / 2 - pad_x),
        y_top_edge - y_bot_edge,
    )
    caption(ax, xs[2] + widths[2] / 2, ys_j[-1] - CELL / 2 - 0.10, "la orden 1 se repite\n(una vez por artículo)")

    def arrow(x0, y0, x1, y1):
        ax.add_patch(
            FancyArrowPatch(
                (x0, y0),
                (x1, y1),
                arrowstyle="-|>",
                mutation_scale=8,
                lw=1.15,
                color=NAVY,
                zorder=1.2,
                shrinkA=1,
                shrinkB=1,
                capstyle="round",
            )
        )

    for y_i, y_j in zip(ys_i, ys_j):
        arrow(xs[1] + widths[1] / 2 + CELL / 2 + 0.04, y_i, xs[2] - 0.04, y_j)
    arrow(xs[0] + widths[0] + 0.03, ys_o[0], xs[1] - 0.04, ys_i[0])
    arrow(xs[0] + widths[0] + 0.03, ys_o[0], xs[1] - 0.04, ys_i[1])
    arrow(xs[0] + widths[0] + 0.03, ys_o[1], xs[1] - 0.04, ys_i[2])

    header_box(ax, xs[3], y_head, widths[3], HEAD_H, "SUM(num_of_item)", fontsize=8.4)
    cxs = xs[3] + widths[3] / 2
    y_top_all = ys_j[0] + CELL / 2 + 0.04
    y_bot_all = ys_j[-1] - CELL / 2 - 0.04
    tip_x, tip_y = curly_brace(ax, xs[2] + widths[2] + 0.02, y_bot_all, y_top_all, depth=0.18)
    mid_all = (ys_j[0] + ys_j[-1]) / 2
    cell(ax, cxs, mid_all, "5", fill=PALE_RED, edge=CRIMSON, lw=1.8)
    ax.plot([tip_x, cxs - CELL / 2 - 0.01], [tip_y, mid_all], color=NAVY, lw=1.3, zorder=3, solid_capstyle="round")
    caption(ax, xs[3] + widths[3] / 2, ys_j[-1] - CELL / 2 - 0.10, "suma incorrecta\n(2+2+1 = 5)\nlo correcto es 3")

    header_box(ax, xs[4], y_head, widths[4], HEAD_H, "COUNT(*)", fontsize=9.5)
    cxc = xs[4] + widths[4] / 2
    cell(ax, cxc, mid_all, "3", fill=WHITE, edge=NAVY)
    # guía tenue: COUNT(*) cuenta las filas que produjo el JOIN.
    # Baja desde el bloque JOIN, pasa por debajo de todas las leyendas y sube por fuera,
    # a la derecha, para entrar al 3 por su lado derecho sin cruzar ningún texto.
    y_cap = ys_j[-1] - CELL / 2 - 0.10
    y_guide = y_cap - 1.02
    x_from = xs[2] + widths[2] / 2
    x_right = xs[4] + widths[4] + 0.22
    ax.plot([x_from, x_from, x_right, x_right, cxc + CELL / 2 + 0.09],
            [y_cap - 0.70, y_guide, y_guide, mid_all, mid_all],
            color=SOURCE_EDGE, lw=1.0, ls=(0, (3, 2.2)), zorder=1.2, solid_capstyle="round")
    ax.annotate("", xy=(cxc + CELL / 2 + 0.02, mid_all), xytext=(cxc + CELL / 2 + 0.10, mid_all),
                arrowprops=dict(arrowstyle="-|>", color=SOURCE_EDGE, lw=1.0, mutation_scale=8), zorder=1.3)

    caption(ax, xs[4] + widths[4] / 2, ys_j[-1] - CELL / 2 - 0.10, "cuenta las filas\ndel JOIN\n(3 artículos)")

    return save(fig, "diagrama_join_duplicacion")


# ===========================================================================
# 4. Función de ventana frente a GROUP BY
# ===========================================================================

def diagrama_ventana_group_by():
    two_w = 1.45
    gb_w = 1.20
    count_w = 0.85
    win_w = 2.45
    widths = [two_w, gb_w, count_w, win_w]
    gaps = [0.48, 0.38, 0.55]
    left_m, right_m = 0.25, 0.25
    body_h = 5 * PILL_H + 4 * PILL_GAP + 0.15
    cols_w = sum(widths) + sum(gaps)
    top_text = 0.42
    code_est_h = 0.12 * 2 + 6 * 0.205
    mid_gap = 0.28
    bot = 0.50
    def _code_w(lines, fontsize=7.8, pad_x=0.14):
        return pad_x * 2 + max(len(line) for line in lines) * 0.0122 * fontsize + 0.06

    _xs = []
    _x = left_m
    for i, w in enumerate(widths):
        _xs.append(_x)
        _x += w + (gaps[i] if i < len(gaps) else 0)
    _x_code_w = max(_xs[3], _xs[1] + _code_w(QUERY_GROUP) + 0.25)
    width = max(left_m + cols_w + right_m, _x_code_w + _code_w(QUERY_WINDOW) + right_m + 0.05)
    height = 0.18 + top_text + code_est_h + mid_gap + HEAD_H + 0.14 + body_h + bot
    fig, ax = new_canvas(width, height)

    title_text(
        ax, left_m, height - 0.12,
        "GROUP BY  colapsa las filas a una por grupo.    La función de ventana conserva cada fila y añade una columna.",
        fontsize=11.3,
    )
    # Dos bloques de consulta, uno por camino, alineados con sus columnas.
    xs = []
    x = left_m
    for i, w in enumerate(widths):
        xs.append(x)
        x += w + (gaps[i] if i < len(gaps) else 0)

    y_code = height - 0.12 - top_text
    # Cada consulta va centrada sobre su propio camino.
    def code_w(lines, fontsize=7.8, pad_x=0.14):
        return pad_x * 2 + max(len(line) for line in lines) * 0.0122 * fontsize + 0.06

    w_g, w_w = code_w(QUERY_GROUP), code_w(QUERY_WINDOW)
    # La consulta de GROUP BY queda sobre el camino de GROUP BY; la de ventana, sobre su columna.
    x_code_g = xs[1]
    x_code_w = max(xs[3], x_code_g + w_g + 0.25)
    _, h_g, _ = code_block(ax, x_code_g, y_code, QUERY_GROUP, fontsize=7.8, line_h=0.190, pad_x=0.14, pad_y=0.10)
    _, h_w, _ = code_block(ax, x_code_w, y_code, QUERY_WINDOW, fontsize=7.8, line_h=0.190, pad_x=0.14, pad_y=0.10)
    code_h = max(h_g, h_w)
    y_head = y_code - code_h - mid_gap - HEAD_H
    y_hdr = y_head - 0.14 - PILL_H / 2
    y_data = y_hdr - PILL_H / 2 - PILL_GAP

    # filas de partida (las 4 de la consulta de ventana, en ORDER BY category, id)
    header_box(ax, xs[0], y_head, widths[0], HEAD_H, "filas")
    pw = 0.72
    c1 = xs[0] + widths[0] / 2 - (pw + 0.05) / 2
    c2 = xs[0] + widths[0] / 2 + (pw + 0.05) / 2
    pill(ax, c1, y_hdr, "category", fill=WHITE, w=pw, fontsize=7.2)
    pill(ax, c2, y_hdr, "retail_price", fill=WHITE, edge=CRIMSON, w=pw, fontsize=6.8)
    ys = stack_y(y_data, len(WINDOW_ROWS))
    for (cat, price, _), y in zip(WINDOW_ROWS, ys):
        pill(ax, c1, y, cat, fill=CAT_FILL[cat], w=pw, fontsize=8.0)
        pill(ax, c2, y, f"{price:.2f}", fill=WHITE, edge=CRIMSON, w=pw, fontsize=8.0)
    caption(ax, xs[0] + widths[0] / 2, ys[-1] - PILL_H / 2 - 0.10, "category, retail_price")

    header_box(
        ax,
        xs[1],
        y_head,
        widths[1],
        HEAD_H,
        "GROUP\nBY",
        icons=[{"text": "", "fill": GREEN, "edge": NAVY, "stack": True},
               {"text": "", "fill": BLUE, "edge": NAVY, "stack": True}],
        fontsize=10,
    )
    ys_a, ys_b = [ys[0], ys[1]], [ys[2], ys[3]]
    cxg = xs[1] + widths[1] / 2
    for price, y in zip((173.11, 165.82), ys_a):
        pill(ax, cxg, y, f"{price:.2f}", fill=GREEN, edge=CRIMSON, w=0.70, fontsize=8.0)
    for price, y in zip((10.64, 17.80), ys_b):
        pill(ax, cxg, y, f"{price:.2f}", fill=BLUE, edge=CRIMSON, w=0.70, fontsize=8.0)
    pill(ax, cxg, y_hdr, "retail_price", fill=WHITE, edge=CRIMSON, w=0.78, fontsize=6.8)
    for ys_g in (ys_a, ys_b):
        y_top_edge = ys_g[0] + PILL_H / 2 - 0.015
        y_bot_edge = ys_g[-1] - PILL_H / 2 + 0.015
        dashed_box(ax, cxg - 0.70 / 2 - 0.10, y_bot_edge, 0.70 + 0.20, y_top_edge - y_bot_edge)

    header_box(ax, xs[2], y_head, widths[2], HEAD_H, "COUNT(*)", fontsize=9.5)
    cxc = xs[2] + widths[2] / 2
    for ys_g, cat, n in ((ys_a, "Jeans", 2), (ys_b, "Socks", 2)):
        y_top_edge = ys_g[0] + PILL_H / 2 + 0.03
        y_bot_edge = ys_g[-1] - PILL_H / 2 - 0.03
        tip_x, tip_y = curly_brace(ax, xs[1] + widths[1] + 0.02, y_bot_edge + 0.01, y_top_edge - 0.01, depth=0.16)
        mid = (ys_g[0] + ys_g[-1]) / 2
        cell(ax, cxc, mid, n, fill=CAT_FILL[cat])
        ax.plot([tip_x, cxc - CELL / 2 - 0.01], [tip_y, mid], color=NAVY, lw=1.3, zorder=3, solid_capstyle="round")
    caption(ax, (xs[1] + xs[2] + widths[2]) / 2, ys[-1] - PILL_H / 2 - 0.10, "colapsa a una fila\npor grupo")

    header_box(ax, xs[3], y_head, widths[3], HEAD_H, "función de ventana", fontsize=9.5)
    wc = (0.66, 0.80, 0.66)
    span = sum(wc) + 2 * 0.06
    c0 = xs[3] + widths[3] / 2 - span / 2 + wc[0] / 2
    c1w = c0 + wc[0] / 2 + 0.06 + wc[1] / 2
    c2w = c1w + wc[1] / 2 + 0.06 + wc[2] / 2
    pill(ax, c0, y_hdr, "category", fill=WHITE, w=wc[0], fontsize=7.2)
    pill(ax, c1w, y_hdr, "retail_price", fill=WHITE, edge=CRIMSON, w=wc[1], fontsize=7.0)
    pill(ax, c2w, y_hdr, "productos", fill=WHITE, w=wc[2], fontsize=7.0)
    for (cat, price, n), y in zip(WINDOW_ROWS, ys):
        pill(ax, c0, y, cat, fill=CAT_FILL[cat], w=wc[0], fontsize=8.0)
        pill(ax, c1w, y, f"{price:.2f}", fill=WHITE, edge=CRIMSON, w=wc[1], fontsize=8.0)
        pill(ax, c2w, y, n, fill=CAT_FILL[cat], w=wc[2], fontsize=8.5)
    caption(ax, xs[3] + widths[3] / 2, ys[-1] - PILL_H / 2 - 0.10, "conserva cada fila\ny añade la cuenta")

    # Divisor vertical: separa el camino de GROUP BY del de la función de ventana.
    x_div = (xs[2] + widths[2] + xs[3]) / 2
    ax.plot([x_div, x_div], [y_head + HEAD_H + 0.02, ys[-1] - PILL_H / 2 - 0.62],
            color=FAINT, lw=1.1, ls=(0, (4, 3)), zorder=1.0, solid_capstyle="round")

    return save(fig, "diagrama_ventana_group_by", pad=0.10)


# ===========================================================================
# 5. Álgebra relacional
# ===========================================================================

def diagrama_algebra_relacional():
    two_w = 1.62
    three_w = 2.05
    widths = [two_w, two_w, three_w, three_w, two_w]
    gaps = [0.28, 0.42, 0.32, 0.32]
    left_m, right_m = 0.25, 0.25
    body_h = 4 * PILL_H + 3 * PILL_GAP + 0.15
    cols_w = sum(widths) + sum(gaps)
    top_text = 0.42
    code_est_h = 0.12 * 2 + 5 * 0.205 + 0.42
    mid_gap = 0.70
    bot = 0.55
    width = left_m + cols_w + right_m
    height = 0.18 + top_text + code_est_h + mid_gap + HEAD_H + 0.14 + body_h + bot
    fig, ax = new_canvas(width, height)

    title_text(
        ax, left_m, height - 0.12,
        "Las operaciones se componen:  combinación,  después selección,  después proyección.",
        fontsize=11.5,
    )
    _, _, code_bot = code_block(ax, left_m, height - 0.12 - top_text, QUERY_ALGEBRA)
    ax.text(
        left_m,
        code_bot - 0.16,
        NOTE_ALGEBRA,
        ha="left",
        va="top",
        fontsize=8.0,
        fontproperties=FONT_REGULAR,
        color=NOTE_GREY,
        zorder=5,
        clip_on=False,
    )
    y_label = code_bot - 0.42
    xs = []
    x = left_m
    for i, w in enumerate(widths):
        xs.append(x)
        x += w + (gaps[i] if i < len(gaps) else 0)
    # Las columnas de pasos (JOIN, WHERE, SELECT) son el orden de evaluación.
    orden_evaluacion(ax, xs[2], xs[-1] + widths[-1], y_label, with_arrow=True)

    y_head = y_label - 0.26 - HEAD_H
    y_hdr = y_head - 0.14 - PILL_H / 2
    y_data = y_hdr - PILL_H / 2 - PILL_GAP

    def two_col(x0, w, rows, left_vals, right_vals, fills, y_start, right_edge=CRIMSON, ellipsis=True,
                names=("id", "traffic_source")):
        pw = min((w - 0.10) / 2 - 0.03, 0.80)
        c1 = x0 + w / 2 - (pw + 0.05) / 2
        c2 = x0 + w / 2 + (pw + 0.05) / 2
        pill(ax, c1, y_hdr, names[0], fill=WHITE, w=pw, fontsize=7.2)
        pill(ax, c2, y_hdr, names[1], fill=WHITE, edge=right_edge, w=pw, fontsize=5.6 if len(names[1]) > 8 else 7.0)
        n = len(rows) + (1 if ellipsis else 0)
        ys = stack_y(y_start, n)
        data_ys = ys[:-1] if ellipsis else ys
        for lv, rv, fill, y in zip(left_vals, right_vals, fills, data_ys):
            pill(ax, c1, y, lv, fill=fill, w=pw, fontsize=8.0)
            pill(ax, c2, y, rv, fill=WHITE, edge=right_edge, w=pw, fontsize=8.0)
        if ellipsis:
            pill(ax, c1, ys[-1], "…", fill=WHITE, w=pw, fontsize=11)
            pill(ax, c2, ys[-1], "…", fill=WHITE, edge=right_edge, w=pw, fontsize=11)
        return ys, c1, c2, pw

    def three_col(x0, w, triples, y_start, ellipsis=True):
        wc = (0.46, 0.84, 0.58)  # id | traffic_source | order_id
        span = sum(wc) + 2 * 0.05
        c0 = x0 + w / 2 - span / 2 + wc[0] / 2
        c1 = c0 + wc[0] / 2 + 0.05 + wc[1] / 2
        c2 = c1 + wc[1] / 2 + 0.05 + wc[2] / 2
        # Borde fijo por tabla de origen: users en carmín, orders en azul (como en orders.order_id).
        pill(ax, c0, y_hdr, "id", fill=WHITE, w=wc[0], fontsize=7.2)
        pill(ax, c1, y_hdr, "traffic_source", fill=WHITE, edge=CRIMSON, w=wc[1], fontsize=6.6)
        pill(ax, c2, y_hdr, "order_id", fill=WHITE, edge=NAVY, w=wc[2], fontsize=6.8)
        n = len(triples) + (1 if ellipsis else 0)
        ys = stack_y(y_start, n)
        data_ys = ys[:-1] if ellipsis else ys
        for (a, src, b, g), y in zip(triples, data_ys):
            fill = SRC_FILL[g]
            pill(ax, c0, y, a, fill=fill, w=wc[0], fontsize=8.0)
            pill(ax, c1, y, src, fill=fill, edge=CRIMSON, w=wc[1], fontsize=7.6)
            pill(ax, c2, y, b, fill=WHITE, edge=NAVY, w=wc[2], fontsize=8.0)
        if ellipsis:
            pill(ax, c0, ys[-1], "…", fill=WHITE, w=wc[0], fontsize=11)
            pill(ax, c1, ys[-1], "…", fill=WHITE, edge=CRIMSON, w=wc[1], fontsize=11)
            pill(ax, c2, ys[-1], "…", fill=WHITE, edge=NAVY, w=wc[2], fontsize=11)
        return ys

    source_header(ax, xs[0], y_head, widths[0], HEAD_H, "users", fontsize=10)
    ys_u, *_ = two_col(
        xs[0],
        widths[0],
        USERS_ROWS,
        [r[0] for r in USERS_ROWS],
        [r[1] for r in USERS_ROWS],
        [SRC_FILL[r[2]] for r in USERS_ROWS],
        y_data,
    )
    caption(ax, xs[0] + widths[0] / 2, ys_u[-1] - PILL_H / 2 - 0.10, "id, traffic_source\nalgunas filas")

    source_header(ax, xs[1], y_head, widths[1], HEAD_H, "orders", fontsize=10)
    ys_o, *_ = two_col(
        xs[1],
        widths[1],
        ORDERS_ALG,
        [r[0] for r in ORDERS_ALG],
        [r[1] for r in ORDERS_ALG],
        [SRC_FILL[r[2]] for r in ORDERS_ALG],
        y_data,
        names=("order_id", "user_id"),
    )
    caption(ax, xs[1] + widths[1] / 2, ys_o[-1] - PILL_H / 2 - 0.10, "order_id, user_id\nalgunas filas")

    header_box(ax, xs[2], y_head, widths[2], HEAD_H, "combinación\nJOIN", fontsize=10)
    ys_j = three_col(xs[2], widths[2], JOIN_ALG, y_data)
    caption(ax, xs[2] + widths[2] / 2, ys_j[-1] - PILL_H / 2 - 0.10, "users.id = orders.user_id\nalgunas filas")

    header_box(ax, xs[3], y_head, widths[3], HEAD_H, "selección\nWHERE", fontsize=10)
    selected = [t for t in JOIN_ALG if t[1] == "Search"]
    ys_s = three_col(xs[3], widths[3], selected, y_data)
    caption(ax, xs[3] + widths[3] / 2, ys_s[-1] - PILL_H / 2 - 0.10, "traffic_source = 'Search'\nalgunas filas")

    header_box(ax, xs[4], y_head, widths[4], HEAD_H, "proyección\nSELECT", fontsize=10)
    ys_p, *_ = two_col(
        xs[4],
        widths[4],
        SELECT_ALG,
        [r[0] for r in SELECT_ALG],
        [r[1] for r in SELECT_ALG],
        [SRC_FILL[r[2]] for r in SELECT_ALG],
        y_data,
    )
    caption(ax, xs[4] + widths[4] / 2, ys_p[-1] - PILL_H / 2 - 0.10, "id, traffic_source\nalgunas filas")

    return save(fig, "diagrama_algebra_relacional", pad=0.10)


# ===========================================================================
# 6. Diagramas de Venn de los tipos de JOIN
# ===========================================================================
# Cada círculo es una tabla. Lo sombreado indica las filas que aparecen en el
# resultado; la intersección son las filas con coincidencia según ON.
# «NULL» marca que las columnas de la otra tabla quedan vacías.

VENN_R = 0.78
VENN_D = 0.46  # distancia del centro de cada círculo al centro del par
VENN_OFF = "#F1F3F5"  # región que no aparece en el resultado
VENN_ON = "#8FBF73"  # región que aparece en el resultado


def _venn_regions(ax, cx, cy, mode):
    """Dibuja el par de círculos con las regiones sombreadas según mode."""
    r, d = VENN_R, VENN_D
    left = Circle((cx - d, cy), r, facecolor="none", edgecolor="none")
    right = Circle((cx + d, cy), r, facecolor="none", edgecolor="none")
    ax.add_patch(left)
    ax.add_patch(right)
    # fondos (región fuera del resultado)
    for c in ((cx - d, cy), (cx + d, cy)):
        ax.add_patch(Circle(c, r, facecolor=VENN_OFF, edgecolor="none", zorder=2))
    shade = dict(facecolor=VENN_ON, edgecolor="none", zorder=2.5)
    if mode in ("left", "left_null", "full"):
        ax.add_patch(Circle((cx - d, cy), r, **shade))
    if mode in ("right", "full"):
        ax.add_patch(Circle((cx + d, cy), r, **shade))
    if mode in ("inner", "right"):
        patch = Circle((cx + d, cy), r, **shade) if mode == "inner" else None
        if mode == "inner":
            patch.set_clip_path(left)
            ax.add_patch(patch)
    if mode == "left_null":
        # Sólo la parte izquierda sin coincidencia: se vuelve a tapar la intersección.
        inter = Circle((cx + d, cy), r, facecolor=VENN_OFF, edgecolor="none", zorder=2.6)
        inter.set_clip_path(left)
        ax.add_patch(inter)
    if mode == "right_null":
        only = Circle((cx + d, cy), r, **shade)
        only.set_clip_path(left)  # placeholder, replaced below
        only.remove()
    for c in ((cx - d, cy), (cx + d, cy)):
        ax.add_patch(Circle(c, r, facecolor="none", edgecolor=NAVY, lw=1.5, zorder=3))


def diagrama_join_venn():
    panels = [
        ("INNER JOIN", "inner", "Sólo las filas con\ncoincidencia en ambas tablas."),
        ("LEFT JOIN", "left", "Todas las filas de la izquierda;\nsin coincidencia, la derecha es NULL."),
        ("LEFT JOIN … IS NULL", "left_null", "Sólo las filas de la izquierda\nsin coincidencia: «lo que falta»."),
        ("RIGHT JOIN", "right", "Todas las filas de la derecha;\nsin coincidencia, la izquierda es NULL."),
        ("FULL OUTER JOIN", "full", "Todas las filas de ambas tablas;\nsin coincidencia, el otro lado es NULL."),
    ]
    pw, ph = 3.45, 3.25
    cols, rows = 3, 2
    left_m = 0.15
    width = left_m * 2 + cols * pw
    top = 0.62
    legend_h = 0.30
    height = top + rows * ph + legend_h
    fig, ax = new_canvas(width, height)
    title_text(ax, left_m + 0.05, height - 0.08,
               "Cada círculo es una tabla.  Lo sombreado indica las filas que aparecen en el resultado.",
               fontsize=12.0)

    r, d = VENN_R, VENN_D

    def panel(i, title, mode, text):
        col, row = i % cols, i // cols
        x0 = left_m + col * pw
        y_top = height - top - row * ph
        cx = x0 + pw / 2
        cy = y_top - 0.92 - r
        rounded(ax, x0 + 0.07, y_top - ph + 0.08, pw - 0.14, ph - 0.14, WHITE, "#D5DCE3", lw=1.0, radius=0.14, zorder=1)
        ax.text(cx, y_top - 0.14, title, ha="center", va="top", fontsize=11.5,
                fontproperties=FONT_MONO_BOLD, color=NAVY_DARK, zorder=5, clip_on=False)
        _venn_regions(ax, cx, cy + 0.08, mode)
        cy2 = cy + 0.08
        tag = dict(ha="center", va="center", fontsize=7.8, fontproperties=FONT_BOLD, color=NAVY_DARK, zorder=6, clip_on=False)
        for tx, label in ((cx - d - r * 0.45, "izquierda"), (cx + d + r * 0.45, "derecha")):
            t = ax.text(tx, cy2 + r + 0.21, label, **tag)
            bb = t.get_window_extent(fig.canvas.get_renderer()).transformed(ax.transData.inverted())
            rounded(ax, bb.x0 - 0.07, bb.y0 - 0.04, bb.width + 0.14, bb.height + 0.08, WHITE, SOURCE_EDGE, lw=0.9,
                    radius=0.07, zorder=5.5)
        # etiquetas NULL en las partes sin coincidencia que sí aparecen
        nul = dict(ha="center", va="center", fontsize=7.6, fontproperties=FONT_MONO_BOLD, color=CRIMSON, zorder=6, clip_on=False)
        if mode in ("left", "full"):
            ax.text(cx - d - r * 0.50, cy2, "NULL", **nul)
        if mode == "left_null":
            ax.text(cx - d - r * 0.50, cy2, "NULL", **nul)
        if mode in ("right", "full"):
            ax.text(cx + d + r * 0.50, cy2, "NULL", **nul)
        if mode == "inner":
            ax.text(cx, cy2, "ON", ha="center", va="center", fontsize=7.6, fontproperties=FONT_MONO_BOLD,
                    color=TEXT, zorder=6, clip_on=False)
        ax.text(cx, y_top - ph + 0.20, text, ha="center", va="bottom", fontsize=8.6,
                fontproperties=FONT_REGULAR, color=TEXT, zorder=5, clip_on=False, linespacing=1.2)

    for i, (t, m, txt) in enumerate(panels):
        panel(i, t, m, txt)

    # Sexto panel: leyenda y puente con el diagrama de duplicación.
    col, row = 2, 1
    x0 = left_m + col * pw
    y_top = height - top - row * ph
    rounded(ax, x0 + 0.07, y_top - ph + 0.08, pw - 0.14, ph - 0.14, LIGHT_GREY, "#D5DCE3", lw=1.0, radius=0.14, zorder=1)
    lx = x0 + 0.28
    ly = y_top - 0.40
    ax.add_patch(FancyBboxPatch((lx, ly - 0.11), 0.34, 0.22, boxstyle="round,pad=0,rounding_size=0.05",
                                facecolor=VENN_ON, edgecolor=NAVY, lw=0.9, zorder=3))
    ax.text(lx + 0.46, ly, "aparece en el resultado", ha="left", va="center", fontsize=8.6, fontproperties=FONT_REGULAR, zorder=5)
    ly -= 0.36
    ax.add_patch(FancyBboxPatch((lx, ly - 0.11), 0.34, 0.22, boxstyle="round,pad=0,rounding_size=0.05",
                                facecolor=VENN_OFF, edgecolor=NAVY, lw=0.9, zorder=3))
    ax.text(lx + 0.46, ly, "no aparece en el resultado", ha="left", va="center", fontsize=8.6, fontproperties=FONT_REGULAR, zorder=5)
    ly -= 0.36
    ax.text(lx, ly, "NULL", ha="left", va="center", fontsize=8.0, fontproperties=FONT_MONO_BOLD, color=CRIMSON, zorder=5)
    ax.text(lx + 0.46, ly, "columnas de la otra tabla vacías", ha="left", va="center", fontsize=8.6, fontproperties=FONT_REGULAR, zorder=5)
    ly -= 0.42
    ax.plot([lx, x0 + pw - 0.28], [ly + 0.12, ly + 0.12], color="#D5DCE3", lw=1.0, zorder=3)
    ax.text(lx, ly + 0.12, "izquierda = tabla del FROM\nderecha = tabla después de JOIN\n\nEl diagrama de Venn muestra qué\nfilas se conservan. Cuántas veces se\nrepite una fila (1:N) se ve en el\ndiagrama de duplicación de filas.",
            ha="left", va="top", fontsize=8.2, fontproperties=FONT_REGULAR, color=NAVY_DARK, zorder=5, linespacing=1.2)
    return save(fig, "diagrama_join_venn", pad=0.10)




# ===========================================================================
# 7. Mapa de tablas y relaciones PK/FK de TheLook eCommerce
# ===========================================================================

def diagrama_esquema_thelook() -> list[Path]:
    W, H = 13.4, 6.2
    fig, ax = new_canvas(W, H)
    title_text(ax, 0.25, H - 0.18,
               "Esquema relacional de TheLook eCommerce: claves primarias (PK) y foráneas (FK).",
               fontsize=12.0)

    def entity_card(x, y_top, w, name, subtitle, cols, hdr_fill=SOURCE_FILL, hdr_edge=SOURCE_EDGE):
        """Tarjeta de tabla con encabezado y filas de columnas (badge PK/FK opcional)."""
        hdr_h = 0.56
        row_h = 0.30
        pad_b = 0.10
        total_h = hdr_h + len(cols) * row_h + pad_b
        y_bot = y_top - total_h
        # Cuerpo
        rounded(ax, x, y_bot, w, total_h, WHITE, hdr_edge, lw=1.35, radius=0.12, zorder=2)
        # Encabezado
        rounded(ax, x, y_top - hdr_h, w, hdr_h, hdr_fill, hdr_edge, lw=1.45, radius=0.12, zorder=3)
        ax.text(x + w / 2, y_top - 0.20, name, ha="center", va="center",
                fontsize=10.2, fontproperties=FONT_MONO_BOLD, color=TEXT, zorder=4)
        ax.text(x + w / 2, y_top - 0.43, subtitle, ha="center", va="center",
                fontsize=7.8, fontproperties=FONT_REGULAR, color=NOTE_GREY, zorder=4)
        # Columnas
        cy = y_top - hdr_h - row_h / 2 - 0.03
        anchors = {}
        for badge, col_txt in cols:
            anchors[col_txt] = cy
            if badge == "PK":
                rounded(ax, x + 0.10, cy - 0.10, 0.36, 0.20, BLUE, NAVY, lw=0.9, radius=0.05, zorder=4)
                ax.text(x + 0.28, cy, "PK", ha="center", va="center",
                        fontsize=6.8, fontproperties=FONT_BOLD, color=TEXT, zorder=5)
                tx = x + 0.54
            elif badge == "FK":
                rounded(ax, x + 0.10, cy - 0.10, 0.36, 0.20, PALE_RED, CRIMSON, lw=0.9, radius=0.05, zorder=4)
                ax.text(x + 0.28, cy, "FK", ha="center", va="center",
                        fontsize=6.8, fontproperties=FONT_BOLD, color=CRIMSON, zorder=5)
                tx = x + 0.54
            else:
                tx = x + 0.16
            ax.text(tx, cy, col_txt, ha="left", va="center",
                    fontsize=8.2, fontproperties=FONT_MONO if badge else FONT_REGULAR,
                    color=TEXT if badge else NOTE_GREY, zorder=4)
            cy -= row_h
        return dict(x=x, y_top=y_top, y_bot=y_bot, w=w, h=total_h, anchors=anchors)

    # Fila superior: users -> orders -> order_items
    top_y = 5.00
    c_users = entity_card(
        0.30, top_y, 2.75, "users", "Clientes",
        [("PK", "id"), (None, "first_name, last_name"), (None, "country, state"), (None, "age, traffic_source")],
        hdr_fill="#F5C6AA", hdr_edge=NAVY,
    )
    c_orders = entity_card(
        4.35, top_y, 2.85, "orders", "Órdenes de compra",
        [("PK", "order_id"), ("FK", "user_id"), (None, "status, created_at"), (None, "num_of_item")],
        hdr_fill=BLUE, hdr_edge=NAVY,
    )
    c_items = entity_card(
        8.60, top_y, 4.45, "order_items", "Artículos de cada orden (hechos)",
        [("PK", "id"), ("FK", "order_id"), ("FK", "product_id"), ("FK", "user_id"), (None, "sale_price, status, created_at")],
        hdr_fill=GREEN, hdr_edge=NAVY,
    )

    # Fila inferior: products <- distribution_centers
    bot_y = 2.18
    c_prods = entity_card(
        4.35, bot_y, 3.65, "products", "Catálogo de productos",
        [("PK", "id"), (None, "name, brand, category"), (None, "department, retail_price"), ("FK", "distribution_center_id")],
        hdr_fill=YELLOW, hdr_edge=NAVY,
    )
    c_dc = entity_card(
        9.45, bot_y, 3.60, "distribution_centers", "Centros de distribución",
        [("PK", "id"), (None, "name")],
        hdr_fill=SOURCE_FILL, hdr_edge=SOURCE_EDGE,
    )

    def rel_arrow(p0, p1, lbl_start="1", lbl_end="N", color=NAVY, ls="-", rad=0.0):
        arr = FancyArrowPatch(
            p0, p1,
            arrowstyle="-|>", mutation_scale=11,
            connectionstyle=f"arc3,rad={rad}",
            color=color, lw=1.5, linestyle=ls, zorder=5, clip_on=False,
        )
        ax.add_patch(arr)

    # 1) users.id (1) -> orders.user_id (N)
    y_u = c_users["anchors"]["id"]
    y_o_fk = c_orders["anchors"]["user_id"]
    ax.plot([c_users["x"] + c_users["w"], 3.65, 3.65], [y_u, y_u, y_o_fk], color=NAVY, lw=1.5, zorder=4)
    rel_arrow((3.65, y_o_fk), (c_orders["x"], y_o_fk))
    ax.text(c_users["x"] + c_users["w"] + 0.14, y_u + 0.10, "1", fontsize=8.5, fontproperties=FONT_BOLD, color=NAVY_DARK)
    ax.text(c_orders["x"] - 0.22, y_o_fk + 0.10, "N", fontsize=8.5, fontproperties=FONT_BOLD, color=CRIMSON)

    # 2) orders.order_id (1) -> order_items.order_id (N)
    y_o_pk = c_orders["anchors"]["order_id"]
    y_i_o = c_items["anchors"]["order_id"]
    ax.plot([c_orders["x"] + c_orders["w"], 7.90, 7.90], [y_o_pk, y_o_pk, y_i_o], color=NAVY, lw=1.5, zorder=4)
    rel_arrow((7.90, y_i_o), (c_items["x"], y_i_o))
    ax.text(c_orders["x"] + c_orders["w"] + 0.14, y_o_pk + 0.10, "1", fontsize=8.5, fontproperties=FONT_BOLD, color=NAVY_DARK)
    ax.text(c_items["x"] - 0.22, y_i_o + 0.10, "N", fontsize=8.5, fontproperties=FONT_BOLD, color=CRIMSON)

    # 3) users.id (1) -> order_items.user_id (N) por el canal superior (sin tocar orders)
    top_ch = 5.42
    ux = c_users["x"] + c_users["w"] * 0.50
    ix = c_items["x"] + c_items["w"] * 0.35
    ax.plot([ux, ux, ix], [c_users["y_top"], top_ch, top_ch], color=SOURCE_EDGE, lw=1.35, ls=(0, (4, 2.5)), zorder=4)
    rel_arrow((ix, top_ch), (ix, c_items["y_top"]), color=SOURCE_EDGE, ls=(0, (4, 2.5)))
    ax.text(ux + 0.12, c_users["y_top"] + 0.12, "1", fontsize=8.2, fontproperties=FONT_BOLD, color=NOTE_GREY)
    ax.text(ix + 0.12, c_items["y_top"] + 0.12, "N", fontsize=8.2, fontproperties=FONT_BOLD, color=CRIMSON)
    ax.text((ux + ix) / 2, top_ch + 0.08, "users.id → order_items.user_id (atajo directo)",
            ha="center", va="bottom", fontsize=7.8, fontproperties=FONT_REGULAR, color=NOTE_GREY)

    # 4) products.id (1) -> order_items.product_id (N)
    y_p_pk = c_prods["anchors"]["id"]
    y_i_p = c_items["anchors"]["product_id"]
    mid_x = 8.28
    ax.plot([c_prods["x"] + c_prods["w"], mid_x, mid_x], [y_p_pk, y_p_pk, y_i_p], color=NAVY, lw=1.5, zorder=4)
    rel_arrow((mid_x, y_i_p), (c_items["x"], y_i_p))
    ax.text(c_prods["x"] + c_prods["w"] + 0.10, y_p_pk + 0.10, "1", fontsize=8.5, fontproperties=FONT_BOLD, color=NAVY_DARK)
    ax.text(c_items["x"] - 0.22, y_i_p + 0.10, "N", fontsize=8.5, fontproperties=FONT_BOLD, color=CRIMSON)

    # 5) distribution_centers.id (1) -> products.distribution_center_id (N)
    y_dc_pk = c_dc["anchors"]["id"]
    y_p_fk = c_prods["anchors"]["distribution_center_id"]
    mid_x2 = 8.75
    ax.plot([c_dc["x"], mid_x2, mid_x2], [y_dc_pk, y_dc_pk, y_p_fk], color=NAVY, lw=1.5, zorder=4)
    rel_arrow((mid_x2, y_p_fk), (c_prods["x"] + c_prods["w"], y_p_fk))
    ax.text(c_dc["x"] - 0.24, y_dc_pk + 0.10, "1", fontsize=8.5, fontproperties=FONT_BOLD, color=NAVY_DARK)
    ax.text(c_prods["x"] + c_prods["w"] + 0.10, y_p_fk + 0.10, "N", fontsize=8.5, fontproperties=FONT_BOLD, color=CRIMSON)

    # Leyenda inferior izquierda
    lx, ly, lw_b, lh_b = 0.30, 0.32, 3.60, 1.85
    rounded(ax, lx, ly, lw_b, lh_b, LIGHT_GREY, "#D5DCE3", lw=1.0, radius=0.12, zorder=1.5)
    ax.text(lx + 0.18, ly + lh_b - 0.24, "Cómo leer el esquema", ha="left", va="center",
            fontsize=9.0, fontproperties=FONT_BOLD, color=NAVY_DARK, zorder=4)
    # PK
    rounded(ax, lx + 0.18, ly + lh_b - 0.66, 0.38, 0.22, BLUE, NAVY, lw=0.9, radius=0.05, zorder=4)
    ax.text(lx + 0.37, ly + lh_b - 0.55, "PK", ha="center", va="center", fontsize=7.0, fontproperties=FONT_BOLD, zorder=5)
    ax.text(lx + 0.68, ly + lh_b - 0.55, "Clave primaria (única por fila)", ha="left", va="center", fontsize=8.1, fontproperties=FONT_REGULAR, zorder=5)
    # FK
    rounded(ax, lx + 0.18, ly + lh_b - 1.04, 0.38, 0.22, PALE_RED, CRIMSON, lw=0.9, radius=0.05, zorder=4)
    ax.text(lx + 0.37, ly + lh_b - 0.93, "FK", ha="center", va="center", fontsize=7.0, fontproperties=FONT_BOLD, color=CRIMSON, zorder=5)
    ax.text(lx + 0.68, ly + lh_b - 0.93, "Clave foránea (apunta a otra tabla)", ha="left", va="center", fontsize=8.1, fontproperties=FONT_REGULAR, zorder=5)
    # 1 -> N
    ax.text(lx + 0.22, ly + lh_b - 1.38, "1", ha="center", va="center", fontsize=8.4, fontproperties=FONT_BOLD, color=NAVY_DARK, zorder=5)
    short_arrow(ax, lx + 0.34, lx + 0.78, ly + lh_b - 1.38, color=NAVY, lw=1.4)
    ax.text(lx + 0.90, ly + lh_b - 1.38, "N", ha="center", va="center", fontsize=8.4, fontproperties=FONT_BOLD, color=CRIMSON, zorder=5)
    ax.text(lx + 1.05, ly + lh_b - 1.38, "Una fila puede tener muchas", ha="left", va="center", fontsize=8.1, fontproperties=FONT_REGULAR, zorder=5)
    ax.text(lx + 1.05, ly + lh_b - 1.62, "filas relacionadas en destino", ha="left", va="center", fontsize=8.1, fontproperties=FONT_REGULAR, zorder=5)

    return save(fig, "diagrama_esquema_thelook", pad=0.14)


# ===========================================================================
# 8. Ventana deslizante (frame) y LAG / LEAD
# ===========================================================================

def diagrama_ventana_frame_lag_lead() -> list[Path]:
    W, H = 13.6, 6.2
    fig, ax = new_canvas(W, H)
    title_text(ax, 0.25, H - 0.18,
               "Funciones de ventana con ORDER BY: desplazamiento (LAG / LEAD) y marco móvil (frame).",
               fontsize=11.8)

    # Divisor vertical central
    div_x = 6.65
    ax.plot([div_x, div_x], [0.35, H - 0.65], color=GREY_EDGE, lw=1.2, ls=(0, (4, 3)), zorder=1)

    # ---------- PANEL IZQUIERDO: LAG y LEAD ----------
    ax.text(0.30, H - 0.68, "1. Desplazamiento: LAG (anterior) y LEAD (siguiente)",
            ha="left", va="top", fontsize=10.2, fontproperties=FONT_BOLD, color=NAVY_DARK)
    code_block(ax, 0.30, H - 1.05, [
        "LAG(ventas, 1)  OVER (ORDER BY mes) AS mes_ant",
        "LEAD(ventas, 1) OVER (ORDER BY mes) AS mes_sig",
    ], fontsize=8.0, pad_x=0.14, pad_y=0.10, line_h=0.21)

    rows_ll = [
        ("Ene", "100", "NULL", "120"),
        ("Feb", "120", "100",  "140"),
        ("Mar", "140", "120",  "160"),
        ("Abr", "160", "140",  "150"),
        ("May", "150", "160",  "NULL"),
    ]
    col_xs = [1.15, 2.25, 3.65, 5.05]
    col_ws = [0.85, 0.95, 1.15, 1.15]
    hdrs = ["mes", "ventas", "LAG (ant.)", "LEAD (sig.)"]
    hdr_y = 3.72
    for cx, cw, htxt in zip(col_xs, col_ws, hdrs):
        is_src = htxt in ("mes", "ventas")
        rounded(ax, cx - cw / 2, hdr_y - 0.20, cw, 0.40,
                SOURCE_FILL if is_src else WHITE, SOURCE_EDGE if is_src else NAVY,
                lw=1.35, radius=0.09, zorder=3)
        ax.text(cx, hdr_y, htxt, ha="center", va="center", fontsize=8.4, fontproperties=FONT_BOLD, zorder=4)

    ys = stack_y(3.38, len(rows_ll), size=0.40, gap=0.11)
    for r_idx, (m, v, lg, ld) in enumerate(rows_ll):
        cy = ys[r_idx]
        is_cur = (r_idx == 2)  # Mar
        vals = [m, v, lg, ld]
        for c_idx, (cx, cw, val) in enumerate(zip(col_xs, col_ws, vals)):
            if is_cur:
                fill = YELLOW if c_idx < 2 else (BLUE if c_idx == 2 else GREEN)
                edge = NAVY
            elif r_idx == 1 and c_idx == 1:
                fill, edge = BLUE, NAVY
            elif r_idx == 3 and c_idx == 1:
                fill, edge = GREEN, NAVY
            else:
                fill, edge = WHITE, SOURCE_EDGE if c_idx < 2 else NAVY
            rounded(ax, cx - cw / 2, cy - 0.20, cw, 0.40, fill, edge, lw=1.25, radius=0.09, zorder=3)
            is_null = (val == "NULL")
            ax.text(cx, cy, val, ha="center", va="center",
                    fontsize=8.5,
                    fontproperties=FONT_MONO_BOLD if is_null else FONT_BOLD,
                    color=CRIMSON if is_null else TEXT, zorder=4)

    # Flechas de LAG (Feb -> Mar) y LEAD (Abr -> Mar) en el margen izquierdo / derecho de ventas
    # LAG: desde borde derecho de ventas[Feb] con arco hacia LAG[Mar]
    arr_lag = FancyArrowPatch(
        (col_xs[1] + col_ws[1] / 2 + 0.03, ys[1]),
        (col_xs[2] - col_ws[2] / 2 - 0.03, ys[2] + 0.04),
        arrowstyle="-|>", mutation_scale=10, color=NAVY, lw=1.5,
        connectionstyle="arc3,rad=-0.18", zorder=6,
    )
    ax.add_patch(arr_lag)
    # LEAD: desde borde izquierdo de ventas[Abr] hacia afuera a la izquierda? Mejor: desde ventas[Abr] por debajo o canal derecho
    # Usemos el canal izquierdo fuera de la tabla para marcar fila actual, y arco limpio a LEAD
    ax.text(0.32, ys[2], "fila\nactual", ha="center", va="center",
            fontsize=7.8, fontproperties=FONT_BOLD, color=NAVY_DARK)
    short_arrow(ax, 0.56, col_xs[0] - col_ws[0] / 2 - 0.04, ys[2], color=NAVY, lw=1.3)

    # Arco LEAD por el borde derecho de LEAD[Mar] desde una etiqueta o desde ventas[Abr] por abajo?
    # Para cero cruces de texto: ponemos una llave/flecha desde el borde derecho de la tabla (en x=5.95)
    # que baja desde Abr hasta Mar? Mejor: mostramos un arco limpio desde ventas[Abr] (borde inferior) hasta LEAD[Mar] (borde inferior)
    # o enrutamos por el canal derecho x=5.90! En x=5.90: LEAD[Mar] está a la derecha, ventas[Abr] no.
    # Más claro aún: flecha desde ventas[Abr] borde derecho hasta debajo de LAG[Abr] no cruza texto si va al borde inferior de LEAD[Mar]? No, cruza LAG[Abr].
    # Solución 100% libre de cruces: anotar al costado derecho de la tabla con flechas desde la fila Feb (LAG) y fila Abr (LEAD) hacia la fila Mar!
    rx_line = 5.82
    ax.plot([col_xs[3] + col_ws[3] / 2 + 0.06, rx_line, rx_line], [ys[3], ys[3], ys[2]],
            color="#2E7D32", lw=1.5, zorder=5)
    short_arrow(ax, rx_line, col_xs[3] + col_ws[3] / 2 + 0.06, ys[2], color="#2E7D32", lw=1.5)
    ax.text(rx_line + 0.08, (ys[2] + ys[3]) / 2, "LEAD\ntoma\nAbr", ha="left", va="center",
            fontsize=7.5, fontproperties=FONT_BOLD, color="#2E7D32")

    ax.text(0.30, 0.62,
            "• En la fila actual (Mar), LAG mira 1 fila atrás (Feb = 120) y LEAD mira 1 fila adelante (Abr = 160).\n"
            "• En los extremos (Ene sin anterior, May sin siguiente) el resultado es NULL.",
            ha="left", va="top", fontsize=8.1, fontproperties=FONT_REGULAR, color=NOTE_GREY, linespacing=1.3)

    # ---------- PANEL DERECHO: MARCO MÓVIL (FRAME) ----------
    rx0 = 6.95
    ax.text(rx0, H - 0.68, "2. Marco móvil (ROWS BETWEEN): se desliza fila por fila",
            ha="left", va="top", fontsize=10.2, fontproperties=FONT_BOLD, color=NAVY_DARK)
    code_block(ax, rx0, H - 1.05, [
        "AVG(ventas) OVER (ORDER BY mes",
        "  ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING)",
    ], fontsize=8.0, pad_x=0.14, pad_y=0.10, line_h=0.21)

    def draw_frame_step(x_left, step_title, cur_idx, frame_indices, avg_txt):
        ax.text(x_left + 1.35, 3.92, step_title, ha="center", va="center",
                fontsize=8.8, fontproperties=FONT_BOLD, color=NAVY_DARK)
        c_m = x_left + 0.48
        c_v = x_left + 1.32
        c_r = x_left + 2.28
        for cx, cw, htxt in ((c_m, 0.72, "mes"), (c_v, 0.78, "ventas"), (c_r, 0.92, "AVG")):
            is_s = htxt != "AVG"
            rounded(ax, cx - cw / 2, 3.44, cw, 0.34,
                    SOURCE_FILL if is_s else WHITE, SOURCE_EDGE if is_s else NAVY, lw=1.2, radius=0.08, zorder=3)
            ax.text(cx, 3.61, htxt, ha="center", va="center", fontsize=8.0, fontproperties=FONT_BOLD, zorder=4)

        f_ys = stack_y(3.32, 5, size=0.38, gap=0.10)
        # Marco punteado alrededor de frame_indices (mes + ventas)
        y_hi = f_ys[min(frame_indices)] + 0.23
        y_lo = f_ys[max(frame_indices)] - 0.23
        dashed_box(ax, c_m - 0.42, y_lo, (c_v + 0.45) - (c_m - 0.42), y_hi - y_lo, radius=0.12)

        for idx, (m, v, _, _) in enumerate(rows_ll):
            cy = f_ys[idx]
            in_f = idx in frame_indices
            is_c = idx == cur_idx
            fill = YELLOW if is_c else (BLUE if in_f else WHITE)
            edge = NAVY if in_f else FAINT
            rounded(ax, c_m - 0.36, cy - 0.19, 0.72, 0.38, fill, edge, lw=1.2, radius=0.08, zorder=3)
            ax.text(c_m, cy, m, ha="center", va="center", fontsize=8.1, fontproperties=FONT_BOLD,
                    color=TEXT if in_f else NOTE_GREY, zorder=4)
            rounded(ax, c_v - 0.39, cy - 0.19, 0.78, 0.38, fill, edge, lw=1.2, radius=0.08, zorder=3)
            ax.text(c_v, cy, v, ha="center", va="center", fontsize=8.1, fontproperties=FONT_BOLD,
                    color=TEXT if in_f else NOTE_GREY, zorder=4)
            if is_c:
                rounded(ax, c_r - 0.46, cy - 0.19, 0.92, 0.38, GREEN, NAVY, lw=1.35, radius=0.08, zorder=3)
                ax.text(c_r, cy, avg_txt, ha="center", va="center", fontsize=8.2, fontproperties=FONT_BOLD, zorder=4)
                short_arrow(ax, c_v + 0.45, c_r - 0.48, cy, color=NAVY, lw=1.2)
            else:
                rounded(ax, c_r - 0.46, cy - 0.19, 0.92, 0.38, LIGHT_GREY, FAINT, lw=0.9, radius=0.08, zorder=2)
                ax.text(c_r, cy, "·", ha="center", va="center", fontsize=10, fontproperties=FONT_BOLD, color=FAINT, zorder=3)

    draw_frame_step(7.00, "En fila Feb (Ene–Mar)", 1, [0, 1, 2], "120.0")
    # Flecha entre pasos
    short_arrow(ax, 9.95, 10.42, 2.35, color=NAVY, lw=1.6)
    ax.text(10.18, 2.52, "baja\n1 fila", ha="center", va="bottom", fontsize=7.6, fontproperties=FONT_BOLD, color=NAVY_DARK)
    draw_frame_step(10.50, "En fila Mar (Feb–Abr)", 2, [1, 2, 3], "140.0")

    ax.text(rx0, 0.62,
            "• Cada fila evalúa el promedio sobre su propio marco de 3 filas (1 anterior, actual, 1 siguiente).\n"
            "• Todas las filas originales se conservan; el marco punteado se desplaza hacia abajo.",
            ha="left", va="top", fontsize=8.1, fontproperties=FONT_REGULAR, color=NOTE_GREY, linespacing=1.3)

    return save(fig, "diagrama_ventana_frame_lag_lead", pad=0.14)


# ===========================================================================
# 9. Antes y después de la denormalización
# ===========================================================================

def diagrama_denormalizacion() -> list[Path]:
    W, H = 13.8, 6.4
    fig, ax = new_canvas(W, H)
    title_text(ax, 0.25, H - 0.18,
               "Antes y después de la denormalización: tablas normalizadas vs. estrella y tabla ancha.",
               fontsize=11.8)

    # Colores por tabla origen
    C_ITEMS = GREEN
    C_ORDERS = BLUE
    C_PRODS = YELLOW
    C_USERS = "#F5C6AA"

    # ---------- ZONA IZQUIERDA: MODELO NORMALIZADO ----------
    ax.text(0.30, H - 0.68, "ANTES · Normalizado (OLTP)", ha="left", va="top",
            fontsize=10.2, fontproperties=FONT_BOLD, color=NAVY_DARK)
    rounded(ax, 0.25, 0.80, 4.15, 4.65, LIGHT_GREY, "#D5DCE3", lw=1.0, radius=0.14, zorder=1)

    def mini_tbl(x, y, w, h, title, cols, fill):
        rounded(ax, x, y, w, h, WHITE, NAVY, lw=1.25, radius=0.09, zorder=2)
        rounded(ax, x, y + h - 0.34, w, 0.34, fill, NAVY, lw=1.25, radius=0.09, zorder=3)
        ax.text(x + w / 2, y + h - 0.17, title, ha="center", va="center",
                fontsize=8.3, fontproperties=FONT_MONO_BOLD, color=TEXT, zorder=4)
        ax.text(x + 0.12, y + (h - 0.34) / 2, cols, ha="left", va="center",
                fontsize=7.5, fontproperties=FONT_MONO, color=NOTE_GREY, linespacing=1.25, zorder=4)

    mini_tbl(0.45, 4.15, 1.75, 1.05, "users", "PK id\ncountry, age", C_USERS)
    mini_tbl(2.45, 4.15, 1.75, 1.05, "orders", "PK order_id\nFK user_id\nstatus", C_ORDERS)
    mini_tbl(1.35, 2.55, 2.05, 1.15, "order_items", "PK id · sale_price\nFK order_id\nFK product_id", C_ITEMS)
    mini_tbl(1.35, 1.02, 2.05, 1.05, "products", "PK id\nbrand, category", C_PRODS)

    # Flechas entre tablas normalizadas
    short_arrow(ax, 2.20, 2.45, 4.65, color=NAVY, lw=1.2)
    ax.annotate("", xy=(2.90, 3.70), xytext=(3.10, 4.15),
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.2, mutation_scale=9), zorder=5)
    ax.annotate("", xy=(2.35, 2.55), xytext=(2.35, 2.07),
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.2, mutation_scale=9), zorder=5)

    ax.text(2.32, 0.42, "Sin datos repetidos · exige varios JOIN\nen cada consulta analítica",
            ha="center", va="center", fontsize=8.0, fontproperties=FONT_REGULAR, color=NOTE_GREY, linespacing=1.2)

    # Flechas de transición hacia la derecha
    ax.annotate("", xy=(5.15, 4.55), xytext=(4.45, 3.60),
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.7, mutation_scale=12), zorder=5)
    ax.annotate("", xy=(5.15, 2.20), xytext=(4.45, 2.80),
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.7, mutation_scale=12), zorder=5)

    # ---------- ZONA DERECHA SUPERIOR: ESQUEMA ESTRELLA ----------
    ax.text(5.25, H - 0.68, "DESPUÉS (opción 1) · Esquema de estrella (punto intermedio)",
            ha="left", va="top", fontsize=10.0, fontproperties=FONT_BOLD, color=NAVY_DARK)
    rounded(ax, 5.20, 3.62, 8.35, 1.83, LIGHT_GREY, "#D5DCE3", lw=1.0, radius=0.14, zorder=1)

    # Centro: tabla de hechos
    fx, fy, fw, fh = 8.15, 4.12, 2.45, 0.85
    rounded(ax, fx, fy, fw, fh, C_ITEMS, NAVY, lw=1.45, radius=0.11, zorder=3)
    ax.text(fx + fw / 2, fy + fh * 0.65, "hechos_ventas", ha="center", va="center",
            fontsize=8.8, fontproperties=FONT_MONO_BOLD, zorder=4)
    ax.text(fx + fw / 2, fy + fh * 0.28, "sale_price · FKs", ha="center", va="center",
            fontsize=7.6, fontproperties=FONT_REGULAR, color=TEXT, zorder=4)

    # Dimensiones alrededor
    dims = [
        (5.45, 4.22, 1.95, 0.66, "dim_cliente", "country, age", C_USERS),
        (11.35, 4.22, 1.95, 0.66, "dim_producto", "brand, category", C_PRODS),
        (8.40, 3.70, 1.95, 0.30, "dim_fecha (año, mes)", "", "#D5C6E8"),
    ]
    for dx, dy, dw, dh, dt, ds, df in dims:
        rounded(ax, dx, dy, dw, dh, df, NAVY, lw=1.2, radius=0.09, zorder=3)
        if ds:
            ax.text(dx + dw / 2, dy + dh * 0.66, dt, ha="center", va="center", fontsize=8.0, fontproperties=FONT_MONO_BOLD, zorder=4)
            ax.text(dx + dw / 2, dy + dh * 0.28, ds, ha="center", va="center", fontsize=7.3, fontproperties=FONT_REGULAR, zorder=4)
        else:
            ax.text(dx + dw / 2, dy + dh / 2, dt, ha="center", va="center", fontsize=7.7, fontproperties=FONT_MONO_BOLD, zorder=4)

    short_arrow(ax, 7.40, fx, 4.55, color=NAVY, lw=1.2)
    short_arrow(ax, 11.35, fx + fw, 4.55, color=NAVY, lw=1.2)
    ax.annotate("", xy=(9.37, fy), xytext=(9.37, 4.00),
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.2, mutation_scale=8), zorder=5)

    # ---------- ZONA DERECHA INFERIOR: TABLA ANCHA (ONE BIG TABLE) ----------
    ax.text(5.25, 3.38, "DESPUÉS (opción 2) · Tabla ancha (modelo.ventas_detalle · 0 JOINs)",
            ha="left", va="top", fontsize=10.0, fontproperties=FONT_BOLD, color=NAVY_DARK)
    rounded(ax, 5.20, 0.80, 8.35, 2.26, LIGHT_GREY, "#D5DCE3", lw=1.0, radius=0.14, zorder=1)

    wide_cols = [
        ("item_id",    0.85, C_ITEMS),
        ("sale_price", 1.02, C_ITEMS),
        ("order_id",   0.92, C_ORDERS),
        ("status",     0.95, C_ORDERS),
        ("category",   0.98, C_PRODS),
        ("brand",      0.95, C_PRODS),
        ("country",    0.95, C_USERS),
        ("age",        0.65, C_USERS),
    ]
    wide_rows = [
        ["501", "89.90", "104", "Complete", "Jeans", "Roble",    "Brasil", "34"],
        ["502", "45.00", "104", "Complete", "Socks", "Altamira", "Brasil", "34"],
        ["503", "89.90", "105", "Complete", "Jeans", "Roble",    "Japan",  "29"],
    ]

    x_cur = 5.42
    hdr_y = 2.66
    col_centers = []
    for cname, cw, cfill in wide_cols:
        cx = x_cur + cw / 2
        col_centers.append((cx, cw, cfill))
        rounded(ax, x_cur, hdr_y - 0.19, cw, 0.38, cfill, NAVY, lw=1.2, radius=0.07, zorder=3)
        ax.text(cx, hdr_y, cname, ha="center", va="center", fontsize=7.6, fontproperties=FONT_MONO_BOLD, zorder=4)
        x_cur += cw + 0.08

    w_ys = stack_y(2.36, len(wide_rows), size=0.36, gap=0.08)
    for r_i, r_vals in enumerate(wide_rows):
        cy = w_ys[r_i]
        for (cx, cw, cfill), val in zip(col_centers, r_vals):
            rounded(ax, cx - cw / 2, cy - 0.18, cw, 0.36, WHITE, NAVY, lw=0.95, radius=0.06, zorder=3)
            ax.text(cx, cy, val, ha="center", va="center", fontsize=7.8, fontproperties=FONT_REGULAR, zorder=4)

    ax.text(9.38, 0.42,
            "El color del encabezado indica la tabla de origen · Atributos como Brasil / 34 / Complete se repiten a propósito para leer sin JOIN.",
            ha="center", va="center", fontsize=8.0, fontproperties=FONT_REGULAR, color=NOTE_GREY)

    return save(fig, "diagrama_denormalizacion", pad=0.14)


# ===========================================================================
# 10. Flujo de MERGE (carga incremental)
# ===========================================================================

def diagrama_merge_incremental() -> list[Path]:
    W, H = 13.4, 6.25
    fig, ax = new_canvas(W, H)
    title_text(ax, 0.25, H - 0.18,
               "MERGE (carga incremental): actualiza filas coincidentes e inserta filas nuevas en una sola operación.",
               fontsize=11.6)

    def draw_mini_table(x, y_top, title, cols, rows, hdr_fill=SOURCE_FILL, hdr_edge=SOURCE_EDGE):
        col_ws = [0.68, 1.08, 1.38]
        total_w = sum(col_ws) + 2 * 0.06
        # Título de tabla
        rounded(ax, x, y_top - 0.40, total_w, 0.40, hdr_fill, hdr_edge, lw=1.35, radius=0.10, zorder=3)
        ax.text(x + total_w / 2, y_top - 0.20, title, ha="center", va="center",
                fontsize=8.8, fontproperties=FONT_BOLD, zorder=4)
        # Encabezados de columna
        cy_h = y_top - 0.64
        cx = x
        cxs = []
        for cw, cname in zip(col_ws, cols):
            cxs.append((cx + cw / 2, cw))
            rounded(ax, cx, cy_h - 0.15, cw, 0.30, LIGHT_GREY, SOURCE_EDGE, lw=0.95, radius=0.06, zorder=3)
            ax.text(cx + cw / 2, cy_h, cname, ha="center", va="center", fontsize=7.6, fontproperties=FONT_MONO_BOLD, zorder=4)
            cx += cw + 0.06
        # Filas
        ry = cy_h - 0.22
        row_ys = []
        for vals, fill, edge in rows:
            cy = ry - 0.19
            row_ys.append(cy)
            for (ccx, cw), val in zip(cxs, vals):
                rounded(ax, ccx - cw / 2, cy - 0.18, cw, 0.36, fill, edge, lw=1.15, radius=0.07, zorder=3)
                ax.text(ccx, cy, val, ha="center", va="center", fontsize=8.0, fontproperties=FONT_BOLD, zorder=4)
            ry -= 0.43
        return dict(x=x, x_right=x + total_w, w=total_w, row_ys=row_ys)

    # Izquierda arriba: origen (clientes_cambios)
    t_orig = draw_mini_table(
        0.30, 5.45, "origen: clientes_cambios",
        ["id", "country", "state"],
        [
            (["100", "Brasil", "Actualizado"], GREEN, NAVY),
            (["300", "Japan",  "Tokyo"],       BLUE,  NAVY),
        ],
    )
    # Izquierda abajo: destino inicial (clientes)
    t_dest0 = draw_mini_table(
        0.30, 3.00, "destino inicial: clientes",
        ["id", "country", "state"],
        [
            (["100", "Brasil", "SP"], GREEN, NAVY),
            (["200", "Brasil", "RJ"], LIGHT_GREY, SOURCE_EDGE),
        ],
    )

    # Centro: caja de comparación ON destino.id = cambios.id
    mx, my, mw, mh = 4.35, 3.35, 2.55, 1.05
    rounded(ax, mx, my, mw, mh, WHITE, NAVY, lw=1.6, radius=0.14, zorder=3)
    ax.text(mx + mw / 2, my + mh * 0.66, "Comparar por clave", ha="center", va="center",
            fontsize=9.2, fontproperties=FONT_BOLD, color=NAVY_DARK, zorder=4)
    ax.text(mx + mw / 2, my + mh * 0.28, "ON destino.id = cambios.id", ha="center", va="center",
            fontsize=8.0, fontproperties=FONT_MONO_BOLD, color=TEXT, zorder=4)

    # Flechas de origen y destino hacia comparar
    ax.annotate("", xy=(mx, my + mh * 0.72), xytext=(t_orig["x_right"] + 0.06, 4.50),
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.5, mutation_scale=11), zorder=5)
    ax.annotate("", xy=(mx, my + mh * 0.28), xytext=(t_dest0["x_right"] + 0.06, 2.20),
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.5, mutation_scale=11), zorder=5)

    # Dos ramas de decisión (MATCHED vs NOT MATCHED)
    bx, bw, bh = 7.45, 2.00, 0.92
    # Rama 1: MATCHED -> UPDATE
    by1 = 4.30
    rounded(ax, bx, by1, bw, bh, GREEN, NAVY, lw=1.4, radius=0.11, zorder=3)
    ax.text(bx + bw / 2, by1 + bh * 0.68, "WHEN MATCHED", ha="center", va="center",
            fontsize=8.0, fontproperties=FONT_MONO_BOLD, color=TEXT, zorder=4)
    ax.text(bx + bw / 2, by1 + bh * 0.30, "→ UPDATE (id = 100)", ha="center", va="center",
            fontsize=8.2, fontproperties=FONT_BOLD, color=TEXT, zorder=4)

    # Rama 2: NOT MATCHED -> INSERT
    by2 = 2.95
    rounded(ax, bx, by2, bw, bh, BLUE, NAVY, lw=1.4, radius=0.11, zorder=3)
    ax.text(bx + bw / 2, by2 + bh * 0.68, "WHEN NOT MATCHED", ha="center", va="center",
            fontsize=8.0, fontproperties=FONT_MONO_BOLD, color=TEXT, zorder=4)
    ax.text(bx + bw / 2, by2 + bh * 0.30, "→ INSERT (id = 300)", ha="center", va="center",
            fontsize=8.2, fontproperties=FONT_BOLD, color=TEXT, zorder=4)

    # Rama 3: sin cambios en el lote
    by3 = 1.75
    rounded(ax, bx, by3, bw, 0.68, LIGHT_GREY, SOURCE_EDGE, lw=1.1, ls=(0, (3, 2)), radius=0.10, zorder=3)
    ax.text(bx + bw / 2, by3 + 0.34, "sin cambio en lote\n(id = 200 permanece)", ha="center", va="center",
            fontsize=7.7, fontproperties=FONT_REGULAR, color=NOTE_GREY, linespacing=1.2, zorder=4)

    # Flechas desde comparar a las 2 ramas
    ax.annotate("", xy=(bx, by1 + bh / 2), xytext=(mx + mw, my + mh * 0.72),
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.5, mutation_scale=11), zorder=5)
    ax.annotate("", xy=(bx, by2 + bh / 2), xytext=(mx + mw, my + mh * 0.28),
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.5, mutation_scale=11), zorder=5)

    # Derecha: destino final actualizado (ordenadas en paralelo con las 3 ramas: cero cruces)
    t_dest1 = draw_mini_table(
        9.95, 5.05, "destino final: clientes",
        ["id", "country", "state"],
        [
            (["100", "Brasil", "Actualizado"], GREEN, NAVY),
            (["300", "Japan",  "Tokyo"],       BLUE,  NAVY),
            (["200", "Brasil", "RJ"],          LIGHT_GREY, SOURCE_EDGE),
        ],
        hdr_fill=WHITE, hdr_edge=NAVY,
    )

    # Flechas paralelas desde las 3 ramas hacia las 3 filas del destino final
    ax.annotate("", xy=(t_dest1["x"] - 0.05, t_dest1["row_ys"][0]), xytext=(bx + bw, by1 + bh / 2),
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.4, mutation_scale=10), zorder=5)
    ax.annotate("", xy=(t_dest1["x"] - 0.05, t_dest1["row_ys"][1]), xytext=(bx + bw, by2 + bh / 2),
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.4, mutation_scale=10), zorder=5)
    ax.annotate("", xy=(t_dest1["x"] - 0.05, t_dest1["row_ys"][2]), xytext=(bx + bw, by3 + 0.34),
                arrowprops=dict(arrowstyle="-|>", color=SOURCE_EDGE, lw=1.2, ls=(0, (3, 2)), mutation_scale=9), zorder=4)

    # Bloque SQL compacto abajo
    code_block(ax, 0.30, 0.96, [
        "MERGE INTO clientes AS destino USING clientes_cambios AS cambios ON destino.id = cambios.id",
        "WHEN MATCHED THEN UPDATE SET state = cambios.state   WHEN NOT MATCHED THEN INSERT ...;",
    ], fontsize=7.9, pad_x=0.16, pad_y=0.10, line_h=0.22)

    return save(fig, "diagrama_merge_incremental", pad=0.14)


# ===========================================================================
# 11. ROW_NUMBER(), RANK() y DENSE_RANK() con empates
# ===========================================================================

def diagrama_ranking_empates() -> list[Path]:
    W, H = 12.6, 5.7
    fig, ax = new_canvas(W, H)
    title_text(ax, 0.25, H - 0.18,
               "Numeración con empates: diferencia entre ROW_NUMBER(), RANK() y DENSE_RANK().",
               fontsize=12.0)

    code_block(ax, 0.30, H - 0.65, [
        "SELECT name, retail_price,",
        "  ROW_NUMBER() OVER (ORDER BY retail_price DESC) AS rn,",
        "  RANK()       OVER (ORDER BY retail_price DESC) AS rk,",
        "  DENSE_RANK() OVER (ORDER BY retail_price DESC) AS drk  FROM products;",
    ], fontsize=8.2, pad_x=0.16, pad_y=0.10, line_h=0.205)

    cols = [
        ("name",          2.55, True),
        ("retail_price",  1.35, True),
        ("ROW_NUMBER()",  2.15, False),
        ("RANK()",        2.15, False),
        ("DENSE_RANK()",  2.15, False),
    ]
    rows = [
        ("Chaqueta Roble",  "$95.00", "1", "1", "1", "norm"),
        ("Jeans Altamira",  "$80.00", "2", "2", "2", "tie"),
        ("Abrigo Marea",    "$80.00", "3", "2", "2", "tie"),
        ("Suéter Lince",    "$65.00", "4", "4", "3", "after"),
        ("Camisa Pampa",    "$50.00", "5", "5", "4", "norm"),
    ]

    x_start = 0.60
    hdr_y = 3.72
    cxs = []
    xc = x_start
    for cname, cw, is_src in cols:
        cx = xc + cw / 2
        cxs.append((cx, cw, is_src))
        rounded(ax, xc, hdr_y - 0.22, cw, 0.44,
                SOURCE_FILL if is_src else WHITE, SOURCE_EDGE if is_src else NAVY, lw=1.4, radius=0.09, zorder=3)
        ax.text(cx, hdr_y, cname, ha="center", va="center",
                fontsize=8.6, fontproperties=FONT_MONO_BOLD, zorder=4)
        xc += cw + 0.14

    ys = stack_y(3.38, len(rows), size=0.40, gap=0.10)
    for r_i, (nm, pr, rn, rk, drk, kind) in enumerate(rows):
        cy = ys[r_i]
        vals = [nm, pr, rn, rk, drk]
        for c_i, ((cx, cw, is_src), val) in enumerate(zip(cxs, vals)):
            if kind == "tie":
                fill = YELLOW
                edge = NAVY
            elif kind == "after" and c_i == 3:
                fill, edge = PALE_RED, CRIMSON
            elif kind == "after" and c_i == 4:
                fill, edge = GREEN, NAVY
            else:
                fill, edge = WHITE, SOURCE_EDGE if is_src else NAVY
            rounded(ax, cx - cw / 2, cy - 0.20, cw, 0.40, fill, edge, lw=1.25, radius=0.08, zorder=3)
            ax.text(cx, cy, val, ha="center", va="center",
                    fontsize=8.8 if c_i >= 2 else 8.4,
                    fontproperties=FONT_BOLD,
                    color=CRIMSON if (kind == "after" and c_i == 3) else TEXT, zorder=4)

    # Llave señalando el empate a la derecha de la tabla
    rx_brace = x_start + sum(c[1] for c in cols) + 4 * 0.14 + 0.10
    tip_x, tip_y = curly_brace(ax, rx_brace, ys[2] - 0.16, ys[1] + 0.16, depth=0.15, color=NAVY_DARK, lw=1.6)
    ax.text(tip_x + 0.10, tip_y, "empate\n($80.00)", ha="left", va="center",
            fontsize=8.3, fontproperties=FONT_BOLD, color=NAVY_DARK)

    # Tarjetas explicativas debajo de cada columna de numeración
    notes = [
        (cxs[2][0], cxs[2][1], WHITE, NAVY,    "Numeración única\n1, 2, 3, 4, 5"),
        (cxs[3][0], cxs[3][1], PALE_RED, CRIMSON, "Mismo número y salta el 3\n1, 2, 2, 4, 5"),
        (cxs[4][0], cxs[4][1], GREEN, NAVY,    "Mismo número sin saltos\n1, 2, 2, 3, 4"),
    ]
    for cx, cw, nf, ne, ntxt in notes:
        rounded(ax, cx - cw / 2, 0.25, cw, 0.62, nf, ne, lw=1.15, radius=0.09, zorder=3)
        ax.text(cx, 0.56, ntxt, ha="center", va="center", fontsize=7.9, fontproperties=FONT_BOLD,
                color=CRIMSON if ne == CRIMSON else TEXT, linespacing=1.22, zorder=4)

    return save(fig, "diagrama_ranking_empates", pad=0.14)


# ===========================================================================
# 12. CTE (WITH) en cascada vs. subconsulta anidada
# ===========================================================================

def diagrama_cte_vs_subconsulta() -> list[Path]:
    W, H = 13.4, 6.25
    fig, ax = new_canvas(W, H)
    title_text(ax, 0.25, H - 0.18,
               "CTE (WITH) en cascada frente a subconsulta anidada: misma consulta, distinta legibilidad.",
               fontsize=11.8)

    div_x = 6.65
    ax.plot([div_x, div_x], [0.35, H - 0.65], color=GREY_EDGE, lw=1.2, ls=(0, (4, 3)), zorder=1)

    # ---------- IZQUIERDA: SUBCONSULTA ANIDADA ----------
    ax.text(0.30, H - 0.68, "Subconsulta anidada · se lee de adentro hacia afuera",
            ha="left", va="top", fontsize=10.1, fontproperties=FONT_BOLD, color=NAVY_DARK)

    # Caja exterior (3)
    rounded(ax, 0.30, 1.05, 6.00, 4.05, LIGHT_GREY, NAVY, lw=1.5, radius=0.14, zorder=2)
    ax.text(0.50, 4.86, "3. Consulta externa: SELECT category, ventas WHERE ventas > (...)",
            ha="left", va="center", fontsize=8.4, fontproperties=FONT_BOLD, color=NAVY_DARK, zorder=4)

    # Caja media superior (FROM)
    rounded(ax, 0.60, 3.55, 5.40, 1.06, BLUE, NAVY, lw=1.3, radius=0.11, zorder=3)
    ax.text(0.80, 4.40, "1a. Subconsulta en FROM (ventas por categoría)", ha="left", va="center",
            fontsize=8.3, fontproperties=FONT_BOLD, zorder=4)
    ax.text(0.80, 3.95, "SELECT p.category, SUM(oi.sale_price) AS ventas\nFROM order_items JOIN products ... GROUP BY p.category",
            ha="left", va="center", fontsize=7.2, fontproperties=FONT_MONO, color=TEXT, linespacing=1.25, zorder=4)

    # Caja media inferior (WHERE AVG)
    rounded(ax, 0.60, 1.32, 5.40, 2.10, YELLOW, NAVY, lw=1.3, radius=0.11, zorder=3)
    ax.text(0.80, 3.18, "2. Subconsulta en WHERE: SELECT AVG(ventas) FROM (...)", ha="left", va="center",
            fontsize=8.3, fontproperties=FONT_BOLD, zorder=4)

    # Caja más interna (repite 1a!)
    rounded(ax, 0.92, 1.56, 4.76, 1.28, PALE_RED, CRIMSON, lw=1.35, ls=(0, (4, 2)), radius=0.10, zorder=4)
    ax.text(1.12, 2.58, "1b. Subconsulta interna (¡repite el mismo cálculo!)", ha="left", va="center",
            fontsize=8.2, fontproperties=FONT_BOLD, color=CRIMSON, zorder=5)
    ax.text(1.12, 2.14, "SELECT p.category, SUM(oi.sale_price) AS ventas\nFROM order_items JOIN products ... GROUP BY p.category",
            ha="left", va="center", fontsize=7.2, fontproperties=FONT_MONO, color=TEXT, linespacing=1.25, zorder=5)

    ax.text(0.30, 0.72,
            "• El ojo salta de adentro hacia afuera (1 → 2 → 3).\n"
            "• Si el cálculo se necesita dos veces, hay que duplicarlo.",
            ha="left", va="top", fontsize=8.2, fontproperties=FONT_REGULAR, color=NOTE_GREY, linespacing=1.3)

    # ---------- DERECHA: CTE EN CASCADA ----------
    rx = 7.00
    ax.text(rx, H - 0.68, "CTE con WITH · flujo secuencial de arriba hacia abajo",
            ha="left", va="top", fontsize=10.1, fontproperties=FONT_BOLD, color=NAVY_DARK)

    # Bloque 1: cte_1
    rounded(ax, rx, 4.02, 6.05, 1.08, BLUE, NAVY, lw=1.45, radius=0.12, zorder=3)
    ax.text(rx + 0.20, 4.84, "1. WITH ventas_cat AS (...)", ha="left", va="center",
            fontsize=8.8, fontproperties=FONT_MONO_BOLD, color=TEXT, zorder=4)
    ax.text(rx + 0.20, 4.38, "Calcula ventas por categoría una sola vez.\nProduce una tabla temporal con nombre: ventas_cat.",
            ha="left", va="center", fontsize=8.0, fontproperties=FONT_REGULAR, color=TEXT, linespacing=1.22, zorder=4)

    # Flecha 1 -> 2
    ax.annotate("", xy=(rx + 3.02, 3.62), xytext=(rx + 3.02, 4.02),
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.7, mutation_scale=12), zorder=5)

    # Bloque 2: cte_2
    rounded(ax, rx, 2.54, 6.05, 1.08, YELLOW, NAVY, lw=1.45, radius=0.12, zorder=3)
    ax.text(rx + 0.20, 3.36, "2. promedio AS (SELECT AVG(ventas) FROM ventas_cat)", ha="left", va="center",
            fontsize=8.3, fontproperties=FONT_MONO_BOLD, color=TEXT, zorder=4)
    ax.text(rx + 0.20, 2.90, "Reutiliza ventas_cat sin repetir el JOIN ni el GROUP BY.\nProduce una fila con el promedio global.",
            ha="left", va="center", fontsize=8.0, fontproperties=FONT_REGULAR, color=TEXT, linespacing=1.22, zorder=4)

    # Flecha 2 -> 3
    ax.annotate("", xy=(rx + 3.02, 2.14), xytext=(rx + 3.02, 2.54),
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.7, mutation_scale=12), zorder=5)

    # Bloque 3: SELECT final
    rounded(ax, rx, 1.05, 6.05, 1.09, GREEN, NAVY, lw=1.5, radius=0.12, zorder=3)
    ax.text(rx + 0.20, 1.88, "3. SELECT * FROM ventas_cat WHERE ventas > (SELECT avg FROM promedio)", ha="left", va="center",
            fontsize=7.2, fontproperties=FONT_MONO_BOLD, color=TEXT, zorder=4)
    ax.text(rx + 0.20, 1.42, "Consulta final limpia: lee ambos bloques previos por su nombre.",
            ha="left", va="center", fontsize=8.1, fontproperties=FONT_REGULAR, color=TEXT, zorder=4)

    ax.text(rx, 0.72,
            "• Cada bloque tiene un nombre claro y se lee en orden natural (1 → 2 → 3).\n"
            "• El cálculo de ventas por categoría se escribe una sola vez.",
            ha="left", va="top", fontsize=8.2, fontproperties=FONT_REGULAR, color=NOTE_GREY, linespacing=1.3)

    return save(fig, "diagrama_cte_vs_subconsulta", pad=0.14)


# ===========================================================================
# 13. UNION ALL vs. UNION DISTINCT
# ===========================================================================

def diagrama_union_all_vs_distinct() -> list[Path]:
    W, H = 13.0, 5.8
    fig, ax = new_canvas(W, H)
    title_text(ax, 0.25, H - 0.18,
               "UNION ALL apila todas las filas; UNION DISTINCT elimina las filas duplicadas.",
               fontsize=12.0)

    def mini_set_table(x, y_top, title, rows, hdr_fill=SOURCE_FILL, hdr_edge=SOURCE_EDGE):
        w1, w2 = 0.90, 1.75
        tw = w1 + w2 + 0.08
        rounded(ax, x, y_top - 0.38, tw, 0.38, hdr_fill, hdr_edge, lw=1.35, radius=0.09, zorder=3)
        ax.text(x + tw / 2, y_top - 0.19, title, ha="center", va="center", fontsize=8.8, fontproperties=FONT_BOLD, zorder=4)
        cy_h = y_top - 0.60
        for cx, cw, htxt in ((x + w1 / 2, w1, "order_id"), (x + w1 + 0.08 + w2 / 2, w2, "evento")):
            rounded(ax, cx - cw / 2, cy_h - 0.14, cw, 0.28, LIGHT_GREY, SOURCE_EDGE, lw=0.95, radius=0.06, zorder=3)
            ax.text(cx, cy_h, htxt, ha="center", va="center", fontsize=7.6, fontproperties=FONT_MONO_BOLD, zorder=4)
        ry = cy_h - 0.20
        for item in rows:
            cy = ry - 0.18
            if item == "GHOST":
                ghost_pill(ax, x + tw / 2, cy, tw, mark="×  duplicado eliminado (102 · enviada)")
            else:
                v1, v2, fill, edge = item
                rounded(ax, x, cy - 0.17, w1, 0.34, fill, edge, lw=1.15, radius=0.07, zorder=3)
                ax.text(x + w1 / 2, cy, v1, ha="center", va="center", fontsize=8.2, fontproperties=FONT_BOLD, zorder=4)
                rounded(ax, x + w1 + 0.08, cy - 0.17, w2, 0.34, fill, edge, lw=1.15, radius=0.07, zorder=3)
                ax.text(x + w1 + 0.08 + w2 / 2, cy, v2, ha="center", va="center", fontsize=8.2, fontproperties=FONT_BOLD, zorder=4)
            ry -= 0.41
        return dict(x=x, x_right=x + tw, y_mid=(y_top + ry) / 2, y_bot=ry)

    # Izquierda: Consulta A y Consulta B
    ta = mini_set_table(0.35, 5.05, "Consulta A (lote 1)", [
        ("101", "creada",  WHITE,  NAVY),
        ("102", "enviada", YELLOW, NAVY),
    ])
    tb = mini_set_table(0.35, 2.75, "Consulta B (lote 2)", [
        ("102", "enviada", YELLOW, NAVY),
        ("103", "entregada", WHITE, NAVY),
    ])
    ax.text(1.72, 0.95, "Mismo número de columnas\ny tipos compatibles", ha="center", va="center",
            fontsize=8.0, fontproperties=FONT_REGULAR, color=NOTE_GREY, linespacing=1.2)

    # Etiquetas de operador en el centro
    ax.annotate("", xy=(5.15, 4.35), xytext=(ta["x_right"] + 0.15, 3.80),
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.6, mutation_scale=12), zorder=5)
    ax.annotate("", xy=(5.15, 4.20), xytext=(tb["x_right"] + 0.15, 2.30),
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.6, mutation_scale=12), zorder=5)

    # Flechas hacia UNION DISTINCT
    ax.annotate("", xy=(5.15, 1.85), xytext=(ta["x_right"] + 0.15, 3.55),
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.6, mutation_scale=12), zorder=5)
    ax.annotate("", xy=(5.15, 1.70), xytext=(tb["x_right"] + 0.15, 2.05),
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.6, mutation_scale=12), zorder=5)

    # Cajas de operación
    rounded(ax, 5.20, 3.88, 2.15, 0.72, BLUE, NAVY, lw=1.45, radius=0.11, zorder=3)
    ax.text(6.275, 4.36, "UNION ALL", ha="center", va="center", fontsize=9.2, fontproperties=FONT_MONO_BOLD, zorder=4)
    ax.text(6.275, 4.06, "conserva todo", ha="center", va="center", fontsize=7.9, fontproperties=FONT_REGULAR, zorder=4)

    rounded(ax, 5.20, 1.38, 2.15, 0.72, GREEN, NAVY, lw=1.45, radius=0.11, zorder=3)
    ax.text(6.275, 1.86, "UNION DISTINCT", ha="center", va="center", fontsize=8.8, fontproperties=FONT_MONO_BOLD, zorder=4)
    ax.text(6.275, 1.56, "deduplica", ha="center", va="center", fontsize=7.9, fontproperties=FONT_REGULAR, zorder=4)

    short_arrow(ax, 7.35, 7.95, 4.24, color=NAVY, lw=1.6)
    short_arrow(ax, 7.35, 7.95, 1.74, color=NAVY, lw=1.6)

    # Derecha arriba: Resultado UNION ALL (4 filas)
    mini_set_table(8.05, 5.25, "Resultado · 4 filas", [
        ("101", "creada",    WHITE,  NAVY),
        ("102", "enviada",   YELLOW, NAVY),
        ("102", "enviada",   YELLOW, NAVY),
        ("103", "entregada", WHITE,  NAVY),
    ], hdr_fill=WHITE, hdr_edge=NAVY)
    ax.text(10.95, 4.22, "duplicado\nconservado\n(más rápido)", ha="left", va="center",
            fontsize=8.0, fontproperties=FONT_BOLD, color=NAVY_DARK, linespacing=1.22)

    # Derecha abajo: Resultado UNION DISTINCT (3 filas + fantasma)
    mini_set_table(8.05, 2.70, "Resultado · 3 filas", [
        ("101", "creada",    WHITE,  NAVY),
        ("102", "enviada",   YELLOW, NAVY),
        "GHOST",
        ("103", "entregada", WHITE,  NAVY),
    ], hdr_fill=WHITE, hdr_edge=NAVY)
    ax.text(10.95, 1.65, "solo queda\nuna copia\núnica", ha="left", va="center",
            fontsize=8.0, fontproperties=FONT_BOLD, color="#2E7D32", linespacing=1.22)

    return save(fig, "diagrama_union_all_vs_distinct", pad=0.14)


# ===========================================================================
# 14. Filtrado con NULL (= NULL vs. IS NULL y COALESCE)
# ===========================================================================

def diagrama_filtrado_null() -> list[Path]:
    W, H = 13.4, 5.8
    fig, ax = new_canvas(W, H)
    title_text(ax, 0.25, H - 0.18,
               "Valores NULL: = NULL devuelve vacío; IS NULL encuentra ausencias y COALESCE las sustituye.",
               fontsize=11.7)

    # Izquierda: tabla origen products
    tx = 0.30
    w1, w2, w3 = 0.62, 1.18, 1.02
    tw = w1 + w2 + w3 + 0.12
    rounded(ax, tx, 4.28, tw, 0.44, SOURCE_FILL, SOURCE_EDGE, lw=1.4, radius=0.10, zorder=3)
    ax.text(tx + tw / 2, 4.50, "FROM products", ha="center", va="center", fontsize=9.0, fontproperties=FONT_MONO_BOLD, zorder=4)
    cxs = [tx + w1 / 2, tx + w1 + 0.06 + w2 / 2, tx + w1 + w2 + 0.12 + w3 / 2]
    cws = [w1, w2, w3]
    for cx, cw, htxt in zip(cxs, cws, ["id", "name", "brand"]):
        rounded(ax, cx - cw / 2, 3.88, cw, 0.30, LIGHT_GREY, SOURCE_EDGE, lw=0.95, radius=0.06, zorder=3)
        ax.text(cx, 4.03, htxt, ha="center", va="center", fontsize=7.8, fontproperties=FONT_MONO_BOLD, zorder=4)

    src_rows = [
        ("10", "Camisa",  "Roble", False),
        ("11", "Gorra",   "NULL",  True),
        ("12", "Bufanda", "Marea", False),
    ]
    ys = stack_y(3.78, 3, size=0.40, gap=0.12)
    for r_i, (rid, rnm, rbr, is_n) in enumerate(src_rows):
        cy = ys[r_i]
        for c_i, (cx, cw, val) in enumerate(zip(cxs, cws, [rid, rnm, rbr])):
            fill = YELLOW if is_n else WHITE
            edge = CRIMSON if (is_n and c_i == 2) else SOURCE_EDGE
            rounded(ax, cx - cw / 2, cy - 0.20, cw, 0.40, fill, edge, lw=1.25 if is_n else 1.0, radius=0.07, zorder=3)
            ax.text(cx, cy, val, ha="center", va="center",
                    fontsize=8.3,
                    fontproperties=FONT_MONO_BOLD if (is_n and c_i == 2) else FONT_BOLD,
                    color=CRIMSON if (is_n and c_i == 2) else TEXT, zorder=4)

    # Dos caminos paralelos saliendo de la fila id=11 (NULL)
    x_src_r = tx + tw + 0.08
    # Camino superior: WHERE brand = NULL (incorrecto)
    ax.annotate("", xy=(4.05, 4.28), xytext=(x_src_r, ys[1] + 0.08),
                arrowprops=dict(arrowstyle="-|>", color=CRIMSON, lw=1.6, mutation_scale=11), zorder=5)
    rounded(ax, 4.10, 3.72, 3.35, 1.12, PALE_RED, CRIMSON, lw=1.5, radius=0.12, zorder=3)
    ax.text(5.775, 4.55, "WHERE brand = NULL", ha="center", va="center",
            fontsize=9.0, fontproperties=FONT_MONO_BOLD, color=CRIMSON, zorder=4)
    ax.text(5.775, 4.12, "NULL = NULL → UNKNOWN\n(no es TRUE; descarta toda fila)", ha="center", va="center",
            fontsize=8.0, fontproperties=FONT_REGULAR, color=TEXT, linespacing=1.22, zorder=4)

    short_arrow(ax, 7.45, 8.20, 4.28, color=CRIMSON, lw=1.6)
    rounded(ax, 8.25, 3.72, 4.80, 1.12, WHITE, CRIMSON, lw=1.4, ls=(0, (4, 2.5)), radius=0.12, zorder=3)
    ax.text(10.65, 4.44, "Resultado: 0 filas (vacío)", ha="center", va="center",
            fontsize=9.4, fontproperties=FONT_BOLD, color=CRIMSON, zorder=4)
    ax.text(10.65, 4.04, "Error frecuente: parece que no hay productos sin marca.", ha="center", va="center",
            fontsize=8.0, fontproperties=FONT_REGULAR, color=NOTE_GREY, zorder=4)

    # Camino inferior: WHERE brand IS NULL -> COALESCE
    ax.annotate("", xy=(4.05, 2.02), xytext=(x_src_r, ys[1] - 0.08),
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.6, mutation_scale=11), zorder=5)
    rounded(ax, 4.10, 1.46, 3.35, 1.12, BLUE, NAVY, lw=1.5, radius=0.12, zorder=3)
    ax.text(5.775, 2.29, "WHERE brand IS NULL", ha="center", va="center",
            fontsize=9.0, fontproperties=FONT_MONO_BOLD, color=TEXT, zorder=4)
    ax.text(5.775, 1.86, "Comprueba ausencia de valor\n→ fila id = 11 (Gorra) SÍ pasa", ha="center", va="center",
            fontsize=8.0, fontproperties=FONT_REGULAR, color=TEXT, linespacing=1.22, zorder=4)

    short_arrow(ax, 7.45, 8.20, 2.02, color=NAVY, lw=1.6)
    rounded(ax, 8.25, 1.46, 4.80, 1.12, GREEN, NAVY, lw=1.5, radius=0.12, zorder=3)
    ax.text(10.65, 2.29, "COALESCE(brand, 'Sin marca')", ha="center", va="center",
            fontsize=8.8, fontproperties=FONT_MONO_BOLD, color=TEXT, zorder=4)
    ax.text(10.65, 1.84, "Resultado:  id = 11  |  Gorra  |  'Sin marca'", ha="center", va="center",
            fontsize=8.6, fontproperties=FONT_BOLD, color=TEXT, zorder=4)

    # Nota inferior
    rounded(ax, 0.30, 0.28, 12.75, 0.72, LIGHT_GREY, "#D5DCE3", lw=1.0, radius=0.10, zorder=1.5)
    ax.text(6.675, 0.64,
            "Regla: NULL representa ausencia de valor (desconocido). Usa siempre IS NULL / IS NOT NULL para filtrar y COALESCE() para dar un valor por omisión.",
            ha="center", va="center", fontsize=8.3, fontproperties=FONT_REGULAR, color=NAVY_DARK, zorder=4)

    return save(fig, "diagrama_filtrado_null", pad=0.14)


# ===========================================================================
# 15. OLTP vs. OLAP (acceso por fila vs. barrido por columna)
# ===========================================================================

def diagrama_oltp_vs_olap() -> list[Path]:
    W, H = 13.4, 5.9
    fig, ax = new_canvas(W, H)
    title_text(ax, 0.25, H - 0.18,
               "OLTP frente a OLAP: acceso por fila para operar vs. barrido por columna para analizar.",
               fontsize=11.8)

    div_x = 6.70
    ax.plot([div_x, div_x], [0.35, H - 0.65], color=GREY_EDGE, lw=1.2, ls=(0, (4, 3)), zorder=1)

    tbl_hdrs = ["order_id", "user_id", "country", "total"]
    tbl_rows = [
        ("1041", "218", "Brasil", "$89"),
        ("1042", "504", "México", "$140"),
        ("1043", "112", "Japan",  "$65"),
        ("1044", "309", "Brasil", "$120"),
        ("1045", "415", "México", "$95"),
    ]
    cws = [1.05, 0.95, 1.05, 0.95]

    def draw_grid(x0, y_top, mode):
        hdr_y = y_top
        cxs = []
        xc = x0
        for cw, htxt in zip(cws, tbl_hdrs):
            cx = xc + cw / 2
            cxs.append((cx, cw))
            hl_col = (mode == "olap" and htxt == "total")
            rounded(ax, xc, hdr_y - 0.18, cw, 0.36,
                    GREEN if hl_col else SOURCE_FILL, NAVY if hl_col else SOURCE_EDGE, lw=1.25, radius=0.07, zorder=3)
            ax.text(cx, hdr_y, htxt, ha="center", va="center", fontsize=8.0, fontproperties=FONT_MONO_BOLD, zorder=4)
            xc += cw + 0.08
        ys = stack_y(hdr_y - 0.26, len(tbl_rows), size=0.38, gap=0.08)
        for r_i, rvals in enumerate(tbl_rows):
            cy = ys[r_i]
            for c_i, ((cx, cw), val) in enumerate(zip(cxs, rvals)):
                if mode == "oltp" and r_i == 1:
                    fill, edge, lw = BLUE, NAVY, 1.4
                elif mode == "olap" and c_i == 3:
                    fill, edge, lw = GREEN, NAVY, 1.4
                else:
                    fill, edge, lw = WHITE, FAINT, 0.95
                rounded(ax, cx - cw / 2, cy - 0.19, cw, 0.38, fill, edge, lw=lw, radius=0.07, zorder=3)
                ax.text(cx, cy, val, ha="center", va="center", fontsize=8.2,
                        fontproperties=FONT_BOLD if lw > 1.0 else FONT_REGULAR,
                        color=TEXT if lw > 1.0 else NOTE_GREY, zorder=4)
        return cxs, ys

    # ---------- IZQUIERDA: OLTP ----------
    ax.text(0.30, H - 0.68, "OLTP · Procesamiento transaccional (por fila)",
            ha="left", va="top", fontsize=10.3, fontproperties=FONT_BOLD, color=NAVY_DARK)
    cxs_l, ys_l = draw_grid(0.55, 4.55, "oltp")
    # Marco punteado horizontal sobre la fila 1042
    dashed_box(ax, 0.45, ys_l[1] - 0.24, sum(cws) + 3 * 0.08 + 0.20, 0.48, radius=0.10)
    # Etiqueta a la derecha de la fila
    short_arrow(ax, 0.55 + sum(cws) + 3 * 0.08 + 0.14, 5.20, ys_l[1], color=NAVY, lw=1.5)
    ax.text(5.28, ys_l[1], "1 fila\ncompleta", ha="left", va="center",
            fontsize=8.3, fontproperties=FONT_BOLD, color=NAVY_DARK)

    rounded(ax, 0.30, 0.38, 6.05, 1.32, LIGHT_GREY, "#D5DCE3", lw=1.0, radius=0.12, zorder=1.5)
    ax.text(0.50, 1.50,
            "• Lee o escribe pocas filas completas a la vez.\n"
            "• Ej.: registrar una compra o consultar la orden 1042.\n"
            "• Datos normalizados; alta concurrencia (PostgreSQL, MySQL).",
            ha="left", va="top", fontsize=8.2, fontproperties=FONT_REGULAR, color=TEXT, linespacing=1.35, zorder=4)

    # ---------- DERECHA: OLAP ----------
    rx0 = 7.00
    ax.text(rx0, H - 0.68, "OLAP · Procesamiento analítico (por columna)",
            ha="left", va="top", fontsize=10.3, fontproperties=FONT_BOLD, color=NAVY_DARK)
    cxs_r, ys_r = draw_grid(7.25, 4.55, "olap")
    # Marco punteado vertical sobre la columna total
    tx_col = cxs_r[3][0]
    dashed_box(ax, tx_col - cws[3] / 2 - 0.07, ys_r[-1] - 0.24, cws[3] + 0.14,
               (ys_r[0] + 0.24) - (ys_r[-1] - 0.24), radius=0.10)
    # Flecha hacia caja SUM(total)
    short_arrow(ax, tx_col + cws[3] / 2 + 0.10, 12.15, ys_r[2], color=NAVY, lw=1.5)
    rounded(ax, 12.20, ys_r[2] - 0.42, 1.00, 0.84, GREEN, NAVY, lw=1.4, radius=0.10, zorder=3)
    ax.text(12.70, ys_r[2] + 0.14, "SUM", ha="center", va="center", fontsize=8.3, fontproperties=FONT_MONO_BOLD, zorder=4)
    ax.text(12.70, ys_r[2] - 0.16, "$509", ha="center", va="center", fontsize=9.2, fontproperties=FONT_BOLD, zorder=4)

    rounded(ax, rx0, 0.38, 6.10, 1.32, LIGHT_GREY, "#D5DCE3", lw=1.0, radius=0.12, zorder=1.5)
    ax.text(rx0 + 0.20, 1.50,
            "• Recorre solo las columnas necesarias en millones de filas.\n"
            "• Ej.: SUM(total) por mes, país o categoría de producto.\n"
            "• Almacenamiento columnar (DuckDB, BigQuery, Snowflake).",
            ha="left", va="top", fontsize=8.2, fontproperties=FONT_REGULAR, color=TEXT, linespacing=1.35, zorder=4)

    return save(fig, "diagrama_oltp_vs_olap", pad=0.14)


# ===========================================================================
# 16. Tabla física (CREATE TABLE ... AS) vs. VIEW
# ===========================================================================

def diagrama_tabla_vs_vista() -> list[Path]:
    W, H = 13.4, 5.9
    fig, ax = new_canvas(W, H)
    title_text(ax, 0.25, H - 0.18,
               "CREATE TABLE ... AS guarda una foto congelada; CREATE VIEW ejecuta la consulta en vivo.",
               fontsize=11.8)

    # Izquierda: tabla base users + evento INSERT posterior
    rounded(ax, 0.30, 3.15, 2.85, 1.75, SOURCE_FILL, SOURCE_EDGE, lw=1.45, radius=0.12, zorder=2)
    ax.text(1.725, 4.62, "Tabla base: users", ha="center", va="center", fontsize=9.4, fontproperties=FONT_MONO_BOLD, zorder=4)
    rounded(ax, 0.55, 3.92, 2.35, 0.42, WHITE, SOURCE_EDGE, lw=1.1, radius=0.07, zorder=3)
    ax.text(1.725, 4.13, "t = 0 · Brasil: 420", ha="center", va="center", fontsize=8.5, fontproperties=FONT_BOLD, zorder=4)
    rounded(ax, 0.55, 3.35, 2.35, 0.42, GREEN, NAVY, lw=1.25, radius=0.07, zorder=3)
    ax.text(1.725, 3.56, "t = 1 · Brasil: 421", ha="center", va="center", fontsize=8.5, fontproperties=FONT_BOLD, zorder=4)

    # Caja de evento INSERT debajo de users
    rounded(ax, 0.30, 1.65, 2.85, 0.92, BLUE, NAVY, lw=1.35, radius=0.11, zorder=2)
    ax.text(1.725, 2.28, "INSERT INTO users ...", ha="center", va="center", fontsize=8.3, fontproperties=FONT_MONO_BOLD, zorder=4)
    ax.text(1.725, 1.92, "Llega 1 cliente nuevo\nde Brasil (t = 1)", ha="center", va="center", fontsize=8.0, fontproperties=FONT_REGULAR, linespacing=1.2, zorder=4)
    ax.annotate("", xy=(1.725, 3.15), xytext=(1.725, 2.57),
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.5, mutation_scale=11), zorder=5)

    # ---------- CARRIL SUPERIOR: TABLA FÍSICA (CTAS) ----------
    # Flecha desde t=0 hacia CTAS
    ax.annotate("", xy=(4.05, 4.45), xytext=(3.15, 4.25),
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.6, mutation_scale=11), zorder=5)
    ax.text(3.60, 4.62, "en t = 0", ha="center", va="center", fontsize=7.8, fontproperties=FONT_BOLD, color=NAVY_DARK)

    rounded(ax, 4.10, 3.45, 4.55, 1.65, YELLOW, NAVY, lw=1.5, radius=0.12, zorder=2)
    ax.text(6.375, 4.82, "Tabla física · CREATE TABLE ... AS", ha="center", va="center",
            fontsize=9.3, fontproperties=FONT_BOLD, color=NAVY_DARK, zorder=4)
    ax.text(6.375, 4.35, "Guarda una copia propia en disco (foto congelada).", ha="center", va="center",
            fontsize=8.2, fontproperties=FONT_REGULAR, color=TEXT, zorder=4)
    rounded(ax, 4.65, 3.65, 3.45, 0.44, WHITE, NAVY, lw=1.15, radius=0.07, zorder=3)
    ax.text(6.375, 3.87, "Datos guardados:  Brasil = 420", ha="center", va="center",
            fontsize=8.6, fontproperties=FONT_BOLD, zorder=4)

    short_arrow(ax, 8.65, 9.35, 4.28, color=NAVY, lw=1.6)
    rounded(ax, 9.40, 3.55, 3.70, 1.45, WHITE, NAVY, lw=1.35, radius=0.12, zorder=2)
    ax.text(11.25, 4.72, "SELECT en t = 1", ha="center", va="center", fontsize=8.6, fontproperties=FONT_MONO_BOLD, color=NAVY_DARK, zorder=4)
    rounded(ax, 10.05, 4.10, 2.40, 0.40, YELLOW, NAVY, lw=1.2, radius=0.07, zorder=3)
    ax.text(11.25, 4.30, "Brasil: 420", ha="center", va="center", fontsize=9.2, fontproperties=FONT_BOLD, zorder=4)
    ax.text(11.25, 3.80, "No ve el INSERT hasta recargar.", ha="center", va="center",
            fontsize=7.9, fontproperties=FONT_REGULAR, color=CRIMSON, zorder=4)

    # ---------- CARRIL INFERIOR: VISTA (VIEW) ----------
    ax.annotate("", xy=(4.05, 2.15), xytext=(3.15, 3.50),
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.6, ls=(0, (4, 2.5)), mutation_scale=11), zorder=5)
    ax.text(3.62, 3.05, "consulta\nen vivo", ha="left", va="center", fontsize=7.6, fontproperties=FONT_BOLD, color=NAVY_DARK)

    rounded(ax, 4.10, 1.25, 4.55, 1.65, WHITE, NAVY, lw=1.5, ls=(0, (4.5, 2.5)), radius=0.12, zorder=2)
    ax.text(6.375, 2.62, "Vista · CREATE VIEW", ha="center", va="center",
            fontsize=9.3, fontproperties=FONT_BOLD, color=NAVY_DARK, zorder=4)
    ax.text(6.375, 2.15, "No guarda filas: guarda solo la definición SQL.", ha="center", va="center",
            fontsize=8.2, fontproperties=FONT_REGULAR, color=TEXT, zorder=4)
    rounded(ax, 4.55, 1.45, 3.65, 0.44, LIGHT_GREY, SOURCE_EDGE, lw=1.05, radius=0.07, zorder=3)
    ax.text(6.375, 1.67, "SELECT country, COUNT(*) FROM users ...", ha="center", va="center",
            fontsize=7.8, fontproperties=FONT_MONO, zorder=4)

    short_arrow(ax, 8.65, 9.35, 2.08, color=NAVY, lw=1.6)
    rounded(ax, 9.40, 1.35, 3.70, 1.45, WHITE, NAVY, lw=1.35, radius=0.12, zorder=2)
    ax.text(11.25, 2.52, "SELECT en t = 1", ha="center", va="center", fontsize=8.6, fontproperties=FONT_MONO_BOLD, color=NAVY_DARK, zorder=4)
    rounded(ax, 10.05, 1.90, 2.40, 0.40, GREEN, NAVY, lw=1.2, radius=0.07, zorder=3)
    ax.text(11.25, 2.10, "Brasil: 421", ha="center", va="center", fontsize=9.2, fontproperties=FONT_BOLD, zorder=4)
    ax.text(11.25, 1.60, "Siempre refleja los datos actuales.", ha="center", va="center",
            fontsize=7.9, fontproperties=FONT_REGULAR, color="#2E7D32", zorder=4)

    # Nota inferior comparativa
    rounded(ax, 0.30, 0.25, 12.80, 0.65, LIGHT_GREY, "#D5DCE3", lw=1.0, radius=0.10, zorder=1.5)
    ax.text(6.70, 0.575,
            "Tabla física (CTAS): rápida al consultar, ocupa espacio, requiere recarga.   ·   Vista (VIEW): sin copia en disco, siempre actualizada, recalcula en cada lectura.",
            ha="center", va="center", fontsize=8.2, fontproperties=FONT_REGULAR, color=NAVY_DARK, zorder=4)

    return save(fig, "diagrama_tabla_vs_vista", pad=0.14)


# ===========================================================================
# Main
# ===========================================================================

def main() -> None:
    generators = [
        diagrama_orden_logico,
        diagrama_where_having,
        diagrama_join_duplicacion,
        diagrama_ventana_group_by,
        diagrama_algebra_relacional,
        diagrama_join_venn,
        diagrama_esquema_thelook,
        diagrama_ventana_frame_lag_lead,
        diagrama_denormalizacion,
        diagrama_merge_incremental,
        diagrama_ranking_empates,
        diagrama_cte_vs_subconsulta,
        diagrama_union_all_vs_distinct,
        diagrama_filtrado_null,
        diagrama_oltp_vs_olap,
        diagrama_tabla_vs_vista,
    ]
    written: list[Path] = []
    for fn in generators:
        written.extend(fn())
    for path in written:
        print(path)


if __name__ == "__main__":
    main()
