"""Tiny helpers for pulling things out of .keymap / .overlay / .h files.

Not a devicetree parser - just enough structure for the repo's checks, with
no third-party dependencies so the checks run on a bare macOS python3.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def strip_comments(text: str) -> str:
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return re.sub(r"//[^\n]*", "", text)


def angle_block(text: str, start: int) -> str:
    """Return the contents of the <...> starting at/after index `start`."""
    i = text.index("<", start)
    depth = 0
    for j in range(i, len(text)):
        if text[j] == "<":
            depth += 1
        elif text[j] == ">":
            depth -= 1
            if depth == 0:
                return text[i + 1 : j]
    raise ValueError("unterminated <...>")


def split_bindings(block: str) -> list[str]:
    """'&kp A &mo 1 &trans' -> ['&kp A', '&mo 1', '&trans']"""
    parts = re.split(r"(?=&)", " ".join(block.split()))
    return [p.strip() for p in parts if p.strip()]


def keymap_layers(path: Path) -> dict[str, list[str]]:
    """Map layer node name -> list of bindings, from the `keymap` node."""
    text = strip_comments(path.read_text())
    km = re.search(r'compatible\s*=\s*"zmk,keymap"\s*;', text)
    if not km:
        raise ValueError(f"{path}: no zmk,keymap node")
    layers = {}
    for m in re.finditer(r"(\w+)\s*\{[^{}]*?bindings\s*=", text[km.end() :]):
        name = m.group(1)
        block = angle_block(text, km.end() + m.end())
        layers[name] = split_bindings(block)
    return layers


def matrix_map(path: Path) -> list[tuple[int, int]]:
    text = strip_comments(path.read_text())
    m = re.search(r'compatible\s*=\s*"zmk,matrix-transform"', text)
    block = angle_block(text, text.index("map", m.end()))
    return [(int(r), int(c)) for r, c in re.findall(r"RC\(\s*(\d+)\s*,\s*(\d+)\s*\)", block)]


def c_defines(path: Path) -> dict[str, str]:
    """#define NAME value (with backslash continuations joined)."""
    text = strip_comments(path.read_text()).replace("\\\n", " ")
    return {
        m.group(1): " ".join(m.group(2).split())
        for m in re.finditer(r"^\s*#define\s+(\w+)[ \t]+(.*)$", text, flags=re.M)
    }


def expand(defs: dict[str, str], name: str) -> list[str]:
    """Recursively expand an object-like macro into its leaf tokens."""
    out = []
    for tok in defs[name].split():
        out.extend(expand(defs, tok) if tok in defs and not defs[tok].isdigit() else [tok])
    return out


def resolve_int(defs: dict[str, str], tok: str) -> int:
    while not tok.isdigit():
        tok = defs[tok]
    return int(tok)


def physical_keys(path: Path) -> list[tuple[int, ...]]:
    """`&key_physical_attrs w h x y rot rx ry` entries, in order.

    Units as in ZMK: 1u = 100, rotation in hundredths of a degree (clockwise
    positive), rx/ry the pivot. Negative values are written `(-2000)`.
    """
    text = strip_comments(path.read_text())
    cells = re.findall(r"&key_physical_attrs((?:\s+(?:\(\s*-?\d+\s*\)|-?\d+)){7})", text)
    return [tuple(int(v.strip("() ")) for v in re.findall(r"\(\s*-?\d+\s*\)|-?\d+", c)) for c in cells]
