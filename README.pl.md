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
  <code>FEDORA + XFCE ──────▸ PULPIT 1999</code><br>
  <sub>MacBook 12″ z 2015 roku (Core M, 8 GB RAM), na którym pod Linuksem działa cały sprzęt, ubrany w pulpit z końca lat 90. Własna poprawka do jądra, czcionka i ikony.</sub>
</p>

<p align="center"><sub>Polski &nbsp;·&nbsp; <a href="README.md">English</a></sub></p>

<br>

## `01` &nbsp;Co to jest

Dwie rzeczy w jednym repozytorium: jak uruchomić Linuksa na **MacBook8,1** i pulpit, który wygląda jak z 1999 roku.

```
sprzęt    klawiatura, gładzik, głośniki, mikrofon, kamera, Bluetooth, Wi-Fi, uśpienie
wygląd    okna Platinum, pikselowa czcionka z polskimi literami, własne ikony, kursor, dźwięki i tapeta
zasada    każdy skrypt da się cofnąć, cudzy kod jest przypięty do przejrzanego commita
```

> [!WARNING]
> Sterowniki są **tylko dla MacBook8,1**. Bez dwóch parametrów jądra wbudowana klawiatura nie działa.
> Najpierw przeczytaj [`docs/SPRZET.md`](docs/SPRZET.md) i miej pod ręką klawiaturę USB.

## `02` &nbsp;Wygląd

<p align="center">
  <img src="docs/screenshot-windows.png" alt="Dwa okna w ramkach Platinum na tapecie ze splotem" width="100%">
</p>
<p align="center"><sub>ramki okien 2×, czcionka tytułów z polskimi literami, tapeta ze splotem (okna przygotowane do zrzutu)</sub></p>

<p align="center">
  <img src="docs/screenshot-panel.png" alt="Pasek: ikony Wi-Fi, Bluetooth, baterii i głośności" width="100%">
</p>
<p align="center"><sub>pasek: Wi-Fi, Bluetooth, bateria i głośność narysowane na jednej siatce 16×16</sub></p>

## `03` &nbsp;Sprzęt

| Element | Stan | Co jest potrzebne |
|---|---|---|
| Klawiatura, gładzik | działa | parametry jądra `initcall_blacklist=dw_pci_driver_init mem_sleep_default=s2idle` |
| Uśpienie | działa | `s2idle` |
| Głośniki, słuchawki, mikrofon | działa | [macbook8.1-speaker-driver](https://github.com/thomas-shirley/macbook8.1-speaker-driver) i poprawki z [`audio/`](audio) |
| Kamera FaceTime HD | działa, 30 kl./s | [facetimehd](https://github.com/patjak/facetimehd) |
| Bluetooth | działa | własny moduł [`mac12_btfix`](bluetooth/mac12_btfix.c) |
| Wi-Fi BCM4350 | działa | Bluetooth uruchamiany po Wi-Fi |

Jak do tego doszło: [`docs/SPRZET.md`](docs/SPRZET.md).

## `04` &nbsp;Instalacja

```bash
git clone https://github.com/pi0trdotsys/mac12.git ~/mac12
cd ~/mac12
bash drivers/install.sh test           # próbna kompilacja, nic nie zmienia
sudo bash drivers/install.sh install   # kamera i Bluetooth przez DKMS
bash theme/macos9.sh install           # motyw, ramki, ikony
bash theme/scale.sh big                # interfejs 2x
bash theme/extras.sh install           # czcionka, ikony programów, kursor, dźwięki, tapeta, Kawa
bash theme/dashboard.sh install        # motyw xfdashboard (przegląd okien)
bash theme/panel.sh slim               # lżejszy pasek, zegar w jednym wierszu
bash keyboard/mac-keys.sh install      # Cmd+C/V/X/Z/A/S/F/T/W/Q, Cmd+spacja, Cmd+strzałki; bez programu w tle
bash apps/wieczor.sh install           # cieplejszy ekran wieczorem (wymaga redshift)
bash system/autostart.sh trim           # bez powiadomień o aktualizacjach i awariach na tym koncie
sudo bash system/services.sh trim      # wyłącza zbędne usługi, cofa restore
bash touchpad/setup.sh                 # gesty (wymaga pakietu touchegg)
```

Każdy skrypt opisuje się w nagłówku. Skrypty motywu mają `restore`, sterowniki mają `remove`.
Własną ikonę menu i awatar połóż w `local/icons/mac12-menu.svg` i `local/awatar.png`; ten katalog nie trafia do repo.

## `05` &nbsp;Przed każdym restartem

Nowe jądro bez parametrów oznacza laptopa bez klawiatury, więc jest na to jedno polecenie:

```bash
bash check-reboot.sh
```

| Wynik | Znaczenie |
|---|---|
| `mozna restartowac` | można bezpiecznie restartować |
| `mozna, ale czesc funkcji...` | dla tego jądra brakuje modułu głośników, kamery lub Bluetooth |
| `STOP` | brakuje parametrów klawiatury albo plików startowych, nie restartuj |

## `06` &nbsp;Narzędzia

```
wifi/test.sh        wykrywa przerwy w Wi-Fi: bash wifi/test.sh 120
wifi/diagnose.sh    porównuje opcje sterownika, po minucie na każdą
apps/mac12-kawa     kubek kawy na pasku: ekran nie gaśnie, z minutnikiem
apps/lista.txt      mniej oczywiste programy open source z repozytoriów Fedory
```

## `07` &nbsp;Dla programistów

```bash
pip install -r requirements-dev.txt
python -m pytest tests
```

CI uruchamia `shellcheck`, `ruff` i testy w kontenerze Fedory oraz kompiluje oba moduły na najnowszym jądrze Fedory,
przy każdej zmianie i raz w tygodniu. Samego sprzętu nie sprawdzi.

## `08` &nbsp;Stan

| Etap | Stan |
|---|---|
| Klawiatura, uśpienie, dźwięk, kamera, Bluetooth | gotowe |
| Przerwy w Wi-Fi | nie wróciły, odkąd Bluetooth rusza później; nadal obserwowane |
| Zużycie baterii w uśpieniu | do zmierzenia |

## `09` &nbsp;Licencja

MIT, zobacz [`LICENSE`](LICENSE), z wyjątkami: `bluetooth/mac12_btfix.c` jest na GPL-2.0, `theme/xfdashboard/` na GPL-2.0-or-later, a czcionka *Mac12 System*
na SIL OFL 1.1, jako pochodna [Sysfont](https://arnesava.github.io/sysfont) Arne Ekberga.
Motyw GTK, bazowe ramki i ikony oraz zewnętrzne sterowniki są pobierane od autorów, nie ma ich w repo.

Projekt nie jest związany z Apple. Mac, MacBook i Mac OS to znaki towarowe Apple Inc. Grafiki są własne.
