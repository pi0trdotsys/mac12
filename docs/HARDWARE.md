# Linux on the MacBook8,1: what works and why

**English** · [Polski](SPRZET.md)

Checked on Fedora 45 Xfce (X11), kernel 7.3.10, December 2026.

## Keyboard and trackpad

They work **only** with these kernel parameters:

    initcall_blacklist=dw_pci_driver_init mem_sleep_default=s2idle

Every new kernel has to get them, so run `check-reboot.sh` after an update. The `deep` sleep mode breaks the SPI bus
(`applespi: SPI transfer timed out`).

## Bluetooth

In the kernel, serial port `00:15.5` accepts one device. The ACPI device `APPLE-UART-SSDC` registers first, so the
controller `BCM2E7C` is refused:

    serial serial0-0: controller busy
    serial serial0-0: failure adding ACPI serdev device. status -EBUSY

[`mac12_btfix`](../bluetooth/mac12_btfix.c) frees the port and registers the controller; the stock `hci_uart` driver
does the rest. The messages `Failed to set baudrate` and `Patch file not found` do not stop it from working.

## Wi-Fi that stalls

Symptom: after connecting, the network works for a moment, then nothing arrives for 20-54 s, on every network and with
a good signal. In a bad boot Bluetooth started 2 s **before** Wi-Fi (both are in one chip, BCM4350). Since
[`mac12-bluetooth.service`](../bluetooth/mac12-bluetooth.service) starts it after Wi-Fi, the problem has not come back:
not after a reboot, under load or after sleep. The link to the start order is likely, but not proven.

## Camera

[facetimehd](https://github.com/patjak/facetimehd) with firmware 5.60.0 gives an even 30 fps. An open camera blocks sleep.
Plain `mpv` buffers about 1 s of the picture; the `[kamera]` profile in [`mpv/mpv.conf`](../mpv/mpv.conf) removes that.

## Video

The Intel HD 5300 decodes H.264 in hardware. VP9, AV1 and HEVC are software only.
