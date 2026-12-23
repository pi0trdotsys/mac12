# Baner README: okno w stylu Platinum, napis czcionka Mac12 System zamieniona na sciezki.
# Uzycie: python3 docs/make-banner.py > docs/banner.svg   (wymaga fonttools)
import os

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
font = TTFont(os.path.join(HERE, "..", "theme", "font", "Mac12System.otf"))
glyphs, cmap = font.getGlyphSet(), font.getBestCmap()


def width(text, px):
    return sum(glyphs[cmap[ord(c)]].width for c in text) * px / 1000


def text(s, x, y, px, fill="#000", anchor="start"):
    if anchor == "middle":
        x -= width(s, px) / 2
    pen, k = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}"), px / 1000
    for c in s:
        g = glyphs[cmap[ord(c)]]
        g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += g.width * k
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"{extra}/>'


def button(x, y, mark):
    return (
        rect(x, y, 28, 28, "#2d2d2d")
        + rect(x + 3, y + 3, 22, 22, "#d5d6d5")
        + f'<path d="{mark}" transform="translate({x} {y})" stroke="#000" stroke-width="3" fill="none"/>'
    )


X, Y, W, H = 90, 48, 1100, 264
o = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="360" viewBox="0 0 1280 360" role="img" aria-label="mac12">',
    '<defs><pattern id="p" width="32" height="32" patternUnits="userSpaceOnUse">',
    rect(0, 0, 32, 32, "#56568f") + rect(0, 2, 16, 12, "#66669f") + rect(18, 0, 12, 16, "#66669f"),
    rect(16, 18, 16, 12, "#66669f") + rect(2, 16, 12, 16, "#66669f") + "</pattern></defs>",
    '<g shape-rendering="crispEdges">',
    rect(0, 0, 1280, 360, "url(#p)"),
    rect(X + 8, Y + 8, W, H, "#000", ' opacity="0.35"'),
    rect(X, Y, W, H, "#000")
    + rect(X + 3, Y + 3, W - 6, H - 6, "#fff")
    + rect(X + 6, Y + 6, W - 9, H - 9, "#ccc"),
    rect(X + 12, Y + 50, W - 24, H - 62, "#000") + rect(X + 15, Y + 53, W - 30, H - 68, "#f4f4f4"),
]
title = "mac12 – MacBook8,1"
half = width(title, 29.17) / 2 + 16
for i in range(6):
    for x0, x1 in ((X + 14, X + W / 2 - half), (X + W / 2 + half, X + W - 118)):
        o.append(
            rect(round(x0), Y + 14 + 5 * i, round(x1 - x0), 2, "#fff")
            + rect(round(x0), Y + 16 + 5 * i, round(x1 - x0), 2, "#777")
        )
o += [
    button(X + W - 108 + 34 * i, Y + 14, m)
    for i, m in enumerate(("M8 14H20", "M9 9H19V19H9Z", "M8 8L20 20M20 8L8 20"))
]
o.append(text(title, X + W / 2, Y + 39, 29.17, anchor="middle"))
o.append(text("mac12", X + 46, Y + 158, 131.25))
o.append(text("Fedora on a 12-inch MacBook, 1999 looks", X + 50, Y + 200, 29.17, "#444"))
o.append(text("keyboard • speakers • camera • Bluetooth • Wi-Fi", X + 50, Y + 234, 21.9, "#63639c"))
# monitor 16x13 pikseli, taki jak ikona menu
C, MX, MY = 14, X + W - 276, Y + 62
for x, y, w, h, c in (
    (0, 0, 16, 10, "#000"),
    (2, 1, 3, 8, "#3D7DD8"),
    (5, 1, 3, 8, "#36A693"),
    (8, 1, 3, 8, "#E8B43A"),
    (11, 1, 3, 8, "#D9603B"),
    (6, 10, 4, 1, "#000"),
    (4, 11, 8, 1, "#000"),
):
    o.append(rect(MX + C * x, MY + C * y, C * w, C * h, c))
o.append("</g></svg>")
print("\n".join(o))
