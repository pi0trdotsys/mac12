import re
import shutil
import struct
import wave
import xml.etree.ElementTree as ET

import pytest


def test_icons(py, tmp_path):
    r = py("theme/icons.py", tmp_path)
    assert r.returncode == 0, r.stderr
    d = tmp_path / "status/symbolic"
    names = {p.stem for p in d.iterdir()}
    need = {f"battery-level-{p}{c}-symbolic" for p in range(0, 101, 10) for c in ("", "-charging")}
    need |= {
        "nm-signal-00",
        "nm-signal-100",
        "audio-volume-muted-symbolic",
        "blueman-tray",
        "mac12-kawa-on",
        "mac12-kawa-off",
    }
    assert need <= names
    for p in d.iterdir():
        for e in ET.parse(p).getroot():
            assert 0 <= int(e.get("x")) < 16 and 0 <= int(e.get("y")) < 16, p.name


def test_app_icons(py, tmp_path):
    r = py("theme/app-icons.py", tmp_path)  # bez zestawu NineIcons: tylko rysunki wlasne
    assert r.returncode == 0, r.stderr
    d = tmp_path / "apps/symbolic"
    assert {"falkon", "org.xfce.terminal", "strawberry", "keepassxc"} <= {p.stem for p in d.iterdir()}
    for p in d.iterdir():
        for e in ET.parse(p).getroot():
            x, y, w = map(int, re.match(r"M(\d+) (\d+)h(\d+)", e.get("d")).groups())
            assert 0 <= y < 32 and 0 < w and x + w <= 32, p.name


@pytest.mark.skipif(not shutil.which("magick"), reason="brak ImageMagick 7")
def test_cursors_and_sounds(py, tmp_path):
    r = py("theme/make-assets.py", tmp_path)
    assert r.returncode == 0, r.stderr
    assert (tmp_path / "mac12-splot.png").read_bytes()[16:24] == struct.pack(">II", 2304, 1440)
    for p in (tmp_path / "cursors/Mac12-Classic/cursors").iterdir():
        b = p.read_bytes()
        assert b[:4] == b"Xcur"
        for i in range(struct.unpack("<I", b[12:16])[0]):
            pos = struct.unpack("<3I", b[16 + 12 * i : 28 + 12 * i])[2]
            w, h, x, y = struct.unpack("<4I", b[pos + 16 : pos + 32])
            assert x < w and y < h and len(b) >= pos + 36 + 4 * w * h
    for p in (tmp_path / "sounds/Mac12/stereo").iterdir():
        with wave.open(str(p)) as w:
            assert w.getframerate() == 44100 and 0 < w.getnframes() / 44100 < 1


def test_window_buttons(py, tmp_path):
    rows = ["." * 26] * 28
    for n in ("close-active", "close-pressed"):
        q = ",\n".join(f'"{x}"' for x in ["26 28 1 1", ".\tc #2D2D2D", *rows])
        (tmp_path / f"{n}.xpm").write_text("/* XPM */\nstatic char * x[] = {\n" + q + "};\n")
    r = py("theme/buttons.py", tmp_path)
    assert r.returncode == 0, r.stderr
    assert len(list(tmp_path.glob("*.xpm"))) == 12
    assert "s\tc #000000" in (tmp_path / "hide-active.xpm").read_text()


def test_font_has_polish_letters(root):
    tt = pytest.importorskip("fontTools.ttLib")
    f = tt.TTFont(root / "theme/font/Mac12System.otf")
    assert not [c for c in "ąćęłńóśźżĄĆĘŁŃÓŚŹŻ„”–…•" if ord(c) not in f.getBestCmap()]
    assert f["name"].getDebugName(1) == "Mac12 System"
