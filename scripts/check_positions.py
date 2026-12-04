#!/usr/bin/env python3
"""Check the hand-written Kinesis key-position map against the hardware.

- every POS_* is unique and covers 0..KINESIS_KEY_COUNT-1
- KEYS_L, KEYS_R and THUMBS partition all positions exactly once
- matrix transform, physical layout and every keymap layer have that many keys
- spot-check a few labels against what the original keymap binds there
"""

import re
import sys

from dtsparse import ROOT, c_defines, expand, keymap_layers, matrix_map, resolve_int, strip_comments

errors = []
defs = c_defines(ROOT / "config/kinesis_positions.h")
count = int(defs["KINESIS_KEY_COUNT"])

pos = {k: int(v) for k, v in defs.items() if k.startswith("POS_")}
if sorted(pos.values()) != list(range(count)):
    dupes = sorted({v for v in pos.values() if list(pos.values()).count(v) > 1})
    missing = sorted(set(range(count)) - set(pos.values()))
    errors.append(f"POS_* values are not exactly 0..{count - 1}: duplicates={dupes} missing={missing}")

groups = {g: [resolve_int(defs, t) for t in expand(defs, g)] for g in ("KEYS_L", "KEYS_R", "THUMBS")}
seen = {}
for g, members in groups.items():
    for p in members:
        if p in seen:
            errors.append(f"position {p} is in both {seen[p]} and {g}")
        seen[p] = g
if missing := sorted(set(range(count)) - set(seen)):
    errors.append(f"positions not in any hand group: {missing}")

# Same count everywhere the layout is described.
shield = ROOT / "module/boards/shields/pillzmod_pro"
n_map = len(matrix_map(shield / "pillzmod_pro.overlay"))
layout = strip_comments((shield / "pillzmod_pro-layouts.dtsi").read_text())
n_phys = len(re.findall(r"&key_physical_attrs", layout))
for what, n in (("matrix transform", n_map), ("physical layout", n_phys)):
    if n != count:
        errors.append(f"{what} has {n} keys, expected {count}")
for name, binds in keymap_layers(ROOT / "config/pillzmod_pro.keymap").items():
    if len(binds) != count:
        errors.append(f"keymap layer {name} has {len(binds)} bindings, expected {count}")

# Labels name the stock legend; the original keymap is stock, so they must agree.
ref = keymap_layers(ROOT / "reference/dcpedit/pillzmod_pro.keymap")["default_layer"]
expect = {"POS_ESC": "&kp ESC", "POS_F12": "&kp F12", "POS_PROG": "&mo 2", "POS_A": "&kp A",
          "POS_F": "&kp F", "POS_J": "&kp J", "POS_SCLN": "&kp SEMI", "POS_LCTL": "&kp LCTRL",
          "POS_BSPC": "&kp BSPC", "POS_SPC": "&kp SPACE", "POS_PGDN": "&kp PG_DN", "POS_UP": "&kp UP",
          "POS_RBRC": "&kp RBKT", "POS_PED1": "&kp A"}
for label, binding in expect.items():
    if ref[pos[label]] != binding:
        errors.append(f"{label}={pos[label]} but original keymap has {ref[pos[label]]!r} there, expected {binding!r}")

for e in errors:
    print(f"FAIL: {e}")
print(f"check_positions: {count} positions, L={len(groups['KEYS_L'])} R={len(groups['KEYS_R'])} "
      f"thumbs+pedals={len(groups['THUMBS'])} - {'FAILED' if errors else 'OK'}")
sys.exit(1 if errors else 0)
