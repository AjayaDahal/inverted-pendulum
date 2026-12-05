# Print tracker

Kobra S1, one material per plate: open `3mf/s1_<material>_plates/<plate>.3mf` in Anycubic Slicer
Next (or the complete project, `3mf/complete_project_kobra_s1.3mf`: every plate, PETG and PLA, one
plate per job), slice, send. Masses and times are the slicer's. Edit only the Status column.
Only the parts you still need, both materials in one project: `3mf/to_print_kobra_s1.3mf`
(`scripts/make_to_print.py` lists what it leaves out). In those two projects filament 1 is PLA and
2 is PETG: a PETG plate selects filament 2, so map it to the PETG spool when you send it.

## Before the first print

- [x] The frame: 686 x 193 x 319 mm (your photos and tape), set in `scripts/params.py`.
- [x] The belt: 175 teeth (1400 mm), your count, and `BELT_TEETH` is set to it.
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
      gives 20 +-1 mm, 15 mm and 4.5 mm; the design had 24. The pulley's set screw
      must sit on the flat, 2.5 mm or more from the tip: on the pulley printed for a 24 mm shaft it
      sits on the tip of a 20 mm one (REPORT.md, Q1). `NEMA17["shaft_len"]`. Without taking the
      pulley off: the calipers' depth rod down its bore from its front face to the shaft's tip;
      the shaft is 33 mm less that reading, if the pulley's back flange stands 1 mm off the
      mount's plate (13 mm: a 20 mm shaft; the old pulley's screw hole is 12.5 mm down).
- [ ] One coil of the motor, with a meter, the motor unplugged: about 5.8 ohm is the 0.84 A winding
      the design counts on; about 2.2 ohm is the 1.33 A one sold under the same label, which gives
      half the force at Vref 1.0 V (REPORT.md, Q3). `MOTOR`.
- [ ] How deep the motor's M3 threads go (its sheet: 4 mm) and the SC8UU's M4 ones (not known:
      4 is what held). `NEMA17["thread"]`, `SC8UU["thread"]`.
- [ ] The frame's slot: from the face to its floor, the lip's thickness, and a T-nut's thickness
      (taken as 6, 2 and 4 mm). An M5 x 10 through 4 mm of plastic reaches 6 mm in: on a
      shallower slot it stops on the floor before it clamps (REPORT.md, Q8). `SLOT_DEPTH`.
- [ ] Before printing `switch_mount`: the lever switch's click point (how far the lever's tip is
      from the switch's body when it clicks: taken as 5.5 mm; the block's slots trim +-3 mm); the
      carriage plate's underside above the -x end bar's top face (taken as 31 mm, the SK8's
      20 and the SC8UU's 11 by their catalogues: within 2 mm the switch still meets the plate's
      edge); and that a T-nut can get into that bar's top slot between the two SK8s: a slide-in
      nut does not pass an SK8's own nuts (REPORT.md, Q11). `ENDSTOP`, `SK8`, `SC8UU`.
- [ ] The belt's thickness over a tooth (taken as 5.6 mm; an HTD 8M is 6.0 by the catalogue: the
      clamp's jaw takes 5.0 to 6.2) (REPORT.md, Q15). `BELT["thick"]`.
- [ ] The optical encoder: its body's diameter (38 to 39), the boss (20 x 5), the shaft (6 x 13,
      round or with a flat) and its M3 holes' circle (28 to 32) and depth. `LPD3806`.
- [ ] Only for the AS5600 instead: the board's size and hole spacing, the magnet (6 x 2.5 mm,
      magnetised across), and the shaft's axis within 0.25 mm of the chip's centre. `AS5600`.

## Plates

| # | Plate | Material | Parts | Filament | Time | Status |
|---|---|---|---|---|---|---|
| 1 | `petg_1_belt_drive` | PETG | motor_mount, idler_mount, clamp_jaw, 2 x idler_slider, idler_sleeve, 4 x rod_bumper, 3 x cable_clip (motor mount, idler mount and sliders, belt jaw, bumpers, clips) | 155 g | 6.1 h | printed; keep: cable_clip with a drop of CA (Q9), motor_mount after a check of its screws (Q4) |
| 2 | `petg_2_pulleys_pivot` | PETG | motor_pulley, idler_pulley, 2 x pulley_flange, pendulum_hub, magnet_cap (both pulleys and their front flanges, pendulum hub, magnet cap) | 81 g | 3.5 h | printed; print again: motor_pulley and one pulley_flange (Q1), in `3mf/to_print_kobra_s1.3mf` |
| 3 | `pla_1_carriage_plate` | PLA | carriage_plate (carriage plate) | 110 g | 4.3 h | printed 2026-11-11 (with the shims: R15) |
| 4 | `pla_2_bridge_clamp_tray` | PLA | pivot_bridge, belt_clamp, electronics_tray, switch_mount, as5600_mount (pivot bridge, belt clamp, electronics tray, -x origin switch block, AS5600 adapter) | 210 g | 8.2 h | printed, all but switch_mount: to print, in `3mf/to_print_kobra_s1.3mf`; keep: pivot_bridge with M4 screws (Q2), electronics_tray with spacers (Q8) |
| 5 | `pla_3_arm` | PLA | pendulum_arm, pendulum_tip (pendulum arm (diagonal) and tip cap) | 41 g | 1.7 h | printed |
| 6 | `pla_4_pivot_shaft` | PLA | pivot_shaft () | 7 g | 0.2 h | printed |
| 7 | `petg_3_option_encoder` | PETG | coupler (only for a 600 P/R optical encoder instead of the AS5600) | 5 g | 0.3 h | printed (the encoder is fitted) |

**Totals** (without the optional encoder coupler): PLA 367 g, 14.4 h; PETG 235 g, 9.6 h; 24.0 h in all.

## Reminders for print time

- PETG: dry the spool first (wet PETG strings into the nut pockets and holes), 75 C bed on the
  textured PEI plate; PLA: 60 C. The 3MFs carry these.
- PLA on the long plates: keep the chamber from warming up (the PLA preset runs the exhaust fan;
  open the lid if it still gets warm): warm PLA softens and can clog the nozzle.
- A 5 mm brim on each part that stands tall on a small first layer, carried in its 3MF:
  `belt_clamp`, `idler_mount`, `idler_sleeve`, `switch_mount`, `pendulum_tip`, `magnet_cap`. Cut each brim off with a sharp blade held flat against the part: the sleeve's ends take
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
- The motor pulley, off the bed: 49.6 mm over its teeth, within 0.2 mm (calipers across two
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
