#!/usr/bin/env python3
"""Build every target in build.yaml (or those matching a filter).

Runs inside the ZMK build container (see Justfile / CI). Outputs land in
firmware/<artifact-name>.uf2, and each build dir is kept in .build/<artifact>
so scripts/check_devicetree.py can inspect the generated devicetree.

Usage: build.py [FILTER]   # FILTER is a substring of the artifact name
"""

import shutil
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def targets():
    matrix = yaml.safe_load((ROOT / "build.yaml").read_text())
    for t in matrix.get("include", []):
        board = t["board"]
        shield = t.get("shield", "")
        artifact = t.get("artifact-name") or (
            f"{shield}-{board}" if shield else board
        ).replace("/", "_")
        yield board, shield, t.get("snippet", ""), artifact, t.get("cmake-args", "")


def main():
    flt = sys.argv[1] if len(sys.argv) > 1 else ""
    out = ROOT / "firmware"
    out.mkdir(exist_ok=True)
    built = 0
    for board, shield, snippet, artifact, cmake_args in targets():
        if flt and flt not in artifact:
            continue
        build_dir = ROOT / ".build" / artifact
        cmd = ["west", "build", "-p", "-s", str(ROOT / "zmk/app"), "-d", str(build_dir), "-b", board]
        if snippet:
            cmd += ["-S", snippet]
        cmd += [
            "--",
            f"-DZMK_CONFIG={ROOT / 'config'}",
            f"-DZMK_EXTRA_MODULES={ROOT / 'module'}",
        ]
        if shield:
            cmd.append(f"-DSHIELD={shield}")
        if cmake_args:
            cmd += cmake_args.split()
        print(f"\n=== Building {artifact}\n$ {' '.join(cmd)}", flush=True)
        subprocess.run(cmd, check=True, cwd=ROOT)
        uf2 = build_dir / "zephyr" / "zmk.uf2"
        shutil.copy(uf2, out / f"{artifact}.uf2")
        print(f"=== {artifact}: {out / (artifact + '.uf2')} ({uf2.stat().st_size} bytes)")
        built += 1
    if not built:
        sys.exit(f"No build.yaml target matches {flt!r}")


if __name__ == "__main__":
    main()
