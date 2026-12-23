# "Mac12 System": Sysfont 1.011 (Arne Ekberg, SIL OFL 1.1) z dorysowanymi polskimi literami.
# Uzycie: python3 build.py sysfont.otf wynik.otf   (wymaga fonttools)
import sys

from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

f = TTFont(sys.argv[1])
P = 68.5714
X0 = 50
gs = f.getGlyphSet()
cm = f.getBestCmap()
top = f["CFF "].cff.topDictIndex[0]
order = f.getGlyphOrder()


def add(ch, name, squares, base=None, shift=(0, 0), width=None, extra=()):
    w = width if width is not None else round(gs[cm[ord(base)]].width + shift[0] * P)
    pen = T2CharStringPen(w, gs)
    for b, (dx, dy) in ([(base, shift)] if base else []) + list(extra):
        gs[cm[ord(b)]].draw(TransformPen(pen, (1, 0, 0, 1, dx * P, dy * P)))
    for c, r in squares:
        x, y = X0 + c * P, r * P
        pen.moveTo((x, y))
        pen.lineTo((x, y + P))
        pen.lineTo((x + P, y + P))
        pen.lineTo((x + P, y))
        pen.closePath()
    cs = pen.getCharString(top.Private, top.GlobalSubrs)
    top.CharStrings.charStringsIndex.append(cs)
    top.CharStrings.charStrings[name] = len(top.CharStrings.charStringsIndex) - 1
    if name not in top.charset:
        top.charset.append(name)
    if name not in order:
        order.append(name)
    f["hmtx"][name] = (w, X0)
    for t in f["cmap"].tables:
        if t.isUnicode():
            t.cmap[ord(ch)] = name


lo, up = lambda c: [(c, 8), (c + 1, 9)], lambda c: [(c, 10), (c + 1, 11)]
add("ć", "cacute", lo(2), "c")
add("ń", "nacute", lo(2), "n")
add("ś", "sacute", lo(2), "s")
add("ź", "zacute", lo(2), "z")
add("Ć", "Cacute", up(2), "C")
add("Ń", "Nacute", up(3), "N")
add("Ś", "Sacute", up(2), "S")
add("Ź", "Zacute", up(2), "Z")
add("ż", "zdotaccent", [(2, 8), (3, 8)], "z")
add("Ż", "Zdotaccent", [(2, 10), (3, 10)], "Z")
add("ą", "aogonek", [(4, -1), (5, -2)], "a")
add("ę", "eogonek", [(4, -1), (5, -2)], "e")
add("Ą", "Aogonek", [(4, -1), (5, -2)], "A")
add("Ę", "Eogonek", [(3, -1), (4, -2)], "E")
add("ł", "lslash", [(0, 4), (3, 5)], "l", (1, 0), round(gs["l"].width + 2 * P))
add("Ł", "Lslash", [(0, 4), (3, 5)], "L", (1, 0))
add(
    "„",
    "quotedblbase",
    [],
    None,
    width=round(gs[","].width * 2 - 40) if "," in gs else 434,
    extra=[(",", (0, 0)), (",", (3, 0))],
)
add("–", "endash", [(c, 4) for c in range(6)], width=512)
add(
    "•",
    "bullet",
    [(c, r) for c in range(4) for r in range(2, 6) if not (c in (0, 3) and r in (2, 5))],
    width=374,
)
top.charset = order if top.charset is not order else top.charset
f.setGlyphOrder(order)
f["maxp"].numGlyphs = len(order)
F = "Mac12 System"
for r in list(f["name"].names):
    if r.nameID in (1, 16):
        r.string = F
    elif r.nameID in (3, 4):
        r.string = F + (" Regular 1.0" if r.nameID == 3 else "")
    elif r.nameID == 6:
        r.string = "Mac12System-Regular"
f["name"].setName(
    "SIL Open Font License 1.1. Pochodna Sysfont 1.011 (Arne Ekberg) z polskimi znakami.", 13, 3, 1, 0x409
)
c = f["CFF "].cff
c.fontNames[0] = "Mac12System-Regular"
top.FamilyName = F
top.FullName = F
f.save(sys.argv[2])
