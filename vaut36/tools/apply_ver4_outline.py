#!/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3

from __future__ import annotations

from pathlib import Path

import pcbnew


OUTLINE = [
    (27.0, 43.0),
    (39.0, 38.5),
    (59.0, 37.5),
    (79.0, 34.0),
    (99.0, 39.0),
    (121.0, 47.0),
    (139.0, 56.0),
    (145.0, 56.0),
    (163.0, 47.0),
    (185.0, 39.0),
    (205.0, 34.0),
    (225.0, 37.5),
    (245.0, 38.5),
    (257.0, 43.0),
    (262.0, 98.0),
    (249.0, 101.0),
    (229.0, 104.5),
    (212.0, 106.5),
    (204.0, 121.0),
    (186.0, 137.0),
    (160.0, 143.0),
    (140.0, 122.0),
    (120.0, 143.0),
    (94.0, 137.0),
    (76.0, 121.0),
    (68.0, 106.5),
    (51.0, 104.5),
    (31.0, 101.0),
    (18.0, 98.0),
]

TARGETS = [
    Path("/Users/mituba/Documents/Playground/pcb/vaut36/kicad/ver4/ver4.kicad_pcb"),
    Path("/Users/mituba/Documents/Playground/pcb/vaut36/kicad/ver4_bottom/ver4.kicad_pcb"),
]


def mm_point(x: float, y: float) -> pcbnew.VECTOR2I:
    return pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))


def apply_outline(board_path: Path) -> None:
    board = pcbnew.LoadBoard(str(board_path))

    for drawing in list(board.GetDrawings()):
        try:
            if drawing.GetLayer() == pcbnew.Edge_Cuts:
                board.Remove(drawing)
        except Exception:
            pass

    for idx, (sx, sy) in enumerate(OUTLINE):
        ex, ey = OUTLINE[(idx + 1) % len(OUTLINE)]
        shape = pcbnew.PCB_SHAPE(board)
        shape.SetShape(pcbnew.SHAPE_T_SEGMENT)
        shape.SetLayer(pcbnew.Edge_Cuts)
        shape.SetStart(mm_point(sx, sy))
        shape.SetEnd(mm_point(ex, ey))
        shape.SetWidth(pcbnew.FromMM(0.1))
        board.Add(shape)

    pcbnew.SaveBoard(str(board_path), board)
    print(f"outlined {board_path}")


def main() -> None:
    for target in TARGETS:
        apply_outline(target)


if __name__ == "__main__":
    main()
