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

# Primary labels are numeric; aliases (POS_LT_BIG_OUT -> POS_BSPC ...) must resolve to one.
pos = {k: int(v) for k, v in defs.items() if k.startswith("POS_") and v.isdigit()}
alias = {k: resolve_int(defs, v) for k, v in defs.items() if k.startswith("POS_") and not v.isdigit()}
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

# Shape aliases must match the physical layout: BIG keys are 2u tall, the rest
# 1u; IN is nearer the middle than OUT; TOP sits above MID above LOW.
phys = [tuple(map(int, m)) for m in re.findall(r"&key_physical_attrs\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)", layout)]
if len(phys) == count:
    centre = (min(x for _, _, x, _ in phys) + max(x + w for w, _, x, _ in phys)) / 2
    for side in ("LT", "RT"):
        a = {k.split("_", 2)[2]: phys[v] for k, v in alias.items() if k.startswith(f"POS_{side}_")}
        dist = {k: abs(x + w / 2 - centre) for k, (w, h, x, y) in a.items()}
        checks = [
            ("BIG keys are 2u tall", a["BIG_IN"][1] == a["BIG_OUT"][1] == 200),
            ("BIG_IN nearer middle than BIG_OUT", dist["BIG_IN"] < dist["BIG_OUT"]),
            ("TOP_IN nearer middle than TOP_OUT", dist["TOP_IN"] < dist["TOP_OUT"]),
            ("TOP above MID above LOW", a["TOP_IN"][3] < a["MID"][3] < a["LOW"][3]),
            ("MID/LOW are the innermost column", dist["MID"] == dist["LOW"] < dist["BIG_IN"]),
        ]
        errors += [f"{side} thumb aliases: expected {what}" for what, ok in checks if not ok]
    peds = [phys[alias[f"POS_PED_{s}"]][2] for s in "LMR"]
    if peds != sorted(peds):
        errors.append("pedal aliases POS_PED_L/M/R are not left to right")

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
