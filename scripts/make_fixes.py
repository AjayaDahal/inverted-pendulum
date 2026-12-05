"""One-off printed fixes for parts printed before a design change, in fixes/ (not part of the
machine, not in the gate).

sc8uu_shims_pla: the first carriage plate (printed 2026-11-11) has 4.2 mm counterbores, so an
M4 x 10 reaches 6.2 mm into an SC8UU and stops on the end of its blind thread before its head
clamps the plate, which then slides (REPORT.md, R15). One shim under each head, in the
counterbore's slot, leaves 3.8 mm in the block; the slot in the shim lets the screw sit anywhere
along the plate's slot. Twenty on one PLA bed: one per screw and four spare.

tray_spacers_pla: the electronics tray printed before 2026-12-04 has its two M5 heads sunk 2.8 mm
into its upright wall, so an M5 x 10 reaches 8 mm into the long member's slot, some 6 mm deep, and
stops on its floor before it clamps the tray (REPORT.md, Q8). One ring in each counterbore, under
the head, brings the head level with the wall's face: the screw then reaches 5.2 mm. Four on one
PLA bed: two and two spare. (An M5 x 8 does the same without a ring.)

Run: python scripts/make_fixes.py [sc8uu_shims_pla | tray_spacers_pla ...]   (no name: all)
"""
import glob
import hashlib
import os
import shutil
import tempfile

import sys

import cad
import geom as G
import params as P
import slice_all as SA

OUT = os.path.join(G.ROOT, "fixes")
CB_PRINTED = 4.2                          # the red plate's M4 counterbores
SHIM_T = 2.4                              # 12 layers: 10 - (8 - 4.2) - 2.4 = 3.8 mm into the block
COPIES, COLS, PITCH = 20, 5, (17.0, 33.0)


def sc8uu_shim():
    r_out = P.HEAD["M4"][0] / 2           # 3.5: 0.2 mm inside the counterbore's 3.7
    r_in = P.D_M4 / 2 + 0.05              # 2.3: the plate's 4.5 mm slot, a little open for the print
    s = P.SC_SLOT
    return cad.slot_z(r_out, 0, -s, 0, s, 0, SHIM_T) - cad.slot_z(r_in, 0, -s, 0, s, -1, SHIM_T + 1)


TRAY_CB = 2.8                             # the printed tray's M5 counterbores: its wall 4.8, 2.0 left under the head


def tray_spacer():
    """Ring for one of the printed tray's counterbores (8.9 mm wide, TRAY_CB deep): the M5's head then sits level
    with the wall's face."""
    return cad.cyl_z(P.HEAD["M5"][0] / 2, 0, 0, 0, TRAY_CB) - cad.cyl_z(P.D_M5 / 2, 0, 0, -1, TRAY_CB + 1)


def _slice(stls, gcode, project, stamp):
    """slice_all's two steps (lay out a project 3MF, slice it), writing into fixes/."""
    settings = [os.path.join(SA.PROFILES, SA.MACHINE["s1"]), os.path.join(SA.PROFILES, SA.PROCESS[("s1", "pla")])]
    with tempfile.TemporaryDirectory() as tmp:
        name3 = os.path.basename(project)
        SA._run([SA.SLICER, "--arrange", "0", "--orient", "0", "--ensure-on-bed",
                 "--datadir", os.path.join(tmp, "cfg"), "--load-settings", ";".join(settings),
                 "--load-filaments", os.path.join(SA.PROFILES, SA.FILAMENT["pla"]),
                 "--metadata-name", SA.META_3MF, "--metadata-value", stamp,
                 "--export-3mf", name3, "--outputdir", tmp, *stls], f"{name3}: no 3MF written")
        sliced = os.path.join(tmp, "sliced")
        os.makedirs(sliced)
        SA._run([SA.SLICER, "--slice", "0", "--arrange", "0", "--orient", "0",
                 "--datadir", os.path.join(tmp, "cfg_3mf"), "--outputdir", sliced, os.path.join(tmp, name3)],
                f"{name3}: slicing")
        found = glob.glob(os.path.join(sliced, "*.gcode"))
        if len(found) != 1:
            raise RuntimeError(f"{len(found)} G-code files for {name3}")
        shutil.move(found[0], gcode)
        shutil.move(os.path.join(tmp, name3), project)
    with open(gcode, "a", newline="\n") as f:
        f.write(f"{SA.STAMP}{stamp}\n")


def _bed(name, solid, copies, cols, pitch):
    """One fix: its STL, `copies` of it on a PLA bed, the 3MF and its G-code. Returns (grams, minutes)."""
    stl = os.path.join(OUT, name + ".stl")
    cad.export(solid, stl)
    tris = G.read_stl(stl)
    cx, cy = SA.bed_centre()
    rows = (copies + cols - 1) // cols
    plural = name + "s"
    with tempfile.TemporaryDirectory() as tmp:
        stls = []
        for k in range(copies):
            dx = (k % cols - (cols - 1) / 2) * pitch[0]
            dy = (k // cols - (rows - 1) / 2) * pitch[1]
            path = os.path.join(tmp, f"{name}_{k + 1}.stl")
            G.write_stl(path, G.transform(tris, None, (cx + dx, cy + dy, 0.0)))
            stls.append(path)
        with open(stl, "rb") as f:
            stamp = hashlib.sha256(f.read() + f"{copies}x{cols}@{pitch}".encode()).hexdigest()
        gcode = os.path.join(OUT, plural + "_pla.gcode")
        _slice(stls, gcode, os.path.splitext(gcode)[0] + ".3mf", stamp)
    g, mins, _ = SA.stats(gcode)
    return g, mins


def sc8uu_shims():
    g, mins = _bed("sc8uu_shim", sc8uu_shim(), COPIES, COLS, PITCH)
    into = 10.0 - (P.PLATE_T - CB_PRINTED) - SHIM_T
    print(f"wrote fixes/sc8uu_shims_pla.3mf and .gcode: {COPIES} shims, {SHIM_T} mm, {g:.1f} g, {mins:.0f} min; "
          f"an M4 x 10 then goes {into:.1f} mm into the SC8UU (thread taken as {P.SC8UU['thread']:g})")


def tray_spacers():
    g, mins = _bed("tray_spacer", tray_spacer(), 4, 2, (16.0, 16.0))
    wall = 4.8
    print(f"wrote fixes/tray_spacers_pla.3mf and .gcode: 4 rings, {TRAY_CB} mm, {g:.1f} g, {mins:.0f} min; "
          f"an M5 x 10 then reaches {10.0 - wall:.1f} mm into the slot (taken as {P.SLOT_DEPTH:g} deep), "
          f"not {10.0 - (wall - TRAY_CB):.1f}")


FIXES = {"sc8uu_shims_pla": sc8uu_shims, "tray_spacers_pla": tray_spacers}


def main(names=None):
    os.makedirs(OUT, exist_ok=True)
    for name in names or FIXES:
        if name not in FIXES:
            sys.exit(f"no fix named {name}: {', '.join(FIXES)}")
        FIXES[name]()


if __name__ == "__main__":
    main(sys.argv[1:])
