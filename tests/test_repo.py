"""Skladnia skryptow i konfiguracji oraz brak danych osobistych w repozytorium."""

import re
import subprocess
import xml.etree.ElementTree as ET

import pytest
from conftest import ROOT

FILES = [
    ROOT / f
    for f in subprocess.run(
        ["git", "-C", ROOT, "ls-files", "-co", "--exclude-standard"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split("\n")
    if f and (ROOT / f).is_file()
]
TEXT = [f for f in FILES if f.suffix not in (".otf", ".png", ".jpg")]
SH = [f for f in TEXT if f.read_text().startswith("#!/bin/bash")]
ID = {"ids": lambda f: str(f.relative_to(ROOT))}


@pytest.mark.parametrize("f", SH, **ID)
def test_bash_syntax(f, run):
    r = run("bash", "-n", f)
    assert r.returncode == 0, r.stderr


@pytest.mark.parametrize("f", TEXT, **ID)
def test_no_private_data(f):
    if f.name in ("CLAUDE.md", "OFL.txt"):
        pytest.skip("poza publikacja lub obcy plik")
    bad = {
        "MAC": r"\b(?:[0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}\b",
        "UUID": r"\b[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\b",
        "klucz": r"gh[pousr]_\w{20}|github_pat_\w{20}|PRIVATE" + " KEY",
        "katalog domowy": r"/home/(?!\$)[a-z]\w+",
    }
    t = f.read_text()
    assert not {k: m[0] for k, p in bad.items() if (m := re.search(p, t))}


def test_gestures_xml(root):
    g = ET.parse(root / "touchpad/touchegg.conf").getroot().iter("gesture")
    keys = [(x.get("type"), x.get("fingers"), x.get("direction")) for x in g]
    assert ("SWIPE", "3", "LEFT") in keys and len(keys) == len(set(keys))


def test_third_party_sources_are_pinned():
    for f in SH:
        for m in re.finditer(r"(?m)^\s*\w*REV=(\S+)", f.read_text()):
            assert re.match(r"^[0-9a-f]{40}\b", m[1]), f"{f.name}: {m[0]}"


def test_readme_links_exist(root):
    for md in (root / "README.md", root / "docs/SPRZET.md"):
        for link in re.findall(r"\]\((?!https?:)([^)#]+)\)", md.read_text()):
            assert (md.parent / link).exists(), f"{md.name}: {link}"
