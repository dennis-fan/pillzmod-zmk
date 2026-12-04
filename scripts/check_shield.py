#!/usr/bin/env python3
"""Diff the ported shield's hardware description against dcpedit's original.

Compares the parts that must not change in a port: the matrix transform, the
row/column GPIO lists, the 74HC595 node, SPI chip select and the LED pins.
Formatting/comment differences are ignored.
"""

import re
import sys

from dtsparse import ROOT, angle_block, matrix_map, strip_comments

ported = ROOT / "module/boards/shields/pillzmod_pro/pillzmod_pro.overlay"
original = ROOT / "reference/dcpedit/pillzmod_pro.overlay"


def prop(path, name):
    text = strip_comments(path.read_text())
    m = re.search(rf"(?<![\w-]){re.escape(name)}\s*=", text)
    if not m:
        return None
    return " ".join(angle_block(text, m.end()).replace(",", " ").split())


def node_props(path, node_re):
    text = strip_comments(path.read_text())
    m = re.search(node_re + r"\s*\{(.*?)\};", text, flags=re.S)
    return sorted(" ".join(line.split()) for line in m.group(1).split(";") if line.strip())


checks = {
    "matrix transform map": (matrix_map(ported), matrix_map(original)),
    "col-gpios": (prop(ported, "col-gpios"), prop(original, "col-gpios")),
    "row-gpios": (prop(ported, "row-gpios"), prop(original, "row-gpios")),
    "SPI cs-gpios": (prop(ported, "cs-gpios"), prop(original, "cs-gpios")),
    "74HC595 node": (node_props(ported, r"595@0"), node_props(original, r"595@0")),
    "LED 0 (caps)": (node_props(ported, r"led_0:\s*led_0"), node_props(original, r"led_0:\s*led_0")),
    "LED 1 (num)": (node_props(ported, r"led_1:\s*led_1"), node_props(original, r"led_1:\s*led_1")),
    "LED 2 (scroll)": (node_props(ported, r"led_2:\s*led_2"), node_props(original, r"led_2:\s*led_2")),
}

failed = False
for name, (new, old) in checks.items():
    ok = new == old and new not in (None, [])
    failed |= not ok
    print(f"{'ok  ' if ok else 'FAIL'} {name}")
    if not ok:
        print(f"     ported:   {new}\n     original: {old}")
print(f"check_shield: {'FAILED' if failed else 'OK'}")
sys.exit(1 if failed else 0)
