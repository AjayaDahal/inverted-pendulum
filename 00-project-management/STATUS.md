# Program Status (v1.1)

| Subsystem | Status | Notes |
|---|---|---|
| **Mechanical CAD & Slicing** | **Finalized & Verified** | 22 part files, 7 machine plates + 1 optional SC8UU shims plate (8 plates in `complete_project_kobra_s1.3mf`), 12/12 FULL CI gate PASS |
| **Control & Firmware** | **Verified (`sim` + C++), not yet on the machine** | `firmware/pendulum/` (`USE_ENCODER 1`, `SINGLE_SWITCH 1`, `FastAccelStepper 2.0.2`, `200 Hz` LQR, kick check, driver re-arm) |
| **Bring-up on the machine** | **Open (`P18`)** | The drive dies under a second into a run and stays dead. Design-side analysis, firmware diagnostics and the ordered bench procedure: [REPORT.md, 2026-12-04](../REPORT.md#2026-12-04-independent-premortem-q1q24); nothing of that date has been run on the machine |
| **Printed parts** | **Built; three to print** | `motor_pulley` again with one `pulley_flange` (`Q1`), `switch_mount`; four printed parts kept with a rework (`Q2`, `Q4`, `Q8`, `Q9`); measure first: [tracker.md](../tracker.md) |
| **3D-Printed Copper-Tape PCB** | **Ready to Print** | `2.0 mm` PETG board + 2-stage zero-drift jig + burnisher (`72.5 g` PETG; Kobra S1 & Kobra X `.3mf`) |
| **Mach-X Offline Viewer** | **Live** | `viewer/` (offline Three.js Engineering Inspector + 3-D PCB/Jig + animated guide + checklist) |

## Active Hardware Selection (Owner Inventory)
- **Controller:** Arduino Nano (classic ATmega328)
- **Angle Sensor:** `600 P/R` QSYZAIL optical encoder (`USE_ENCODER 1` in `firmware/pendulum/pendulum.ino`, `D2`/`D3` + `2.2–4.7 kΩ` pull-ups)
- **Stepper Driver:** Universal 16-pin Pololu StepStick socket (`TMC2209` / `DRV8825` / `A4988`, `1/16` microstepping, `1.0 A` peak for the `0.8 A` motor)
- **Limit Switch:** 1 physical stationary `-x` origin switch (`20.25 × 19.83 mm` PCB, `14.37 mm` hole pitch; `switch_mount` on `top_bar_m`, `+x` guarded by step-counter `CFG_X_SOFT = ±228.25 mm`)
