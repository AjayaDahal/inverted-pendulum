"""3D-printed PETG copper-tape PCB, 2-stage copper-tape slitting jig, burnisher,
3D STL renders, cut list, and Kobra S1 / Kobra X PETG print plates.

Additive to the machine: writes only inside `pcb/` (does not modify `parts/`, `3mf/`, `gcode/`,
`BOM.md`, or `tracker.md`, so the main gate stays untouched).

Run:
  PENDULUM_SLICER=/usr/bin/AnycubicSlicerNext uv run --with-requirements requirements.txt python scripts/make_pcb.py
  uv run --with-requirements requirements.txt python scripts/make_pcb.py --no-slice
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

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches as patches
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cad
import geom as G
import params as P
import slice_all as SA

OUT = os.path.join(G.ROOT, "pcb")

# ------------------------------------------------------------------ board geometry (mm)
# Premortem #1: 2.0 mm total thickness (1.4 mm base + 0.6 mm channel walls) lets 2.8-3.0 mm
# female header pins protrude ~0.8-1.0 mm proud of the copper so the iron avoids melting PETG.
BOARD_W = 120.0
BOARD_H = 90.0
BOARD_CHAMFER = 4.0
BASE_T = 1.4        # 7 layers at 0.2 mm: solid PETG floor under every pin
WALL_H = 0.6        # 3 layers at 0.2 mm: raised insulating walls between copper channels
TOTAL_T = BASE_T + WALL_H

# Premortem #2: snug hole sizes leave max copper foil collar around every pin
HOLE_HEADER = 1.15  # 2.54 mm square pins (Nano, StepStick, jumpers, encoder, switches, motor)
HOLE_LEAD = 1.00    # axial R1/R2, radial C1, solid-core jumper wires JW1..JW3
HOLE_PWR = 1.50     # 19 V supply input (screw terminal / 18-20 AWG wire / doubled pin)
HOLE_M3 = P.D_M3    # 3.4 mm corner M3 holes matching electronics_tray

MOUNT_HOLES = [(sx * 52.0, sy * 40.0) for sx in (-1, 1) for sy in (-1, 1)]  # 104 x 80 mm

# Premortem #5: zip-tie strain relief slot pairs (component-side cx, cy; 3.0 x 1.6 mm horizontal)
ZIP_SLOTS = [
    ("PWR", 54.5, 32.0), ("PWR", 54.5, 27.5),
    ("MOTOR", 54.5, 20.0), ("MOTOR", 54.5, 15.5),
    ("ENC", -41.0, -27.5), ("ENC", -41.0, -32.0),
]
ZIP_W, ZIP_H = 3.0, 1.6

# ------------------------------------------------------------------ component footprints (component-side cx, cy)
PITCH = 2.54


def _nano_pins():
    """Arduino Nano (classic ATmega328), USB at +Y top edge. Left col D13..VIN, right col D12..TX1."""
    x_l, x_r, y0 = -41.62, -26.38, 33.00
    left = ["D13", "3V3", "REF", "A0", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "5V", "RST_L", "GND_L", "VIN"]
    right = ["D12", "D11", "D10", "D9", "D8", "D7", "D6", "D5", "D4", "D3", "D2", "GND_R", "RST_R", "RX0", "TX1"]
    pins = {}
    for i, name in enumerate(left):
        pins[name] = (round(x_l, 2), round(y0 - i * PITCH, 2))
    for i, name in enumerate(right):
        pins[name] = (round(x_r, 2), round(y0 - i * PITCH, 2))
    return pins


def _drv_pins():
    """Universal 16-pin Pololu StepStick (TMC2209 / DRV8825 / A4988), EN top-left, VMOT top-right."""
    x_l, x_r, y0 = 15.65, 28.35, 27.00
    left = ["EN", "MS1", "MS2", "MS3", "RST", "SLP", "STEP", "DIR"]
    right = ["VMOT", "GND_MOT", "2B", "2A", "1A", "1B", "VDD", "GND_LOG"]
    pins = {}
    for i, name in enumerate(left):
        pins[name] = (round(x_l, 2), round(y0 - i * PITCH, 2))
    for i, name in enumerate(right):
        pins[name] = (round(x_r, 2), round(y0 - i * PITCH, 2))
    return pins


NANO = _nano_pins()
DRV = _drv_pins()

PINS = []


def _add_pin(ref, pin_name, x, y, net, dia):
    PINS.append(dict(ref=ref, name=pin_name, x=round(x, 2), y=round(y, 2), net=net, dia=dia))


NANO_NETS = {
    "5V": "5V_L", "GND_L": "GND",
    "D9": "STEP", "D8": "DIR", "D7": "EN",
    "D5": "SW_PLUS", "D4": "SW_MINUS", "D3": "ENC_B", "D2": "ENC_A",
}
for pname, (px, py) in NANO.items():
    _add_pin("U1", pname, px, py, NANO_NETS.get(pname), HOLE_HEADER)

DRV_NETS = {
    "EN": "EN", "MS1": "MS1", "MS2": "MS2", "MS3": "MS3",
    "RST": "RST", "SLP": "SLP", "STEP": "STEP", "DIR": "DIR",
    "VMOT": "VMOT", "GND_MOT": "GND", "2B": "2B", "2A": "2A",
    "1A": "1A", "1B": "1B", "VDD": "VDD_DRV", "GND_LOG": "GND",
}
for pname, (px, py) in DRV.items():
    _add_pin("U2", pname, px, py, DRV_NETS[pname], HOLE_HEADER)

# Jumpers (2.54 mm header blocks)
for ms in ("MS1", "MS2", "MS3"):
    y_ms = DRV[ms][1]
    _add_pin("JP_MS", f"{ms}_5V", 5.46, y_ms, "5V_M", HOLE_HEADER)
    _add_pin("JP_MS", ms, 8.00, y_ms, ms, HOLE_HEADER)

_add_pin("JP_RST", "RST", 11.00, DRV["RST"][1], "RST", HOLE_HEADER)
_add_pin("JP_RST", "SLP", 11.00, DRV["SLP"][1], "SLP", HOLE_HEADER)

_add_pin("JP_VDD", "VDD", 34.00, DRV["VDD"][1], "VDD_DRV", HOLE_HEADER)
_add_pin("JP_VDD", "5V", 34.00, DRV["GND_LOG"][1], "5V_R", HOLE_HEADER)

# 19 V input & bulk electrolytic capacitor (47-100 uF >= 25 V)
_add_pin("C1", "+", 37.00, 34.00, "VMOT", HOLE_LEAD)
_add_pin("C1", "-", 37.00, 26.50, "GND", HOLE_LEAD)
_add_pin("J_PWR", "+19V", 46.00, 34.00, "VMOT", HOLE_PWR)
_add_pin("J_PWR", "GND", 46.00, 26.50, "GND", HOLE_PWR)

# Motor 4-pin header
for mpin in ("2B", "2A", "1A", "1B"):
    _add_pin("J_MOTOR", mpin, 46.00, DRV[mpin][1], mpin, HOLE_HEADER)

# 600 P/R Optical Encoder 4-pin header + 2x pull-up resistors (2.2-4.7 kOhm)
_add_pin("J_ENC", "5V", -34.00, -30.00, "5V_L", HOLE_HEADER)
_add_pin("J_ENC", "A", -31.46, -30.00, "ENC_A", HOLE_HEADER)
_add_pin("J_ENC", "B", -28.92, -30.00, "ENC_B", HOLE_HEADER)
_add_pin("J_ENC", "GND", -26.38, -30.00, "GND", HOLE_HEADER)

_add_pin("R1", "5V", -34.00, -14.00, "5V_L", HOLE_LEAD)
_add_pin("R1", "A", -22.50, -14.00, "ENC_A", HOLE_LEAD)
_add_pin("R2", "5V", -34.00, -18.50, "5V_L", HOLE_LEAD)
_add_pin("R2", "B", -19.00, -18.50, "ENC_B", HOLE_LEAD)

# Limit switches (NC to GND)
_add_pin("J_SW_MINUS", "SW-", -10.00, -30.00, "SW_MINUS", HOLE_HEADER)
_add_pin("J_SW_MINUS", "GND", -7.46, -30.00, "GND", HOLE_HEADER)
_add_pin("J_SW_PLUS", "SW+", 6.00, -30.00, "SW_PLUS", HOLE_HEADER)
_add_pin("J_SW_PLUS", "GND", 8.54, -30.00, "GND", HOLE_HEADER)

# 3 component-side insulated solid-core jumper wires (all 5V distribution)
JUMPER_WIRES = [
    ("JW1", (-34.00, -7.50), (5.46, -7.50), "5V_L", "5V_M", "5V hop over D2..D5"),
    ("JW2", (5.46, -2.50), (5.46, 16.84), "5V_M", "5V_M", "5V hop over DIR & STEP to JP_MS"),
    ("JW3", (5.46, -5.00), (34.00, -5.00), "5V_M", "5V_R", "5V hop over GND bus to JP_VDD"),
]
for jname, p0, p1, n0, n1, _ in JUMPER_WIRES:
    _add_pin(jname, "1", p0[0], p0[1], n0, HOLE_LEAD)
    _add_pin(jname, "2", p1[0], p1[1], n1, HOLE_LEAD)


# ------------------------------------------------------------------ copper-tape strips & channels
# Every strip uses ONLY 3 widths matching the 2-stage jig:
#   uncut 6.35 mm -> 6.65-6.80 mm channels
#   1/2-slit 3.17 mm -> 3.20-3.60 mm channels
#   1/4-slit 1.58 mm -> 1.70 mm channels
STRIPS = []   # list of dicts: id, net, pts, width, cut_type


def _add_strip(sid, net, pts, width, cut_type):
    STRIPS.append(dict(
        id=sid, net=net,
        pts=[(round(p[0], 2), round(p[1], 2)) for p in pts],
        width=width, cut_type=cut_type,
    ))


# High-current buses (uncut 6.35 mm + 1/2-slit 3.17 mm + 1/4-slit pin stubs)
_add_strip("T01", "VMOT", [(33.50, 34.00), (46.50, 34.00)], 6.65, "uncut 6.35 mm")
_add_strip("T02", "VMOT", [DRV["VMOT"], (28.35, 34.00), (33.50, 34.00)], 1.70, "1/4-slit 1.58 mm")

_add_strip("T03", "GND", [(22.00, 24.46), (22.00, -36.50)], 6.80, "uncut 6.35 mm")
_add_strip("T04", "GND", [(22.00, -36.50), (-35.00, -36.50)], 6.80, "uncut 6.35 mm")
_add_strip("T05", "GND", [(35.00, 26.50), (46.50, 26.50)], 3.60, "1/2-slit 3.17 mm")
_add_strip("T06", "GND", [(-35.00, -36.50), (-46.50, -36.50), (-46.50, NANO["GND_L"][1])], 3.20, "1/2-slit 3.17 mm")
_add_strip("T07", "GND", [DRV["GND_MOT"], (32.00, DRV["GND_MOT"][1]), (35.00, 26.50)], 1.70, "1/4-slit 1.58 mm")
_add_strip("T08", "GND", [DRV["GND_MOT"], (22.00, DRV["GND_MOT"][1])], 1.70, "1/4-slit 1.58 mm")
_add_strip("T09", "GND", [DRV["GND_LOG"], (22.00, DRV["GND_LOG"][1])], 1.70, "1/4-slit 1.58 mm")
_add_strip("T10", "GND", [(-46.50, NANO["GND_L"][1]), NANO["GND_L"]], 1.70, "1/4-slit 1.58 mm")
_add_strip("T11", "GND", [(-26.38, -30.00), (-26.38, -36.50)], 1.70, "1/4-slit 1.58 mm")
_add_strip("T12", "GND", [(-7.46, -30.00), (-7.46, -36.50)], 1.70, "1/4-slit 1.58 mm")
_add_strip("T13", "GND", [(8.54, -30.00), (8.54, -36.50)], 1.70, "1/4-slit 1.58 mm")

# Motor coils (4 straight 1/4-slit strips)
for idx, mpin in enumerate(("2B", "2A", "1A", "1B"), start=14):
    _add_strip(f"T{idx:02d}", mpin, [DRV[mpin], (46.00, DRV[mpin][1])], 1.70, "1/4-slit 1.58 mm")

# Driver config straps (short 1/4-slit strips)
_add_strip("T18", "MS1", [(8.00, DRV["MS1"][1]), DRV["MS1"]], 1.70, "1/4-slit 1.58 mm")
_add_strip("T19", "MS2", [(8.00, DRV["MS2"][1]), DRV["MS2"]], 1.70, "1/4-slit 1.58 mm")
_add_strip("T20", "MS3", [(8.00, DRV["MS3"][1]), DRV["MS3"]], 1.70, "1/4-slit 1.58 mm")
_add_strip("T21", "RST", [(11.00, DRV["RST"][1]), DRV["RST"]], 1.70, "1/4-slit 1.58 mm")
_add_strip("T22", "SLP", [(11.00, DRV["SLP"][1]), DRV["SLP"]], 1.70, "1/4-slit 1.58 mm")
_add_strip("T23", "VDD_DRV", [DRV["VDD"], (34.00, DRV["VDD"][1])], 1.70, "1/4-slit 1.58 mm")

# 5V islands connected by component-side wires JW1..JW3 (all 1/4-slit 1.58 mm)
_add_strip("T24", "5V_L", [NANO["5V"], (-34.00, NANO["5V"][1]), (-34.00, -30.00)], 1.70, "1/4-slit 1.58 mm")
_add_strip("T25", "5V_M", [(5.46, -7.50), (5.46, -2.50)], 1.70, "1/4-slit 1.58 mm")
_add_strip("T26", "5V_M", [(5.46, 16.84), (5.46, DRV["MS1"][1])], 1.70, "1/4-slit 1.58 mm")
_add_strip("T27", "5V_R", [(34.00, -5.00), (34.00, DRV["GND_LOG"][1])], 1.70, "1/4-slit 1.58 mm")

# Folded continuous signal runs (1 strip each using 45 deg corner folds)
_add_strip("T28", "EN", [NANO["D7"], (-34.00, NANO["D7"][1]), (-34.00, 37.50), (15.65, 37.50), DRV["EN"]], 1.70, "1/4-slit 1.58 mm")
_add_strip("T29", "STEP", [NANO["D9"], (-5.00, NANO["D9"][1]), (-5.00, DRV["STEP"][1]), DRV["STEP"]], 1.70, "1/4-slit 1.58 mm")
_add_strip("T30", "DIR", [NANO["D8"], (-8.50, NANO["D8"][1]), (-8.50, DRV["DIR"][1]), DRV["DIR"]], 1.70, "1/4-slit 1.58 mm")
_add_strip("T31", "SW_PLUS", [NANO["D5"], (-12.00, NANO["D5"][1]), (-12.00, -14.00), (6.00, -14.00), (6.00, -30.00)], 1.70, "1/4-slit 1.58 mm")
_add_strip("T32", "SW_MINUS", [NANO["D4"], (-15.50, NANO["D4"][1]), (-15.50, -18.00), (-10.00, -18.00), (-10.00, -30.00)], 1.70, "1/4-slit 1.58 mm")
_add_strip("T33", "ENC_B", [NANO["D3"], (-19.00, NANO["D3"][1]), (-19.00, -26.00), (-28.92, -26.00), (-28.92, -30.00)], 1.70, "1/4-slit 1.58 mm")
_add_strip("T34", "ENC_A", [NANO["D2"], (-22.50, NANO["D2"][1]), (-22.50, -22.50), (-31.46, -22.50), (-31.46, -30.00)], 1.70, "1/4-slit 1.58 mm")

SEGMENTS = [
    (s["net"], a, b, s["width"], s["cut_type"])
    for s in STRIPS
    for a, b in zip(s["pts"], s["pts"][1:])
]


# ------------------------------------------------------------------ copper against current
# Premortem 2026-12-04 (pcb/README.md, section 6; REPORT.md, Q17): the tape's copper against each net's current.
TAPE_CU = 0.035     # mm of copper in the tape (1 oz/ft2: 0.03-0.06 by the roll; to confirm on the roll)
TAPE_W = {"uncut 6.35 mm": 6.35, "1/2-slit 3.17 mm": 3.17, "1/4-slit 1.58 mm": 1.58}
# A, the most a net carries: the supply and its return, and a motor phase at twice the 1.0 A peak the design sets
# (a trimpot left high); every other net is a signal (under 50 mA)
NET_AMPS = {"VMOT": 2.0, "GND": 2.0, "2B": 2.0, "2A": 2.0, "1A": 2.0, "1B": 2.0}
SIGNAL_AMPS = 0.05
CU_MARGIN = 2.0     # times the IPC-2221 width: PETG softens near 70 C and carries heat away worse than FR-4
RHO_CU = 1.72e-8    # ohm m


def ipc2221_width(amps, rise=10.0, cu=TAPE_CU):
    """Width (mm) of an outer-layer track `cu` mm thick that carries `amps` with `rise` C of warming:
    IPC-2221, I = 0.048 dT^0.44 A^0.725, A in square mils."""
    area = (amps / (0.048 * rise ** 0.44)) ** (1.0 / 0.725)
    return area / (cu / 0.0254) * 0.0254


def copper_check():
    """Every strip at least CU_MARGIN times as wide as IPC-2221 asks for its net's current; returns the
    narrowest margin and the most a strip dissipates (name, value)."""
    worst, hottest = (1e9, ""), (0.0, "")
    for s_ in STRIPS:
        amps = NET_AMPS.get(s_["net"], SIGNAL_AMPS)
        w = TAPE_W[s_["cut_type"]]
        need = ipc2221_width(amps)
        length = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(s_["pts"], s_["pts"][1:]))
        watts = amps ** 2 * RHO_CU * (length / 1000.0) / (w / 1000.0 * TAPE_CU / 1000.0)
        if w < CU_MARGIN * need:
            raise RuntimeError(f"DRC copper fail: {s_['id']} ({s_['net']}, {amps:g} A) is {w:g} mm wide, "
                               f"needs {CU_MARGIN:g} x {need:.2f} mm")
        if w / need < worst[0]:
            worst = (w / need, f"{s_['id']} {s_['net']}")
        if watts > hottest[0]:
            hottest = (watts, f"{s_['id']} {s_['net']}")
    return worst, hottest


# ------------------------------------------------------------------ geometric DRC
def _pt_seg_dist(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    d2 = vx * vx + vy * vy
    t = 0.0 if d2 < 1e-12 else max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / d2))
    return math.hypot(px - (ax + t * vx), py - (ay + t * vy))


def _seg_seg_dist(a0, a1, b0, b1):
    """Minimum Euclidean distance between two closed line segments in 2D."""
    def ccw(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

    d1, d2 = ccw(b0, b1, a0), ccw(b0, b1, a1)
    d3, d4 = ccw(a0, a1, b0), ccw(a0, a1, b1)
    if ((d1 > 0 and d2 < 0) or (d1 < 0 and d2 > 0)) and ((d3 > 0 and d4 < 0) or (d3 < 0 and d4 > 0)):
        return 0.0
    return min(
        _pt_seg_dist(a0[0], a0[1], b0[0], b0[1], b1[0], b1[1]),
        _pt_seg_dist(a1[0], a1[1], b0[0], b0[1], b1[0], b1[1]),
        _pt_seg_dist(b0[0], b0[1], a0[0], a0[1], a1[0], a1[1]),
        _pt_seg_dist(b1[0], b1[1], a0[0], a0[1], a1[0], a1[1]),
    )


def run_drc():
    for p in PINS:
        if p["net"] is None:
            continue
        ok = any(_pt_seg_dist(p["x"], p["y"], a[0], a[1], b[0], b[1]) <= w / 2 - 0.1
                 for net, a, b, w, _ in SEGMENTS if net == p["net"])
        if not ok:
            raise RuntimeError(f"DRC pin miss: {p['ref']}.{p['name']} ({p['net']}) not inside channel")

    min_wall = (1e9, "")
    for i, (n1, a0, a1, w1, _) in enumerate(SEGMENTS):
        for n2, b0, b1, w2, _ in SEGMENTS[i + 1:]:
            if n1 == n2:
                continue
            gap = _seg_seg_dist(a0, a1, b0, b1) - (w1 + w2) / 2
            if gap < min_wall[0]:
                min_wall = (gap, f"{n1} vs {n2}")
    if min_wall[0] < 0.78:
        raise RuntimeError(f"DRC clearance fail: {min_wall[1]} wall={min_wall[0]:.2f} mm < 0.78 mm")

    min_unrouted = (1e9, "")
    for p in PINS:
        if p["net"] is not None:
            continue
        for net, a, b, w, _ in SEGMENTS:
            gap = _pt_seg_dist(p["x"], p["y"], a[0], a[1], b[0], b[1]) - w / 2 - p["dia"] / 2
            if gap < min_unrouted[0]:
                min_unrouted = (gap, f"{p['ref']}.{p['name']} vs {net}")
    if min_unrouted[0] < 0.78:
        raise RuntimeError(f"DRC unrouted pin fail: {min_unrouted[1]} gap={min_unrouted[0]:.2f} mm < 0.78 mm")

    min_mnt = (1e9, "")
    for mx, my in MOUNT_HOLES:
        for net, a, b, w, _ in SEGMENTS:
            gap = _pt_seg_dist(mx, my, a[0], a[1], b[0], b[1]) - w / 2 - HOLE_M3 / 2
            if gap < min_mnt[0]:
                min_mnt = (gap, f"M3({mx:g},{my:g}) vs {net}")
    if min_mnt[0] < 2.0:
        raise RuntimeError(f"DRC mount hole fail: {min_mnt[1]} gap={min_mnt[0]:.2f} mm < 2.0 mm")

    min_zip = (1e9, "")
    for label, zx, zy in ZIP_SLOTS:
        for net, a, b, w, _ in SEGMENTS:
            d_box = _seg_seg_dist((zx - ZIP_W / 2, zy), (zx + ZIP_W / 2, zy), a, b) - ZIP_H / 2 - w / 2
            if d_box < min_zip[0]:
                min_zip = (d_box, f"ZIP_{label} vs {net}")
    if min_zip[0] < 1.2:
        raise RuntimeError(f"DRC zip-tie slot fail: {min_zip[1]} gap={min_zip[0]:.2f} mm < 1.2 mm")

    tray_x_max = P.TRAY["x"] / 2 - 12.0
    for mx, _ in MOUNT_HOLES:
        if not (12.0 <= abs(mx) <= tray_x_max):
            raise RuntimeError(f"DRC tray slot mismatch: |{mx}|")
    if abs(MOUNT_HOLES[0][1] - MOUNT_HOLES[1][1]) != 80.0:
        raise RuntimeError("DRC tray row spacing mismatch")

    cu_worst, cu_hot = copper_check()
    print(f"[PASS] DRC: {len(PINS)} holes, {len(STRIPS)} strips ({len(SEGMENTS)} segments); "
          f"min wall {min_wall[0]:.2f} mm ({min_wall[1]}), unrouted {min_unrouted[0]:.2f} mm, "
          f"M3 {min_mnt[0]:.2f} mm, zip-tie {min_zip[0]:.2f} mm ({min_zip[1]}), tray-aligned; "
          f"copper {TAPE_CU * 1000:.0f} um: every strip {cu_worst[0]:.1f} x the IPC-2221 width or more ({cu_worst[1]}), "
          f"at most {cu_hot[0] * 1000:.0f} mW in a strip ({cu_hot[1]})")


# ------------------------------------------------------------------ cut list export
def export_cut_list():
    """Export numbered copper-tape cut list with exact path length + 6 mm solder/corner margin."""
    rows = []
    totals = {}
    for s in STRIPS:
        pts = s["pts"]
        path_len = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))
        folds = max(0, len(pts) - 2)
        cut_len = math.ceil(path_len + 6.0 + folds * 3.0)
        rows.append(dict(
            id=s["id"], net=s["net"], cut_type=s["cut_type"],
            path_mm=round(path_len, 1), cut_mm=cut_len, folds=folds,
        ))
        totals[s["cut_type"]] = totals.get(s["cut_type"], 0) + cut_len
    out = dict(strips=rows, totals_mm=totals)
    with open(os.path.join(OUT, "cut_list.json"), "w") as f:
        json.dump(out, f, indent=2)
    print("Cut list totals:", ", ".join(f"{k}: {v} mm" for k, v in totals.items()))
    return rows, totals


# ------------------------------------------------------------------ 3D CAD solids
def _chamfered_rect(x0, x1, y0, y1, c):
    return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c),
            (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]


def build_pcb():
    """Printed solder-side up (z = 1.4..2.0 mm channels). Mirrors cx -> -cx so solder face matches diagram."""
    pcb = cad.prism_xy(_chamfered_rect(-BOARD_W / 2, BOARD_W / 2, -BOARD_H / 2, BOARD_H / 2, BOARD_CHAMFER),
                       0.0, TOTAL_T)
    channels = None
    for _, a, b, w, _ in SEGMENTS:
        s = cad.slot_z(w / 2, -a[0], a[1], -b[0], b[1], BASE_T, TOTAL_T + 0.5)
        channels = s if channels is None else channels + s
    pcb -= channels
    for p in PINS:
        pcb -= cad.cyl_z(p["dia"] / 2, -p["x"], p["y"], -1.0, TOTAL_T + 1.0)
    for mx, my in MOUNT_HOLES:
        pcb -= cad.cyl_z(HOLE_M3 / 2, -mx, my, -1.0, TOTAL_T + 1.0)
    for _, zx, zy in ZIP_SLOTS:
        pcb -= cad.box(-zx - ZIP_W / 2, -zx + ZIP_W / 2, zy - ZIP_H / 2, zy + ZIP_H / 2, -1.0, TOTAL_T + 1.0)
    # Component-side (z = 0..0.4) orientation & polarity engravings (mirrored in X)
    # 1. USB arrow at top of Nano (cx = -34.0 -> print_x = +34.0)
    pcb -= cad.prism_xy([(30.0, 38.0), (38.0, 38.0), (34.0, 42.5)], -0.5, 0.4)
    # 2. '+' above J_PWR/C1 +19V (cx = +41.5 -> print_x = -41.5, cy = 38.5)
    pcb -= cad.box(-43.2, -39.8, 38.1, 38.9, -0.5, 0.4)
    pcb -= cad.box(-41.9, -41.1, 36.8, 40.2, -0.5, 0.4)
    # 3. '-' below J_PWR/C1 GND (cx = +41.5 -> print_x = -41.5, cy = 22.8)
    pcb -= cad.box(-43.2, -39.8, 22.4, 23.2, -0.5, 0.4)
    # 4. StepStick Pin-1 (EN) dot (cx = +13.2 -> print_x = -13.2, cy = 27.0) and VMOT bar (cx = +31.0 -> -31.0, 27.0)
    pcb -= cad.cyl_z(0.8, -13.2, DRV["EN"][1], -0.5, 0.4)
    pcb -= cad.box(-31.8, -30.2, DRV["VMOT"][1] - 1.2, DRV["VMOT"][1] + 1.2, -0.5, 0.4)
    return pcb


# ------------------------------------------------------------------ 2-stage zero-drift copper-tape slitting jig
JIG_L, JIG_W, JIG_T = 124.0, 50.0, 4.0
# Trough 1 (y=+12): 6.55 mm wide -> centered cut splits 6.35 mm tape into two 3.17 mm halves
# Trough 2 (y=0):   3.40 mm wide -> holds 3.17 mm half snugly on BOTH sides, splits into two 1.58 mm quarters
# Trough 3 (y=-12): 6.55 mm wide -> optional 1/3-strip (~2.1 mm) cut
JIG_TROUGHS = [
    (12.0, 6.55, 12.0, 1),       # 1/2-slit (1 notch)
    (0.0, 3.40, 0.0, 2),         # 1/4-slit (2 notches, 2nd stage)
    (-12.0, 6.55, -13.125, 3),   # optional 1/3-slit (3 notches)
]
SLOT_W = 0.70
PEG_XY = [(sx * 54.0, sy * 20.0) for sx in (-1, 1) for sy in (-1, 1)]


def build_slit_base():
    """Base block with 2-stage zero-drift troughs, blade relief grooves, and 4 alignment pegs."""
    base = cad.prism_xy(_chamfered_rect(-JIG_L / 2, JIG_L / 2, -JIG_W / 2, JIG_W / 2, 3.0), 0.0, JIG_T)
    for yc, tw, y_cut, _ in JIG_TROUGHS:
        base -= cad.box(-JIG_L / 2 - 1, JIG_L / 2 + 1, yc - tw / 2, yc + tw / 2, JIG_T - 0.6, JIG_T + 1.0)
        base -= cad.box(-50.0, 50.0, y_cut - 0.22, y_cut + 0.22, JIG_T - 1.1, JIG_T)
    for px, py in PEG_XY:
        base += cad.cyl_z(2.4, px, py, JIG_T - 0.1, JIG_T + 3.6)
        base += cad.cyl_z(2.1, px, py, JIG_T + 3.6, JIG_T + 4.2)
    return base


def build_slit_guide():
    """Snap-on top guide with chamfered 0.70 mm knife slots, index notches, and 10 mm ruler ticks."""
    guide = cad.prism_xy(_chamfered_rect(-JIG_L / 2, JIG_L / 2, -JIG_W / 2, JIG_W / 2, 3.0), 0.0, JIG_T)
    for _, _, y_cut, idx in JIG_TROUGHS:
        guide -= cad.box(-46.0, 46.0, y_cut - SLOT_W / 2, y_cut + SLOT_W / 2, -1.0, JIG_T + 1.0)
        guide -= cad.box(-46.5, 46.5, y_cut - SLOT_W / 2 - 0.4, y_cut + SLOT_W / 2 + 0.4, JIG_T - 0.8, JIG_T + 1.0)
        for n in range(idx):
            nx = -54.0 + n * 2.2
            guide -= cad.box(nx - 0.5, nx + 0.5, y_cut + 1.5, y_cut + 3.2, JIG_T - 0.5, JIG_T + 1.0)
    # 10 mm ruler ticks along top front edge (+Y) for quick length measurement (-50..+50 mm = 100 mm span)
    for tx in range(-50, 51, 10):
        h_tick = 2.6 if tx % 50 == 0 else 1.8
        guide -= cad.box(tx - 0.35, tx + 0.35, JIG_W / 2 - h_tick, JIG_W / 2 + 0.5, JIG_T - 0.5, JIG_T + 1.0)
    for px, py in PEG_XY:
        guide -= cad.cyl_z(2.6, px, py, -1.0, JIG_T + 1.0)
    return guide


def build_burnisher():
    """90 x 13 x 4 mm burnisher: 1.4 mm narrow chisel tip at -X, 5.8 mm wide spatula at +X."""
    pts = [
        (-45.0, -0.7), (-28.0, -6.5), (28.0, -6.5), (45.0, -2.9),
        (45.0, 2.9), (28.0, 6.5), (-28.0, 6.5), (-45.0, 0.7),
    ]
    return cad.prism_xy(pts, 0.0, 4.0)


# ------------------------------------------------------------------ 3D shaded STL renders (no Axes3D)
def _render_stl_iso(ax, meshes, elev_deg=34.0, azim_deg=-52.0, title=""):
    """Pure numpy + PolyCollection shaded isometric renderer for (tris, base_rgb, offset, flip_x) items."""
    az, el = math.radians(azim_deg), math.radians(elev_deg)
    ca, sa = math.cos(az), math.sin(az)
    ce, se = math.cos(el), math.sin(el)
    light = np.array([-0.38, -0.52, 0.77])
    light /= np.linalg.norm(light)

    all_polys, all_colors, all_depths = [], [], []
    for tris, rgb, offset, flip_x in meshes:
        t = tris.copy()
        if flip_x:
            t[..., 0] = -t[..., 0]
            t[..., 2] = -t[..., 2]
            t = t[:, ::-1, :]  # preserve outward winding
        t = t + np.asarray(offset, float)
        x, y, z = t[..., 0], t[..., 1], t[..., 2]
        x1 = x * ca - y * sa
        y1 = x * sa + y * ca
        z1 = z
        sx = x1
        sy = z1 * ce + y1 * se
        sz = z1 * se - y1 * ce  # camera +Z (larger = closer)

        v0, v1, v2 = np.stack([sx[:, 0], sy[:, 0], sz[:, 0]], 1), np.stack([sx[:, 1], sy[:, 1], sz[:, 1]], 1), np.stack([sx[:, 2], sy[:, 2], sz[:, 2]], 1)
        normals = np.cross(v1 - v0, v2 - v0)
        nz = normals[:, 2]
        keep = nz > 1e-9
        if not np.any(keep):
            continue
        normals = normals[keep]
        nlen = np.linalg.norm(normals, axis=1, keepdims=True)
        normals = normals / np.maximum(nlen, 1e-12)
        shade = 0.34 + 0.66 * np.clip(normals @ light, 0.0, 1.0)
        cols = np.clip(np.asarray(rgb)[None, :] * shade[:, None], 0.0, 1.0)

        polys = np.stack([sx[keep], sy[keep]], axis=-1)
        depths = sz[keep].mean(axis=1)
        all_polys.append(polys)
        all_colors.append(cols)
        all_depths.append(depths)

    polys = np.concatenate(all_polys, axis=0)
    cols = np.concatenate(all_colors, axis=0)
    depths = np.concatenate(all_depths, axis=0)
    order = np.argsort(depths)  # back to front
    pc = PolyCollection(polys[order], facecolors=cols[order], edgecolors="none", antialiased=False)
    ax.add_collection(pc)
    pts = polys.reshape(-1, 2)
    lo, hi = pts.min(0), pts.max(0)
    pad = 0.08 * (hi - lo).max()
    ax.set_xlim(lo[0] - pad, hi[0] + pad)
    ax.set_ylim(lo[1] - pad, hi[1] + pad)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, color="#f8fafc", fontsize=10.5, fontweight="bold", pad=8)


def _render_3d_sheet():
    pcb_tris = G.read_stl(os.path.join(OUT, "pendulum_pcb.stl"))
    base_tris = G.read_stl(os.path.join(OUT, "tape_slit_base.stl"))
    guide_tris = G.read_stl(os.path.join(OUT, "tape_slit_guide.stl"))
    burn_tris = G.read_stl(os.path.join(OUT, "tape_burnisher.stl"))

    fig, axes = plt.subplots(1, 3, figsize=(16, 5.8), dpi=220)
    fig.patch.set_facecolor("#0f172a")
    for ax in axes:
        ax.set_facecolor("#0f172a")

    petg_teal = (0.18, 0.68, 0.64)
    jig_amber = (0.85, 0.56, 0.22)
    burn_slate = (0.58, 0.66, 0.78)

    _render_stl_iso(axes[0], [(pcb_tris, petg_teal, (0, 0, 0), False)],
                    elev_deg=38.0, azim_deg=-48.0, title="PCB Top (Copper Channels Face Up, 2.0 mm)")
    _render_stl_iso(axes[1], [(pcb_tris, petg_teal, (0, 0, 0), True)],
                    elev_deg=38.0, azim_deg=-48.0, title="PCB Bottom (Component Side, Polarity Marks)")
    _render_stl_iso(axes[2], [
        (base_tris, petg_teal, (0, 0, 0), False),
        (guide_tris, jig_amber, (0, 0, 16.0), False),
        (burn_tris, burn_slate, (0, -40.0, 0), False),
    ], elev_deg=30.0, azim_deg=-54.0, title="2-Stage Slitting Jig (Exploded) & Burnisher")

    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "pcb_render_3d.png"), dpi=220)
    plt.close(fig)


# ------------------------------------------------------------------ 2D wiring diagrams
def _draw_diagrams():
    for side in ("solder", "component"):
        fig, ax = plt.subplots(figsize=(12.5, 9.2), dpi=220)
        fig.patch.set_facecolor("#0f172a")
        ax.set_facecolor("#1e293b")
        sx = -1.0 if side == "solder" else 1.0

        board = patches.FancyBboxPatch((-BOARD_W / 2, -BOARD_H / 2), BOARD_W, BOARD_H,
                                       boxstyle="round,pad=0,rounding_size=4",
                                       facecolor="#111827", edgecolor="#64748b", linewidth=1.8)
        ax.add_patch(board)

        alpha_cu = 0.85 if side == "solder" else 0.18
        for s in STRIPS:
            net, w, ct = s["net"], s["width"], s["cut_type"]
            c = "#ef4444" if net == "VMOT" else ("#22c55e" if net == "GND" else (
                "#38bdf8" if net.startswith("5V") else "#d97706"))
            for a, b in zip(s["pts"], s["pts"][1:]):
                ax.plot([sx * a[0], sx * b[0]], [a[1], b[1]], color=c,
                        linewidth=w * 5.2, solid_capstyle="round", alpha=alpha_cu, zorder=2)

        # Strip ID badges on solder side for fast assembly
        if side == "solder":
            badge_box = dict(facecolor="#0f172a", alpha=0.88, edgecolor="#475569", linewidth=0.5, pad=0.8)
            for s in STRIPS:
                pts = s["pts"]
                # pick longest segment midpoint for strip label
                best_seg = max(zip(pts, pts[1:]), key=lambda ab: math.hypot(ab[1][0] - ab[0][0], ab[1][1] - ab[0][1]))
                mx = sx * (best_seg[0][0] + best_seg[1][0]) / 2
                my = (best_seg[0][1] + best_seg[1][1]) / 2
                if math.hypot(best_seg[1][0] - best_seg[0][0], best_seg[1][1] - best_seg[0][1]) >= 8.0:
                    ax.text(mx, my, s["id"], color="#f8fafc", fontsize=5.8, fontweight="bold",
                            ha="center", va="center", bbox=badge_box, zorder=5)

        u1_x = sorted([sx * NANO["D13"][0], sx * NANO["D12"][0]])
        ax.add_patch(patches.Rectangle((u1_x[0] - 1.5, -4.5), u1_x[1] - u1_x[0] + 3.0, 39.5,
                                       fill=False, edgecolor="#94a3b8", linestyle="--", linewidth=1.1, zorder=3))
        ax.text((u1_x[0] + u1_x[1]) / 2, 36.2, "Arduino Nano (USB UP)", color="#e2e8f0",
                fontsize=8.5, fontweight="bold", ha="center", zorder=5)

        u2_x = sorted([sx * DRV["EN"][0], sx * DRV["VMOT"][0]])
        ax.add_patch(patches.Rectangle((u2_x[0] - 1.5, 7.2), u2_x[1] - u2_x[0] + 3.0, 21.8,
                                       fill=False, edgecolor="#f43f5e", linestyle="--", linewidth=1.1, zorder=3))
        ax.text((u2_x[0] + u2_x[1]) / 2, 30.0, "StepStick (TMC2209 / DRV8825)", color="#fda4af",
                fontsize=8.0, fontweight="bold", ha="center", zorder=5)

        wire_alpha = 0.95 if side == "component" else 0.25
        for jname, p0, p1, _, _, _ in JUMPER_WIRES:
            ax.plot([sx * p0[0], sx * p1[0]], [p0[1], p1[1]], color="#38bdf8",
                    linewidth=2.4, linestyle="-", alpha=wire_alpha, zorder=4)
            mx, my = sx * (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
            if side == "component":
                ax.text(mx, my + 1.3, jname, color="#7dd3fc", fontsize=7.5, fontweight="bold", ha="center", zorder=6)

        for rname, y_r, x_r in (("R1 (2.2-4.7k)", -14.0, -22.5), ("R2 (2.2-4.7k)", -18.5, -19.0)):
            ax.plot([sx * -34.0, sx * x_r], [y_r, y_r], color="#eab308", linewidth=2.2, alpha=wire_alpha, zorder=4)
            if side == "component":
                ax.text(sx * (-34.0 + x_r) / 2, y_r + 1.2, rname, color="#fde047",
                        fontsize=7.0, fontweight="bold", ha="center", zorder=6)

        for mx, my in MOUNT_HOLES:
            ax.add_patch(patches.Circle((sx * mx, my), HOLE_M3 / 2, facecolor="#0f172a",
                                        edgecolor="#cbd5e1", linewidth=1.2, zorder=4))
        for _, zx, zy in ZIP_SLOTS:
            ax.add_patch(patches.Rectangle((sx * zx - ZIP_W / 2, zy - ZIP_H / 2), ZIP_W, ZIP_H,
                                           facecolor="#0f172a", edgecolor="#94a3b8", linewidth=0.9, zorder=4))
        for p in PINS:
            fc = "#0f172a" if p["net"] is not None else "#334155"
            ec = "#f8fafc" if p["net"] is not None else "#64748b"
            ax.add_patch(patches.Circle((sx * p["x"], p["y"]), p["dia"] / 2, facecolor=fc,
                                        edgecolor=ec, linewidth=0.7, zorder=4))

        pill = dict(facecolor="#0f172a", alpha=0.86, edgecolor="none", pad=1.3)
        labels = [
            (sx * 46.0, 39.0, "J_PWR +19V (top) / GND", "#fca5a5"),
            (sx * 43.0, 30.2, "C1 47-100uF (+ top)", "#fca5a5"),
            (sx * 54.5, 34.8, "ZIP PWR", "#94a3b8"),
            (sx * 54.5, 22.8, "ZIP MTR", "#94a3b8"),
            (sx * 46.0, 10.6, "J_MOTOR (2B..1B)", "#fdba74"),
            (sx * 6.7, 27.6, "JP_MS1-3", "#7dd3fc"),
            (sx * 11.0, 20.8, "JP_RST", "#cbd5e1"),
            (sx * 37.8, 6.4, "JP_VDD", "#7dd3fc"),
            (sx * -41.0, -24.5, "ZIP ENC", "#94a3b8"),
            (sx * -30.2, -33.2, "J_ENC (5V A B GND)", "#f8fafc"),
            (sx * -8.7, -33.2, "J_SW-", "#f8fafc"),
            (sx * 7.3, -33.2, "J_SW+", "#f8fafc"),
        ]
        for lx, ly, txt, col in labels:
            ax.text(lx, ly, txt, color=col, fontsize=7.2, fontweight="bold", ha="center", va="center",
                    bbox=pill, zorder=6)

        title = ("SOLDER / COPPER-TAPE SIDE (Print Face Up — Lay T01..T34 Copper Strips & Solder Here)"
                 if side == "solder" else
                 "COMPONENT SIDE (Print Bed Side — Insert Sockets, Nano, Driver, R1/R2, C1, JW1-JW3 Here)")
        ax.set_title(title, color="#f8fafc", fontsize=11.0, fontweight="bold", pad=10)
        ax.set_xlim(-BOARD_W / 2 - 6, BOARD_W / 2 + 6)
        ax.set_ylim(-BOARD_H / 2 - 6, BOARD_H / 2 + 6)
        ax.set_aspect("equal")
        ax.set_xlabel("X (mm)", color="#94a3b8")
        ax.set_ylabel("Y (mm)", color="#94a3b8")
        ax.tick_params(colors="#94a3b8")

        legend_items = [
            patches.Patch(color="#22c55e", label="GND (uncut 6.35 mm + 1/2-slit 3.17 mm)"),
            patches.Patch(color="#ef4444", label="VMOT 19 V (uncut 6.35 mm)"),
            patches.Patch(color="#38bdf8", label="5V (1/4-slit 1.58 mm + JW1-3 wires)"),
            patches.Patch(color="#d97706", label="Signals / Motor (1/4-slit 1.58 mm)"),
        ]
        ax.legend(handles=legend_items, loc="lower right", facecolor="#0f172a", edgecolor="#475569",
                  labelcolor="#e2e8f0", fontsize=7.5)
        plt.tight_layout()
        plt.savefig(os.path.join(OUT, f"pcb_{side}_side.png"), dpi=220)
        plt.close(fig)


# ------------------------------------------------------------------ slicing onto Kobra S1 & Kobra X PETG plates
def _slice_petg_plate(stls_placed, printer, machine_json, process_json, filament_json):
    if not os.path.exists(SA.SLICER):
        sys.exit(f"slicer not found: {SA.SLICER} (set PENDULUM_SLICER)")
    gcode_out = os.path.join(OUT, f"pendulum_pcb_{printer}_petg.gcode")
    proj_out = os.path.join(OUT, f"pendulum_pcb_{printer}_petg.3mf")
    h = hashlib.sha256()
    for p in stls_placed:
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
            "--export-3mf", name3, "--outputdir", tmp, *stls_placed,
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


def _check_gcode_air(gcode):
    import check_parts as CP
    bad = []
    for kind, ln, d, ends, z, free in CP.over_air(gcode):
        if free and ln > CP.FREE_RUN and d > CP.FREE_AIR and not (ends == 2 and ln <= CP.BRIDGE_MAX) and \
                not (ends == 1 and ln <= CP.CANTILEVER_MAX):
            bad.append(f"z={z:.1f} mid-air wall {ln:.1f} mm")
        elif not free and d > CP.CANTILEVER_MAX and (ends < 2 or ln > CP.BRIDGE_MAX):
            bad.append(f"z={z:.1f} {kind} over air {d:.1f} mm")
    if bad:
        raise RuntimeError(f"{os.path.basename(gcode)} air check failed: " + "; ".join(bad[:5]))


def _kobra_x_petg_profiles(tmp):
    with open(os.path.join(SA.PROFILES, SA.PROCESS[("s1", "petg")])) as f:
        proc = json.load(f)
    proc["compatible_printers"] = ["Anycubic Kobra X 0.4 nozzle"]
    proc["print_settings_id"] = "0.20mm Standard @Anycubic Kobra X 0.4 nozzle"
    proc["name"] = "PETG @pendulum (X)"
    proc_p = os.path.join(tmp, "process_petg_x.json")
    with open(proc_p, "w") as f:
        json.dump(proc, f, indent=2)

    with open(os.path.join(SA.PROFILES, SA.FILAMENT["petg"])) as f:
        fil = json.load(f)
    fil["compatible_printers"] = list(fil.get("compatible_printers", [])) + ["Anycubic Kobra X 0.4 nozzle"]
    fil_p = os.path.join(tmp, "filament_petg_x.json")
    with open(fil_p, "w") as f:
        json.dump(fil, f, indent=2)
    return os.path.join(OUT, "profiles", "machine_kobra_x.json"), proc_p, fil_p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-slice", action="store_true", help="skip slicing with AnycubicSlicerNext")
    args = ap.parse_args()

    os.makedirs(OUT, exist_ok=True)
    run_drc()
    export_cut_list()

    parts = {
        "pendulum_pcb": build_pcb(),
        "tape_slit_base": build_slit_base(),
        "tape_slit_guide": build_slit_guide(),
        "tape_burnisher": build_burnisher(),
    }
    for name, solid in parts.items():
        if not solid.is_valid:
            raise RuntimeError(f"{name}: invalid solid")
        bb = solid.bounding_box()
        if abs(bb.min.Z) > 0.01:
            raise RuntimeError(f"{name}: not resting on z=0 (z_min={bb.min.Z:.3f})")
        stl = os.path.join(OUT, f"{name}.stl")
        cad.export(solid, stl)
        print(f"wrote pcb/{name}.stl  ({bb.max.X - bb.min.X:.1f} x {bb.max.Y - bb.min.Y:.1f} x {bb.max.Z - bb.min.Z:.1f} mm)")

    _render_3d_sheet()
    _draw_diagrams()
    print("wrote pcb/pcb_render_3d.png, pcb/pcb_solder_side.png, pcb/pcb_component_side.png")

    if not args.no_slice:
        base_placements = [
            ("pendulum_pcb", (78.0, 178.0), None),
            ("tape_slit_base", (78.0, 96.0), None),
            ("tape_slit_guide", (78.0, 38.0), None),
            ("tape_burnisher", (182.0, 125.0), G.rotation("z", 90.0)),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            kx_machine, kx_proc, kx_fil = _kobra_x_petg_profiles(tmp)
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
                placed_stls = []
                for name, (px, py), rot in base_placements:
                    tris = G.read_stl(os.path.join(OUT, f"{name}.stl"))
                    out_stl = os.path.join(sub, f"{name}.stl")
                    G.write_stl(out_stl, G.transform(tris, rot, (px + shift, py + shift, 0.0)))
                    placed_stls.append(out_stl)
                proj, gcode = _slice_petg_plate(placed_stls, printer, m_json, p_json, f_json)
                g, mins, _ = SA.stats(gcode)
                _check_gcode_air(gcode)
                print(f"sliced {os.path.relpath(proj, G.ROOT)} & .gcode: {g:.1f} g PETG, {mins:.0f} min ({mins / 60:.2f} h) [air PASS]")


if __name__ == "__main__":
    main()
