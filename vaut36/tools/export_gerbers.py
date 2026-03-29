#!/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3

from __future__ import annotations

from pathlib import Path

import pcbnew


PROJECTS = [
    Path("/Users/mituba/Documents/Playground/pcb/vaut36/kicad/ver4/ver4.kicad_pcb"),
    Path("/Users/mituba/Documents/Playground/pcb/vaut36/kicad/ver4_top/ver4.kicad_pcb"),
    Path("/Users/mituba/Documents/Playground/pcb/vaut36/kicad/ver4_bottom/ver4.kicad_pcb"),
]

LAYERS = [
    (pcbnew.F_Cu, "F_Cu", "Top copper"),
    (pcbnew.B_Cu, "B_Cu", "Bottom copper"),
    (pcbnew.F_Mask, "F_Mask", "Top solder mask"),
    (pcbnew.B_Mask, "B_Mask", "Bottom solder mask"),
    (pcbnew.F_SilkS, "F_Silkscreen", "Top silkscreen"),
    (pcbnew.B_SilkS, "B_Silkscreen", "Bottom silkscreen"),
    (pcbnew.Edge_Cuts, "Edge_Cuts", "Board outline"),
]


def export_project(board_path: Path) -> None:
    board = pcbnew.LoadBoard(str(board_path))
    out_dir = board_path.parent / "gerbers"
    out_dir.mkdir(exist_ok=True)

    plot_controller = pcbnew.PLOT_CONTROLLER(board)
    plot_options = plot_controller.GetPlotOptions()
    plot_options.SetOutputDirectory(str(out_dir))
    plot_options.SetPlotFrameRef(False)
    plot_options.SetSketchPadLineWidth(pcbnew.FromMM(0.1))
    plot_options.SetAutoScale(False)
    plot_options.SetScale(1)
    plot_options.SetMirror(False)
    plot_options.SetUseGerberAttributes(True)
    plot_options.SetUseGerberProtelExtensions(False)
    plot_options.SetSubtractMaskFromSilk(False)
    plot_options.SetDrillMarksType(pcbnew.DRILL_MARKS_NO_DRILL_SHAPE)
    plot_options.SetSkipPlotNPTH_Pads(False)

    for layer_id, suffix, description in LAYERS:
        plot_controller.SetLayer(layer_id)
        plot_controller.OpenPlotfile(suffix, pcbnew.PLOT_FORMAT_GERBER, description)
        plot_controller.PlotLayer()

    plot_controller.ClosePlot()

    drill_writer = pcbnew.EXCELLON_WRITER(board)
    drill_writer.SetMapFileFormat(pcbnew.PLOT_FORMAT_GERBER)
    drill_writer.SetOptions(False, False, board.GetDesignSettings().GetAuxOrigin(), False)
    drill_writer.SetFormat(True, pcbnew.EXCELLON_WRITER.DECIMAL_FORMAT, 3, 3)
    drill_writer.CreateDrillandMapFilesSet(
        str(out_dir),
        True,
        False,
    )

    job_writer = pcbnew.GERBER_JOBFILE_WRITER(board)
    job_writer.CreateJobFile(str(out_dir / f"{board_path.stem}-job.gbrjob"))

    print(f"exported {board_path} -> {out_dir}")


def main() -> None:
    for project in PROJECTS:
        export_project(project)


if __name__ == "__main__":
    main()
