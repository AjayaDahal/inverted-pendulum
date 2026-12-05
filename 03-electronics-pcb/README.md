# 03 — Electronics & Copper-Tape PCB

- **Controller:** Arduino Nano (classic ATmega328)
- **Stepper driver:** Universal 16-pin Pololu StepStick socket (`TMC2209` recommended, or `DRV8825` / `A4988`) at `1/16` microstep, `1.0 A` peak (`Vref 1.00 V` on a TMC2209: the motor is rated `0.8 A`), `19 V` supply + `47–100 µF ≥ 25 V` cap
- **Angle sensor:** `600 P/R` QSYZAIL optical encoder (`D2 = A`, `D3 = B`, with two external `2.2–4.7 kΩ` pull-ups)
- **Limit switch:** Stationary `-x` origin switch (`20.25 × 19.83 mm` PCB, `14.37 mm` hole pitch; `switch_mount` on `top_bar_m`, `SINGLE_SWITCH 1`) + step-counter `+x` soft limit (`CFG_X_SOFT = ±228.25 mm`)

All PCB CAD (`pendulum_pcb.stl`), 2-stage zero-drift slitting jig (`tape_slit_base.stl`, `tape_slit_guide.stl`), burnisher, DRC (`82` holes, `34` strips), cut list (`pcb/cut_list.json`), diagrams, and Kobra S1 / Kobra X PETG plates live in [`pcb/`](../pcb/README.md).

Premortem of the board as built (`PCB-8`–`PCB-16`, 2026-12-04): [`pcb/README.md`, section 6](../pcb/README.md#6-premortem-of-the-board-itself-2026-12-04-pcb-8pcb-16). Its copper is ample (the DRC now checks each strip against its net's current); what fails is a header held by solder on foil alone, so glue the headers, lay wire along the motor and supply strips, and run a `TMC2209` in SpreadCycle from the start ([REPORT.md](../REPORT.md), `Q12`, `Q17`).
