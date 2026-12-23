// SPDX-License-Identifier: GPL-2.0
/*
 * MacBook8,1: port szeregowy 00:15.5 przyjmuje jedno urzadzenie serdev, a jadro
 * przypisuje mu ACPI APPLE-UART-SSDC, wiec kontroler Bluetooth (BCM2E7C) dostaje
 * -EBUSY. Modul usuwa nieuzywane SSDC i rejestruje BCM2E7C; dalej dziala zwykly
 * sterownik hci_uart (hci_bcm). Nie dotyka sprzetu bezposrednio.
 */
#include <linux/acpi.h>
#include <linux/dmi.h>
#include <linux/module.h>
#include <linux/serdev.h>

static struct serdev_controller *ctrl;
static struct serdev_device *bt;

static const struct dmi_system_id models[] = {
	{ .matches = { DMI_MATCH(DMI_SYS_VENDOR, "Apple Inc."),
		       DMI_EXACT_MATCH(DMI_PRODUCT_NAME, "MacBook8,1") } },
	{ }
};

static int __init btfix_init(void)
{
	struct acpi_device *ssdc, *blth;
	struct serdev_device *old;
	struct device *dev;
	int err = -ENODEV;

	if (!dmi_check_system(models))
		return -ENODEV;

	ssdc = acpi_dev_get_first_match_dev("APPLE-UART-SSDC", NULL, -1);
	blth = acpi_dev_get_first_match_dev("BCM2E7C", NULL, -1);
	if (!ssdc || !blth)
		goto out;

	/* SSDC musi byc urzadzeniem serdev, bez sterownika, a BT jeszcze wolny. */
	dev = acpi_get_first_physical_node(ssdc);
	if (!dev || !dev->bus || strcmp(dev->bus->name, "serial") ||
	    dev->driver || acpi_get_first_physical_node(blth)) {
		pr_err("mac12_btfix: nieoczekiwany stan portu, nic nie zmieniam\n");
		goto out;
	}

	old = to_serdev_device(dev);
	if (!old->ctrl || old->ctrl->serdev != old)
		goto out;

	ctrl = old->ctrl;
	get_device(&ctrl->dev);

	bt = serdev_device_alloc(ctrl);
	if (!bt) {
		err = -ENOMEM;
		goto put_ctrl;
	}
	ACPI_COMPANION_SET(&bt->dev, blth);

	serdev_device_remove(old);
	err = serdev_device_add(bt);
	if (err) {
		pr_err("mac12_btfix: rejestracja BCM2E7C: %d\n", err);
		serdev_device_put(bt);
		goto put_ctrl;
	}
	pr_info("mac12_btfix: zarejestrowano kontroler Bluetooth\n");
	goto out;

put_ctrl:
	put_device(&ctrl->dev);
out:
	acpi_dev_put(ssdc);
	acpi_dev_put(blth);
	return err;
}

static void __exit btfix_exit(void)
{
	if (ctrl->serdev == bt)
		serdev_device_remove(bt);
	put_device(&ctrl->dev);
}

module_init(btfix_init);
module_exit(btfix_exit);
MODULE_DESCRIPTION("MacBook8,1 Bluetooth serdev fix");
MODULE_LICENSE("GPL");
MODULE_SOFTDEP("pre: 8250_lpss hci_uart");
