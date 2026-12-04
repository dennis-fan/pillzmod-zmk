#!/usr/bin/env python3
"""Compare config/pillzmod_pro.keymap with dcpedit's original, key by key.

Every difference must be listed in INTENTIONAL below, so an accidental edit
(wrong position, dropped key, shifted row) fails CI while deliberate changes
are documented in one place.
"""

import sys

from dtsparse import ROOT, c_defines, keymap_layers

P = {k: int(v) for k, v in c_defines(ROOT / "config/kinesis_positions.h").items() if k.startswith("POS_")}

# (layer, position) -> binding now expected there. Original binding is implied.
INTENTIONAL: dict[tuple[str, int], str] = {}

orig = keymap_layers(ROOT / "reference/dcpedit/pillzmod_pro.keymap")
new = keymap_layers(ROOT / "config/pillzmod_pro.keymap")
names = {v: k for k, v in P.items()}

errors = []
if list(orig) != list(new):
    errors.append(f"layer list changed: {list(orig)} -> {list(new)}")
seen = set()
for layer, binds in new.items():
    old = orig.get(layer, [])
    for i, b in enumerate(binds):
        before = old[i] if i < len(old) else None
        want = INTENTIONAL.get((layer, i))
        if want is not None:
            seen.add((layer, i))
            if b != want:
                errors.append(f"{layer}[{names.get(i, i)}]: expected intentional change to {want!r}, found {b!r}")
        elif b != before:
            errors.append(f"{layer}[{names.get(i, i)}]: {before!r} -> {b!r} (not listed in INTENTIONAL)")
for key in INTENTIONAL.keys() - seen:
    errors.append(f"INTENTIONAL entry {key} not found in keymap")

for e in errors:
    print(f"FAIL: {e}")
total = sum(len(b) for b in new.values())
print(f"check_keymap: {total} bindings in {len(new)} layers, {len(INTENTIONAL)} intentional changes - "
      f"{'FAILED' if errors else 'OK'}")
sys.exit(1 if errors else 0)
