"""Wylaczanie uslug musi dac sie cofnac i nie ruszac tego, co uzytkownik wylaczyl sam."""

import os

SYSTEMCTL = """
d=%s
case "$1" in
is-enabled) [ -e "$d/$2" ] && echo enabled || { echo disabled; exit 1; } ;;
disable) rm "$d/$3" ;;
enable) touch "$d/$3" ;;
esac
"""


def test_services_roundtrip(root, tmp_path, fake, run):
    on = tmp_path / "on"
    on.mkdir()
    before = {"ModemManager.service", "abrtd.service", "smartd.service"}
    for u in before:
        (on / u).touch()
    fake("systemctl", SYSTEMCTL % on)
    env = {**fake.env, "MAC12_STATE": str(tmp_path / "s/off")}
    go = lambda a: run("bash", root / "system/services.sh", a, env=env)
    for _ in range(2):  # drugi raz nie moze zgubic listy
        r = go("trim")
        assert r.returncode == 0, r.stderr
        assert set(os.listdir(on)) == {"smartd.service"}
    assert go("restore").returncode == 0
    assert set(os.listdir(on)) == before


def test_autostart_keeps_user_files(root, tmp_path, run):
    d = tmp_path / ".config/autostart"
    d.mkdir(parents=True)
    own = d / "org.freedesktop.problems.applet.desktop"
    own.write_text("[Desktop Entry]\nName=moje\n")
    env = {**os.environ, "HOME": str(tmp_path)}
    assert run("bash", root / "system/autostart.sh", "trim", env=env).returncode == 0
    assert "Hidden=true" in (d / "org.mageia.dnfdragora-updater.desktop").read_text()
    assert run("bash", root / "system/autostart.sh", "restore", env=env).returncode == 0
    assert os.listdir(d) == [own.name] and "moje" in own.read_text()


def test_bluetooth_does_not_delay_boot(root):
    u = (root / "bluetooth/mac12-bluetooth.service").read_text()
    assert "Type=exec" in u and "After=NetworkManager.service" in u
