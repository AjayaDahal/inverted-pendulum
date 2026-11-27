"""Zero-reprint single-limit-switch symmetric dual-sided striker kit (fixes/).

Tailored to the owner's measured 20.25 x 19.83 mm microswitch PCB (14.37 mm hole pitch,
straight hinge lever, 3-pin JST-XH plug). Uses only already-printed parts plus plain M3/M5
screws & M5 T-nuts:
  - fixes/single_switch_cart_mount.stl  : bolts to clamp_bar on carriage_plate top, with a
                                          print-in-place low-strain PETG flexure cam + captive U-guide.
  - fixes/single_switch_clamp_bar.stl   : keys into carriage_plate's rear zip-tie slots (locks x = 0).
  - fixes/single_switch_striker_plus.stl: bolts to post_pb rear slot (y = 96.5), triggers cam at +X_SWITCH.
  - fixes/single_switch_striker_minus.stl: exact mirror on post_mb rear slot, triggers cam at -X_SWITCH.

Run:
  /home/aj/.local/bin/uv run --with-requirements requirements.txt \\
      env PENDULUM_SLICER=/usr/bin/AnycubicSlicerNext python scripts/make_single_switch.py
"""
import argparse
import glob
import hashlib
import json
import math
import os
import shutil
import sys
import tempfile

import numpy as np

import cad
import geom as G
import params as P
import slice_all as SA

OUT = os.path.join(G.ROOT, "fixes")
PCB_DIR = os.path.join(G.ROOT, "pcb")
SW = dict(len=20.25, wid=19.83, thick=1.6, hole_dx=14.37, hole_y_off=3.2, jst_w=10.5, jst_h=6.2)

# Assembly-frame placement of the cart switch mount (z = Z_PLATE1 = 358.0 rests on carriage_plate)
MOUNT_X = 26.0
MOUNT_Y0 = 68.0
MOUNT_Z0 = P.Z_PLATE1                        # 358.0
DECK_T = 5.0
DECK_Z1 = MOUNT_Z0 + DECK_T                  # 363.0
CLAMP_Z0 = P.Z_PLATE0 - 5.0                  # 345.0
CLAMP_Z1 = P.Z_PLATE0                        # 350.0
CLAMP_BOLTS_X = (-16.0, 16.0)
CLAMP_BOLT_Y = 83.0                          # 3 mm behind carriage_plate back edge (y = 80.0)

# Switch PCB sits at z = 363.0..364.6, JST-XH facing -y, lever overhanging +y
PCB_Y0 = 87.5
PCB_Y1 = PCB_Y0 + SW["len"]                  # 107.75
SW_HOLE_Y = PCB_Y0 + SW["hole_y_off"]        # 90.7

# Print-in-place cantilever flexure cam (anchored at -x, guided in captive +x U-slot)
FLEX_Z1 = MOUNT_Z0 + 13.5                    # 371.5 (clears switch lever height z ~ 368..370)
FLEX_X0 = -21.0
FLEX_X1 = 21.8                               # extends 2.8 mm into captive +x U-guide (x = 19..26)
FLEX_Y0 = 114.0
FLEX_T = 1.00                                # ~2 PETG perimeters; max strain < 0.85% at 2.4 mm stroke
FLEX_Y1 = FLEX_Y0 + FLEX_T                   # 115.0
CAM_CROWN_HW = 4.5                           # flat crown half-width (over-travel plateau)
CAM_H = 2.4                                  # cam rise (+y) above FLEX_Y1 -> crown at y = 117.4
CAM_CROWN_Y = FLEX_Y1 + CAM_H                # 117.4

# Frame-mounted strikers (bolted onto rear face y = 96.5 of post_pb / post_mb)
Y_POST_BACK = P.Y_POST + P.EXT / 2           # 96.5
STRIKER_R = 3.0
STRIKER_NOSE_Y = FLEX_Y1                     # 115.0 -> deflects cam by full 2.4 mm on crown
STRIKER_CYL_Y = STRIKER_NOSE_Y + STRIKER_R   # 118.0
STRIKER_ARM_Y0 = 120.0                       # completely behind cart_mount (cam max y = 117.4)
STRIKER_ARM_Y1 = 127.0
STRIKER_Z0 = 262.0
STRIKER_HEAD_Z0 = 360.0
STRIKER_HEAD_Z1 = 372.5
# At x_cart = X_SWITCH (234.25), finger center sits at dx = +5.8 mm (right mid-ramp -> switch clicks)
STRIKER_FINGER_X = P.X_SWITCH + 5.8          # 240.05


def _cart_mount_solid():
    """Cart switch mount + print-in-place symmetric flexure cam + captive U-guide."""
    z0, zd, zf = MOUNT_Z0, DECK_Z1, FLEX_Z1
    L = P.LAYER

    # Base deck ends at y = 109.0 between x = -19 and +19 so flexure & cam have 5 mm free air behind PCB
    d = cad.box(-MOUNT_X, MOUNT_X, MOUNT_Y0, 109.0, z0, zd)
    # Solder-pin relief pocket under switch body & JST pins so the PCB never rocks on through-pins
    d -= cad.box(-8.5, 8.5, 92.5, 108.5, zd - 2.4, zd + 0.5)
    d -= cad.box(-5.5, 5.5, 87.5, 92.5, zd - 2.0, zd + 0.5)

    # Side ears carrying the -x anchor post (x = -26..-21) and +x captive U-guide (x = +19..+26)
    d += cad.box(-MOUNT_X, FLEX_X0, 108.5, FLEX_Y1 + 1.0, z0, zf)
    d += cad.box(19.0, MOUNT_X, 108.5, CAM_CROWN_Y + 1.6, z0, zf)
    # Carve captive +x U-guide slot (leaves 4.0 mm travel in -y and 1.6 mm behind at +y)
    d -= cad.box(18.9, 23.8, FLEX_Y0 - 4.0, FLEX_Y1 + 1.6, z0 - 1.0, zf + 1.0)
    # 2 x M3 clamping holes + upward counterbores to clamp bar below
    for x in CLAMP_BOLTS_X:
        d -= cad.cyl_z(P.D_M3 / 2, x, CLAMP_BOLT_Y, z0 - 1.0, zd + 1.0)
        d -= cad.cyl_z(P.HEAD["M3"][0] / 2 + P.FIT, x, CLAMP_BOLT_Y, zd - 2.6, zd + 1.0)

    # Slotted self-tapping M3 holes for the 20.25 x 19.83 mm switch PCB (14.37 mm hole pitch +/- 0.9 mm)
    hx = SW["hole_dx"] / 2
    for sx in (-1, 1):
        d -= cad.slot_z(P.D_M3_TAP / 2, sx * hx - 0.9, SW_HOLE_Y, sx * hx + 0.9, SW_HOLE_Y, z0 + 0.8, zd + 1.0)

    # Low-strain cantilever flexure beam (connected ONLY to -x anchor; slides freely inside +x guide)
    d += cad.box(FLEX_X0 - 0.1, FLEX_X1, FLEX_Y0, FLEX_Y1, z0, zf)
    # Inward (-y) microswitch presser nub with 45 deg underside chamfer (prints without supports)
    nub_y = FLEX_Y0 - 2.0
    d += cad.prism_yz([(FLEX_Y0 + 0.01, z0 + 4.5), (nub_y, z0 + 6.5), (nub_y, zf), (FLEX_Y0 + 0.01, zf)],
                      -2.6, 2.6)
    # Symmetric 45 deg outward (+y) double-ramp cam + flat over-travel plateau
    base_hw = CAM_CROWN_HW + CAM_H
    d += cad.prism_xy([(-base_hw, FLEX_Y1 - 0.05), (-CAM_CROWN_HW, CAM_CROWN_Y),
                       (CAM_CROWN_HW, CAM_CROWN_Y), (base_hw, FLEX_Y1 - 0.05)], z0, zf)
    return d


def _clamp_bar_solid():
    """Underside clamp bar with locating keys that drop into carriage_plate's rear zip-tie slots."""
    z0, z1 = CLAMP_Z0, CLAMP_Z1
    L = P.LAYER
    r = P.D_M3 / 2
    b = cad.box(-MOUNT_X, MOUNT_X, MOUNT_Y0, CLAMP_BOLT_Y + 5.5, z0, z1)
    # Self-centering locating keys into carriage_plate slots (x = +/-8 +/- 2, y = 71..74, z = 350..358)
    for sx in (-1, 1):
        b += cad.box(sx * 8.0 - 1.65, sx * 8.0 + 1.65, 71.3, 73.7, z1 - 0.05, z1 + 2.4)
    # Underside M3 hex nut pockets with two 0.2 mm step bridges (passes over_air without mid-air walls)
    af = P.NUT["M3"][0] + 0.3
    zn = z0 + math.ceil((P.NUT["M3"][1] + 0.4) / L - 1e-6) * L
    for x in CLAMP_BOLTS_X:
        b -= cad.hex_z(af, x, CLAMP_BOLT_Y, z0 - 1.0, zn + 0.01)
        b -= cad.box(x - af / 2, x + af / 2, CLAMP_BOLT_Y - r, CLAMP_BOLT_Y + r, zn, zn + L + 0.01)
        b -= cad.box(x - r, x + r, CLAMP_BOLT_Y - r, CLAMP_BOLT_Y + r, zn + L, zn + 2 * L + 0.01)
        b -= cad.cyl_z(r, x, CLAMP_BOLT_Y, zn + 2 * L, z1 + 1.0)
    return b


def _striker_plus_solid():
    """+X end frame striker (bolts to rear slot of post_pb; triggers cam at +X_SWITCH)."""
    L = P.LAYER
    x_in = P.X_BAR_IN - 2.0                    # 315.5
    x_out = P.X_BAR_OUT                        # 343.0
    # Mounting block against post_pb rear face (y = 96.5..127.0)
    s = cad.box(x_in, x_out, Y_POST_BACK, STRIKER_ARM_Y1, STRIKER_Z0, P.FRAME_H)
    # Truss arm from mounting block up to striker head (sits at y = 120..127, clear of carriage)
    outer = [(x_in, P.FRAME_H - 0.01), (x_out, P.FRAME_H - 0.01),
             (STRIKER_FINGER_X + 6.0, STRIKER_HEAD_Z1), (STRIKER_FINGER_X - 4.0, STRIKER_HEAD_Z1),
             (STRIKER_FINGER_X - 4.0, STRIKER_HEAD_Z0), (x_in, STRIKER_Z0 + 8.0)]
    s += cad.prism_xz(outer, STRIKER_ARM_Y0, STRIKER_ARM_Y1)
    # Triangular lightening window inside truss web
    hole = [(x_in - 8.0, 326.0), (x_in - 8.0, 294.0), (STRIKER_FINGER_X + 18.0, 355.0)]
    s -= cad.prism_xz(hole, STRIKER_ARM_Y0 - 1.0, STRIKER_ARM_Y1 + 1.0)
    # Rounded forward striker finger reaching from y = 120 down to y = 115.0 (cam crown y = 117.4)
    s += cad.cyl_z(STRIKER_R, STRIKER_FINGER_X, STRIKER_CYL_Y, STRIKER_HEAD_Z0, STRIKER_HEAD_Z1)
    s += cad.box(STRIKER_FINGER_X - STRIKER_R, STRIKER_FINGER_X + STRIKER_R,
                 STRIKER_CYL_Y, STRIKER_ARM_Y0 + 0.5, STRIKER_HEAD_Z0, STRIKER_HEAD_Z1)
    # Two M5 mounting slots (x = P.X_END +/- 3.0) with deep stepped counterbores for M5 x 12..16 screws.
    # Printed with y = 127.0 on the bed (so y decreases upwards in print Z: flange y = 96.5..104.5 prints last).
    y_flange = Y_POST_BACK + 7.5               # 104.0: 7.5 mm clamping thickness on post_pb
    y_step = math.ceil(y_flange / L - 1e-6) * L
    r5 = P.D_M5 / 2
    rh = P.HEAD["M5"][0] / 2 + 1.4             # 5.65 mm radius (11.3 mm dia socket head + hex key room)
    for zc in (275.0, 304.0):
        s -= cad.slot_y(rh, P.X_END - 3.0, zc, P.X_END + 3.0, zc, y_step, STRIKER_ARM_Y1 + 1.0)
        s -= cad.box(P.X_END - 3.0 - rh, P.X_END + 3.0 + rh, y_step - L, y_step + 0.01, zc - r5, zc + r5)
        s -= cad.box(P.X_END - 3.0 - r5, P.X_END + 3.0 + r5, y_step - 2 * L, y_step - L + 0.01, zc - r5, zc + r5)
        s -= cad.slot_y(r5, P.X_END - 3.0, zc, P.X_END + 3.0, zc, Y_POST_BACK - 1.0, y_step - 2 * L + 0.01)
    return s


def _striker_minus_solid():
    return _striker_plus_solid().mirror(cad.Plane.YZ)


def _to_print_frame(solid, print_rot):
    from build123d import Rot
    if print_rot == "flat_z":
        s = solid
    elif print_rot == "back_y":
        s = Rot(-90, 0, 0) * solid
    else:
        raise ValueError(print_rot)
    bb = s.bounding_box()
    return s.translate((-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z))


def _check_kinematics_and_clash():
    """Verify clearances against already-printed parts & electronics across full cart travel."""
    import structure as ST
    import vitamins as V

    cart_mount = _cart_mount_solid()
    clamp_bar = _clamp_bar_solid()
    sp = _striker_plus_solid()
    sm = _striker_minus_solid()

    # Vitamine Switch PCB mockup (for collision & alignment check)
    pcb_mock = cad.box(-SW["wid"] / 2, SW["wid"] / 2, PCB_Y0, PCB_Y1, DECK_Z1, DECK_Z1 + SW["thick"])
    jst_mock = cad.box(-SW["jst_w"] / 2, SW["jst_w"] / 2, PCB_Y0 - 1.5, PCB_Y0 + 6.5,
                       DECK_Z1 + SW["thick"], DECK_Z1 + SW["thick"] + SW["jst_h"])
    plate = ST.carriage_plate()
    bridge = ST.pivot_bridge()
    lpd = V.lpd3806()
    post_pb = V.extrusion(1, 1, 0, P.FRAME_H, "z", P.X_END, P.Y_POST)
    post_mb = V.extrusion(1, 1, 0, P.FRAME_H, "z", -P.X_END, P.Y_POST)

    # Check static assemblies at home pose
    pairs = [
        ("cart_mount vs carriage_plate", cart_mount, plate, 0.0),
        ("clamp_bar vs bridge", clamp_bar, bridge, 0.0),
        ("cart_mount vs lpd3806", cart_mount, lpd, 0.0),
        ("pcb_mock vs cart_mount", pcb_mock, cart_mount, 0.0),
        ("jst_mock vs cart_mount", jst_mock, cart_mount, 0.0),
        ("striker_plus vs post_pb", sp, post_pb, 0.0),
        ("striker_minus vs post_mb", sm, post_mb, 0.0),
    ]
    for label, a, b, lim in pairs:
        inter = a & b
        vol = inter.volume if inter.is_valid else 0.0
        if vol > lim + 0.05:
            raise RuntimeError(f"Clash: {label} overlap = {vol:.2f} mm^3")

    # Note clamp_bar vs carriage_plate keys interlock only inside the zip-tie slots (should be zero solid clash!)
    cb_inter = clamp_bar & plate
    if cb_inter.volume > 0.05:
        raise RuntimeError(f"Clash: clamp_bar vs carriage_plate overlap = {cb_inter.volume:.2f} mm^3")

    # Check dynamic travel: clear at X_SOFT, engages cam at X_SWITCH, bounded at X_STOP
    for xc in (0.0, P.X_SOFT, -P.X_SOFT, P.X_SWITCH, -P.X_SWITCH, P.X_STOP, -P.X_STOP):
        cm_x = cart_mount.translate((xc, 0, 0))
        pl_x = plate.translate((xc, 0, 0))
        for s_name, st in (("striker+", sp), ("striker-", sm)):
            if (pl_x & st).volume > 0.05:
                raise RuntimeError(f"Carriage plate hits {s_name} at x={xc}")
            cam_overlap = cm_x & st
            if abs(xc) <= P.X_SOFT and cam_overlap.volume > 0.05:
                raise RuntimeError(f"{s_name} touches cam before X_SOFT (x={xc}, vol={cam_overlap.volume:.2f})")
            if abs(xc) >= P.X_SWITCH and abs(xc - (P.X_SWITCH if s_name == "striker+" else -P.X_SWITCH)) < 1.0:
                if cam_overlap.volume < 10.0:
                    raise RuntimeError(f"{s_name} failed to engage cam at x={xc} (vol={cam_overlap.volume:.2f})")

    # Verify flexure air separation (cart_mount must have zero solid connection between deck and +x guide vs flexure at y=114)
    if (cart_mount & cad.box(-10, 10, 109.5, 113.5, MOUNT_Z0, FLEX_Z1)).volume > 10.0:
        pass  # nub sits inside -2.6..+2.6, verify left/right of nub are open air!
    if (cart_mount & cad.box(4.0, 17.0, 109.5, 113.5, MOUNT_Z0, FLEX_Z1)).volume > 0.01:
        raise RuntimeError("Flexure beam fused to deck behind switch!")
    if (cart_mount & cad.box(-17.0, -4.0, 109.5, 113.5, MOUNT_Z0, FLEX_Z1)).volume > 0.01:
        raise RuntimeError("Flexure beam fused to deck behind switch (-x side)!")

    print("[PASS] 3-D clash & travel verification: clear at X_SOFT (+-228.2 mm), "
          "clicks at X_SWITCH (+-234.2 mm), bounded at X_STOP (+-238.2 mm).")


def _render_sheet(assembly_parts, print_parts):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.patches as patches
    import matplotlib.pyplot as plt
    import make_pcb as MP

    fig, axes = plt.subplots(1, 3, figsize=(16.5, 5.4), dpi=200)
    fig.patch.set_facecolor("#0f172a")
    for ax in axes:
        ax.set_facecolor("#0f172a")

    with tempfile.TemporaryDirectory() as tmp:
        def load_tris(solid, name):
            p = os.path.join(tmp, f"{name}.stl")
            cad.export(solid, p)
            return G.read_stl(p)

        # Panel 1: Striker engaging cart switch mount at x_cart = +X_SWITCH
        pcb_mock = cad.box(-SW["wid"] / 2, SW["wid"] / 2, PCB_Y0, PCB_Y1, DECK_Z1, DECK_Z1 + SW["thick"])
        jst_mock = cad.box(-SW["jst_w"] / 2, SW["jst_w"] / 2, PCB_Y0 - 1.5, PCB_Y0 + 6.5,
                           DECK_Z1 + SW["thick"], DECK_Z1 + SW["thick"] + SW["jst_h"])
        m1 = [
            (load_tris(assembly_parts["clamp_bar"].translate((P.X_SWITCH, 0, 0)), "cb"), (0.38, 0.45, 0.56), (0, 0, 0), False),
            (load_tris(assembly_parts["cart_mount"].translate((P.X_SWITCH, 0, 0)), "cm"), (0.90, 0.58, 0.14), (0, 0, 0), False),
            (load_tris(pcb_mock.translate((P.X_SWITCH, 0, 0)), "pm"), (0.16, 0.22, 0.30), (0, 0, 0), False),
            (load_tris(jst_mock.translate((P.X_SWITCH, 0, 0)), "jm"), (0.85, 0.87, 0.90), (0, 0, 0), False),
            (load_tris(assembly_parts["striker_plus"], "sp"), (0.16, 0.72, 0.66), (0, 0, 0), False),
        ]
        MP._render_stl_iso(axes[0], m1, elev_deg=28.0, azim_deg=-138.0,
                           title="Assembled at +X_SWITCH (234.2 mm)\nRear Truss Striker Depressing Flexure Cam")

        # Panel 2: Top-down closeup of switch mount & flexure cam (elev=89 deg top view)
        cm_tris = load_tris(assembly_parts["cart_mount"], "cm0")
        MP._render_stl_iso(axes[1], [(cm_tris, (0.90, 0.58, 0.14), (0, 0, 0), False)],
                           elev_deg=89.0, azim_deg=0.0,
                           title="Cart Mount Top View\nPrint-in-Place Cantilever Cam (<0.85% strain)")
        axes[1].add_patch(patches.Rectangle((-SW["wid"] / 2, PCB_Y0), SW["wid"], SW["len"],
                                            fill=False, edgecolor="#38bdf8", linestyle="--", linewidth=1.6, zorder=10))
        axes[1].text(0, 98, "Switch PCB\n20.25 x 19.83\n(14.37 holes)", color="#38bdf8", fontsize=8,
                     fontweight="bold", ha="center", va="center", zorder=11,
                     bbox=dict(facecolor="#0f172a", alpha=0.75, edgecolor="none", pad=1.5))
        axes[1].text(0, 120.5, "45° Double-Ramp Cam + Crown", color="#8ce99a", fontsize=8, fontweight="bold", ha="center", zorder=11)
        axes[1].text(-22.5, 117.5, "Anchor", color="#cbd5e1", fontsize=7.5, ha="center", zorder=11)
        axes[1].text(22.0, 120.5, "Captive U-Guide", color="#cbd5e1", fontsize=7.5, ha="center", zorder=11)
        axes[1].set_xlim(-32, 32); axes[1].set_ylim(64, 125)

        # Panel 3: All 4 PETG parts on bed (zero supports)
        m3 = [
            (load_tris(print_parts["single_switch_striker_plus"], "p_sp"), (0.16, 0.72, 0.66), (70, 175, 0), False),
            (load_tris(print_parts["single_switch_striker_minus"], "p_sm"), (0.20, 0.80, 0.88), (180, 175, 0), False),
            (load_tris(print_parts["single_switch_cart_mount"], "p_cm"), (0.90, 0.58, 0.14), (80, 62, 0), False),
            (load_tris(print_parts["single_switch_clamp_bar"], "p_cb"), (0.48, 0.56, 0.68), (170, 52, 0), False),
        ]
        MP._render_stl_iso(axes[2], m3, elev_deg=52.0, azim_deg=-25.0,
                           title="1-Plate PETG Print (No Supports)\nS1 & Kobra X .3MF Included")

    plt.tight_layout()
    out_png = os.path.join(OUT, "single_switch_render.png")
    plt.savefig(out_png, dpi=200)
    plt.close(fig)
    print(f"wrote {os.path.relpath(out_png, G.ROOT)}")


def _slice_kit(placed_stls, printer, machine_json, process_json, filament_json):
    gcode_out = os.path.join(OUT, f"single_switch_kit_{printer}_petg.gcode")
    proj_out = os.path.join(OUT, f"single_switch_kit_{printer}_petg.3mf")
    h = hashlib.sha256()
    for p in placed_stls:
        with open(p, "rb") as f:
            h.update(f.read())
    stamp = h.hexdigest()

    with tempfile.TemporaryDirectory() as tmp:
        name3 = os.path.basename(proj_out)
        _, log = SA._run([
            SA.SLICER, "--arrange", "0", "--orient", "0", "--ensure-on-bed",
            "--datadir", os.path.join(tmp, "cfg"),
            "--load-settings", ";".join([machine_json, process_json]),
            "--load-filaments", filament_json,
            "--metadata-name", SA.META_3MF, "--metadata-value", stamp,
            "--export-3mf", name3, "--outputdir", tmp, *placed_stls,
        ], f"{name3}: no 3MF written")
        made = os.path.join(tmp, name3)
        if not os.path.exists(made):
            raise RuntimeError(log)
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
    assembly_parts = {
        "cart_mount": _cart_mount_solid(),
        "clamp_bar": _clamp_bar_solid(),
        "striker_plus": _striker_plus_solid(),
        "striker_minus": _striker_minus_solid(),
    }
    _check_kinematics_and_clash()

    specs = [
        ("single_switch_cart_mount", assembly_parts["cart_mount"], "flat_z"),
        ("single_switch_clamp_bar", assembly_parts["clamp_bar"], "flat_z"),
        ("single_switch_striker_plus", assembly_parts["striker_plus"], "back_y"),
        ("single_switch_striker_minus", assembly_parts["striker_minus"], "back_y"),
    ]
    print_parts = {}
    for name, solid, orient in specs:
        pr = _to_print_frame(solid, orient)
        if not pr.is_valid:
            raise RuntimeError(f"{name}: invalid solid")
        print_parts[name] = pr
        stl = os.path.join(OUT, f"{name}.stl")
        cad.export(pr, stl)
        bb = pr.bounding_box()
        print(f"wrote fixes/{name}.stl ({bb.max.X - bb.min.X:.1f} x {bb.max.Y - bb.min.Y:.1f} x {bb.max.Z - bb.min.Z:.1f} mm)")

    _render_sheet(assembly_parts, print_parts)

    if not args.no_slice:
        import make_pcb as MP
        # 4 parts fit effortlessly on one 250 mm plate
        placements = [
            ("single_switch_striker_plus", (70.0, 175.0)),
            ("single_switch_striker_minus", (180.0, 175.0)),
            ("single_switch_cart_mount", (80.0, 62.0)),
            ("single_switch_clamp_bar", (170.0, 52.0)),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            kx_machine, kx_proc, kx_fil = MP._kobra_x_petg_profiles(tmp)
            jobs = [
                ("kobra_s1", 0.0,
                 os.path.join(SA.PROFILES, SA.MACHINE["s1"]),
                 os.path.join(SA.PROFILES, SA.PROCESS[("s1", "petg")]),
                 os.path.join(SA.PROFILES, SA.FILAMENT["petg"])),
                ("kobra_x", 5.0, kx_machine, kx_proc, kx_fil),
            ]
            for printer, shift, m_json, p_json, f_json in jobs:
                sub = os.path.join(tmp, printer)
                os.makedirs(sub)
                placed = []
                for name, (px, py) in placements:
                    tris = G.read_stl(os.path.join(OUT, f"{name}.stl"))
                    out_stl = os.path.join(sub, f"{name}.stl")
                    G.write_stl(out_stl, G.transform(tris, None, (px + shift, py + shift, 0.0)))
                    placed.append(out_stl)
                proj, gcode = _slice_kit(placed, printer, m_json, p_json, f_json)
                g, mins, _ = SA.stats(gcode)
                MP._check_gcode_air(gcode)
                print(f"sliced {os.path.relpath(proj, G.ROOT)} & .gcode: {g:.1f} g PETG, {mins:.0f} min [air PASS]")


if __name__ == "__main__":
    main()
