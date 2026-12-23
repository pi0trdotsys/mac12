import os
import pathlib
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent


@pytest.fixture
def root():
    return ROOT


@pytest.fixture
def fake(tmp_path):
    """Podstawia polecenia systemowe: fake('ping', 'tresc skryptu')."""
    d = tmp_path / "bin"
    d.mkdir()

    def make(name, body):
        f = d / name
        f.write_text("#!/bin/bash\n" + body)
        f.chmod(0o755)

    make.env = {**os.environ, "PATH": f"{d}:{os.environ['PATH']}", "LC_ALL": "C.UTF-8"}
    return make


@pytest.fixture
def run():
    def go(*cmd, **kw):
        return subprocess.run([str(c) for c in cmd], capture_output=True, text=True, timeout=90, **kw)

    return go


@pytest.fixture
def py(run):
    return lambda script, *a: run(sys.executable, "-I", ROOT / script, *a)
