#!/usr/bin/env python3
"""Assert the per-board main builds in build.yaml are identical except for
CONFIG_ZMK_KEYBOARD_NAME, so features (e.g. KeyPeek) never drift between
LF, SEA and REG. Stdlib only, so build.yaml is parsed line by line."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
text = (ROOT / "build.yaml").read_text()

entries = []
for chunk in re.split(r"^  - ", text, flags=re.M)[1:]:
    fields = {}
    for line in chunk.splitlines():
        line = line.split("#", 1)[0].strip()
        if ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
    entries.append(fields)

main = [e for e in entries if e.get("artifact-name", "").startswith("pillzmod_pro-nice_nano-studio-")]
if len(main) < 2:
    sys.exit(f"check_builds: expected the per-board builds in build.yaml, found {len(main)}")

def normalised(e):
    e = dict(e)
    e["cmake-args"] = re.sub(r'-DCONFIG_ZMK_KEYBOARD_NAME="[^"]*"', "", e.get("cmake-args", "")).strip()
    e.pop("artifact-name")
    return e

ref = normalised(main[0])
failed = False
for e in main[1:]:
    n = normalised(e)
    for key in sorted(set(ref) | set(n)):
        if ref.get(key) != n.get(key):
            failed = True
            print(f"check_builds: {e['artifact-name']} {key}={n.get(key)!r} "
                  f"differs from {main[0]['artifact-name']} ({ref.get(key)!r})")
if failed:
    sys.exit("check_builds: per-board builds must differ only in CONFIG_ZMK_KEYBOARD_NAME")
print(f"check_builds: {len(main)} board builds identical apart from the name")
