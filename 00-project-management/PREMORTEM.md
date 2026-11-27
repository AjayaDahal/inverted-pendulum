# Premortem Index

All failure modes, root causes, and verified mitigations live across three focused documents:

1. **Machine & Control Premortem (`P1–P17`):** [`REPORT.md` — Premortem](../REPORT.md#premortem-how-it-could-still-fail)  
   Covers motor torque-speed collapse (`P1`), idler sleeve drag (`P2`), pivot stick-slip hunting (`P3`, `P16`), planner delay & catch saturation (`P4`, `P5`, `P17`), I²C/encoder glitching (`P9`), NC switch safety (`P10`), and driver surge protection (`P14`).
2. **FDM Print & Fit Audit (`R1–R16`):** [`REPORT.md` — Printing: audit and premortem](../REPORT.md#printing-audit-and-premortem)  
   Covers mid-air hole walls over pockets (`R1`, `R2`), bridged fit sag (`R3`), saddle clearance (`R4`), slender-part brims (`R5`), `SC8UU` blind-thread counterbores (`R15`), and multi-plate Kobra S1 GUI grid spacing (`R16`).
3. **Copper-Tape PCB Premortem (`PCB-1…7`):** [`pcb/README.md`](../pcb/README.md#5-build-steps--premortem-checklist)  
   Covers buried pins/melted PETG (`2.0 mm` thickness), foil tearing (`1.15 mm` snug holes + needle poke), slitting drift (2-stage jig), conductive-adhesive resistance (soldered seams + 45° folds), cable peel (`ZIP` strain-relief slots), reversed StepStick/cap engravings, and header squareness.
4. **Stationary `-x` Origin Switch Premortem (`SW-1…5`, finalized in `switch_mount` & `pendulum.ino`):**
   - `SW-1`: Thin wall risk between `M5` counterbore and `M3` slots mitigated (`Ø 9.7 mm` counterbore + `2.0 mm` outboard PCB offset = `1.89 mm` nominal / `1.04 mm` min wall).
   - `SW-2`: Microswitch body overhang crush at `-X_STOP` mitigated (`1.55 mm` outboard gap at `-238.25 mm` hard stop; `±3.0 mm` X-trim slots).
   - `SW-3`: Through-hole JST & microswitch pin rocking mitigated (`Ø 9.7 mm` counterbore + separated open-ended `2.4 mm` relief slot).
   - `SW-4`: Reversed motor-direction homing runaway mitigated (bounded homing stroke + `Serial` abort inside `home()`).
   - `SW-5`: Trailing Serial Monitor line endings (`\r`/`\n` after `h` + Enter) would immediately abort `home()` on any `Serial.available()` byte — fixed by ignoring `\r`, `\n`, and `' '` while still aborting immediately on `s` (or any non-whitespace character).
