<div align="center">

<img src="docs/banner.svg" width="100%" alt="">

# mac12

**Fedora Linux na 12-calowym MacBooku z 2015 roku: działa cały sprzęt, a pulpit wygląda jak z 1999 roku.**

[🇬🇧 English](README.md) · 🇵🇱 Polski

[![CI](https://github.com/pi0trdotsys/mac12/actions/workflows/ci.yml/badge.svg)](https://github.com/pi0trdotsys/mac12/actions/workflows/ci.yml)
![Fedora Xfce](https://img.shields.io/badge/Fedora-Xfce-51A2DA?logo=fedora&logoColor=white)
[![Licencja](https://img.shields.io/github/license/pi0trdotsys/mac12)](LICENSE)

[Instalacja](#jak-zacząć) · [Opis sprzętu](docs/SPRZET.md) · [Zgłoś problem](https://github.com/pi0trdotsys/mac12/issues)

</div>

12-calowy MacBook z 2015 roku (Core M, 8 GB RAM) jest lekki i cichy, ale na świeżym Linuksie nie ma klawiatury, dźwięku, kamery ani Bluetooth. W tym repozytorium jest wszystko, co je uruchamia, razem z moim własnym modułem jądra do Bluetooth.

Druga połowa to wygląd: ramki okien Platinum, pikselowa czcionka z polskimi literami oraz własne ikony, kursor, dźwięki i tapeta. Cudzy kod jest pobierany z przejrzanego, przypiętego commita.

> [!WARNING]
> Sterowniki są **tylko dla MacBook8,1**. Bez dwóch parametrów jądra wbudowana klawiatura nie działa.
> Najpierw przeczytaj [opis sprzętu](docs/SPRZET.md) i miej pod ręką klawiaturę USB.

## Zrzuty ekranu

<p align="center">
  <img src="docs/screenshot-windows.png" alt="Dwa okna w ramkach Platinum na fioletowej tapecie ze splotem" width="100%"><br>
  <sub>Ramki okien 2×, czcionka tytułów z polskimi literami i tapeta ze splotem. Okna przygotowane do zrzutu</sub>
</p>

<p align="center">
  <img src="docs/screenshot-panel.png" alt="Pasek z ikonami Wi-Fi, Bluetooth, baterii i głośności" width="100%"><br>
  <sub>Ikony paska narysowane na jednej siatce 16×16</sub>
</p>

## Funkcje

- **Działający sprzęt:** klawiatura, gładzik, głośniki, słuchawki, mikrofon, kamera, Bluetooth, Wi-Fi i uśpienie.
- **Jedno sprawdzenie przed każdym restartem.** Mówi, czy z nowym jądrem klawiatura i sterowniki będą działać.
- **Pulpit z końca lat 90.:** ramki, czcionka, ikony, kursor, dźwięki, tapeta i pasujący przegląd okien.
- **Skróty jak na Macu bez programu w tle.** Cmd+C, Cmd+V i inne są częścią układu klawiatury, a Ctrl+C nadal przerywa program w terminalu.
- **Gesty gładzika:** zmiana obszaru roboczego, przegląd okien, pulpit i lista programów.
- **Kawa, czyli kubek na pasku,** nie daje ekranowi zgasnąć, z minutnikiem od 30 minut do 5 godzin.
- **Mniej w tle.** Zbędne usługi i powiadomienia są wyłączone, a jedno polecenie je przywraca.
- **Łatwo cofnąć.** Skrypty motywu, klawiatury i systemu mają `restore`, sterowniki mają `remove`.

## Jak zacząć

### Zanim zaczniesz

- MacBook8,1 z Fedorą Xfce (X11). Sprawdzone na Fedorze 45 z jądrem 7.3.10 w grudniu 2026.
- Klawiatura USB na pierwsze uruchomienie.
- Pakiety `dkms` i `kernel-devel` dla działającego jądra. Opcjonalnie `redshift` do cieplejszego ekranu wieczorem i `touchegg` do gestów (uruchom go przez `sudo systemctl enable --now touchegg`).

Dodaj dwa parametry jądra do wszystkich zainstalowanych jąder, a także do `GRUB_CMDLINE_LINUX` w `/etc/default/grub`, żeby dostały je też przyszłe:

```bash
sudo grubby --update-kernel=ALL --args="initcall_blacklist=dw_pci_driver_init mem_sleep_default=s2idle"
```

### Instalacja

```bash
git clone https://github.com/pi0trdotsys/mac12.git ~/mac12
cd ~/mac12

# sterowniki
bash drivers/install.sh test           # próbna kompilacja, nic nie zmienia
sudo bash drivers/install.sh install   # kamera i Bluetooth przez DKMS

# wygląd
bash theme/macos9.sh install           # motyw, ramki, ikony
bash theme/scale.sh big                # interfejs 2x
bash theme/extras.sh install           # czcionka, ikony programów, kursor, dźwięki, tapeta, Kawa
bash theme/dashboard.sh install        # przegląd okien (xfdashboard)
bash theme/panel.sh slim               # lżejszy pasek, zegar w jednym wierszu

# wygoda
bash keyboard/mac-keys.sh install      # Cmd+C/V/X/Z/A/S/F/T/W/Q, Cmd+spacja, Cmd+strzałki
bash apps/wieczor.sh install           # cieplejszy ekran wieczorem (redshift)
bash system/autostart.sh trim          # bez powiadomień o aktualizacjach i awariach na tym koncie
sudo bash system/services.sh trim      # wyłącza zbędne usługi
bash touchpad/setup.sh                 # gesty (touchegg)
```

Możesz uruchomić tylko wybrane części, a każdy skrypt opisuje się w nagłówku. Głośniki, słuchawki i mikrofon wymagają osobnego sterownika: [macbook8.1-speaker-driver](https://github.com/thomas-shirley/macbook8.1-speaker-driver) z poprawkami opisanymi w [`audio/`](audio/README.md).

Własną ikonę menu i awatar połóż w `local/icons/mac12-menu.svg` i `local/awatar.png`. Ten katalog nie trafia do repozytorium.

### Aktualizacja

Nowe jądro bez parametrów oznacza laptopa bez klawiatury. Aktualizuj ręcznie i sprawdź system przed restartem:

```bash
sudo dnf upgrade --refresh
bash ~/mac12/check-reboot.sh
```

| Wynik | Znaczenie |
|---|---|
| `mozna restartowac` | można bezpiecznie restartować |
| `mozna restartowac, ale czesc funkcji…` | dla nowego jądra brakuje modułu głośników, kamery lub Bluetooth |
| `STOP` | brakuje parametrów klawiatury albo plików startowych, nie restartuj |

## Sprzęt

| Element | Stan | Co jest potrzebne |
|---|---|---|
| Klawiatura, gładzik | działa | parametry jądra `initcall_blacklist=dw_pci_driver_init mem_sleep_default=s2idle` |
| Uśpienie | działa | `s2idle`; tryb `deep` psuje połączenie z klawiaturą |
| Głośniki, słuchawki, mikrofon | działa | [macbook8.1-speaker-driver](https://github.com/thomas-shirley/macbook8.1-speaker-driver) i poprawki z [`audio/`](audio/README.md) |
| Kamera FaceTime HD | działa, 30 kl./s | [facetimehd](https://github.com/patjak/facetimehd) |
| Bluetooth | działa | własny moduł [`mac12_btfix`](bluetooth/mac12_btfix.c) |
| Wi-Fi (BCM4350) | działa | Bluetooth uruchamiany po Wi-Fi |

[Opis sprzętu](docs/SPRZET.md) wyjaśnia, jak do tego doszło.

## Więcej skryptów

| Skrypt | Co robi |
|---|---|
| `bash wifi/test.sh 120` | przez 120 sekund szuka przerw w Wi-Fi |
| `sudo bash wifi/diagnose.sh "NAZWA SIECI"` | porównuje opcje sterownika Wi-Fi, razem ok. 7 minut |
| `sudo bash bluetooth/try.sh`, `sudo bash camera/try.sh` | próba Bluetooth lub kamery do następnego restartu, bez instalowania sterownika |
| `bash theme/desktop.sh apply` | gładki niebieski pulpit bez dolnego panelu |
| `sudo bash theme/login-screen.sh apply` | ekran logowania w tym samym stylu |
| `bash theme/battery-percent.sh` | procent baterii na pasku |
| `bash apps/install.sh` | instaluje mniej oczywiste programy open source z [`apps/lista.txt`](apps/lista.txt) |
| `bash apps/domyslna-przegladarka.sh falkon` | ustawia domyślną przeglądarkę: `falkon` albo `firefox` |

Są też gotowe ustawienia mpv, Firefoksa, zsh i dnf w katalogach [`mpv/`](mpv), [`firefox/`](firefox), [`zsh/`](zsh) i [`dnf/`](dnf). Dwa pierwsze wybierają filmy w H.264, bo ten procesor dekoduje je sprzętowo, a VP9 i AV1 już nie.

## Technologie

- Bash w skryptach instalacji i sprawdzania
- C w module jądra, budowanym przez DKMS
- Python do ikon, kursora, dźwięków, tapety, czcionki i Kawy (GTK 3)
- Xfce na X11, xfdashboard, touchegg i układ klawiatury XKB

## Dla deweloperów

```
mac12/
├─ check-reboot.sh             sprawdzenie przed restartem
├─ drivers/ bluetooth/ camera/ instalator DKMS, moduł jądra, skrypty do prób
├─ audio/ wifi/ touchpad/      poprawki dźwięku, narzędzia Wi-Fi, gesty
├─ theme/                      instalatory i generatory (ikony, kursor, dźwięki, tapeta, czcionka)
├─ keyboard/                   skróty Maca jako układ XKB
├─ system/                     usługi w tle i autostart
├─ apps/ mpv/ firefox/ zsh/    Kawa, lista programów, ustawienia
├─ tests/                      pytest, polecenia systemowe są udawane
└─ docs/                       opis sprzętu, baner, zrzuty ekranu
```

```bash
pip install -r requirements-dev.txt
python -m pytest tests
```

[CI](.github/workflows/ci.yml) uruchamia `shellcheck`, `ruff` i testy w kontenerze Fedory. Przy każdej zmianie i raz w tygodniu buduje też oba moduły na najnowszym jądrze Fedory. Samego sprzętu nie sprawdzi.

## Status projektu

Wszystko z tabeli sprzętu działa. Otwarte są jeszcze dwie rzeczy.

| Element | Stan |
|---|---|
| Klawiatura, uśpienie, dźwięk, kamera, Bluetooth | gotowe |
| Przerwy w Wi-Fi | nie wróciły, odkąd Bluetooth rusza później; nadal obserwowane |
| Zużycie baterii w uśpieniu | do zmierzenia |

## Licencja

[MIT](LICENSE), z wyjątkami:

- `bluetooth/mac12_btfix.c` jest na GPL-2.0
- `theme/xfdashboard/` jest na GPL-2.0-or-later
- czcionka *Mac12 System* jest na SIL OFL 1.1, jako pochodna [Sysfont](https://arnesava.github.io/sysfont) Arne Ekberga

Motyw GTK, bazowe ramki i ikony oraz zewnętrzne sterowniki są pobierane od autorów i nie ma ich w repozytorium.

Projekt nie jest związany z Apple. Mac, MacBook i Mac OS to znaki towarowe Apple Inc. Grafiki są własne.
