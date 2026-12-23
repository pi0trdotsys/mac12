# Tapeta, kursory i dzwieki wlasnego projektu. Uzycie: python3 make-assets.py KATALOG_WYNIKOWY
import math
import os
import random
import struct
import subprocess
import sys
import wave

O = sys.argv[1]
j = os.path.join
# --- tapeta: splot 16x16 pikseli (powiekszony 2x) na kolorze pulpitu #63639C
B = (99, 99, 156)
T = 16


def cell(x, y):
    a, b = x % 8, y % 8
    k = (x // 8 + y // 8) % 2
    u, v = (a, b) if k else (b, a)
    if v in (0, 7):
        return -13
    return (9 if v == 1 else -6 if v == 6 else 3) + (-9 if u in (0, 7) else 0)


px = bytes(max(0, min(255, c + cell(x // 2, y // 2))) for y in range(2 * T) for x in range(2 * T) for c in B)
open(j(O, "tile.ppm"), "wb").write(b"P6 %d %d 255\n" % (2 * T, 2 * T) + px)
subprocess.run(
    ["magick", "-size", "2304x1440", "tile:" + j(O, "tile.ppm"), "-strip", j(O, "mac12-splot.png")],
    check=True,
)
os.remove(j(O, "tile.ppm"))
# --- kursory (format Xcursor); ten sam obraz 2x dla rozmiarow 24 i 48
C = j(O, "cursors", "Mac12-Classic", "cursors")
os.makedirs(C, exist_ok=True)
open(j(O, "cursors", "Mac12-Classic", "index.theme"), "w").write(
    "[Icon Theme]\nName=Mac12 Classic\nInherits=Adwaita\n"
)


def cursor(names, rows, hot, outline=True):
    g = {(x, y): c for y, l in enumerate(rows.strip("\n").split("\n")) for x, c in enumerate(l) if c in "#."}
    if outline:
        g = {
            **{
                (x + a, y + b): "."
                for (x, y), c in g.items()
                if c == "#"
                for a in (-1, 0, 1)
                for b in (-1, 0, 1)
            },
            **g,
        }
    g = {(x + 1, y + 1): c for (x, y), c in g.items()}
    hot = (hot[0] + 1, hot[1] + 1)
    W = 40
    img = b"".join(
        struct.pack("<I", {"#": 0xFF000000, ".": 0xFFFFFFFF, None: 0}[g.get((x // 2, y // 2))])
        for y in range(W)
        for x in range(W)
    )
    sizes = (24, 48)
    n = len(sizes)
    pos = 16 + 12 * n
    toc = body = b""
    for s in sizes:
        ch = struct.pack("<9I", 36, 0xFFFD0002, s, 1, W, W, hot[0] * 2, hot[1] * 2, 0) + img
        toc += struct.pack("<3I", 0xFFFD0002, s, pos + len(body))
        body += ch
    data = b"Xcur" + struct.pack("<3I", 16, 0x10000, n) + toc + body
    first, *rest = names.split()
    open(j(C, first), "wb").write(data)
    for r in rest:
        if os.path.lexists(j(C, r)):
            os.remove(j(C, r))
        os.symlink(first, j(C, r))


cursor(
    "left_ptr default arrow top_left_arrow",
    """
#
##
###
####
#####
######
#######
########
#########
######
##.###
#...##
....###
.....##
......#""".replace(".", " "),
    (0, 0),
)
cursor(
    "xterm text ibeam",
    "##.##\n..#..\n..#..\n..#..\n..#..\n..#..\n..#..\n..#..\n..#..\n..#..\n..#..\n..#..\n##.##".replace(
        ".", " "
    ),
    (2, 6),
)
cursor(
    "crosshair cross tcross",
    "\n".join(["       #       "] * 7 + ["#" * 15] + ["       #       "] * 7),
    (7, 7),
)
cursor(
    "watch wait",
    """
  ######
  ######
  ######
 #......#
#....#...#
#....#...##
#....#...##
#..###...#
#........#
 #......#
  ######
  ######
  ######""",
    (5, 6),
    True,
)
cursor(
    "hand2 pointer hand1 pointing_hand hand",
    """
    ##
   #..#
   #..#
   #..#
   #..###
   #..#..##
## #..#..#.#
#.##..#..#..#
#..#........#
 #..........#
  #.........#
  #........#
   #.......#
    #.....#
    #.....#
    #######""",
    (4, 0),
    False,
)
# --- dzwieki: krotkie, ciche, syntetyczne
S = j(O, "sounds", "Mac12", "stereo")
os.makedirs(S, exist_ok=True)
open(j(O, "sounds", "Mac12", "index.theme"), "w").write(
    "[Sound Theme]\nName=Mac12\nInherits=freedesktop\nDirectories=stereo\n\n[stereo]\nOutputProfile=stereo\n"
)
R = 44100
random.seed(12)


def tone(f, d, decay, vol, at=0.0, noise=0.0, harm=0.25, slide=0.0):
    return dict(f=f, d=d, k=decay, v=vol, at=at, n=noise, h=harm, s=slide)


def snd(names, *ts):
    n = int(R * (max(t["at"] + t["d"] for t in ts) + 0.03))
    buf = [0.0] * n
    for t in ts:
        ph = 0.0
        for i in range(int(R * t["d"])):
            q = i / R
            ph += 2 * math.pi * (t["f"] + t["s"] * q) / R
            e = min(1, q / 0.0015) * math.exp(-t["k"] * q) * min(1, (t["d"] - q) / 0.004)
            buf[int(R * t["at"]) + i] += (
                t["v"]
                * e
                * (
                    (1 - t["n"]) * (math.sin(ph) + t["h"] * math.sin(2 * ph) + t["h"] / 2 * math.sin(3 * ph))
                    + t["n"] * random.uniform(-1, 1)
                )
            )
    d = b"".join(struct.pack("<hh", *(int(32767 * max(-1, min(1, x))),) * 2) for x in buf)
    first, *rest = names.split()
    for nm in [first] + rest:
        with wave.open(j(S, nm + ".wav"), "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(R)
            w.writeframes(d)


snd("button-pressed", tone(1900, 0.018, 260, 0.16, noise=0.45))
snd("button-released", tone(2500, 0.012, 340, 0.09, noise=0.4))
snd("button-toggle-on", tone(1700, 0.02, 220, 0.16, noise=0.3), tone(2300, 0.02, 220, 0.12, 0.03))
snd("button-toggle-off", tone(2300, 0.02, 220, 0.12, noise=0.3), tone(1700, 0.02, 220, 0.16, 0.03))
snd("menu-popup", tone(1300, 0.02, 200, 0.1, noise=0.3))
snd("menu-popdown", tone(1000, 0.016, 240, 0.07, noise=0.3))
snd("window-minimized", tone(900, 0.09, 28, 0.14, slide=-5000))
snd("window-unminimized window-maximized", tone(500, 0.09, 28, 0.14, slide=5000))
snd("dialog-information message", tone(784, 0.35, 11, 0.2), tone(1175, 0.4, 10, 0.16, 0.09))
snd("dialog-question", tone(660, 0.3, 12, 0.2), tone(880, 0.35, 11, 0.17, 0.1))
snd("dialog-warning bell bell-window-system", tone(622, 0.4, 10, 0.24, harm=0.5))
snd("dialog-error", tone(330, 0.4, 9, 0.26, harm=0.6), tone(247, 0.45, 9, 0.2, 0.08, harm=0.6))
snd("device-added", tone(523, 0.16, 18, 0.18), tone(784, 0.25, 14, 0.18, 0.09))
snd("device-removed", tone(784, 0.16, 18, 0.18), tone(523, 0.25, 14, 0.18, 0.09))
snd("trash-empty", *[tone(500 + 90 * k, 0.05, 60, 0.16, 0.045 * k, noise=0.6) for k in range(5)])
print("dzwiekow:", len(os.listdir(S)), "kursorow:", len(os.listdir(C)))
