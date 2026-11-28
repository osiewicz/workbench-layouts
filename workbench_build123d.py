"""Editable 2000 x 1000 mm Remodelaholic-style bench, original orientation.

Install: python -m pip install build123d==0.13.0 ocp-vscode==4.3.0 ocp-viewer==1.3.0
Standalone viewer (separate terminal): python -m ocp_viewer
Run: python workbench_build123d.py
Alternatives: --view frame | blank | exploded; --export bench.step; --no-viewer
In VS Code, start OCP CAD Viewer first; this script uses ocp_vscode.show().

X = bench length, Y = front saw-operator edge to rear outfeed, Z = floor up.
Saw feeds across the 1000 mm depth, NOT along the 2000 mm length.
No drawers/cabinet walls; the lengthwise structural partition is retained.

Frame geometry follows the companion metric planning drawings, NOT tested
joinery or a rated structure. Height 900 and caster height 125 are examples.
ALL machine hardware, openings, saw supports, casters and track/slot markers
are ILLUSTRATIVE: not measurements of the actual saw or existing router lift.
No fasteners, lift ledges, manufacturer fence rail system, guarding, electrics
or extraction are designed here. Do not fabricate machine openings from this.
The blank view has complete undrilled top sheets and no illustrative hardware.

Public source only (no paid PDF copied):
https://www.remodelaholic.com/table-saw-workbench-building-plans-rockler-t-track-system/
"""

from dataclasses import dataclass, replace
from pathlib import Path
import argparse

from build123d import Align, Box, Color, Compound, Cylinder, Pos, Rot, export_step


@dataclass(frozen=True)
class Params:
    length: float = 2000
    depth: float = 1000
    height: float = 900               # example only
    caster_height: float = 125         # example floor-to-base-underside height
    overhang: float = 75
    plywood: float = 18
    post: float = 90                  # actual finished section, not nominal
    rail_width: float = 45
    rail_height: float = 95
    partition_back_y: float = 600     # proposed, subject to actual machine fit
    notch_clearance: float = 1
    show_top: bool = True
    show_schematic_hardware: bool = True
    show_track_layout: bool = True
    exploded: float = 0               # lift per top layer, inspection only
    illustrative_saw_width: float = 520
    illustrative_saw_depth: float = 450
    illustrative_saw_height: float = 300
    illustrative_lift_width: float = 240
    illustrative_lift_depth: float = 280


def build_bench(p: Params = Params()) -> Compound:
    """Return a named assembly; toggle or inspect groups in OCP CAD Viewer."""
    lx, ly, h, c, t, a = p.length, p.depth, p.height, p.caster_height, p.plywood, p.post
    o, rw, rh, py = p.overhang, p.rail_width, p.rail_height, p.partition_back_y
    base_l, base_d = lx - 2 * o, ly - 2 * o
    leg = h - c - 3 * t
    base_top, top_bottom = c + t, h - 2 * t
    rail_bottom = top_bottom - rh
    post_x = [o, (lx - a) / 2, lx - o - a]
    post_y = [o, ly - o - a]
    cross_x = [x + (a - rw) / 2 for x in post_x]
    partition_front = py - t
    cross_length = base_d - 2 * a
    centre_length = cross_x[1] - cross_x[0] - rw
    if not (t > 0 and c > 20 and a > 0 and base_l > 3 * a and
            cross_length > 0 and leg > rh > 0 and 0 < rw <= a and
            p.notch_clearance >= 0 and p.exploded >= 0 and
            o + a + t < py < ly - o - a - rw):
        raise ValueError("Frame parameters leave insufficient rail span, partition space or leg height")

    frame, hardware, layout = [], [], []

    def box(x, y, z, dx, dy, dz):
        return Pos(x, y, z) * Box(dx, dy, dz, align=(Align.MIN, Align.MIN, Align.MIN))

    def add(group, label, shape, color):
        shape.label, shape.color = label, Color(color)
        group.append(shape)

    add(frame, "Base", box(o, o, c, base_l, base_d, t), "#cbb18b")
    for i, x in enumerate(post_x, 1):
        for j, y in enumerate(post_y, 1):
            add(frame, f"Post {i}-{j}", box(x, y, base_top, a, a, leg), "#ad8050")
    for i, x in enumerate(cross_x, 1):
        add(frame, f"Transverse rail {i}",
            box(x, o + a, rail_bottom, rw, cross_length, rh), "#b98e5a")
    for i in range(2):
        add(frame, f"Centre rail {i + 1}",
            box(cross_x[i] + rw, py, rail_bottom, centre_length, rw, rh), "#b98e5a")
    partition = box(o, partition_front, base_top, base_l, t, leg)
    clearance = p.notch_clearance
    for x in cross_x:
        partition -= box(x - clearance, partition_front - 1, rail_bottom - clearance,
                         rw + 2 * clearance, t + 2, rh + clearance + 1)
    add(frame, "Partition with three clearance notches", partition, "#c3a57d")

    # All following tool dimensions are intentionally prefixed 'illustrative'.
    sw, sd, sh = p.illustrative_saw_width, p.illustrative_saw_depth, p.illustrative_saw_height
    sx = (post_x[0] + a + post_x[1]) / 2 - sw / 2
    lw, ld = p.illustrative_lift_width, p.illustrative_lift_depth
    rx, ry = lx - 170 - lw, 380 - ld / 2
    lift = p.exploded
    if p.show_schematic_hardware and not (
        sw > 80 and sd > 120 and sh > 80 and sx > o + a and sx + sw < post_x[1]
        and sd + 3 < partition_front and h - sh - t > base_top
        and lw > 100 and ld > 100 and rx > post_x[1] + a
        and rx + lw < cross_x[2] and ry > o and ry + ld < partition_front
    ):
        raise ValueError("Illustrative tools no longer fit their zones; revise placeholders or hide hardware")

    if p.show_top:
        for layer in range(2):
            sheet = box(0, 0, top_bottom + layer * t, lx, ly, t)
            if p.show_schematic_hardware:
                # Display openings only: no fabrication template or mounting ledge.
                sheet -= box(sx - 3, -1, top_bottom - 1, sw + 6, sd + 4, 2 * t + 2)
                sheet -= box(rx, ry, top_bottom - 1, lw, ld, 2 * t + 2)
            sheet = Pos(0, 0, (layer + 1) * lift) * sheet
            label = f"Top layer {layer + 1}" + (" - illustrative openings" if p.show_schematic_hardware else " - undrilled")
            add(frame, label, sheet, "#e8d1a6" if layer else "#d0b589")

    if p.show_schematic_hardware:
        radius, wheel_z = c * .36, c * .36 + 5
        for i, x in enumerate(post_x, 1):
            for j, y in enumerate(post_y, 1):
                cx, cy = x + a / 2, y + a / 2
                bracket = Compound(children=[
                    box(x, y, c - 8, a, a, 8),
                    box(cx - 20, cy - 24, wheel_z, 40, 8, c - 8 - wheel_z),
                    box(cx - 20, cy + 16, wheel_z, 40, 8, c - 8 - wheel_z),
                ])
                add(hardware, f"Illustrative caster bracket {i}-{j}", bracket, "#59636d")
                # Cylinder initially extends in +Z; -90 degrees about X maps to +Y.
                wheel = Pos(cx, cy - 16, wheel_z) * Rot(-90, 0, 0) * Cylinder(
                    radius, 32, align=(Align.CENTER, Align.CENTER, Align.MIN))
                add(hardware, f"Illustrative wheel {i}-{j}", wheel, "#30353a")

        shelf_z = h - sh - t
        shelf_d, shelf_w = partition_front - o, post_x[1] + a - o
        shelf = box(o, o, shelf_z, shelf_w, shelf_d, t)
        for x in (post_x[0], post_x[1]):
            shelf -= box(x - 1, o - 1, shelf_z - 1, a + 2, a + 2, t + 2)
        add(hardware, "Illustrative saw platform - NOT engineered", shelf, "#bca17c")
        for i, x in enumerate((sx - 45, sx + sw + 27), 1):
            add(hardware, f"Illustrative platform support {i} - NOT engineered",
                box(x, o + a, base_top, t, shelf_d - a - 18, shelf_z - base_top), "#c3a57d")
        add(hardware, "Illustrative saw body - NOT measured",
            box(sx + 15, 80, h - sh, sw - 30, sd - 120, sh - 20), "#777f87")
        add(hardware, "Illustrative lift-router envelope - NOT existing tool",
            box(rx + 35, ry + 30, h - 310, lw - 70, ld - 60, 2 * t + 238), "#798893")
        if p.show_top:
            z = h + 2 * lift
            add(hardware, "Illustrative saw table", box(sx, 0, z - 20, sw, sd, 20), "#a5adb4")
            add(hardware, "Illustrative saw fence - complete real rail system TBD",
                box(sx + sw * .76, -65, z, 32, sd + 120, 65), "#606d79")
            add(hardware, "Illustrative front rail - NOT a mounting design",
                box(sx - 60, -40, z - 48, sw + 260, 25, 30), "#46515d")
            add(hardware, "Illustrative lift plate - NOT a template",
                box(rx, ry, z - 10, lw, ld, 10), "#a5adb4")
            add(hardware, "Illustrative router fence - operator at right short end",
                box(rx + 45, 90, z, 30, ly - 180, 70), "#5d6c79")
            insert = Pos(rx + lw / 2, 380, z) * Cylinder(
                24, 1, align=(Align.CENTER, Align.CENTER, Align.MIN))
            add(hardware, "Illustrative insert marker - NOT cutter or guard", insert, "#37424b")
            # Vise at the opposite short end, shown only as an installation placeholder.
            add(hardware, "Illustrative vise mounting body - fixings TBD",
                box(-20, 550, z - 95, 90, 180, 45), "#425d76")
            add(hardware, "Illustrative vise fixed jaw - backing TBD",
                box(-18, 500, z - 100, 18, 300, 100), "#b98e5a")
            add(hardware, "Illustrative vise moving jaw - NOT hardware dimensions",
                box(-90, 500, z - 100, 30, 300, 100), "#ad8050")
            for index, y in enumerate((560, 650, 740), 1):
                rod = Pos(-125, y, z - 62) * Rot(0, 90, 0) * Cylinder(
                    7, 125, align=(Align.CENTER, Align.CENTER, Align.MIN))
                add(hardware, f"Illustrative vise rod {index}", rod, "#59636d")
            handle = Pos(-125, 650, z - 160) * Cylinder(
                5, 196, align=(Align.CENTER, Align.CENTER, Align.MIN))
            add(hardware, "Illustrative vise handle", handle, "#59636d")
            for i, x in enumerate((sx + sw * .25, sx + sw * .7), 1):
                add(layout, f"Mitre-slot-relief axis {i} - NOT routed",
                    box(x, 0, z + .2, 8, min(ly - 100, sd + 270), .5), "#59616b")

    if p.show_top and p.show_track_layout:
        z = h + 2 * lift + .25
        holes = [(sx - 3, -1, sw + 6, sd + 4), (rx, ry, lw, ld)] if p.show_schematic_hardware else []
        bars = [(x - 4, 0, 8, ly) for x in (o, lx / 2, lx - o)]
        bars += [(0, y - 4, lx, 8) for y in (o, ly * .33, ly - o)]
        for i, (x, y, dx, dy) in enumerate(bars, 1):
            marker = box(x, y, z, dx, dy, .6)
            for hx, hy, hw, hd in holes:
                marker -= box(hx, hy, z - 1, hw, hd, 3)
            add(layout, f"Clamping grid axis {i} - NOT track profile", marker, "#2675a6")

    groups = [Compound(label="Frame geometry - joints not detailed", children=frame)]
    if hardware:
        groups.append(Compound(label="ILLUSTRATIVE hardware - not for fabrication", children=hardware))
    if layout:
        groups.append(Compound(label="LAYOUT markers - not routed grooves", children=layout))
    return Compound(label="2000 x 1000 open-frame workbench", children=groups)


def parameters_for_view(view: str) -> Params:
    if view == "frame":
        return replace(Params(), show_schematic_hardware=False, show_track_layout=False, show_top=False)
    if view == "blank":
        return replace(Params(), show_schematic_hardware=False, show_track_layout=False)
    if view == "exploded":
        return replace(Params(), exploded=180)
    return Params()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--view", choices=("assembled", "frame", "blank", "exploded"), default="assembled")
    parser.add_argument("--port", type=int, default=3939)
    parser.add_argument("--export", type=Path)
    parser.add_argument("--no-viewer", action="store_true")
    args = parser.parse_args()
    bench = build_bench(parameters_for_view(args.view))
    solids = bench.solids()
    if not bench.is_valid or any(not solid.is_valid or solid.volume <= 0 for solid in solids):
        raise RuntimeError("CAD validation failed: invalid or zero-volume solid")
    print(f"{args.view}: {len(solids)} valid positive-volume solids; dimensions in mm")
    if args.export:
        export_step(bench, args.export)
        print(f"STEP saved: {args.export}")
    if not args.no_viewer:
        from ocp_vscode import Camera, Collapse, show
        show(bench, port=args.port, reset_camera=Camera.RESET, up="Z",
             collapse=Collapse.LEAVES, axes=False, grid=False, ortho=True,
             metalness=.1, roughness=.8, default_edgecolor="#5b5042")
