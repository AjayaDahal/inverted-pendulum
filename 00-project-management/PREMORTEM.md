# Premortem Index

All failure modes, root causes, and mitigations live across three focused documents:

1. **Machine & Control Premortem (`P1–P19`):** [`REPORT.md` — Premortem](../REPORT.md#premortem-how-it-could-still-fail)  
   Covers motor torque-speed collapse (`P1`), idler sleeve drag (`P2`), pivot stick-slip hunting (`P3`, `P16`), planner delay & catch saturation (`P4`, `P5`, `P17`), I²C/encoder glitching (`P9`), NC switch safety (`P10`), and driver surge protection (`P14`).
2. **FDM Print & Fit Audit (`R1–R16`):** [`REPORT.md` — Printing: audit and premortem](../REPORT.md#printing-audit-and-premortem)  
   Covers mid-air hole walls over pockets (`R1`, `R2`), bridged fit sag (`R3`), saddle clearance (`R4`), slender-part brims (`R5`), `SC8UU` blind-thread counterbores (`R15`), and multi-plate Kobra S1 GUI grid spacing (`R16`).
3. **Copper-Tape PCB Premortem (`PCB-1…7`, and `PCB-8…16` for the board as built):** [`pcb/README.md`](../pcb/README.md#5-build-steps--premortem-checklist)  
   Covers buried pins/melted PETG (`2.0 mm` thickness), foil tearing (`1.15 mm` snug holes + needle poke), slitting drift (2-stage jig), conductive-adhesive resistance (soldered seams + 45° folds), cable peel (`ZIP` strain-relief slots), reversed StepStick/cap engravings, and header squareness.
4. **Stationary `-x` Origin Switch Premortem (`SW-1…5`, finalized in `switch_mount` & `pendulum.ino`):**
   - `SW-1`: Thin wall risk between `M5` counterbore and `M3` slots mitigated (`Ø 9.7 mm` counterbore + `2.0 mm` outboard PCB offset = `1.89 mm` nominal / `1.04 mm` min wall).
   - `SW-2`: Microswitch body overhang crush at `-X_STOP` mitigated (`1.55 mm` outboard gap at `-238.25 mm` hard stop; `±3.0 mm` X-trim slots).
   - `SW-3`: Through-hole JST & microswitch pin rocking mitigated (`Ø 9.7 mm` counterbore + separated open-ended `2.4 mm` relief slot).
   - `SW-4`: Reversed motor-direction homing runaway mitigated (bounded homing stroke + `Serial` abort inside `home()`).
   - `SW-5`: Trailing Serial Monitor line endings (`\r`/`\n` after `h` + Enter) would immediately abort `home()` on any `Serial.available()` byte — fixed by ignoring `\r`, `\n`, and `' '` while still aborting immediately on `s` (or any non-whitespace character).
5. **Independent Premortem, 2026-12-04 (`Q1–Q24`):** [`REPORT.md` — 2026-12-04 independent premortem](../REPORT.md#2026-12-04-independent-premortem-q1q24)  
   The bought parts against their makers' drawings, every print file as a mesh, every screw, the machine as built (optical encoder), `P18` from the design side, and the copper-tape board. Nothing in it was run on the machine.
   - `Q1` (blocks the drive): the motor pulley's set screw sat on the tip of the motor's `20 mm` shaft (drawn for `24 mm`); fixed in the CAD and gated, the pulley is to print again.
   - `Q2`, `Q3`, `Q12` (high): the `KP08`s take `M4`, not `M5`; two motors carry the label `42HB34F08AB`; a `TMC2209` in StealthChop can switch a coil off until it is re-enabled (the firmware now re-arms it; SpreadCycle from the start).
   - `Q5`, `Q6`: the cart is `0.16 kg` heavier than modelled, and the gate checked the AS5600 machine, not the one built: `params.SENSOR`.
   - `Q13`: the firmware now stops a run whose kick leaves no swing (`KickCheck`), and `d` measures whether the cart follows.
   - **Open:** `P18` (the bench procedure in that section), and the measurements in [`tracker.md`](../tracker.md), "Measure before printing".
