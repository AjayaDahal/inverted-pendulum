# Program Status (v1.1)

| Subsystem | Status | Notes |
|---|---|---|
| **Mechanical CAD & Slicing** | **Printed & Assembled** | 22 part files, 7 Kobra S1 plates (`376 g` PLA, `234 g` PETG); `11/11` gate PASS |
| **Control & Firmware** | **Verified (`sim` + C++)** | `firmware/pendulum/` (`Arduino Uno / Nano / ESP32`, `FastAccelStepper`, `200 Hz` LQR) |
| **3D-Printed Copper-Tape PCB** | **Ready to Print** | `2.0 mm` PETG board + 2-stage zero-drift jig + burnisher (`72.5 g` PETG; Kobra S1 & Kobra X `.3mf`) |
| **Mach-X Offline Viewer** | **Live** | `viewer/` (offline Three.js Engineering Inspector + 3-D PCB/Jig + animated guide + checklist) |

## Active Hardware Selection (Owner Inventory)
- **Controller:** Arduino Nano (classic ATmega328)
- **Angle Sensor:** `600 P/R` QSYZAIL optical encoder (`USE_ENCODER 1` in `firmware/pendulum/pendulum.ino`, `D2`/`D3` + `2.2–4.7 kΩ` pull-ups)
- **Stepper Driver:** Universal 16-pin Pololu StepStick socket (`TMC2209` / `DRV8825` / `A4988`, `1/16` microstepping, `1.5 A`)
- **Limit Switch:** 1 physical switch on hand — supports `-x` homing + calibrated soft limit, or carriage-mounted dual-sided striker (`-234 mm` & `+234 mm`)
