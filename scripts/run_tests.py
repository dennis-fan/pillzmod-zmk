#!/usr/bin/env python3
"""Run the ZMK behaviour tests in tests/.

Each tests/<case>/ holds a native_sim.keymap (which #includes the real
config/pillzmod_pro.keymap and scripts simulated key presses), an
events.patterns sed filter and the expected keycode_events.snapshot. This is
the same mechanism as zmk/app/run-test.sh, built for the native_sim test board
so no hardware is needed. Runs inside the ZMK build container.

Usage: run_tests.py [--accept] [FILTER]
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

args = sys.argv[1:]
accept = "--accept" in args
args = [a for a in args if a != "--accept"]
flt = args[0] if args else ""

cases = sorted(p.parent for p in (ROOT / "tests").glob("*/native_sim.keymap") if flt in p.parent.name)
if not cases:
    sys.exit(f"no test cases match {flt!r}")

results = []
for case in cases:
    build = ROOT / ".build" / "tests" / case.name
    cmd = ["west", "build", "-p", "-s", str(ROOT / "zmk/app"), "-d", str(build),
           "-b", "native_sim//zmk_test_mock", "--", "-DCONFIG_ASSERT=y", "-DCONFIG_ZMK_POINTING=y", "-DCONFIG_ZMK_KEYPEEK_LAYER_NOTIFIER=n", f"-DZMK_CONFIG={case}"]
    log = build.parent / f"{case.name}.build.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("w") as f:
        rc = subprocess.run(cmd, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT).returncode
    if rc:
        print(f"BUILD FAILED: {case.name} (see {log.relative_to(ROOT)})")
        print("".join(log.read_text().splitlines(True)[-25:]))
        results.append((case.name, False))
        continue

    raw = subprocess.run([str(build / "zephyr/zmk.exe")], capture_output=True, text=True, timeout=120).stdout
    lines = [l.split("> ", 1)[-1] for l in raw.splitlines()]
    (build / "keycode_events_full.log").write_text("\n".join(lines) + "\n")
    filtered = subprocess.run(["sed", "-n", "-f", str(case / "events.patterns")],
                              input="\n".join(lines) + "\n", capture_output=True, text=True).stdout
    (build / "keycode_events.log").write_text(filtered)

    snap = case / "keycode_events.snapshot"
    if accept:
        snap.write_text(filtered)
        print(f"ACCEPTED: {case.name}")
        results.append((case.name, True))
        continue
    expected = snap.read_text() if snap.exists() else ""
    ok = expected.strip() == filtered.strip()
    if not ok:
        diff = subprocess.run(["diff", "-u", str(snap), str(build / "keycode_events.log")],
                              capture_output=True, text=True).stdout
        print(f"FAILED: {case.name}\n{diff}")
    else:
        print(f"PASS: {case.name}")
    results.append((case.name, ok))

failed = [n for n, ok in results if not ok]
print(f"\n{len(results) - len(failed)}/{len(results)} test cases passed")
sys.exit(1 if failed else 0)
