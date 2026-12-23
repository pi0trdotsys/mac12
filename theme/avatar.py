# Retro awatar 40x40 pikseli (terminal z kursorem), powiekszony 8x. Uzycie: python3 avatar.py wynik.png
import subprocess
import sys

N, K = 40, 8
g = [[(107, 107, 166) if (x // 2 + y // 2) % 2 else (99, 99, 156) for x in range(N)] for y in range(N)]


def box(x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        g[y][x0 : x1 + 1] = [c] * (x1 - x0 + 1)


BK, GR, LI, SH, SC, GN = (
    (0, 0, 0),
    (200, 204, 210),
    (240, 242, 246),
    (140, 146, 156),
    (16, 32, 28),
    (96, 230, 140),
)
box(3, 5, 36, 27, BK)
box(4, 6, 35, 26, GR)
box(4, 6, 35, 6, LI)
box(4, 6, 4, 26, LI)
box(35, 7, 35, 26, SH)
box(5, 26, 35, 26, SH)
box(6, 8, 33, 23, BK)
box(7, 9, 32, 22, SC)
for i in range(3):
    box(10 + i, 12 + i, 11 + i, 12 + i, GN)
    box(10 + i, 18 - i, 11 + i, 18 - i, GN)
box(13, 15, 14, 15, GN)
box(17, 18, 23, 19, GN)
box(30, 24, 32, 24, GN)
box(15, 28, 24, 30, BK)
box(16, 28, 23, 30, SH)
box(4, 31, 35, 36, BK)
box(5, 32, 34, 35, GR)
box(5, 32, 34, 32, LI)
for x in range(7, 32, 3):
    box(x, 34, x + 1, 34, SH)
raw = b"".join(bytes(g[y // K][x // K]) for y in range(N * K) for x in range(N * K))
subprocess.run(
    ["magick", "-size", f"{N * K}x{N * K}", "-depth", "8", "rgb:-", "-strip", sys.argv[1]],
    input=raw,
    check=True,
)
