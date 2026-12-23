<p align="center">
  <img src="docs/banner.svg" alt="mac12" width="100%">
</p>

<p align="center">
  <a href="https://github.com/pi0trdotsys/mac12/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/pi0trdotsys/mac12/ci.yml?style=flat-square&labelColor=111111&label=CI" alt="CI"></a>
  <img src="https://img.shields.io/badge/platform-MacBook_12″_2015-63639C?style=flat-square&labelColor=111111" alt="platform">
  <img src="https://img.shields.io/badge/Fedora-45_Xfce-9C9CFF?style=flat-square&labelColor=111111&logo=fedora&logoColor=9C9CFF" alt="Fedora">
  <img src="https://img.shields.io/badge/kernel-7.3.10-DDDDDD?style=flat-square&labelColor=111111" alt="kernel">
  <img src="https://img.shields.io/badge/license-MIT-A1A1A1?style=flat-square&labelColor=111111" alt="license">
</p>

<p align="center">
  <code>FEDORA + XFCE ──────▸ 1999 DESKTOP</code><br>
  <sub>A 2015 12″ MacBook (Core M, 8 GB RAM) with every part working on Linux, dressed as a late-1990s desktop. Own kernel fix, own pixel font, own icons.</sub>
</p>

<p align="center"><sub><a href="README.pl.md">Polski</a> &nbsp;·&nbsp; English</sub></p>

<br>

## `01` &nbsp;What it is

Two things in one repository: what it takes to run Linux on a **MacBook8,1**, and a desktop that looks like 1999.

```
hardware  keyboard, trackpad, speakers, microphone, camera, Bluetooth, Wi-Fi, sleep
look      Platinum windows, pixel font with Polish letters, own icons, cursor, sounds and wallpaper
rule      every script can be undone, third-party code is pinned to a reviewed commit
```

> [!WARNING]
> The drivers are for the **MacBook8,1 only**. Without two kernel parameters the built-in keyboard does not work.
> Read [`docs/HARDWARE.md`](docs/HARDWARE.md) first and keep a USB keyboard at hand.

## `02` &nbsp;Look

<p align="center">
  <img src="docs/screenshot-windows.png" alt="Two windows with Platinum frames on the woven wallpaper" width="100%">
</p>
<p align="center"><sub>window frames at 2×, title font with Polish letters, woven wallpaper (staged windows, UI text is in Polish)</sub></p>

<p align="center">
  <img src="docs/screenshot-panel.png" alt="Panel: Wi-Fi, Bluetooth, battery and volume icons" width="100%">
</p>
<p align="center"><sub>panel: Wi-Fi, Bluetooth, battery and volume drawn on one 16×16 grid</sub></p>

## `03` &nbsp;Hardware

| Part | State | What it needs |
|---|---|---|
| Keyboard, trackpad | works | kernel parameters `initcall_blacklist=dw_pci_driver_init mem_sleep_default=s2idle` |
| Sleep | works | `s2idle` |
| Speakers, headphones, mic | works | [macbook8.1-speaker-driver](https://github.com/thomas-shirley/macbook8.1-speaker-driver) + fixes from [`audio/`](audio) |
| FaceTime HD camera | works, 30 fps | [facetimehd](https://github.com/patjak/facetimehd) |
| Bluetooth | works | own module [`mac12_btfix`](bluetooth/mac12_btfix.c) |
| Wi-Fi BCM4350 | works | Bluetooth started after Wi-Fi |

How each of these was found: [`docs/HARDWARE.md`](docs/HARDWARE.md).

## `04` &nbsp;Install

```bash
git clone https://github.com/pi0trdotsys/mac12.git ~/mac12
cd ~/mac12
bash drivers/install.sh test           # trial build, changes nothing
sudo bash drivers/install.sh install   # camera and Bluetooth through DKMS
bash theme/macos9.sh install           # theme, frames, icons
bash theme/scale.sh big                # interface at 2x
bash theme/extras.sh install           # font, app icons, cursor, sounds, wallpaper, Kawa
bash theme/dashboard.sh install        # xfdashboard theme (window overview)
bash theme/panel.sh slim               # lighter panel, one-line clock
bash keyboard/mac-keys.sh install      # Cmd+C/V/X/Z/A/S/F/T/W/Q, Cmd+Space, Cmd+arrows; no daemon
bash apps/wieczor.sh install           # warmer screen in the evening (needs redshift)
bash system/autostart.sh trim           # no update and crash pop-ups for this account
sudo bash system/services.sh trim      # unneeded services off, undo with restore
bash touchpad/setup.sh                 # gestures (needs the touchegg package)
```

Every script explains itself in its header. The theme scripts have `restore`, the drivers have `remove`.
Your own menu icon and avatar go to `local/icons/mac12-menu.svg` and `local/awatar.png`; that folder is not in the repository.

## `05` &nbsp;Before every reboot

A new kernel without the parameters means a laptop without a keyboard, so there is one command for it:

```bash
bash check-reboot.sh
```

| Result | Meaning |
|---|---|
| `mozna restartowac` | safe to reboot |
| `mozna, ale czesc funkcji...` | a speaker, camera or Bluetooth module is missing for that kernel |
| `STOP` | keyboard parameters or boot files are missing, do not reboot |

## `06` &nbsp;Tools

```
wifi/test.sh        finds Wi-Fi stalls: bash wifi/test.sh 120
wifi/diagnose.sh    compares driver options, one minute each
apps/mac12-kawa     coffee cup in the panel: keeps the screen on, with a timer
apps/lista.txt      less obvious open source apps from the Fedora repositories
```

## `07` &nbsp;For developers

```
mac12/
├─ check-reboot.sh             pre-reboot check
├─ drivers/ bluetooth/ camera/ DKMS installer, kernel module, trial scripts
├─ audio/ wifi/ touchpad/      sound fixes, Wi-Fi tools, gestures
├─ theme/                      installers and generators (icons, cursor, sounds, wallpaper, font)
├─ keyboard/                   Mac shortcuts as an XKB layout
├─ system/                     background services and autostart
├─ apps/ mpv/ firefox/ zsh/    Kawa, app list, configs
├─ tests/                      pytest, system commands are faked
└─ docs/                       hardware notes, banner, screenshots
```

```bash
pip install -r requirements-dev.txt
python -m pytest tests
```

CI runs `shellcheck`, `ruff` and the tests in a Fedora container, and builds both kernel modules against the newest
Fedora kernel on every change and once a week. It cannot test the hardware itself.

## `08` &nbsp;Status

| Stage | State |
|---|---|
| Keyboard, sleep, sound, camera, Bluetooth | done |
| Wi-Fi stalls | not seen since Bluetooth starts later, still watched |
| Battery drain in sleep | to measure |

## `09` &nbsp;License

MIT, see [`LICENSE`](LICENSE), except: `bluetooth/mac12_btfix.c` is GPL-2.0, `theme/xfdashboard/` is GPL-2.0-or-later, and the font *Mac12 System* is
SIL OFL 1.1, derived from [Sysfont](https://arnesava.github.io/sysfont) by Arne Ekberg.
The GTK theme, base frames, base icons and external drivers are downloaded from their authors, not stored here.

Not affiliated with Apple. Mac, MacBook and Mac OS are trademarks of Apple Inc. The artwork here is original.
