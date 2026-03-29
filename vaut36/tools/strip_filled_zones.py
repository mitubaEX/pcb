#!/usr/bin/env python3

from __future__ import annotations

from pathlib import Path


TARGETS = [
    Path("/Users/mituba/Documents/Playground/pcb/vaut36/kicad/ver3/ver3.kicad_pcb"),
]


def strip_blocks(text: str, marker: str) -> str:
    out = []
    i = 0
    while True:
        start = text.find(marker, i)
        if start == -1:
            out.append(text[i:])
            return "".join(out)

        out.append(text[i:start])
        depth = 0
        end = start
        while end < len(text):
            ch = text[end]
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    end += 1
                    break
            end += 1
        i = end


def main() -> None:
    for path in TARGETS:
        text = path.read_text()
        updated = strip_blocks(text, "    (filled_polygon")
        path.write_text(updated)
        print(f"stripped filled polygons from {path}")


if __name__ == "__main__":
    main()
