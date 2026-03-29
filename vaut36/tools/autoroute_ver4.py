#!/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3

from __future__ import annotations

import subprocess
from pathlib import Path

import pcbnew


ROOT = Path("/Users/mituba/Documents/Playground/pcb/vaut36")
BOARD_PATH = ROOT / "kicad/ver4/ver4.kicad_pcb"
WORK_DIR = ROOT / "kicad/ver4/autoroute"
DSN_PATH = WORK_DIR / "ver4.dsn"
SES_PATH = WORK_DIR / "ver4.ses"
JAVA_BIN = Path("/opt/homebrew/opt/openjdk@21/bin/java")
FREEROUTING_JAR = ROOT / "tools/bin/freerouting-2.1.0.jar"


def clear_tracks(board: pcbnew.BOARD) -> None:
    for item in list(board.GetTracks()):
        board.Remove(item)


def export_dsn(board: pcbnew.BOARD) -> None:
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    if not pcbnew.ExportSpecctraDSN(board, str(DSN_PATH)):
        raise RuntimeError(f"failed to export DSN: {DSN_PATH}")


def run_freerouting() -> None:
    cmd = [
        str(JAVA_BIN),
        "-jar",
        str(FREEROUTING_JAR),
        "--gui.enabled=false",
        "--user_data_path=" + str(WORK_DIR),
        "--logging.file.enabled=false",
        "--logging.console.level=INFO",
        "-de",
        str(DSN_PATH),
        "-do",
        str(SES_PATH),
        "-mp",
        "30",
        "-mt",
        "4",
        "-inc",
        "GND,VCC",
    ]
    subprocess.run(cmd, check=True)


def import_ses(board: pcbnew.BOARD) -> None:
    if not pcbnew.ImportSpecctraSES(board, str(SES_PATH)):
        raise RuntimeError(f"failed to import SES: {SES_PATH}")


def refill_zones(board: pcbnew.BOARD) -> None:
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())


def main() -> None:
    board = pcbnew.LoadBoard(str(BOARD_PATH))
    clear_tracks(board)
    pcbnew.SaveBoard(str(BOARD_PATH), board)
    export_dsn(board)
    run_freerouting()
    board = pcbnew.LoadBoard(str(BOARD_PATH))
    import_ses(board)
    refill_zones(board)
    pcbnew.SaveBoard(str(BOARD_PATH), board)
    print(f"autorouted {BOARD_PATH}")


if __name__ == "__main__":
    main()
