#!/usr/bin/env python3
"""Enforce that the keymap can always be recovered and re-paired from the
keyboard itself: no ZMK Studio, no reset button (it's inside the case).

Required, each on a key reachable from the base layer by holding, toggling
or switching layers, or on a combo active on the base layer:
  - &bootloader            (flash new firmware)
  - &bt BT_SEL 0 .. 3      (Bluetooth profiles 1-4)
  - &bt BT_CLR             (clear the current profile's pairing)
  - &bt BT_CLR_ALL         (clear every profile's pairing)

"Reachable" follows the layer graph: a layer counts once some binding on an
already-reachable layer activates it (&mo/&lt/&tog/&to/&sl, or a custom
behaviour such as a hold-tap or tap-dance whose definition names the
layer). For a layer reached only by holding a key, the required binding must
not sit on that same key. A combo counts if it has no `layers` property or
lists the base layer (layer 0).

Usage: check_essentials.py [KEYMAP]   (default config/pillzmod_pro.keymap)
"""

import re
import sys
from pathlib import Path

from dtsparse import ROOT, c_defines, keymap_layers, strip_comments

REQUIRED = {
    "bootloader": "&bootloader",
    "Bluetooth profile 1": "&bt BT_SEL 0",
    "Bluetooth profile 2": "&bt BT_SEL 1",
    "Bluetooth profile 3": "&bt BT_SEL 2",
    "Bluetooth profile 4": "&bt BT_SEL 3",
    "Bluetooth clear": "&bt BT_CLR",
    "Bluetooth clear all": "&bt BT_CLR_ALL",
}
LAYER_BUILTINS = {"mo": 0, "lt": 0, "tog": 0, "to": 0, "sl": 0}  # behaviour -> index of its layer argument
MOMENTARY = {"mo", "lt"}


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "config/pillzmod_pro.keymap"
    text = strip_comments(path.read_text())
    layers = keymap_layers(path)
    names = list(layers)
    ldefs = {k: int(v) for k, v in c_defines(path).items() if k.startswith("LAYER_") and v.isdigit()}
    pos = {int(v): k for k, v in c_defines(ROOT / "config/kinesis_positions.h").items()
           if k.startswith("POS_") and v.isdigit()}

    # Custom behaviours that mention layers (hold-taps, tap-dances, macros):
    # binding them activates those layers, momentarily unless they only &to/&tog.
    custom = {}
    for m in re.finditer(r"(\w+)\s*:\s*\1\s*\{", text):
        depth, j = 1, m.end()
        while depth:
            depth += {"{": 1, "}": -1}.get(text[j], 0)
            j += 1
        custom[m.group(1)] = text[m.end() : j - 1]

    def activates(binding: str) -> list[tuple[int, bool]]:
        """Layers a binding activates, each with whether it's held (momentary)."""
        tok = binding.split()
        name, args = tok[0][1:], tok[1:]
        lay = lambda t: ldefs.get(t, int(t) if t.isdigit() else None)
        if name in LAYER_BUILTINS and len(args) > LAYER_BUILTINS[name]:
            i = lay(args[LAYER_BUILTINS[name]])
            return [(i, name in MOMENTARY)] if i is not None else []
        out = [(lay(a), True) for a in args if a in ldefs]
        if name in custom:
            body = custom[name]
            out += [(ldefs[t], kind not in ("to", "tog")) for kind, t in re.findall(r"&(\w+)\s+(LAYER_\w+)", body)]
        return [(i, held) for i, held in out if i is not None]

    # Breadth-first over the layer graph from the base layer.
    via: dict[int, list[tuple[int, int, bool]]] = {0: []}  # layer -> [(from layer, key, held)]
    todo = [0]
    while todo:
        li = todo.pop(0)
        for p, b in enumerate(layers[names[li]]):
            for target, held in activates(b):
                if 0 <= target < len(names) and target != li:
                    first = target not in via
                    via.setdefault(target, []).append((li, p, held))
                    if first:
                        todo.append(target)

    # Combos active on the base layer: name -> (binding, key positions).
    combos = {}
    for name, body in re.findall(r"(\w+)\s*\{([^{}]*key-positions[^{}]*)\}", text):
        if "bindings" not in body:
            continue
        lm = re.search(r"layers\s*=\s*<([^>]*)>", body)
        if lm and 0 not in [ldefs.get(t, int(t) if t.isdigit() else -1) for t in lm.group(1).split()]:
            continue
        bnd = " ".join(re.search(r"bindings\s*=\s*<([^>]*)>", body).group(1).split())
        keys = re.search(r"key-positions\s*=\s*<([^>]*)>", body).group(1).split()
        combos[name] = (bnd, keys)

    errors, found = [], {}
    for label, want in REQUIRED.items():
        hits = []
        for li in via:
            for p, b in enumerate(layers[names[li]]):
                if b != want:
                    continue
                routes = via[li]
                # On a held layer, the binding can't be on the only key(s) holding it.
                if li == 0 or any(not held or key != p for _, key, held in routes):
                    hits.append((li, p))
        combo_hits = [f"combo {n} ({' + '.join(k)})" for n, (b, k) in combos.items() if b == want]
        if not hits and combo_hits:
            found[label] = combo_hits[0]
        elif hits:
            li, p = hits[0]
            route = "base layer" if li == 0 else "via " + ", ".join(
                f"{names[f]} {pos.get(k, k)}{' (hold)' if h else ''}" for f, k, h in via[li])
            found[label] = f"{names[li]} {pos.get(p, p)} ({route})"
        else:
            unreachable = [names[li] for li, binds in enumerate(layers.values()) if want in binds and li not in via]
            errors.append(f"{label} ({want}) is not on any reachable key"
                          + (f"; it is on unreachable layer(s) {unreachable}" if unreachable else ""))

    for label, where in found.items():
        print(f"ok   {label}: {where}")
    for e in errors:
        print(f"FAIL {e}")
    print(f"check_essentials: {len(found)}/{len(REQUIRED)} recovery keys reachable - {'FAILED' if errors else 'OK'}")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
