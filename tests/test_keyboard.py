"""Uklad klawiatury Mac: kompiluje sie, a zwykle pisanie po polsku zostaje bez zmian."""

import re
import shutil
import subprocess

import pytest

BASE = """xkb_keymap {
 xkb_keycodes { include "evdev+aliases(qwerty)" };
 xkb_types { include "complete%s" };
 xkb_compat { include "complete" };
 xkb_symbols { include "pc+pl+inet(evdev)%s" };
};"""


@pytest.mark.skipif(not shutil.which("xkbcomp"), reason="brak xkbcomp")
def test_layout_compiles_and_keeps_polish(root, tmp_path):
    def build(extra):
        out = tmp_path / "out.xkb"
        r = subprocess.run(
            ["xkbcomp", "-w0", f"-I{root}/keyboard/xkb", "-xkb", "-", str(out)],
            input=BASE % (extra, extra),
            capture_output=True,
            text=True,
        )
        assert r.returncode == 0, r.stderr
        keys = re.findall(r"key\s+<(\w+)>\s*\{(.*?)\};", out.read_text(), re.S)
        return dict(keys)

    def levels(body):  # pierwsza lista znakow; "[Group1]" to nie lista
        return re.split(r",\s*", re.search(r"\[\s*(.*?)\s*\]", body.replace("[Group1]", ""), re.S)[1])

    plain = build("")
    mac = build("+mac12")
    changed = re.findall(r"key <(\w+)>", (root / "keyboard/xkb/symbols/mac12").read_text())
    assert len(changed) == len(set(changed)) >= 13
    for k in changed:
        a, b = levels(plain[k]), levels(mac[k])
        assert b[: len(a)] == a, k
        assert "RedirectKey" in mac[k], k


def test_terminal_interrupt_is_safe(root):
    """Cmd+C nie moze wyslac Ctrl+C, bo w terminalu przerwaloby program."""
    s = (root / "keyboard/xkb/symbols/mac12").read_text()
    c = re.search(r"key <AB03> .*?\};", s, re.S)[0]
    assert "key=<INS>" in c and "mods=Control" in c
