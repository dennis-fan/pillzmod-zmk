#!/usr/bin/env python3
"""Compare config/pillzmod_pro.keymap with dcpedit's original, key by key.

Every difference must be listed in INTENTIONAL below, so an accidental edit
(wrong position, dropped key, shifted row) fails CI while deliberate changes
are documented in one place.
"""

import sys

from dtsparse import ROOT, c_defines, keymap_layers

P = {k: int(v) for k, v in c_defines(ROOT / "config/kinesis_positions.h").items() if k.startswith("POS_") and v.isdigit()}

# (layer, position) -> binding now expected there. Original binding is implied.
INTENTIONAL: dict[tuple[str, int], str] = {
    # Step 3: timeless home-row mods, CAGS (pinky -> index), per user's layout
    ("default_layer", P["POS_A"]): "&hml LCTRL A",
    ("default_layer", P["POS_S"]): "&hml LALT S",
    ("default_layer", P["POS_D"]): "&hml LGUI D",
    ("default_layer", P["POS_F"]): "&hml LSHFT F",
    ("default_layer", P["POS_J"]): "&hmr RSHFT J",
    ("default_layer", P["POS_K"]): "&hmr RGUI K",
    ("default_layer", P["POS_L"]): "&hmr LALT L",
    ("default_layer", P["POS_SCLN"]): "&hmr RCTRL SEMI",
    # User's thumb layout: Cmd on the left Ctrl key, Space/Backspace on the
    # left big keys (Delete dropped), Enter on both right big keys.
    ("default_layer", P["POS_LCTL"]): "&kp LGUI",
    ("default_layer", P["POS_BSPC"]): "&kp SPACE",
    ("default_layer", P["POS_DEL"]): "&kp BSPC",
    ("default_layer", P["POS_SPC"]): "&kp ENTER",
    # Step 4: soft-off on Program + F12 (hold 1 s, wake with reset button)
    ("system_layer", P["POS_F12"]): "&soft_off",
}

orig = keymap_layers(ROOT / "reference/dcpedit/pillzmod_pro.keymap")
new = keymap_layers(ROOT / "config/pillzmod_pro.keymap")

# Resolve numeric #defines used in bindings (e.g. "&tog KEYPAD" -> "&tog 1").
nums = {k: v for k, v in c_defines(ROOT / "config/pillzmod_pro.keymap").items() if v.isdigit()}
new = {layer: [" ".join(nums.get(t, t) for t in b.split()) for b in binds] for layer, binds in new.items()}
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
