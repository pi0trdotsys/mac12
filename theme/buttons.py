# Symbole na przyciskach ramki xfwm4 (x, kreska, kwadrat) i przyciski w nieaktywnych oknach.
# Uzycie: python3 buttons.py KATALOG_XFWM4 (swiezo powiekszona ramka PlatiPlus 2x)
import os
import re
import sys

d = sys.argv[1]


def load(n):
    s = re.findall(r'"([^"]*)"', open(os.path.join(d, n), encoding="latin-1").read())
    w, h, c, cpp = map(int, s[0].split())
    assert cpp == 1
    return s[1 : 1 + c], [list(r) for r in s[1 + c :]]


R = range(8, 18)


def box(a, b, n):
    return {
        (x, y)
        for x in range(a, a + n)
        for y in range(b, b + n)
        if min(x - a, y - b, a + n - 1 - x, b + n - 1 - y) < 2
    }


S = {
    "close": {(x + k, y) for x in R for y in R for k in (0, 1) if (x == y or x + y == 25) and x + k < 18},
    "hide": {(x, y) for x in R for y in (12, 13)},
    "maximize": box(8, 8, 10),
    "maximize-toggled": box(8, 11, 7) | {(x, y) for x, y in box(11, 8, 7) if not (x < 15 and y > 10)},
}
base = {"active": load("close-active.xpm"), "pressed": load("close-pressed.xpm")}
base["inactive"] = base["active"]
for name, px in S.items():
    for state, (pal, rows) in base.items():
        ink = {"active": "#000000", "pressed": "#FFFFFF", "inactive": "#8A8A8A"}[state]
        p = [re.sub("#2D2D2D", "#8A8A8A", l) if state == "inactive" else l for l in pal]
        assert not any(l[0] == "s" for l in p)
        out = ["".join("s" if (x, y) in px else c for x, c in enumerate(r)) for y, r in enumerate(rows)]
        lines = [f"{len(rows[0])} {len(rows)} {len(p) + 1} 1"] + p + [f"s\tc {ink}"] + out
        open(os.path.join(d, f"{name}-{state}.xpm"), "w", encoding="latin-1").write(
            "/* XPM */\nstatic char * x[] = {\n" + ",\n".join(f'"{l}"' for l in lines) + "};\n"
        )
