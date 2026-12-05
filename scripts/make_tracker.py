"""Write tracker.md: the print table (plates in print order, from the sliced G-code: mass, time),
the checklists, and totals. Edit only the Status column and the text in the checklists; the
gate fails when the table is stale.

Run: python scripts/make_tracker.py
"""
import os
import re

import geom as G
import params as P
import plates as PT
import slice_all as SA
from make_print_ready import PARTS

PATH = os.path.join(G.ROOT, "tracker.md")
NOTES = {
    "petg_1_belt_drive": "motor mount, idler mount and sliders, belt jaw, bumpers, clips",
    "petg_2_pulleys_pivot": "both pulleys and their front flanges, pendulum hub, magnet cap",
    "pla_1_carriage_plate": "carriage plate",
    "pla_2_bridge_clamp_tray": "pivot bridge, belt clamp, electronics tray, -x origin switch block, AS5600 adapter",
    "pla_3_arm": "pendulum arm (diagonal) and tip cap",
    "petg_3_option_encoder": "only for a 600 P/R optical encoder instead of the AS5600",
}
HEAD = """# Print tracker

Kobra S1, one material per plate: open `3mf/s1_<material>_plates/<plate>.3mf` in Anycubic Slicer
Next (or the complete project, `3mf/complete_project_kobra_s1.3mf`: every plate, PETG and PLA, one
plate per job), slice, send. Masses and times are the slicer's. Edit only the Status column.
Only the parts you still need, both materials in one project: `3mf/to_print_kobra_s1.3mf`
(`scripts/make_to_print.py` lists what it leaves out). In those two projects filament 1 is PLA and
2 is PETG: a PETG plate selects filament 2, so map it to the PETG spool when you send it.

## Before the first print

- [x] The frame: {L} x {W} x {H} mm (your photos and tape), set in `scripts/params.py`.
- [x] The belt: {TEETH} teeth ({LOOP} mm), your count, and `BELT_TEETH` is set to it.
- [ ] Print `petg_1_belt_drive` first: check the motor mount and idler mount on the top end bars
      and the T-nuts before printing the rest.
- [ ] Check your T-nuts: the saddles bolt into the top end bars' side slots. Drop-in (roll-in)
      T-nuts go in from the side; slide-in ones mean loosening one end of each bar.
- [x] The SC8UU's screw holes: 18.3 mm along the rod, 23.8 across (your calipers); the carriage
      plate is drawn to them.
- [ ] The KP08s, before fitting them to the pivot bridge (its holes are fixed 42 mm apart):
      measure their bolt holes and their base-to-shaft height (DESIGN.md, "Measure first"). Their
      catalogue gives 4.8 mm holes, for M4: an M5 does not go through (REPORT.md, Q2).
- [ ] The carriage plate goes on with its engraved lines over the rods and its arrow to the front
      (the pendulum's side): the slots then run across the rods. Until the screws are tight it slides
      +-8 mm across the rods: centre it (every screw mid-slot), then tighten crosswise.
- [ ] The red carriage plate (printed 2026-11-11) has 4.2 mm counterbores: an M4 x 10 there goes
      6.2 mm into the SC8UU and stops on the end of its thread before the head clamps, so the plate
      still slides. Print `fixes/sc8uu_shims_pla.3mf` (also Plate 8 OPTIONAL in
      `3mf/complete_project_kobra_s1.3mf`: 20 shims, 2.4 mm, 8 min) and drop one into each
      counterbore under its screw's head (REPORT.md, R15). A plate printed now has 2 mm
      counterbores and needs none.

## Measure before printing

From the 2026-12-04 premortem (REPORT.md, Q1-Q24): sizes the design takes from a catalogue or a data
sheet and you have not measured. Each goes into `scripts/params.py`, then `python scripts/build_all.py`.

- [ ] The motor's shaft, before printing `motor_pulley`: from the motor's face (not its round boss)
      to the shaft's tip, the flat's length from the tip and the shaft across the flat. Its sheet
      gives {SHAFT} +-{SHAFT_TOL} mm, {FLAT} mm and 4.5 mm; the design had 24. The pulley's set screw
      must sit on the flat, 2.5 mm or more from the tip: on the pulley printed for a 24 mm shaft it
      sits on the tip of a 20 mm one (REPORT.md, Q1). `NEMA17["shaft_len"]`. Without taking the
      pulley off: the calipers' depth rod down its bore from its front face to the shaft's tip;
      the shaft is {BORE_SUM:g} mm less that reading, if the pulley's back flange stands 1 mm off the
      mount's plate ({BORE_20:g} mm: a 20 mm shaft; the old pulley's screw hole is {OLD_SCREW:g} mm down).
- [ ] One coil of the motor, with a meter, the motor unplugged: about 5.8 ohm is the 0.84 A winding
      the design counts on; about 2.2 ohm is the 1.33 A one sold under the same label, which gives
      half the force at Vref 1.0 V (REPORT.md, Q3). `MOTOR`.
- [ ] How deep the motor's M3 threads go (its sheet: {THREAD} mm) and the SC8UU's M4 ones (not known:
      {SC_THREAD} is what held). `NEMA17["thread"]`, `SC8UU["thread"]`.
- [ ] The frame's slot: from the face to its floor, the lip's thickness, and a T-nut's thickness
      (taken as {SLOT_DEPTH:g}, {SLOT_LIP:g} and {TNUT:g} mm). An M5 x 10 through 4 mm of plastic reaches 6 mm in: on a
      shallower slot it stops on the floor before it clamps (REPORT.md, Q8). `SLOT_DEPTH`.
- [ ] Before printing `switch_mount`: the lever switch's click point (how far the lever's tip is
      from the switch's body when it clicks: taken as {LEVER:g} mm; the block's slots trim +-3 mm); the
      carriage plate's underside above the -x end bar's top face (taken as {PLATE_UP:g} mm, the SK8's
      {SK8_H:g} and the SC8UU's {SC_H:g} by their catalogues: within 2 mm the switch still meets the plate's
      edge); and that a T-nut can get into that bar's top slot between the two SK8s: a slide-in
      nut does not pass an SK8's own nuts (REPORT.md, Q11). `ENDSTOP`, `SK8`, `SC8UU`.
- [ ] The belt's thickness over a tooth (taken as {BELT_T} mm; an HTD 8M is 6.0 by the catalogue: the
      clamp's jaw takes 5.0 to 6.2) (REPORT.md, Q15). `BELT["thick"]`.
- [ ] The optical encoder: its body's diameter (38 to 39), the boss ({BOSS:g} x 5), the shaft (6 x 13,
      round or with a flat) and its M3 holes' circle (28 to 32) and depth. `LPD3806`.
- [ ] Only for the AS5600 instead: the board's size and hole spacing, the magnet (6 x 2.5 mm,
      magnetised across), and the shaft's axis within 0.25 mm of the chip's centre. `AS5600`.

## Plates

"""


def _status():
    """Status cells from the current tracker.md, by plate."""
    out = {}
    if os.path.exists(PATH):
        with open(PATH, encoding="utf-8") as f:
            for line in f:
                m = re.match(r"\| \d+ \| `([a-z0-9_]+)` \|.*\| ([^|]*) \|\s*$", line)
                if m:
                    out[m.group(1)] = m.group(2).strip()
    return out


def render():
    status = _status()
    head = (HEAD.replace("{TEETH}", str(P.BELT_TEETH)).replace("{LOOP}", f"{P.BELT_LOOP:.0f}")
            .replace("{L}", f"{P.FRAME_L:.0f}").replace("{W}", f"{P.FRAME_W:.0f}").replace("{H}", f"{P.FRAME_H:.0f}")
            .replace("{SHAFT}", f"{P.NEMA17['shaft_len']:g}").replace("{SHAFT_TOL}", f"{P.NEMA17['shaft_tol']:g}")
            .replace("{FLAT}", f"{P.NEMA17['flat_len']:g}").replace("{THREAD}", f"{P.NEMA17['thread']:g}")
            .replace("{SC_THREAD}", f"{P.SC8UU['thread']:g}").replace("{SLOT_DEPTH:g}", f"{P.SLOT_DEPTH:g}")
            .replace("{SLOT_LIP:g}", f"{P.SLOT_LIP:g}").replace("{TNUT:g}", f"{P.TNUT_T:g}")
            .replace("{BELT_T}", f"{P.BELT['thick']:g}").replace("{BOSS:g}", f"{P.LPD3806['boss_d']:g}")
            .replace("{LEVER:g}", f"{P.ENDSTOP['lever']:g}").replace("{PLATE_UP:g}", f"{P.Z_PLATE0 - P.FRAME_H:g}")
            .replace("{SK8_H:g}", f"{P.SK8['h']:g}").replace("{SC_H:g}", f"{P.SC8UU['h_axis']:g}")
            .replace("{BORE_SUM:g}", f"{P.Y_MOTOR_FACE + P.PULLEY_W / 2:g}")
            .replace("{BORE_20:g}", f"{P.Y_MOTOR_FACE + P.PULLEY_W / 2 - 20:g}")
            .replace("{OLD_SCREW:g}", f"{P.PULLEY_W - (P.FLANGE_T + P.TOOTH_W / 2):g}"))
    rows, tot = [], {"pla": [0.0, 0.0], "petg": [0.0, 0.0]}
    for i, (plate, items) in enumerate(PT.PLATES.items(), start=1):
        g, mins, stamp = SA.stats(PT.gcode_path(plate))
        mat = PT.material(plate)
        fresh = stamp == PT.plate_hash(plate)
        parts = ", ".join(n if c == 1 else f"{c} x {n}" for n, c in items)
        opt = any(PARTS[n]["optional"] for n, _ in items)
        if g is not None and fresh and not opt:
            tot[mat][0] += g
            tot[mat][1] += mins
        gs = f"{g:.0f} g" if g is not None and fresh else "not sliced"
        ts = f"{mins / 60:.1f} h" if mins is not None and fresh else "-"
        st = status.get(plate, "to print" if not opt else "optional")
        rows.append(f"| {i} | `{plate}` | {mat.upper()} | {parts} ({NOTES.get(plate, '')}) | {gs} | {ts} | {st} |")
    table = ["| # | Plate | Material | Parts | Filament | Time | Status |", "|---|---|---|---|---|---|---|"] + rows
    totals = (f"\n**Totals** (without the optional encoder coupler): PLA {tot['pla'][0]:.0f} g, {tot['pla'][1] / 60:.1f} h; "
              f"PETG {tot['petg'][0]:.0f} g, {tot['petg'][1] / 60:.1f} h; "
              f"{(tot['pla'][1] + tot['petg'][1]) / 60:.1f} h in all.\n")
    brims = ", ".join(f"`{n}`" for n, spec in PARTS.items() if spec["brim"])
    tail = """
## Reminders for print time

- PETG: dry the spool first (wet PETG strings into the nut pockets and holes), 75 C bed on the
  textured PEI plate; PLA: 60 C. The 3MFs carry these.
- PLA on the long plates: keep the chamber from warming up (the PLA preset runs the exhaust fan;
  open the lid if it still gets warm): warm PLA softens and can clog the nozzle.
- A 5 mm brim on each part that stands tall on a small first layer, carried in its 3MF:
  {BRIMS}. Cut each brim off with a sharp blade held flat against the part: the sleeve's ends take
  the axle's clamping, so leave no lip.
- No part needs supports. The idler mount prints upside down: its slider windows' tops bridge 32 mm,
  and the edge each slider rests on has 1 mm of room for that bridge's sag. Each slider must slide
  end to end in its window: if one sticks, file the bridge flat.
- Pulleys: print with the integral flange on the bed. The motor pulley's set-screw nut drops into
  its slot from that face (the motor's side); press the separate front flange on after the belt
  is on (motor pulley) and after the sleeve is in (idler).
- A part printed before a change, and how to keep it (REPORT.md, "2026-12-04 independent
  premortem"): `pivot_bridge` (M4 screws for the KP08s, Q2), `motor_mount` (the motor's screws,
  Q4), `electronics_tray` (shorter screws or a spacer, Q8), `cable_clip` (a drop of CA, Q9).
- The motor pulley, off the bed: {OD:.1f} mm over its teeth, within 0.2 mm (calipers across two
  opposite teeth), and the belt wrapped round it by hand lies with its teeth down in the grooves,
  not rocking on them (REPORT.md, Q15).
- Before assembly, test-fit: an M5 T-nut bolt through a saddle cheek and each saddle on its bar,
  the printed shaft in each KP08's bore (snug, no play you can feel; sand it if it will not go in),
  in the hub and in the magnet cap, the motor's shaft in the pulley's D bore, the arm in the hub's
  socket, an M3 nut in the pulley's nut slot, and each front flange on its boss (a press fit: push
  it on square, a drop of CA). Ream or file printed holes rather than forcing.
- The printed shaft takes the pendulum's swing, not a push across it: pressed sideways at the tip
  with about 8 N (a firm push), it breaks. Hold the pendulum by its hub when you move the machine.
- Grease (or oil) the idler's sleeve before the pulley goes on: it is a plain bearing, and dry it
  takes a share of the motor's force (REPORT.md, P2).
- Free the KP08 inserts before fitting them (seals off, grease out, a drop of light oil) and run
  the firmware's `f` test: the pivot's friction decides how still it balances (REPORT.md, P16).
""".replace("{BRIMS}", brims).replace("{OD:.1f}", f"{2 * P.R_TIP:.1f}")
    return head + "\n".join(table) + "\n" + totals + tail


def current():
    if not os.path.exists(PATH):
        return None
    with open(PATH, encoding="utf-8") as f:
        return f.read()


def main():
    # render() reads the Status column from the file: opened for writing first, the file was empty by then
    # and every status went back to "to print" (REPORT.md, Q19)
    text = render()
    with open(PATH, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"wrote tracker.md ({len(PT.PLATES)} plates)")


if __name__ == "__main__":
    main()
