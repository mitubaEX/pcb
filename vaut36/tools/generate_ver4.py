#!/usr/bin/env python3

from __future__ import annotations

import re
import shutil
from pathlib import Path

ROOT = Path("/Users/mituba/Documents/Playground/pcb/vaut36/kicad")

SWITCH_LAYOUT = {
    "SW1": (39.0, 54.0, -16),
    "SW2": (58.5, 50.0, -12),
    "SW3": (78.0, 46.5, -8),
    "SW4": (98.0, 52.0, -4),
    "SW5": (118.5, 60.0, -6),
    "SW6": (159.5, 60.0, 6),
    "SW7": (180.0, 52.0, 4),
    "SW8": (200.0, 46.5, 8),
    "SW9": (219.5, 50.0, 12),
    "SW10": (239.0, 54.0, 16),
    "SW11": (36.5, 74.5, -16),
    "SW12": (56.0, 70.5, -12),
    "SW13": (76.0, 67.0, -8),
    "SW14": (96.0, 72.5, -4),
    "SW15": (116.5, 80.5, -6),
    "SW16": (161.5, 80.5, 6),
    "SW17": (182.0, 72.5, 4),
    "SW18": (202.0, 67.0, 8),
    "SW19": (222.0, 70.5, 12),
    "SW20": (241.5, 74.5, 16),
    "SW21": (34.5, 95.5, -16),
    "SW22": (54.5, 91.0, -12),
    "SW23": (74.5, 87.0, -8),
    "SW24": (95.0, 93.0, -4),
    "SW25": (116.0, 101.5, -6),
    "SW26": (162.0, 101.5, 6),
    "SW27": (183.0, 93.0, 4),
    "SW28": (203.5, 87.0, 8),
    "SW29": (223.5, 91.0, 12),
    "SW30": (243.5, 95.5, 16),
    "SW31": (79.0, 117.5, -30),
    "SW32": (98.5, 126.0, -18),
    "SW33": (118.0, 133.0, -6),
    "SW34": (160.0, 133.0, 6),
    "SW35": (179.5, 126.0, 18),
    "SW36": (199.0, 117.5, 30),
}

TOP_SCREW_HOLES = [
    (39.0, 63.0),
    (36.5, 83.5),
    (92.5, 112.5),
    (122.0, 122.5),
    (113.0, 72.5),
    (165.0, 72.5),
    (156.0, 122.5),
    (185.5, 112.5),
    (241.5, 83.5),
    (239.0, 63.0),
]

PCB_SPACER_HOLES = [
    (40.0, 63.0),
    (37.5, 84.0),
    (91.5, 112.0),
    (122.0, 121.0),
    (113.5, 74.5),
    (164.5, 74.5),
    (156.0, 121.0),
    (186.5, 112.0),
    (240.5, 84.0),
    (238.0, 63.0),
]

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

ZONE_POLYGON = [
    (31.0, 45.0),
    (43.0, 42.0),
    (61.0, 41.0),
    (79.0, 37.0),
    (98.0, 42.0),
    (118.0, 49.0),
    (138.0, 58.0),
    (146.0, 58.0),
    (166.0, 49.0),
    (186.0, 42.0),
    (205.0, 37.0),
    (223.0, 41.0),
    (241.0, 42.0),
    (253.0, 46.0),
    (257.0, 96.0),
    (208.0, 103.0),
    (211.0, 124.0),
    (152.0, 140.0),
    (140.0, 112.0),
    (120.0, 112.0),
    (108.0, 140.0),
    (49.0, 124.0),
    (52.0, 103.0),
    (23.0, 97.0),
]

CONTROL_LAYOUT = {
    "U1": (140.0, 76.0, 0),
    "SW37": (140.0, 97.0, 0),
}


def iter_blocks(text: str, marker: str):
    pos = 0
    while True:
        start = text.find(marker, pos)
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
            raise ValueError(f"unterminated block for {marker}")


def replace_first_at(block: str, x: float, y: float, rot: int | None = None) -> str:
    coords = f"{x:.3f} {y:.3f}" if rot is None else f"{x:.3f} {y:.3f} {rot}"
    return re.sub(r"(\n\s*\(at )([^)]+)(\))", rf"\g<1>{coords}\g<3>", block, count=1)


def collect_reference_positions(text: str) -> dict[str, tuple[float, float, float]]:
    refs = {}
    for _, _, block in iter_blocks(text, '(footprint "'):
        ref_match = re.search(r'\(fp_text reference "([^"]+)"', block)
        at_match = re.search(r"\n\s*\(at ([^\s\)]+) ([^\s\)]+)(?: ([^\s\)]+))?\)", block)
        if ref_match and at_match:
            refs[ref_match.group(1)] = (
                float(at_match.group(1)),
                float(at_match.group(2)),
                float(at_match.group(3) or 0),
            )
    return refs


def update_switches(text: str) -> str:
    parts = []
    cursor = 0
    for start, end, block in iter_blocks(text, '(footprint "'):
        parts.append(text[cursor:start])
        ref_match = re.search(r'\(fp_text reference "(SW\d+)"', block)
        if ref_match and ref_match.group(1) in SWITCH_LAYOUT:
            x, y, rot = SWITCH_LAYOUT[ref_match.group(1)]
            block = replace_first_at(block, x, y, rot)
        parts.append(block)
        cursor = end
    parts.append(text[cursor:])
    return "".join(parts)


def update_refs(text: str, positions: dict[str, tuple[float, float, float]]) -> str:
    parts = []
    cursor = 0
    for start, end, block in iter_blocks(text, '(footprint "'):
        parts.append(text[cursor:start])
        ref_match = re.search(r'\(fp_text reference "([^"]+)"', block)
        if ref_match and ref_match.group(1) in positions:
            x, y, rot = positions[ref_match.group(1)]
            block = replace_first_at(block, x, y, rot)
        parts.append(block)
        cursor = end
    parts.append(text[cursor:])
    return "".join(parts)


def update_holes(text: str, footprint_name: str, positions: list[tuple[float, float]]) -> str:
    parts = []
    cursor = 0
    hole_index = 0
    for start, end, block in iter_blocks(text, f'(footprint "{footprint_name}"'):
        parts.append(text[cursor:start])
        x, y = positions[hole_index]
        hole_index += 1
        block = replace_first_at(block, x, y, None)
        parts.append(block)
        cursor = end
    parts.append(text[cursor:])
    return "".join(parts)


def build_edgecuts_lines(points: list[tuple[float, float]]) -> str:
    lines = []
    for i, (sx, sy) in enumerate(points):
        ex, ey = points[(i + 1) % len(points)]
        lines.append(
            f'  (gr_line (start {sx:.3f} {sy:.3f}) (end {ex:.3f} {ey:.3f})\n'
            '    (stroke (width 0.1) (type default)) (layer "Edge.Cuts") (tstamp 00000000-0000-0000-0000-000000000000))'
        )
    return "\n".join(lines)


def replace_edgecuts(text: str, points: list[tuple[float, float]]) -> str:
    stripped = re.sub(
        r'^\s*\(gr_line .*?\(layer "Edge\.Cuts"\).*?\)\n?',
        "",
        text,
        flags=re.M | re.S,
    )
    insert_at = stripped.rfind("\n)")
    return stripped[:insert_at] + "\n" + build_edgecuts_lines(points) + stripped[insert_at:]


def build_polygon_pts(points: list[tuple[float, float]], indent: str) -> str:
    return "\n".join(f"{indent}(xy {x:.3f} {y:.3f})" for x, y in points)


def replace_zone_polygon(block: str, points: list[tuple[float, float]]) -> str:
    block = re.sub(
        r'(\(polygon\s*\n\s*\(pts\s*\n)(.*?)(\n\s*\)\n\s*\))',
        lambda m: m.group(1) + build_polygon_pts(points, "        ") + m.group(3),
        block,
        count=1,
        flags=re.S,
    )
    return block


def update_zones(text: str, points: list[tuple[float, float]]) -> str:
    parts = []
    cursor = 0
    for start, end, block in iter_blocks(text, "(zone "):
        parts.append(text[cursor:start])
        if 'net_name "GND"' in block:
            block = replace_zone_polygon(block, points)
        parts.append(block)
        cursor = end
    parts.append(text[cursor:])
    return "".join(parts)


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


def strip_all(text: str, markers: list[str]) -> str:
    for marker in markers:
        text = strip_blocks(text, marker)
    return text


def copy_project(src_dir: Path, dst_dir: Path, new_basename: str) -> None:
    if dst_dir.exists():
        shutil.rmtree(dst_dir)
    shutil.copytree(src_dir, dst_dir)
    for pattern in ("*.gbr", "*.drl", "*.gbrjob", "*.zip", "kbplacer.log", "fp-info-cache"):
        for file in dst_dir.glob(pattern):
            file.unlink()
    for file in list(dst_dir.glob("ver1*")):
        file.rename(dst_dir / file.name.replace("ver1", new_basename, 1))
    for file in dst_dir.glob("*"):
        if file.is_file():
            text = file.read_text()
            text = text.replace("ver1.kicad_prl", f"{new_basename}.kicad_prl")
            text = text.replace("ver1.kicad_pro", f"{new_basename}.kicad_pro")
            text = text.replace("ver1.kicad_sch", f"{new_basename}.kicad_sch")
            text = text.replace("ver1.kicad_pcb", f"{new_basename}.kicad_pcb")
            file.write_text(text)


def main() -> None:
    ver4 = ROOT / "ver4"
    ver4_top = ROOT / "ver4_top"
    ver4_bottom = ROOT / "ver4_bottom"
    copy_project(ROOT / "ver2", ver4, "ver4")
    copy_project(ROOT / "ver2_top", ver4_top, "ver4")
    copy_project(ROOT / "ver2_bottom", ver4_bottom, "ver4")

    src_pcb_text = (ROOT / "ver2" / "ver1.kicad_pcb").read_text()
    src_refs = collect_reference_positions(src_pcb_text)

    derived_positions = dict(CONTROL_LAYOUT)
    for idx in range(1, 37):
        sw_ref = f"SW{idx}"
        d_ref = f"D{idx}"
        sw_old_x, sw_old_y, sw_old_rot = src_refs[sw_ref]
        d_old_x, d_old_y, d_old_rot = src_refs[d_ref]
        sw_new_x, sw_new_y, sw_new_rot = SWITCH_LAYOUT[sw_ref]
        derived_positions[d_ref] = (
            sw_new_x + (d_old_x - sw_old_x),
            sw_new_y + (d_old_y - sw_old_y),
            sw_new_rot + (d_old_rot - sw_old_rot),
        )

    pcb = (ver4 / "ver4.kicad_pcb").read_text()
    pcb = update_switches(pcb)
    pcb = update_refs(pcb, derived_positions)
    pcb = update_holes(pcb, "kbd_Hole:m2_Spacer_Hole", PCB_SPACER_HOLES)
    pcb = replace_edgecuts(pcb, OUTLINE)
    pcb = update_zones(pcb, ZONE_POLYGON)
    pcb = strip_all(pcb, ["  (segment ", "  (via ", "    (filled_polygon"])
    (ver4 / "ver4.kicad_pcb").write_text(pcb)

    plate = (ver4_top / "ver4.kicad_pcb").read_text()
    plate = update_switches(plate)
    plate = update_holes(plate, "kbd_Hole:m2_Screw_Hole", TOP_SCREW_HOLES)
    plate = replace_edgecuts(plate, OUTLINE)
    (ver4_top / "ver4.kicad_pcb").write_text(plate)

    bottom = (ver4_bottom / "ver4.kicad_pcb").read_text()
    bottom = update_holes(bottom, "kbd_Hole:m2_Screw_Hole", TOP_SCREW_HOLES)
    bottom = replace_edgecuts(bottom, OUTLINE)
    (ver4_bottom / "ver4.kicad_pcb").write_text(bottom)

    print("generated ver4, ver4_top, and ver4_bottom")


if __name__ == "__main__":
    main()
