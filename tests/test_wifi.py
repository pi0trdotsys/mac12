import pytest


def ping(times, lost=()):
    ev = [(t, f"[{t:.3f}] 64 bytes from r") for t in times] + [(t, f"[{t:.3f}] no answer yet") for t in lost]
    return "cat <<E\nPING r\n" + "\n".join(x for _, x in sorted(ev)) + "\nE\n"


@pytest.fixture
def wifi(root, fake, run):
    def go(body, route="default via 10.0.0.1 dev wl0"):
        fake("ip", f'echo "{route}"\n')
        fake("iw", 'echo "signal: -50 dBm"\n')
        fake("ping", body)
        return run("bash", root / "wifi/test.sh", "5", env={**fake.env, "WIFI_IF": "wl0"})

    return go


def test_steady_link(wifi):
    r = wifi(ping([i / 5 for i in range(1, 100)]))
    assert "WYNIK: OK" in r.stdout and "brak 0, przerwy: zadnych" in r.stdout


def test_stall_in_the_middle(wifi):
    r = wifi(ping([1, 1.2, 21.2, 21.4], [2 + i / 5 for i in range(90)]))
    assert "zawiesza" in r.stdout and " 20.0s" in r.stdout


def test_dead_until_the_end(wifi):
    r = wifi(ping([1, 1.2], [2 + i / 5 for i in range(50)]))
    assert "zawiesza" in r.stdout and "(na koncu)" in r.stdout


def test_no_reply_at_all(wifi):
    assert "zawiesza" in wifi(ping([], [1, 1.2])).stdout


def test_not_connected(wifi):
    r = wifi("exit 2\n", route="")
    assert r.returncode == 1 and "BRAK POLACZENIA" in r.stdout
