# Ikony programow w stylu lat 90. na siatce 32x32 (SVG). Uzycie: python3 app-icons.py ~/.icons/NineIcons
# 1) rysunki wlasne, 2) nowe nazwy programow dla klasycznych ikon, ktore sa juz w zestawie.
import math
import os
import sys

N = 32
K = "#000000"


class Art:
    def __init__(self):
        self.p = {}

    def px(self, c, *pts):
        for x, y in pts:
            if 0 <= x < N and 0 <= y < N:
                self.p[x, y] = c
        return self

    def rect(self, c, x, y, w, h):
        return self.px(c, *((a, b) for a in range(x, x + w) for b in range(y, y + h)))

    def ell(self, c, cx, cy, rx, ry=None, only=None):
        rx, ry = rx + 0.35, (ry or rx) + 0.35  # bez pojedynczych pikseli na biegunach
        pts = [
            (x, y)
            for x in range(N)
            for y in range(N)
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1 and (only is None or only(x, y))
        ]
        return self.px(c, *pts)

    def poly(self, c, *v):
        for y in range(N):
            for x in range(N):
                a = False
                for (x1, y1), (x2, y2) in zip(v, v[1:] + v[:1], strict=True):
                    if (y1 > y + 0.5) != (y2 > y + 0.5) and x + 0.5 < (x2 - x1) * (y + 0.5 - y1) / (
                        y2 - y1
                    ) + x1:
                        a = not a
                if a:
                    self.p[x, y] = c
        return self

    def line(self, c, x1, y1, x2, y2, w=1):
        n = max(abs(x2 - x1), abs(y2 - y1), 1)
        for i in range(n + 1):
            x, y = round(x1 + (x2 - x1) * i / n), round(y1 + (y2 - y1) * i / n)
            self.rect(c, x, y, w, w)
        return self

    def text(self, c, x, y, rows):
        return self.px(
            c, *((x + a, y + b) for b, r in enumerate(rows.split("/")) for a, q in enumerate(r) if q == "#")
        )

    def edge(self, c=K):  # kontur wokol tego, co juz narysowane
        s = set(self.p)
        return self.px(
            c, *({(x + a, y + b) for x, y in s for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))} - s)
        )

    def svg(self):
        s = set(self.p)
        sh = {(x + 2, y + 2) for x, y in s} - s
        cells = {q: "#000000;.4" for q in sh if q[0] < N and q[1] < N} | self.p
        o = []
        for y in range(N):
            x = 0
            while x < N:
                c, a = cells.get((x, y)), x
                while x < N and cells.get((x, y)) == c:
                    x += 1
                if c:
                    f, _, op = c.partition(";")
                    o.append(
                        f'<path fill="{f}"{f' fill-opacity="{op}"' if op else ""} d="M{a} {y}h{x - a}v1h-{x - a}z"/>'
                    )
        return (
            '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32" '
            f'shape-rendering="crispEdges">{"".join(o)}</svg>\n'
        )


def screen(a, c="#101018"):  # monitor z epoki
    a.rect("#DDDDDD", 3, 3, 25, 20).rect("#FFFFFF", 3, 3, 25, 1).rect("#FFFFFF", 3, 3, 1, 20)
    a.rect("#999999", 27, 4, 1, 19).rect("#999999", 4, 22, 24, 1)
    a.rect("#BBBBBB", 10, 23, 11, 2).rect("#DDDDDD", 7, 25, 17, 2).rect("#999999", 7, 26, 17, 1).edge()
    return a.rect(K, 5, 5, 20, 15).rect(c, 6, 6, 18, 13).rect("#33CC33", 23, 21, 2, 1)


def terminal(a):
    screen(a).text("#33FF66", 8, 8, "#..../##.../.##../..##./.##../##.../#....").rect("#33FF66", 14, 14, 6, 1)


def tv(a):
    screen(a, "#333399").poly("#FFFFFF", (12, 7), (20, 12.5), (12, 18))


def meter(a):
    screen(a)
    for i, h in enumerate((4, 8, 6, 11, 9, 5)):
        a.rect("#33CC33", 7 + 3 * i, 18 - h, 2, h).rect(
            "#FFCC00" if h < 9 else "#FF3333", 7 + 3 * i, 18 - h, 2, 1
        )


def falcon(a):
    a.ell("#3366CC", 15, 15, 13).ell("#6699FF", 11, 9, 7).ell("#3366CC", 13, 12, 8).edge()
    b = Art().poly("#7A4A24", (6, 13), (20, 17), (24, 29), (3, 29)).ell("#8B5A2B", 14, 11, 8, 7)
    b.poly("#F5E6C8", (14, 13), (22, 13), (20, 20), (23, 29), (12, 29), (11, 19)).poly(
        "#C98A4B", (8, 7), (13, 4), (17, 5), (10, 10)
    )
    b.poly("#FFCC00", (21, 9), (26, 11), (28, 16), (25, 15), (21, 15)).edge()
    b.rect("#FFCC00", 15, 8, 5, 5).rect(K, 16, 9, 3, 3).rect("#FFFFFF", 16, 9, 1, 1).poly(
        "#4A2A12", (15, 13), (19, 13), (17, 20)
    )
    a.p |= b.p
    for x, y in ((14, 22), (18, 21), (16, 24), (19, 25), (14, 27), (17, 27)):
        a.rect("#8B5A2B", x, y, 2, 1)


def strawberry(a):
    a.poly("#DD2222", (4, 11), (8, 7), (23, 7), (27, 11), (26, 17), (21, 24), (16, 28), (11, 25), (5, 18))
    a.poly("#FF6666", (6, 11), (9, 9), (12, 9), (9, 14), (8, 18), (6, 16)).poly(
        "#AA1111", (24, 13), (26, 12), (25, 17), (17, 27), (16, 26)
    )
    a.poly(
        "#33AA33", (5, 5), (12, 6), (15, 2), (18, 6), (26, 5), (21, 9), (22, 12), (16, 9), (10, 12), (11, 8)
    )
    a.px(
        "#FFEE88", (10, 14), (15, 13), (20, 14), (12, 18), (17, 18), (22, 17), (14, 22), (19, 22), (16, 25)
    ).edge()


def notebook(a):
    a.rect("#3355BB", 6, 3, 20, 25).rect("#6688EE", 6, 3, 20, 1).rect("#223377", 25, 4, 1, 24)
    a.rect("#FFFFFF", 11, 7, 12, 9).edge().text(
        "#333399", 14, 8, "######/....##/...##./..##../.##.../##..../######"
    )
    for y in range(5, 27, 3):
        a.rect("#DDDDDD", 4, y, 5, 1).rect(K, 4, y + 1, 5, 1)


def news(a):
    a.poly("#FFFFFF", (4, 5), (25, 3), (28, 26), (6, 28)).edge().rect(K, 7, 7, 15, 2).rect(
        "#FF8800", 7, 12, 8, 9
    )
    a.text("#FFFFFF", 7, 12, "......../.####.../.....#../.###..#./....#.#./.##..#.#/.##..#.#")
    for y in range(12, 25, 2):
        a.rect("#888888", 17, y, 8, 1)
    a.rect("#888888", 7, 23, 8, 1)


def typewriter(a):
    a.rect("#FFFFFF", 8, 2, 15, 11).rect("#999999", 10, 5, 11, 1).rect("#999999", 10, 8, 8, 1)
    a.rect("#444455", 3, 12, 25, 4).rect("#8888AA", 3, 12, 25, 1).poly(
        "#555577", (5, 16), (26, 16), (29, 27), (2, 27)
    )
    a.rect("#7777AA", 5, 16, 21, 1).edge()
    for y, x0, n in ((18, 7, 6), (21, 6, 7), (24, 9, 5)):
        for i in range(n):
            a.rect("#EEEEEE", x0 + 3 * i, y, 2, 1).rect("#BBBBBB", x0 + 3 * i, y + 1, 2, 1)


def book(a):
    a.poly("#884422", (1, 8), (15, 10), (29, 8), (29, 27), (15, 29), (1, 27))
    a.poly("#FFFFFF", (3, 5), (10, 4), (15, 8), (15, 27), (10, 24), (3, 25)).poly(
        "#EEEEDD", (16, 8), (21, 4), (28, 5), (28, 25), (21, 24), (16, 27)
    )
    a.edge().rect(K, 15, 8, 1, 19)
    for y in range(9, 22, 3):
        a.line("#888888", 5, y, 12, y + 1).line("#888888", 19, y + 1, 26, y)


def planet(a):
    a.rect("#111133", 2, 2, 26, 26).px(
        "#FFFFFF", (5, 5), (24, 6), (8, 24), (25, 22), (13, 4), (4, 15), (20, 26)
    ).edge()
    ring = lambda x, y: (
        0.72 < math.hypot((x - 15 + (y - 15) * 0.9) / 13, (y - 15 + (x - 15) * 0.35) / 5) < 1.05
    )
    pts = [(x, y) for x in range(3, 27) for y in range(3, 27) if ring(x, y)]
    a.px("#FFDD99", *(q for q in pts if q[1] < 15)).ell("#CC6633", 15, 15, 7).ell("#FF9955", 13, 13, 4)
    a.rect("#AA4422", 9, 17, 12, 1).px("#FFDD99", *(q for q in pts if q[1] >= 15))


def sync(a):
    a.poly("#3399DD", (3, 10), (17, 10), (17, 4), (28, 12), (17, 19), (17, 14), (3, 14)).rect(
        "#99DDFF", 4, 10, 13, 1
    ).edge()
    b = Art().poly("#33AA55", (28, 21), (14, 21), (14, 28.9), (3, 21), (3, 20), (14, 13), (14, 17), (28, 17))
    b.rect("#99EEAA", 14, 17, 14, 1).edge()
    a.p |= b.p


def padlock(a):
    a.ell("#CCCCCC", 15, 11, 9, 9, lambda x, y: math.hypot(x - 15, y - 11) > 5.2 and y < 14).rect(
        "#CCCCCC", 6, 11, 4, 4
    )
    a.rect("#CCCCCC", 21, 11, 4, 4).rect("#EEBB22", 4, 14, 23, 14).rect("#FFEE88", 4, 14, 23, 2).rect(
        "#AA7711", 25, 16, 2, 12
    )
    a.rect("#AA7711", 5, 26, 22, 2).edge().ell(K, 15, 19, 2.5).rect(K, 14, 20, 3, 5)


def bluetooth(a):
    a.ell("#2255CC", 15, 15, 10, 13).ell("#5588EE", 12, 10, 5, 7).ell(
        "#2255CC", 14, 14, 8, 11, lambda x, y: x > 9 or y > 12
    ).edge()
    for q in ((15, 5, 15, 24), (15, 5, 20, 10), (20, 10, 10, 20), (15, 24, 20, 19), (20, 19, 10, 9)):
        a.line("#FFFFFF", *q, 2 if q[0] == q[2] else 1).line("#FFFFFF", q[0] + 1, *q[1:2], q[2] + 1, q[3])


def eyecam(a):
    a.poly("#666677", (10, 23), (21, 23), (26, 28), (5, 28)).rect("#9999AA", 10, 23, 11, 1)
    a.ell("#CCCCDD", 15, 13, 11).ell("#FFFFFF", 12, 9, 6).ell("#CCCCDD", 14, 12, 7).edge()
    a.ell("#444455", 15, 13, 6).ell(K, 15, 13, 4.5).ell("#3355AA", 15, 13, 2.6).rect(
        "#FFFFFF", 13, 11, 2, 2
    ).rect("#33FF33", 24, 6, 2, 2)


def page(a, x, y, c="#FFFFFF"):
    b = Art().poly(c, (x, y), (x + 12, y), (x + 17, y + 5), (x + 17, y + 21), (x, y + 21)).edge()
    b.poly("#BBBBBB", (x + 12, y), (x + 17, y + 5), (x + 12, y + 5)).line(K, x + 11, y, x + 11, y + 5).line(
        K, x + 11, y + 5, x + 16, y + 5
    )
    a.p |= b.p


def pages(a):
    page(a, 3, 2, "#EEEEEE")
    page(a, 10, 7)
    a.rect("#CC2222", 10, 14, 17, 7).text(
        "#FFFFFF", 12, 15, "##..##..###/#.#.#.#.#../##..#.#.##./#...#.#.#../#...##..#.."
    )
    a.rect("#999999", 12, 23, 13, 1).rect("#999999", 12, 25, 9, 1)


def pen(a):
    page(a, 4, 5)
    for x, y in (
        (6, 20),
        (7, 19),
        (8, 18),
        (9, 19),
        (9, 20),
        (10, 21),
        (11, 20),
        (12, 19),
        (13, 20),
        (14, 21),
        (15, 21),
        (16, 20),
    ):
        a.rect("#2244CC", x, y, 1, 2)
    b = (
        Art()
        .poly("#3366DD", (25, 2), (29, 6), (19, 17), (15, 13))
        .poly("#99BBFF", (25, 2), (27, 4), (17, 15), (15, 13))
    )
    b.poly("#FFCC88", (15, 13), (19, 17), (14, 19)).edge().px(K, (14, 18), (15, 17))
    a.p |= b.p


def palette(a):
    a.ell("#D9A05B", 14, 17, 12, 10).ell("#F0C48A", 11, 13, 7, 5).ell("#D9A05B", 13, 16, 8, 6).edge()
    for c, x, y in (
        ("#DD2222", 6, 15),
        ("#FFCC00", 10, 10),
        ("#33AA33", 17, 10),
        ("#3355DD", 7, 21),
        ("#AA33AA", 13, 23),
    ):
        a.rect(K, x - 1, y - 1, 5, 4).rect(c, x, y, 3, 2)
    b = (
        Art()
        .line("#8B4513", 28, 3, 20, 14, 2)
        .line("#CCCCCC", 20, 14, 18, 17, 2)
        .poly("#3355DD", (16, 17), (20, 19), (13, 24))
        .edge()
    )
    a.p |= b.p


OWN = {  # rysunek: nazwy ikon programow
    terminal: "org.xfce.terminal org.xfce.terminalemulator utilities-terminal nvim xterm-color xterm",
    meter: "btop org.xfce.taskmanager",
    tv: "mpv org.xfce.parole",
    falcon: "falkon org.kde.falkon org.xfce.webbrowser",
    strawberry: "strawberry",
    notebook: "org.zim_wiki.Zim zim",
    news: "net.sourceforge.liferea liferea",
    typewriter: "focuswriter",
    book: "com.github.johnfactotum.Foliate",
    planet: "fi.skyjake.Lagrange",
    sync: "syncthing",
    padlock: "keepassxc org.gnome.seahorse.Application",
    bluetooth: "blueman-device blueman bluetooth",
    eyecam: "camera-web",
    pages: "com.github.jeromerobert.pdfarranger atril",
    pen: "com.github.xournalpp.xournalpp",
    palette: "mtpaint",
}
ALIAS = """
apps/accessories-text-editor: org.xfce.mousepad
apps/application-default-icon: geany
apps/Thunar: org.xfce.thunar org.xfce.filemanager
apps/catfish: org.xfce.catfish org.xfce.appfinder
apps/claws-mail: org.xfce.mailreader
apps/accessories-calculator: galculator qalculate
apps/accessories-dictionary: org.xfce.Dictionary
apps/accessories-character-map: im-chooser
apps/administration: org.xfce.settings.manager org.xfce.settings.editor org.xfce.settings.default-applications org.xfce.panel org.xfce.PanelProfiles
apps/background: org.xfce.settings.display org.xfce.xfdesktop org.xfce.ScreenSaver
apps/fonts: org.xfce.settings.appearance
apps/access: org.xfce.settings.accessibility
apps/gnome-audio: org.pulseaudio.pavucontrol
apps/gnome-panel-workspace-switcher: org.xfce.workspaces org.xfce.xfdashboard
apps/gnome-fs-blockdev: gparted org.xfce.volman
apps/archive-manager: xarchiver
apps/preferences-system-network: firewall-config
places/desktop: org.xfce.xfwm4 org.xfce.xfwm4-tweaks org.xfce.session
places/folder-images: org.xfce.ristretto
places/folder-download: transmission-gtk org.mageia.dnfdragora dnfdragora
categories/applications-internet: dillo
"""


def png_to_svg(path):  # ostre piksele przy kazdej skali
    import gi

    gi.require_version("GdkPixbuf", "2.0")
    from gi.repository import GdkPixbuf

    b = GdkPixbuf.Pixbuf.new_from_file(path)
    w, h, s, n, d = b.get_width(), b.get_height(), b.get_rowstride(), b.get_n_channels(), b.get_pixels()
    o = []
    for y in range(h):
        for x in range(w):
            q = d[y * s + x * n : y * s + x * n + n]
            al = q[3] / 255 if n == 4 else 1
            if al:
                op = f' fill-opacity="{al:.2f}"' if al < 1 else ""
                o.append(f'<path fill="#{q[0]:02x}{q[1]:02x}{q[2]:02x}"{op} d="M{x} {y}h1v1h-1z"/>')
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'shape-rendering="crispEdges">{"".join(o)}</svg>\n'
    )


def main(root):
    out = os.path.join(root, "apps", "symbolic")  # jedyny skalowalny katalog programow w index.theme
    os.makedirs(out, exist_ok=True)

    def save(names, svg):
        for n in names.split():
            p = os.path.join(out, n + ".svg")
            if os.path.lexists(p):
                os.remove(p)
            open(p, "w").write(svg)

    for draw, names in OWN.items():
        a = Art()
        draw(a)
        save(names, a.svg())
    for line in ALIAS.strip().splitlines():
        src, names = line.split(": ")
        d, n = src.split("/")
        p = os.path.join(root, d, "32", n + ".png")
        if os.path.exists(p):
            save(names, png_to_svg(p))
    print("ikon programow:", len(os.listdir(out)))


if __name__ == "__main__":
    main(sys.argv[1])
