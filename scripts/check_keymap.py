#!/usr/bin/env python3
"""Check the KA2-only parts of config/pillzmod_pro.keymap against dcpedit's
original Kinesis keymap.

Most of the keymap started as a port of a Glove80 layout by
scripts/port_glove80.py. What stays Kinesis is checked here,
key by key, so an accidental edit fails CI while deliberate changes are
listed in one place (INTENTIONAL):
  - the layer list: the ported Glove80 layers, then Keypad, System and Nav
  - on the base layer, the keys the Glove80 has no equivalent for: the
    function row (Esc, F1-F12, PrtSc, ScrLk, Pause, Keypad, Program) and the
    three pedals
  - the Keypad and System layers

Every layer must also have exactly 89 bindings (one per KA2 position).
"""

import sys

from dtsparse import ROOT, c_defines, keymap_layers
from port_glove80 import KA2_ONLY_BASE, SKIP_LAYERS, SRC

P = {k: int(v) for k, v in c_defines(ROOT / "config/kinesis_positions.h").items() if k.startswith("POS_") and v.isdigit()}
names = {v: k for k, v in P.items()}

ported = [n for n in keymap_layers(SRC) if n not in SKIP_LAYERS]
BASE = ported[0]
HAND = ["device_layer", "system_layer"]  # stock Kinesis layers, checked key by key
NEW = ["nav_layer"]  # KA2-only additions with no stock version (only counted)

# (layer, position) -> binding now expected there. Original binding is implied.
# Layer numbers are resolved, so "&tog 7" is "&tog LAYER_Keypad".
INTENTIONAL: dict[tuple[str, int], str] = {
    # Keypad and System moved up to layers 7 and 8, after the ported layers.
    (BASE, P["POS_KPAD"]): "&tog 7",
    (BASE, P["POS_PROG"]): "&mo 8",
    # Soft-off on Program + F12 (hold 1 s, wake with the reset button)
    ("system_layer", P["POS_F12"]): "&soft_off",
    # Bluetooth moved from Program + F1-F4 / F9 to Program + 1-4 / 6, plus
    # clear-all on Program + 7: F1, F4 and F10 share matrix row 13 with
    # Program and are masked while it's held, so Program + them can't work.
    **{("system_layer", P[k]): "&trans" for k in ("POS_F1", "POS_F2", "POS_F3", "POS_F4", "POS_F9")},
    **{("system_layer", P[f"POS_N{i + 1}"]): f"&bt BT_SEL {i}" for i in range(4)},
    ("system_layer", P["POS_N6"]): "&bt BT_CLR",
    ("system_layer", P["POS_N7"]): "&bt BT_CLR_ALL",
    # Program + T: Typing layer (home-row mods off). Program + H: back to the
    # HRM base layer. Replaces the Glove80 Magic layer's layer switches.
    ("system_layer", P["POS_T"]): "&to 1",
    ("system_layer", P["POS_H"]): "&to 0",
}

orig = keymap_layers(ROOT / "reference/dcpedit/pillzmod_pro.keymap")
orig[BASE] = orig.pop("default_layer")
new = keymap_layers(ROOT / "config/pillzmod_pro.keymap")

nums = {k: v for k, v in c_defines(ROOT / "config/pillzmod_pro.keymap").items() if v.isdigit()}
new = {layer: [" ".join(nums.get(t, t) for t in b.split()) for b in binds] for layer, binds in new.items()}

errors = []
if list(new) != ported + HAND + NEW:
    errors.append(f"layer list: expected {ported + HAND + NEW}, found {list(new)}")

for layer, binds in new.items():  # hand edits: a missing binding would shift every key after it
    if len(binds) != 89:
        errors.append(f"{layer}: {len(binds)} bindings, expected 89")

checked = {BASE: sorted(KA2_ONLY_BASE), **{layer: range(len(orig[layer])) for layer in HAND}}
seen = set()
for layer, positions in checked.items():
    binds = new.get(layer, [])
    if len(binds) != 89:
        continue
    for i in positions:
        before, now = orig[layer][i], binds[i]
        want = INTENTIONAL.get((layer, i))
        if want is not None:
            seen.add((layer, i))
            if now != want:
                errors.append(f"{layer}[{names.get(i, i)}]: expected intentional change to {want!r}, found {now!r}")
        elif now != before:
            errors.append(f"{layer}[{names.get(i, i)}]: {before!r} -> {now!r} (not listed in INTENTIONAL)")
for key in INTENTIONAL.keys() - seen:
    errors.append(f"INTENTIONAL entry {key} not found in keymap")

for e in errors:
    print(f"FAIL: {e}")
total = sum(len(p) for p in checked.values())
print(f"check_keymap: {total} Kinesis bindings checked in {len(checked)} layers, "
      f"{len(INTENTIONAL)} intentional changes - {'FAILED' if errors else 'OK'}")
sys.exit(1 if errors else 0)
