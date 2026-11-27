"""Zero-reprint stationary -x origin switch mount tailored to owner's caliper-measured endstop.

Measured switch PCB: 20.25 x 19.83 mm, 2 x M3 holes 14.37 mm apart near the 3-pin JST-XH edge,
straight metal hinge lever on the opposite edge.

Mounts to the top face (z = 319.0) of the -x top end bar (`top_bar_m`) at y = Y_SWITCH (20.0 mm)
using a single M5 x 10/12 screw + M5 T-nut, keyed into the bar's 5.9 mm top slot so it cannot
rotate. Places the switch stationary on the frame (zero extra moving wire on the cart!) with
its lever triggering at x_cart = -X_SWITCH (-234.25 mm) while staying 1.05 mm clear of hard
stop crushing at -X_STOP (-238.25 mm).

Run:
  /home/aj/.local/bin/uv run --with-requirements requirements.txt \\
      env PENDULUM_SLICER=/usr/bin/AnycubicSlicerNext python scripts/make_origin_switch.py
"""
import argparse
import glob
import hashlib
import math
import os
import shutil
import tempfile

from build123d import Rot

import cad
import geom as G
import params as P
import slice_all as SA

OUT = os.path.join(G.ROOT, "fixes")
SW = dict(len=20.25, wid=19.83, thick=1.6, hole_dx=14.37, hole_x_off=3.2,
          sw_len=12.8, sw_wid=5.8, sw_h=6.5, jst_w=10.5, jst_h=6.2)

# Block position on top_bar_m (x = -343..-317.5, y = -71..+71, z_top = 319.0)
X_MIN = -340.0
X_MAX = -315.0                               # 1.75 mm clear of carriage_plate at -X_STOP (-313.25)
Y_CTR = P.Y_SWITCH                           # 20.0: centered between front (y=-57) & rear SK8 (y=+36..+78)
Y_HALF = 13.0                                # y = 7..33 (3 mm clear of rear SK8 at y = 36.0)
Z0 = P.FRAME_H                               # 319.0
Z1 = P.Z_PLATE0 - 2.5                        # 347.5: switch PCB sits at z = 347.5..349.1 -> lever hits plate (350..358)

# Switch PCB placement (JST-XH facing -x outboard, lever facing +x toward carriage_plate)
PCB_X0 = -335.05                             # JST edge
PCB_X1 = PCB_X0 + SW["len"]                  # -314.80 (+x edge; lever trips at -X_SWITCH - PLATE_X = -309.25)
SW_HOLE_X = PCB_X0 + SW["hole_x_off"]        # -331.85


def origin_switch_mount_solid():
    """Assembly-frame solid for the stationary -x origin limit switch mount."""
    L = P.LAYER
    b = cad.box(X_MIN, X_MAX, Y_CTR - Y_HALF, Y_CTR + Y_HALF, Z0, Z1)
    # Anti-rotation key in top_bar_m's 5.9 mm top slot
    b += cad.box(-P.X_END - (P.SLOT - 0.4) / 2, -P.X_END + (P.SLOT - 0.4) / 2,
                 Y_CTR - Y_HALF, Y_CTR + Y_HALF, Z0 - 1.5, Z0 + 0.05)

    # Frame clamp bolt (-P.X_END = -330.25, Y_CTR = 20.0).
    # Prints upside down (Z1 on print bed, z_print = Z1 - z_asm), so M5 counterbore sits at bed
    # and steps down at z_asm = Z0 + 6.0 = 325.0 with two 0.2 mm square bridge transitions.
    r5 = P.D_M5 / 2                          # 2.75
    rc = P.HEAD["M5"][0] / 2 + 1.05          # 5.30 (10.6 mm dia: fits M5 head + JST-XH solder pins above!)
    z_step = Z1 - math.floor((Z1 - (Z0 + 6.0)) / L + 1e-6) * L
    b -= cad.cyl_z(rc, -P.X_END, Y_CTR, z_step, Z1 + 1.0)
    b -= cad.box(-P.X_END - rc, -P.X_END + rc, Y_CTR - r5, Y_CTR + r5, z_step - L, z_step + 0.02)
    b -= cad.box(-P.X_END - r5, -P.X_END + r5, Y_CTR - r5, Y_CTR + r5, z_step - 2 * L, z_step - L + 0.02)
    b -= cad.cyl_z(r5, -P.X_END, Y_CTR, Z0 - 2.0, z_step - 2 * L + 0.02)

    # Open-ended solder-pin relief slot for microswitch legs & thru-screws (separated from M5 bore
    # by a 1.0 mm wall at x = -324.95..-323.95 under the flat empty center band of the switch PCB).
    b -= cad.box(-323.95, X_MAX + 1.0, Y_CTR - 6.0, Y_CTR + 6.0, Z1 - 2.4, Z1 + 1.0)

    # 2 x slotted M3 self-tapping holes for the 20.25 x 19.83 mm switch PCB (14.37 mm Y-pitch, +/-2.5 mm X-trim)
    for sy in (-1, 1):
        yh = Y_CTR + sy * SW["hole_dx"] / 2
        b -= cad.slot_z(P.D_M3_TAP / 2, SW_HOLE_X - 2.5, yh, SW_HOLE_X + 2.5, yh, Z1 - 10.5, Z1 + 1.0)
    return b


def _to_print_frame(solid):
    p = Rot(180, 0, 0) * solid
    bb = p.bounding_box()
    return p.translate((-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z))


def _check_kinematics_and_clash(mount):
    import structure as ST
    import vitamins as V

    plate = ST.carriage_plate()
    top_bar = V.extrusion(1, round(P.BAR_H / P.EXT), -(P.Y_POST - P.EXT / 2), P.Y_POST - P.EXT / 2,
                          "y", -P.X_END, sum(P.Z_BAR) / 2)
    motor = ST.motor_mount()
    sk8_f = V.sk8(-P.X_END, -P.Y_ROD)
    sk8_b = V.sk8(-P.X_END, P.Y_ROD)
    sc8_mb = V.sc8uu(-P.BEARING_X, P.Y_ROD)

    pcb_mock = cad.box(PCB_X0, PCB_X1, Y_CTR - SW["wid"] / 2, Y_CTR + SW["wid"] / 2, Z1, Z1 + SW["thick"])
    sw_mock = cad.box(PCB_X1 - SW["sw_len"], PCB_X1 + 0.5, Y_CTR - SW["sw_wid"] / 2, Y_CTR + SW["sw_wid"] / 2,
                      Z1 + SW["thick"], Z1 + SW["thick"] + SW["sw_h"])
    jst_mock = cad.box(PCB_X0 - 1.5, PCB_X0 + 6.5, Y_CTR - SW["jst_w"] / 2, Y_CTR + SW["jst_w"] / 2,
                       Z1 + SW["thick"], Z1 + SW["thick"] + SW["jst_h"])

    for name, other in [
        ("motor_mount", motor), ("sk8_mf", sk8_f), ("sk8_mb", sk8_b),
        ("pcb_mock", pcb_mock), ("sw_mock", sw_mock), ("jst_mock", jst_mock),
    ]:
        vol = (mount & other).volume
        if vol > 0.05:
            raise RuntimeError(f"Clash with {name}: {vol:.2f} mm^3")

    # T-slot key sits inside top_bar_m's 5.9 mm top slot (volume = 0 clash)
    bar_vol = (mount & top_bar).volume
    if bar_vol > 0.05:
        raise RuntimeError(f"Mount clashes with top_bar_m shoulders: {bar_vol:.2f} mm^3")

    for xc in (0.0, -P.X_SOFT, -P.X_SWITCH, -P.X_STOP):
        for cname, solid in (("carriage_plate", plate), ("sc8uu_mb", sc8_mb)):
            for target_name, t in (("mount", mount), ("pcb_mock", pcb_mock), ("sw_mock", sw_mock), ("jst_mock", jst_mock)):
                vol = (solid.translate((xc, 0, 0)) & t).volume
                if vol > 0.05:
                    raise RuntimeError(f"{cname} at x={xc} hits {target_name}: {vol:.2f} mm^3")

    print("[PASS] 3-D clash & travel verification: zero interference with top_bar_m, motor_mount, SK8, "
          "SC8UU, or carriage_plate down to -X_STOP (-238.25 mm).")


def _render_sheet(mount_asm, mount_print):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.patches as patches
    import matplotlib.pyplot as plt
    import make_pcb as MP
    import structure as ST

    fig, axes = plt.subplots(1, 3, figsize=(16.5, 5.4), dpi=200)
    fig.patch.set_facecolor("#0f172a")
    for ax in axes:
        ax.set_facecolor("#0f172a")

    with tempfile.TemporaryDirectory() as tmp:
        def load_tris(solid, name):
            p = os.path.join(tmp, f"{name}.stl")
            cad.export(solid, p)
            return G.read_stl(p)

        # Panel 1: Assembled on -x end bar with carriage_plate at -X_SWITCH (-234.25 mm)
        pcb_mock = cad.box(PCB_X0, PCB_X1, Y_CTR - SW["wid"] / 2, Y_CTR + SW["wid"] / 2, Z1, Z1 + SW["thick"])
        sw_mock = cad.box(PCB_X1 - SW["sw_len"], PCB_X1 + 0.5, Y_CTR - SW["sw_wid"] / 2, Y_CTR + SW["sw_wid"] / 2,
                          Z1 + SW["thick"], Z1 + SW["thick"] + SW["sw_h"])
        jst_mock = cad.box(PCB_X0 - 1.5, PCB_X0 + 6.5, Y_CTR - SW["jst_w"] / 2, Y_CTR + SW["jst_w"] / 2,
                           Z1 + SW["thick"], Z1 + SW["thick"] + SW["jst_h"])
        lever_mock = cad.box(PCB_X1 - 3.0, -P.X_SWITCH - P.PLATE_X, Y_CTR - 2.0, Y_CTR + 2.0,
                             Z1 + SW["thick"] + 3.0, Z1 + SW["thick"] + 5.8)
        m1 = [
            (load_tris(ST.carriage_plate().translate((-P.X_SWITCH, 0, 0)), "pl"), (0.88, 0.52, 0.22), (0, 0, 0), False),
            (load_tris(mount_asm, "m"), (0.16, 0.72, 0.66), (0, 0, 0), False),
            (load_tris(pcb_mock, "pcb"), (0.16, 0.22, 0.30), (0, 0, 0), False),
            (load_tris(sw_mock, "sw"), (0.18, 0.20, 0.22), (0, 0, 0), False),
            (load_tris(jst_mock, "jst"), (0.86, 0.88, 0.91), (0, 0, 0), False),
            (load_tris(lever_mock, "lev"), (0.76, 0.80, 0.85), (0, 0, 0), False),
        ]
        MP._render_stl_iso(axes[0], m1, elev_deg=26.0, azim_deg=-42.0,
                           title="At Origin -X_SWITCH (-234.25 mm)\nCarriage Trips Lever, Body Clears Hard Stop")

        # Panel 2: Top-down closeup of switch mount (elev=90 deg -> exact XY projection)
        m_tris = load_tris(mount_asm, "m2")
        MP._render_stl_iso(axes[1], [(m_tris, (0.16, 0.72, 0.66), (0, 0, 0), False)],
                           elev_deg=90.0, azim_deg=0.0,
                           title="Mount Top View (Switch Footprint)\n14.37 mm Holes w/ +-2.5 mm X-Trim Slots")
        axes[1].add_patch(patches.Rectangle((PCB_X0, Y_CTR - SW["wid"] / 2), SW["len"], SW["wid"],
                                            fill=False, edgecolor="#38bdf8", linestyle="--", linewidth=1.8, zorder=10))
        axes[1].text(-325.0, Y_CTR, "Switch PCB\n20.25 x 19.83\n(M5 bore below)", color="#f8fafc",
                     fontsize=8, fontweight="bold", ha="center", va="center", zorder=11,
                     bbox=dict(facecolor="#0f172a", alpha=0.80, edgecolor="none", pad=2.0))
        axes[1].text(-336.5, Y_CTR, "JST", color="#fbbf24", fontsize=7.5, fontweight="bold", rotation=90, va="center", zorder=11)
        axes[1].text(-311.5, Y_CTR, "Lever ->", color="#8ce99a", fontsize=8, fontweight="bold", ha="left", va="center", zorder=11)
        axes[1].set_xlim(X_MIN - 6, X_MAX + 12); axes[1].set_ylim(Y_CTR - Y_HALF - 4, Y_CTR + Y_HALF + 4)

        # Panel 3: Upside-down print orientation (5 mm brim)
        p_tris = load_tris(mount_print, "mp")
        MP._render_stl_iso(axes[2], [(p_tris, (0.16, 0.72, 0.66), (0, 0, 0), False)],
                           elev_deg=34.0, azim_deg=-48.0,
                           title="Print Orientation (Upside Down)\nZero Supports + 5 mm Brim (~14 g)")

    plt.tight_layout()
    out_png = os.path.join(OUT, "origin_switch_mount_render.png")
    plt.savefig(out_png, dpi=200)
    plt.close(fig)
    print(f"wrote {os.path.relpath(out_png, G.ROOT)}")


def _slice_one(stl_path, tag, material, machine_json, process_json, filament_json, with_brim=True):
    gcode_out = os.path.join(OUT, f"origin_switch_mount_{tag}.gcode")
    proj_out = os.path.join(OUT, f"origin_switch_mount_{tag}.3mf")
    with open(stl_path, "rb") as f:
        stamp = hashlib.sha256(f.read() + f"{tag}:{material}".encode()).hexdigest()

    with tempfile.TemporaryDirectory() as tmp:
        placed = os.path.join(tmp, "origin_switch_mount.stl")
        cx, cy = SA.bed_centre()
        if "kobra_x" in tag:
            cx += 5.0
            cy += 5.0
        G.write_stl(placed, G.transform(G.read_stl(stl_path), None, (cx, cy, 0.0)))

        name3 = os.path.basename(proj_out)
        _, log = SA._run([
            SA.SLICER, "--arrange", "0", "--orient", "0", "--ensure-on-bed",
            "--datadir", os.path.join(tmp, "cfg"),
            "--load-settings", ";".join([machine_json, process_json]),
            "--load-filaments", filament_json,
            "--metadata-name", SA.META_3MF, "--metadata-value", stamp,
            "--export-3mf", name3, "--outputdir", tmp, placed,
        ], f"{name3}: no 3MF written")
        made = os.path.join(tmp, name3)
        if not os.path.exists(made):
            raise RuntimeError(log)
        if with_brim:
            SA._set_object_settings(made, {"origin_switch_mount.stl": {"brim_type": "outer_only", "brim_width": "5"}})
        sliced = os.path.join(tmp, "sliced")
        os.makedirs(sliced)
        _, log = SA._run([
            SA.SLICER, "--slice", "0", "--arrange", "0", "--orient", "0",
            "--datadir", os.path.join(tmp, "cfg_3mf"), "--outputdir", sliced, made,
        ], f"{name3}: slicing")
        found = glob.glob(os.path.join(sliced, "*.gcode"))
        if len(found) != 1:
            raise RuntimeError(f"{len(found)} G-code files: {log}")
        shutil.move(found[0], gcode_out)
        shutil.move(made, proj_out)
    with open(gcode_out, "a", newline="\n") as f:
        f.write(f"{SA.STAMP}{stamp}\n")
    return proj_out, gcode_out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-slice", action="store_true")
    args = ap.parse_args()

    os.makedirs(OUT, exist_ok=True)
    mount_asm = origin_switch_mount_solid()
    if not mount_asm.is_valid:
        raise RuntimeError("origin_switch_mount: invalid solid")
    _check_kinematics_and_clash(mount_asm)

    mount_print = _to_print_frame(mount_asm)
    stl_out = os.path.join(OUT, "origin_switch_mount.stl")
    cad.export(mount_print, stl_out)
    bb = mount_print.bounding_box()
    print(f"wrote fixes/origin_switch_mount.stl ({bb.max.X - bb.min.X:.1f} x {bb.max.Y - bb.min.Y:.1f} x {bb.max.Z - bb.min.Z:.1f} mm)")

    _render_sheet(mount_asm, mount_print)

    if not args.no_slice:
        import make_pcb as MP
        with tempfile.TemporaryDirectory() as tmp:
            kx_machine, kx_proc, kx_fil = MP._kobra_x_petg_profiles(tmp)
            jobs = [
                ("kobra_s1_pla", "pla",
                 os.path.join(SA.PROFILES, SA.MACHINE["s1"]),
                 os.path.join(SA.PROFILES, SA.PROCESS[("s1", "pla")]),
                 os.path.join(SA.PROFILES, SA.FILAMENT["pla"])),
                ("kobra_s1_petg", "petg",
                 os.path.join(SA.PROFILES, SA.MACHINE["s1"]),
                 os.path.join(SA.PROFILES, SA.PROCESS[("s1", "petg")]),
                 os.path.join(SA.PROFILES, SA.FILAMENT["petg"])),
                ("kobra_x_petg", "petg", kx_machine, kx_proc, kx_fil),
            ]
            for tag, mat, m_json, p_json, f_json in jobs:
                proj, gcode = _slice_one(stl_out, tag, mat, m_json, p_json, f_json)
                g, mins, _ = SA.stats(gcode)
                MP._check_gcode_air(gcode)
                print(f"sliced {os.path.relpath(proj, G.ROOT)} & .gcode: {g:.1f} g {mat.upper()}, {mins:.0f} min [air PASS]")


if __name__ == "__main__":
    main()
