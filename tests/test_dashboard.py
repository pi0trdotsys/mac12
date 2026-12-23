"""Motyw xfdashboard: kompletny, spojny i bez odwolan do nieistniejacych elementow."""

import re
import xml.etree.ElementTree as ET

import pytest


@pytest.fixture
def theme(root):
    return root / "theme/xfdashboard"


def test_theme_lists_existing_files(theme):
    keys = dict(x.split("=", 1) for x in (theme / "xfdashboard.theme").read_text().splitlines() if "=" in x)
    for k in ("Style", "Layout", "Effects", "Animations"):
        for f in keys[k].split(";"):
            assert (theme / f).is_file(), f


@pytest.mark.parametrize("name", ["xfdashboard.xml", "xfdashboard-secondary.xml"])
def test_layout_references(theme, name):
    x = ET.parse(theme / name).getroot()
    ids = [e.get("id") for e in x.iter("object") if e.get("id")]
    assert len(ids) == len(set(ids))
    assert {e.get("ref") for e in x.iter() if e.get("ref")} <= set(ids)


def test_css(theme):
    css = re.sub(r"/\*.*?\*/", "", (theme / "xfdashboard.css").read_text(), flags=re.S)
    assert css.count("{") == css.count("}")
    names = set(re.findall(r"@([\w-]+)", css)) - {"constants", "try_icons"}
    assert names <= set(re.findall(r"^\t([\w-]+):", css.split("}")[0], flags=re.M))
    effects = {e.get("id") for e in ET.parse(theme / "effects.xml").getroot().iter("object")}
    assert set(re.findall(r"effects: ([\w-]+);", css)) <= effects
    for f in re.findall(r"[\w-]+\.svg", css + (theme / "effects.xml").read_text()):
        ET.parse(theme / f)
