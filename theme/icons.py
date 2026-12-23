# Jednolite ikony zasobnika na siatce 16x16 (SVG). Uzycie: python3 icons.py ~/.icons/NineIcons
import math
import os
import shutil
import sys

out = os.path.join(sys.argv[1], "status", "symbolic")
os.makedirs(out, exist_ok=True)


def save(names, px, dim=()):
    r = lambda s, o: "".join(f'<rect x="{x}" y="{y}" width="1" height="1"{o}/>' for x, y in sorted(s))
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16" shape-rendering="crispEdges">'
        + r(set(dim) - set(px), ' opacity="0.28"')
        + r(set(px), "")
        + "</svg>\n"
    )
    for n in names.split():
        p = os.path.join(out, n + ".svg")
        if os.path.lexists(p):
            os.remove(p)
        open(p, "w").write(svg)


def art(s, ox=0, oy=0):
    return {
        (x + ox, y + oy) for y, l in enumerate(s.strip("\n").split("\n")) for x, c in enumerate(l) if c == "#"
    }


def grow(s):
    return {(x + a, y + b) for x, y in s for a in (-1, 0, 1) for b in (-1, 0, 1)}


def ring(a, b, cx=7.5, cy=13.5, half=47):
    return {
        (x, y)
        for x in range(16)
        for y in range(16)
        if a <= math.hypot(x - cx, y - cy) < b
        and y <= cy
        and abs(math.degrees(math.atan2(x - cx, cy - y))) <= half
    }


W = [ring(0, 1.6, half=180), ring(4, 5.6), ring(7.4, 9), ring(10.8, 12.4)]
allw = set().union(*W)
cross = art("#...#\n.#.#.\n..#..\n.#.#.\n#...#", 11, 10)
for lvl, n, alt in ((0, 1, "none"), (25, 2, "weak"), (50, 2, "ok"), (75, 3, "good"), (100, 4, "excellent")):
    save(
        f"nm-signal-{lvl:02d} nm-signal-{lvl:02d}-secure network-wireless-signal-{alt}-symbolic",
        set().union(*W[:n]),
        allw,
    )
save("nm-device-wireless network-wireless-symbolic network-wireless-connected-symbolic", allw)
save("nm-no-connection network-wireless-offline-symbolic network-offline-symbolic", cross, allw - grow(cross))
eth = art(
    "..######..\n..#....#..\n..#....#..\n..######..\n....##....\n.########.\n.#......#.\n###....###\n###....###",
    3,
    3,
)
save("nm-device-wired network-wired-symbolic", eth)
save("network-wired-disconnected-symbolic", (), eth)
for st in (1, 2, 3):
    for i in range(1, 12):
        save(f"nm-stage{st:02d}-connecting{i:02d}", W[0] | W[1 + (i - 1) % 3], allw)
body = {(x, y) for x in range(1, 14) for y in range(4, 12) if x in (1, 13) or y in (4, 11)} | {
    (14, y) for y in range(6, 10)
}
bolt = art("...#.\n..##.\n.##..\n#####\n..##.\n.##..\n.#...", 5, 4)


def batt(p):
    return body | {(x, y) for x in range(3, 3 + round(9 * p / 100)) for y in range(6, 10)}


def chg(p):
    return (batt(p) - grow(bolt)) | bolt


for p in range(0, 101, 10):
    save(f"battery-level-{p}-symbolic", batt(max(p, 0)))
    save(f"battery-level-{p}-charging-symbolic", chg(p))
save("battery-level-100-charged-symbolic battery-full-charged-symbolic", chg(100))
for n, p in (("empty", 0), ("caution", 10), ("low", 25), ("good", 70), ("full", 100)):
    save(f"battery-{n}-symbolic", batt(p))
    save(f"battery-{n}-charging-symbolic", chg(p))
save("battery-missing-symbolic", (), body)
spk = art("....#\n...##\n#####\n#####\n#####\n#####\n...##\n....#", 1, 4)
V = [
    ring_
    for ring_ in (
        {(8, y) for y in range(6, 10)},
        {(10, y) for y in range(5, 11)} | {(9, 4), (9, 11)},
        {(13, y) for y in range(4, 12)} | {(12, 3), (12, 12), (11, 2), (11, 13)},
    )
]
for n, k in (("low", 1), ("medium", 2), ("high", 3)):
    save(f"audio-volume-{n}-symbolic", spk | set().union(*V[:k]), set().union(*V))
save("audio-volume-overamplified-symbolic", spk | set().union(*V))
save(
    "audio-volume-muted-symbolic",
    spk | {(x, y + 1) for x, y in art("#...#\n.#.#.\n..#..\n.#.#.\n#...#", 8, 5)},
)
bt = art(
    "...#...\n...##..\n#..#.#.\n.#.#..#\n..##.#.\n...##..\n...##..\n..##.#.\n.#.#..#\n#..#.#.\n...##..\n...#...",
    4,
    2,
)
save("blueman-tray", bt)
save("blueman-disabled bluetooth-disabled-symbolic", (), bt)
save("blueman-active bluetooth-active-symbolic", bt | {(1, 7), (1, 8), (13, 7), (13, 8)})
cup = art(
    "###########..\n#.........###\n#.........#.#\n#.........#.#\n#.........###\n.#.......#...\n..#######....\n.............\n###########..",
    1,
    6,
)
save("mac12-kawa-off", (), cup)
save(
    "mac12-kawa-on",
    cup
    | {(x, y) for x in range(2, 11) for y in range(8, 11)}
    | {(x, 11) for x in range(3, 10)}
    | art(".#..#\n#..#.\n.#..#\n#..#.", 4, 1),
)
# Przycisk menu: kolorowy monitor. Wlasna wersje mozna polozyc w local/icons/mac12-menu.svg (poza repo).
frame = art(
    """
.##############.
.#............#.
.#............#.
.#............#.
.#............#.
.#............#.
.#............#.
.#............#.
.##############.
......####......
....########....""",
    0,
    2,
)
stripe = lambda x: ("#3D7DD8", "#36A693", "#E8B43A", "#D9603B")[(x - 2) // 3]
cells = [(x, y, "#000000") for x, y in sorted(frame)] + [
    (x, y, stripe(x)) for y in range(3, 10) for x in range(2, 14)
]
open(os.path.join(out, "mac12-menu.svg"), "w").write(
    '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16" shape-rendering="crispEdges">'
    + "".join(f'<rect x="{x}" y="{y}" width="1" height="1" fill="{c}"/>' for x, y, c in cells)
    + "</svg>\n"
)
own = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "local", "icons")
for n in os.listdir(own) if os.path.isdir(own) else ():
    shutil.copy(os.path.join(own, n), out)
print("ikon:", len(os.listdir(out)))
