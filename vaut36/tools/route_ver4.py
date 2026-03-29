#!/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3

from __future__ import annotations

from collections import defaultdict
from pathlib import Path

import pcbnew


BOARD_PATH = Path("/Users/mituba/Documents/Playground/pcb/vaut36/kicad/ver4/ver4.kicad_pcb")
TRACK_WIDTH = pcbnew.FromMM(0.25)

LEFT_ROW_ESCAPE_X = 128.0
RIGHT_ROW_ESCAPE_X = 149.0
LEFT_COL_LANES = {
    "Column1": (150.5, 106.0),
    "Column2": (152.0, 110.0),
    "Column3": (153.5, 114.0),
    "Column4": (155.0, 118.0),
    "Column5": (156.5, 122.0),
}
RIGHT_COL_LANES = {
    "Column6": (158.0, 106.0),
    "Column7": (159.5, 110.0),
    "Column8": (161.0, 114.0),
    "Column9": (162.5, 118.0),
    "Column10": (164.0, 122.0),
}


def mm_point(x: float, y: float) -> pcbnew.VECTOR2I:
    return pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))


def add_segment(
    board: pcbnew.BOARD,
    start: tuple[float, float],
    end: tuple[float, float],
    layer: int,
    netcode: int,
) -> None:
    if start == end:
        return
    track = pcbnew.PCB_TRACK(board)
    track.SetStart(mm_point(*start))
    track.SetEnd(mm_point(*end))
    track.SetLayer(layer)
    track.SetWidth(TRACK_WIDTH)
    track.SetNetCode(netcode)
    board.Add(track)


def add_path(
    board: pcbnew.BOARD,
    points: list[tuple[float, float]],
    layer: int,
    netcode: int,
) -> None:
    for a, b in zip(points, points[1:]):
        add_segment(board, a, b, layer, netcode)


def pad_xy(pad: pcbnew.PAD) -> tuple[float, float]:
    pos = pad.GetPosition()
    return (pos.x / 1e6, pos.y / 1e6)


def get_pad(board: pcbnew.BOARD, ref: str, pad_number: str) -> pcbnew.PAD:
    fp = board.FindFootprintByReference(ref)
    return next(pad for pad in fp.Pads() if pad.GetNumber() == pad_number)


def clear_tracks(board: pcbnew.BOARD) -> None:
    for item in list(board.GetTracks()):
        board.Remove(item)


def route_switch_to_diode(board: pcbnew.BOARD) -> None:
    for idx in range(1, 37):
        sw_pad = get_pad(board, f"SW{idx}", "2")
        d_pad = get_pad(board, f"D{idx}", "2")
        add_segment(
            board,
            pad_xy(sw_pad),
            pad_xy(d_pad),
            pcbnew.B_Cu,
            sw_pad.GetNetCode(),
        )


def connect_chain(
    board: pcbnew.BOARD,
    pads: list[pcbnew.PAD],
    layer: int,
) -> None:
    for a, b in zip(pads, pads[1:]):
        add_segment(board, pad_xy(a), pad_xy(b), layer, a.GetNetCode())


def route_columns(board: pcbnew.BOARD) -> None:
    by_col = defaultdict(list)
    for idx in range(1, 37):
        pad = get_pad(board, f"SW{idx}", "1")
        by_col[pad.GetNetname()].append((f"SW{idx}", pad))

    for col_net, members in by_col.items():
        members.sort(key=lambda item: pad_xy(item[1])[1])
        mcu_pad = None
        for pad in board.FindFootprintByReference("U1").Pads():
            if pad.GetNetname() == col_net:
                mcu_pad = pad
                break
        if mcu_pad is None:
            continue

        netcode = mcu_pad.GetNetCode()
        pads = [pad for _, pad in members]
        connect_chain(board, pads, pcbnew.B_Cu)

        member_side = "left" if max(pad_xy(pad)[0] for pad in pads) < 140.0 else "right"
        escape_x, lane_y = (
            LEFT_COL_LANES[col_net] if member_side == "left" else RIGHT_COL_LANES[col_net]
        )
        anchor = min(pads, key=lambda pad: abs(pad_xy(pad)[1] - lane_y))
        anchor_x, anchor_y = pad_xy(anchor)
        mcu_x, mcu_y = pad_xy(mcu_pad)
        add_path(
            board,
            [
                (mcu_x, mcu_y),
                (escape_x, mcu_y),
                (escape_x, lane_y),
                (anchor_x, lane_y),
                (anchor_x, anchor_y),
            ],
            pcbnew.B_Cu,
            netcode,
        )


def route_rows(board: pcbnew.BOARD) -> None:
    by_row = defaultdict(list)
    for idx in range(1, 37):
        pad = get_pad(board, f"D{idx}", "1")
        by_row[pad.GetNetname()].append((f"D{idx}", pad))

    for row_net, members in by_row.items():
        members.sort(key=lambda item: pad_xy(item[1])[0])
        mcu_pad = None
        for pad in board.FindFootprintByReference("U1").Pads():
            if pad.GetNetname() == row_net:
                mcu_pad = pad
                break
        if mcu_pad is None:
            continue

        netcode = mcu_pad.GetNetCode()
        left_members = [pad for _, pad in members if pad_xy(pad)[0] < 140.0]
        right_members = [pad for _, pad in members if pad_xy(pad)[0] >= 140.0]
        mcu_x, mcu_y = pad_xy(mcu_pad)

        if left_members:
            connect_chain(board, left_members, pcbnew.F_Cu)
            anchor = max(left_members, key=lambda pad: pad_xy(pad)[0])
            anchor_x, anchor_y = pad_xy(anchor)
            add_path(
                board,
                [(mcu_x, mcu_y), (LEFT_ROW_ESCAPE_X, mcu_y), (LEFT_ROW_ESCAPE_X, anchor_y), (anchor_x, anchor_y)],
                pcbnew.F_Cu,
                netcode,
            )

        if right_members:
            connect_chain(board, right_members, pcbnew.F_Cu)
            anchor = min(right_members, key=lambda pad: pad_xy(pad)[0])
            anchor_x, anchor_y = pad_xy(anchor)
            add_path(
                board,
                [(mcu_x, mcu_y), (RIGHT_ROW_ESCAPE_X, mcu_y), (RIGHT_ROW_ESCAPE_X, anchor_y), (anchor_x, anchor_y)],
                pcbnew.F_Cu,
                netcode,
            )


def route_reset(board: pcbnew.BOARD) -> None:
    rst_pad = get_pad(board, "SW37", "2")
    u1_rst = get_pad(board, "U1", "22")
    add_path(
        board,
        [pad_xy(u1_rst), (136.75, pad_xy(u1_rst)[1]), pad_xy(rst_pad)],
        pcbnew.F_Cu,
        u1_rst.GetNetCode(),
    )

    gnd_pad = get_pad(board, "SW37", "1")
    u1_gnd = get_pad(board, "U1", "3")
    add_path(
        board,
        [pad_xy(u1_gnd), (143.25, pad_xy(u1_gnd)[1]), pad_xy(gnd_pad)],
        pcbnew.F_Cu,
        u1_gnd.GetNetCode(),
    )


def refill_zones(board: pcbnew.BOARD) -> None:
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())


def main() -> None:
    board = pcbnew.LoadBoard(str(BOARD_PATH))
    clear_tracks(board)
    route_switch_to_diode(board)
    route_columns(board)
    route_rows(board)
    route_reset(board)
    refill_zones(board)
    pcbnew.SaveBoard(str(BOARD_PATH), board)
    print(f"routed {BOARD_PATH}")


if __name__ == "__main__":
    main()
