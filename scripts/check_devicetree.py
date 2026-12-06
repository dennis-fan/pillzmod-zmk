#!/usr/bin/env python3
"""Assert the *generated* devicetree of the last pillzmod_pro build is wired
the way the PCB expects. Catches board-definition changes upstream (e.g. the
pro_micro_spi label or pin map moving) that a source diff can't see.

Run after `just build`. Reads .build/<artifact>/zephyr/zephyr.dts.
"""

import re
import sys

from dtsparse import ROOT

builds = sorted((ROOT / ".build").glob("pillzmod_pro*/zephyr/zephyr.dts"))
if not builds:
    sys.exit("check_devicetree: no pillzmod_pro build found - run `just build` first")

failed = False
for dts_path in builds:
    dts = dts_path.read_text()
    cfg = (dts_path.parent / ".config").read_text()

    def node(label):
        m = re.search(rf"\b{label}: [^{{]*\{{(.*?)\n\t*\}};", dts, flags=re.S)
        return m.group(1) if m else ""

    # The node that directly contains the 595 must be the one labelled pro_micro_spi.
    before_595 = dts[: dts.index("shifter: 595@0")]
    parent = before_595[before_595.rindex(": spi@") - 40 : before_595.rindex(": spi@")]
    kscan = node("kscan0")
    rows = re.search(r"row-gpios = (.*?);", kscan, flags=re.S)
    cols = re.search(r"col-gpios = (.*?);", kscan, flags=re.S)
    chosen = re.search(r"chosen \{(.*?)\};", dts, flags=re.S).group(1)

    checks = [
        ("74HC595 node enabled", 'compatible = "zmk,gpio-595"' in node("shifter") and 'status = "okay"' in node("shifter")),
        ("595 sits on pro_micro_spi (spi1)", "spi1: pro_micro_spi" in parent),
        ("SPI chip select = pro_micro D10, active low", "cs-gpios = < &pro_micro 0xa 0x1 >" in dts),
        # NRF_PSEL(fn, port, pin) = fn << 24 | (port * 32 + pin); SCK=4 MOSI=5 MISO=6
        ("SPI pins SCK=P1.13 MOSI=P0.10 MISO=P1.11",
         "psels = < 0x400002d >, < 0x500000a >, < 0x600002b >" in node("spi1_default")),
        ("15 matrix rows on pro_micro pins", rows is not None and rows.group(1).count("&pro_micro") == 15),
        ("7 matrix columns on the 595", cols is not None and cols.group(1).count("&shifter") == 7),
        ("diode direction col2row", 'diode-direction = "col2row"' in kscan),
        ("caps LED gpio1 1", "gpios = < &gpio1 0x1 0x20 >" in node("led_0")),
        ("num LED gpio1 2", "gpios = < &gpio1 0x2 0x20 >" in node("led_1")),
        ("scroll LED gpio1 7", "gpios = < &gpio1 0x7 0x20 >" in node("led_2")),
        ("chosen kscan + physical layout", "zmk,kscan = &kscan0" in chosen and "zmk,physical-layout = &physical_layout0" in chosen),
        ("CONFIG_SPI=y", "\nCONFIG_SPI=y" in cfg),
        ("CONFIG_ZMK_HID_INDICATORS=y", "\nCONFIG_ZMK_HID_INDICATORS=y" in cfg),
        ("CONFIG_LED=y", "\nCONFIG_LED=y" in cfg),
        ("CONFIG_GPIO_595=y", "\nCONFIG_GPIO_595=y" in cfg),
        # Name is set per board in build.yaml; BLE device names max out at 16 chars.
        ("keyboard name set, <= 16 chars", re.search(r'\nCONFIG_ZMK_KEYBOARD_NAME="[^"]{1,16}"\n', cfg) is not None),
    ]
    checks.append(("CONFIG_ZMK_PM_SOFT_OFF=y", "\nCONFIG_ZMK_PM_SOFT_OFF=y" in cfg))
    checks.append(("soft_off hold-time-ms = 1000", re.search(r"z_so_off \{[^}]*hold-time-ms = < 0x3e8 >", dts) is not None))
    if "studio" in dts_path.parts[-3]:
        checks.append(("CONFIG_ZMK_STUDIO=y", "\nCONFIG_ZMK_STUDIO=y" in cfg))

    print(f"== {dts_path.relative_to(ROOT)}")
    for name, ok in checks:
        failed |= not ok
        print(f"{'ok  ' if ok else 'FAIL'} {name}")

print(f"check_devicetree: {'FAILED' if failed else 'OK'}")
sys.exit(1 if failed else 0)
