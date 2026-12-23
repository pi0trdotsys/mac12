# MacBook8,1 na Fedorze: co działa i dlaczego

[English](HARDWARE.md) · **Polski**

Sprawdzone na Fedorze 45 Xfce (X11), jądro 7.3.10, grudzień 2026.

| Element | Stan | Co jest potrzebne |
|---|---|---|
| Klawiatura i gładzik | działa | dwa parametry jądra (niżej) |
| Uśpienie | działa | tryb `s2idle` |
| Głośniki, słuchawki, mikrofon | działa | [thomas-shirley/macbook8.1-speaker-driver](https://github.com/thomas-shirley/macbook8.1-speaker-driver) i poprawki z [`audio/`](../audio) |
| Kamera | działa, 30 kl./s | [patjak/facetimehd](https://github.com/patjak/facetimehd), `drivers/install.sh` |
| Bluetooth | działa | moduł `mac12_btfix`, `drivers/install.sh` |
| Wi-Fi | działa | Bluetooth uruchamiany po Wi-Fi |
| Wideo | H.264 sprzętowo | VP9, AV1 i HEVC tylko programowo |

## Klawiatura i gładzik

Działają **tylko** z parametrami:

    initcall_blacklist=dw_pci_driver_init mem_sleep_default=s2idle

Każde nowe jądro musi je dostać, dlatego po aktualizacji uruchom `check-reboot.sh`. Tryb uśpienia `deep`
psuje magistralę SPI (`applespi: SPI transfer timed out`).

## Bluetooth

Port szeregowy `00:15.5` przyjmuje w jądrze jedno urządzenie. Pierwsze zgłasza się ACPI `APPLE-UART-SSDC`,
więc kontroler `BCM2E7C` dostaje odmowę:

    serial serial0-0: controller busy
    serial serial0-0: failure adding ACPI serdev device. status -EBUSY

Moduł [`mac12_btfix`](../bluetooth/mac12_btfix.c) zwalnia port i rejestruje kontroler, a dalej działa zwykły `hci_uart`.
Komunikaty `Failed to set baudrate` i `Patch file not found` nie przeszkadzają w działaniu.

## Wi-Fi, które zamiera

Objaw: po połączeniu sieć działa chwilę, potem przez 20–54 s nic nie przychodzi, w każdej sieci i przy dobrym sygnale.
W złym starcie Bluetooth ruszał 2 s **przed** Wi-Fi (to ta sama kość, BCM4350). Od kiedy usługa
[`mac12-bluetooth.service`](../bluetooth/mac12-bluetooth.service) uruchamia go po Wi-Fi, problem nie wrócił: po restarcie,
pod obciążeniem ani po uśpieniu. Związek z kolejnością jest prawdopodobny, ale nie udowodniony.

`wifi/test.sh` wykrywa takie przerwy, a `wifi/diagnose.sh` porównuje ustawienia sterownika.
