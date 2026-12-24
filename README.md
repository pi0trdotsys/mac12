<div align="center">

<img src="docs/banner.svg" width="100%" alt="">

# mac12

**Fedora Linux on a 12-inch MacBook from 2015: all of the hardware working, and a desktop that looks like 1999.**

🇬🇧 English · [🇵🇱 Polski](README.pl.md)

[![CI](https://github.com/pi0trdotsys/mac12/actions/workflows/ci.yml/badge.svg)](https://github.com/pi0trdotsys/mac12/actions/workflows/ci.yml)
![Fedora Xfce](https://img.shields.io/badge/Fedora-Xfce-51A2DA?logo=fedora&logoColor=white)
[![License](https://img.shields.io/github/license/pi0trdotsys/mac12)](LICENSE)

[Install](#getting-started) · [Hardware notes](docs/HARDWARE.md) · [Report a problem](https://github.com/pi0trdotsys/mac12/issues)

</div>

The 12-inch MacBook from 2015 (Core M, 8 GB of RAM) is light and silent, but a fresh Linux leaves it without a keyboard, sound, camera or Bluetooth. This repository holds everything needed to make them work, including my own kernel module for Bluetooth.

The second half is the look: Platinum window frames, a pixel font with Polish letters, and my own icons, cursor, sounds and wallpaper. Code from other people is downloaded at a reviewed, pinned commit.

> [!WARNING]
> The drivers are for the **MacBook8,1 only**. Without two kernel parameters the built-in keyboard does not work.
> Read the [hardware notes](docs/HARDWARE.md) first and keep a USB keyboard at hand.

## Screenshots

<p align="center">
  <img src="docs/screenshot-windows.png" alt="Two windows with Platinum frames on a woven violet wallpaper" width="100%"><br>
  <sub>Window frames at 2×, the title font with Polish letters and the woven wallpaper. The windows were staged for the picture; the interface is in Polish</sub>
</p>

<p align="center">
  <img src="docs/screenshot-panel.png" alt="Panel with Wi-Fi, Bluetooth, battery and volume icons" width="100%"><br>
  <sub>Panel icons drawn on one 16×16 grid</sub>
</p>

## Features

- **Working hardware:** keyboard, trackpad, speakers, headphones, microphone, camera, Bluetooth, Wi-Fi and sleep.
- **One check before every reboot.** It tells you whether the keyboard and the drivers will still work with the new kernel.
- **A late-1990s desktop** with frames, font, icons, cursor, sounds, wallpaper and a matching window overview.
- **Mac shortcuts without a background program.** Cmd+C, Cmd+V and others are part of the keyboard layout, and Ctrl+C still stops a program in the terminal.
- **Trackpad gestures:** switch workspaces, show all windows, the desktop or the list of programs.
- **Kawa, a coffee cup in the panel,** keeps the screen on, with a timer from 30 minutes to 5 hours.
- **Less running in the background.** Unneeded services and pop-ups are turned off, and one command brings them back.
- **Easy to undo.** Theme, keyboard and system scripts have `restore`, the drivers have `remove`.

## Getting started

### Before you start

- A MacBook8,1 with Fedora Xfce (X11). Checked on Fedora 45 with kernel 7.3.10 in December 2026.
- A USB keyboard for the first start.
- The packages `dkms` and `kernel-devel` for the running kernel. Optional: `redshift` for a warmer evening screen and `touchegg` for gestures (start it with `sudo systemctl enable --now touchegg`).

Give the two kernel parameters to all installed kernels, and add them to `GRUB_CMDLINE_LINUX` in `/etc/default/grub` so that future kernels get them too:

```bash
sudo grubby --update-kernel=ALL --args="initcall_blacklist=dw_pci_driver_init mem_sleep_default=s2idle"
```

### Install

```bash
git clone https://github.com/pi0trdotsys/mac12.git ~/mac12
cd ~/mac12

# drivers
bash drivers/install.sh test           # trial build, changes nothing
sudo bash drivers/install.sh install   # camera and Bluetooth through DKMS

# look
bash theme/macos9.sh install           # theme, frames, icons
bash theme/scale.sh big                # interface at 2x
bash theme/extras.sh install           # font, app icons, cursor, sounds, wallpaper, Kawa
bash theme/dashboard.sh install        # window overview (xfdashboard)
bash theme/panel.sh slim               # lighter panel, one-line clock

# comfort
bash keyboard/mac-keys.sh install      # Cmd+C/V/X/Z/A/S/F/T/W/Q, Cmd+Space, Cmd+arrows
bash apps/wieczor.sh install           # warmer screen in the evening (redshift)
bash system/autostart.sh trim          # no update and crash pop-ups for this account
sudo bash system/services.sh trim      # turns unneeded services off
bash touchpad/setup.sh                 # gestures (touchegg)
```

You can run only the parts you want, and every script explains itself in its header. Speakers, headphones and the microphone need a separate driver: [macbook8.1-speaker-driver](https://github.com/thomas-shirley/macbook8.1-speaker-driver) with the fixes described in [`audio/`](audio/README.md).

Your own menu icon and avatar go to `local/icons/mac12-menu.svg` and `local/awatar.png`. That folder stays out of the repository.

### Update

A new kernel without the parameters means a laptop without a keyboard. Update by hand and run the check before you restart:

```bash
sudo dnf upgrade --refresh
bash ~/mac12/check-reboot.sh
```

| Result | Meaning |
|---|---|
| `mozna restartowac` | safe to restart |
| `mozna restartowac, ale czesc funkcji…` | a speaker, camera or Bluetooth module is missing for the new kernel |
| `STOP` | keyboard parameters or boot files are missing, do not restart |

## Hardware

| Part | State | What it needs |
|---|---|---|
| Keyboard, trackpad | works | kernel parameters `initcall_blacklist=dw_pci_driver_init mem_sleep_default=s2idle` |
| Sleep | works | `s2idle`; the `deep` mode breaks the link to the keyboard |
| Speakers, headphones, microphone | works | [macbook8.1-speaker-driver](https://github.com/thomas-shirley/macbook8.1-speaker-driver) and the fixes from [`audio/`](audio/README.md) |
| FaceTime HD camera | works, 30 fps | [facetimehd](https://github.com/patjak/facetimehd) |
| Bluetooth | works | my own module, [`mac12_btfix`](bluetooth/mac12_btfix.c) |
| Wi-Fi (BCM4350) | works | Bluetooth started after Wi-Fi |

The [hardware notes](docs/HARDWARE.md) explain how each of these was found.

## More scripts

| Script | What it does |
|---|---|
| `bash wifi/test.sh 120` | looks for Wi-Fi stalls for 120 seconds |
| `sudo bash wifi/diagnose.sh "NETWORK NAME"` | compares Wi-Fi driver options, about 7 minutes in total |
| `sudo bash bluetooth/try.sh`, `sudo bash camera/try.sh` | try Bluetooth or the camera until the next restart, without installing a driver |
| `bash theme/desktop.sh apply` | plain blue desktop without the bottom panel |
| `sudo bash theme/login-screen.sh apply` | login screen in the same style |
| `bash theme/battery-percent.sh` | battery percentage in the panel |
| `bash apps/install.sh` | installs less obvious open source programs from [`apps/lista.txt`](apps/lista.txt) |
| `bash apps/domyslna-przegladarka.sh falkon` | sets the default browser: `falkon` or `firefox` |

There are also ready settings for mpv, Firefox, zsh and dnf in [`mpv/`](mpv), [`firefox/`](firefox), [`zsh/`](zsh) and [`dnf/`](dnf). The first two make videos use H.264, because this processor decodes it in hardware, but not VP9 or AV1.

## Tech stack

- Bash scripts for installing and checking
- C for the kernel module, built with DKMS
- Python for icons, the cursor, sounds, the wallpaper, the font and Kawa (GTK 3)
- Xfce on X11, xfdashboard, touchegg and an XKB keyboard layout

## Development

```
mac12/
├─ check-reboot.sh             check before a restart
├─ drivers/ bluetooth/ camera/ DKMS installer, kernel module, trial scripts
├─ audio/ wifi/ touchpad/      sound fixes, Wi-Fi tools, gestures
├─ theme/                      installers and generators (icons, cursor, sounds, wallpaper, font)
├─ keyboard/                   Mac shortcuts as an XKB layout
├─ system/                     background services and autostart
├─ apps/ mpv/ firefox/ zsh/    Kawa, list of programs, settings
├─ tests/                      pytest, system commands are faked
└─ docs/                       hardware notes, banner, screenshots
```

```bash
pip install -r requirements-dev.txt
python -m pytest tests
```

[CI](.github/workflows/ci.yml) runs `shellcheck`, `ruff` and the tests in a Fedora container. On every change and once a week it also builds both kernel modules against the newest Fedora kernel. It cannot test the hardware itself.

## Project status

Everything in the hardware table works. Two things are still open.

| Part | State |
|---|---|
| Keyboard, sleep, sound, camera, Bluetooth | done |
| Wi-Fi stalls | not seen since Bluetooth starts later, still watched |
| Battery drain in sleep | to measure |

## License

[MIT](LICENSE), with these exceptions:

- `bluetooth/mac12_btfix.c` is GPL-2.0
- `theme/xfdashboard/` is GPL-2.0-or-later
- the *Mac12 System* font is SIL OFL 1.1, derived from [Sysfont](https://arnesava.github.io/sysfont) by Arne Ekberg

The GTK theme, base frames, base icons and external drivers are downloaded from their authors and are not stored here.

Not affiliated with Apple. Mac, MacBook and Mac OS are trademarks of Apple Inc. The artwork here is original.
