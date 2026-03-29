#!/usr/bin/env python3

from __future__ import annotations

import re
from pathlib import Path


LAYOUT = {
    "SW1": (39.8, 51.0, -12),
    "SW2": (59.4, 48.6, -10),
    "SW3": (79.0, 46.8, -8),
    "SW4": (98.6, 54.0, -6),
    "SW5": (118.2, 61.0, -8),
    "SW6": (159.8, 61.0, 8),
    "SW7": (179.4, 54.0, 6),
    "SW8": (199.0, 46.8, 8),
    "SW9": (218.6, 48.6, 10),
    "SW10": (238.2, 51.0, 12),
    "SW11": (37.0, 71.0, -12),
    "SW12": (56.6, 68.6, -10),
    "SW13": (76.2, 66.8, -8),
    "SW14": (95.8, 74.0, -6),
    "SW15": (115.4, 81.0, -8),
    "SW16": (162.6, 81.0, 8),
    "SW17": (182.2, 74.0, 6),
    "SW18": (201.8, 66.8, 8),
    "SW19": (221.4, 68.6, 10),
    "SW20": (241.0, 71.0, 12),
    "SW21": (34.2, 91.0, -12),
    "SW22": (53.8, 88.6, -10),
    "SW23": (73.4, 86.8, -8),
    "SW24": (93.0, 94.0, -6),
    "SW25": (112.6, 101.0, -8),
    "SW26": (165.4, 101.0, 8),
    "SW27": (185.0, 94.0, 6),
    "SW28": (204.6, 86.8, 8),
    "SW29": (224.2, 88.6, 10),
    "SW30": (243.8, 91.0, 12),
    "SW31": (76.0, 113.5, -24),
    "SW32": (95.0, 121.0, -14),
    "SW33": (114.0, 128.0, -4),
    "SW34": (164.0, 128.0, 4),
    "SW35": (183.0, 121.0, 14),
    "SW36": (202.0, 113.5, 24),
}

TARGETS = [
    Path("/Users/mituba/Documents/Playground/pcb/vaut36/kicad/ver2/ver1.kicad_pcb"),
    Path("/Users/mituba/Documents/Playground/pcb/vaut36/kicad/ver2_top/ver1.kicad_pcb"),
]


def iter_footprint_blocks(text: str):
    pos = 0
    while True:
        start = text.find("(footprint ", pos)
        if start == -1:
            return
        depth = 0
        for end in range(start, len(text)):
            ch = text[end]
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    yield start, end + 1, text[start : end + 1]
                    pos = end + 1
                    break
        else:
            raise ValueError("unterminated footprint block")


def update_block(block: str) -> str:
    ref_match = re.search(r'\(fp_text reference "(SW\d+)"', block)
    if not ref_match:
        return block

    ref = ref_match.group(1)
    if ref not in LAYOUT:
        return block

    x, y, rot = LAYOUT[ref]
    return re.sub(
        r"(\n\s*\(at )([^)]+)(\))",
        rf"\g<1>{x:.3f} {y:.3f} {rot}\g<3>",
        block,
        count=1,
    )


def update_file(path: Path) -> None:
    raw = path.read_bytes()
    original = raw.decode()
    parts = []
    cursor = 0

    for start, end, block in iter_footprint_blocks(original):
        parts.append(original[cursor:start])
        parts.append(update_block(block))
        cursor = end

    parts.append(original[cursor:])
    updated = "".join(parts)
    path.write_bytes(updated.encode())


def main() -> None:
    for path in TARGETS:
        update_file(path)
        print(f"updated {path}")


if __name__ == "__main__":
    main()
