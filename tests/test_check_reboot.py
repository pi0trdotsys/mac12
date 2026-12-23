"""Najwazniejszy test: bledne "mozna restartowac" oznacza komputer bez klawiatury."""

import pytest

K = "9.9.9-1.fc45.x86_64"
OK = "initcall_blacklist=dw_pci_driver_init mem_sleep_default=s2idle"
DKMS = "".join(
    f"{m}, {K}, x86_64: installed\n" for m in ("facetimehd/0.7.0.1", "mac12_btfix/1.0", "macbook12-audio/0.1")
)


@pytest.fixture
def check(root, tmp_path, fake, run):
    def go(entries=((K, OK),), grub=OK, dkms=DKMS, img="applespi.ko.xz\nnvme.ko.xz", initramfs=True):
        r = tmp_path / "r"
        for d in ("etc/default", "boot", f"lib/modules/{K}"):
            (r / d).mkdir(parents=True)
        (r / "etc/default/grub").write_text(f'GRUB_CMDLINE_LINUX="rhgb {grub}"\n')
        (r / f"boot/vmlinuz-{K}").write_text("x")
        (r / f"lib/modules/{K}/modules.builtin").write_text("")
        if initramfs:
            (r / f"boot/initramfs-{K}.img").write_text("x")
        (tmp_path / "info").write_text(
            "".join(
                f'index={i}\nkernel="/boot/vmlinuz-{k}"\nargs="ro {a}"\n' for i, (k, a) in enumerate(entries)
            )
        )
        (tmp_path / "dkms").write_text(dkms)
        fake("sudo", '[ "$1" = -v ] && exit 0\nexec "$@"\n')
        fake("grubby", f'[ "$1" = --default-kernel ] && echo /boot/vmlinuz-{K} || cat {tmp_path}/info\n')
        fake("lsinitrd", "".join(f"echo usr/lib/modules/x/{m}\n" for m in img.split()) + "true\n")
        fake("dkms", f"cat {tmp_path}/dkms\n")
        fake("pgrep", "exit 1\n")
        fake("df", "echo Avail; echo 1000\n")
        return run("bash", root / "check-reboot.sh", env={**fake.env, "CHECK_ROOT": str(r)})

    return go


def test_all_good(check):
    r = check()
    assert r.returncode == 0, r.stdout + r.stderr
    assert "WYNIK: mozna restartowac." in r.stdout


@pytest.mark.parametrize("args", ["", OK.split()[0], OK.split()[1], OK.replace("s2idle", "deep"), OK + "x"])
def test_missing_keyboard_parameter_stops(check, args):
    r = check(entries=((K, OK), ("8.8.8", args)))
    assert r.returncode == 1 and "STOP, nie restartuj" in r.stdout


@pytest.mark.parametrize(
    "kw", [{"grub": "quiet"}, {"initramfs": False}, {"img": "nvme.ko.xz"}, {"entries": ()}]
)
def test_other_boot_problems_stop(check, kw):
    assert check(**kw).returncode == 1


def test_missing_driver_only_warns(check):
    r = check(dkms=DKMS.replace(f"mac12_btfix/1.0, {K}", "mac12_btfix/1.0, 1.2.3"))
    assert r.returncode == 2 and "uwaga  mac12_btfix" in r.stdout
