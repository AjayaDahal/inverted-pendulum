# Engineering Decisions (`DIP-01` – `DIP-08`)

| ID | Decision | Rationale |
|---|---|---|
| **DIP-01** | **Belt on `y = 0` (`z = 242 mm`), pendulum at `y = -109.5 mm`** | Eliminates carriage yaw twist and lets the `300 mm` arm swing `360°` clear of the frame and rails ([REPORT.md](../REPORT.md) `A3`, `A6`). |
| **DIP-02** | **Printed `7.9 mm` PLA pivot shaft with flat** | Eliminates sourcing a precision `8 mm` steel shaft; longitudinal print walls + set-screw flat hold swing loads cleanly (`O4`). |
| **DIP-03** | **Tanh energy pump + integral LQR (`200 Hz`)** | Prevents catch saturation across `8–20 ms` step-planner delay and eliminates DC cart offset from calibration error (`P4–P6`, `P17`). |
| **DIP-04** | **600 P/R QSYZAIL optical encoder (`USE_ENCODER 1`)** | Uses owner's on-hand optical encoder instead of AS5600; stiffer `2.2–4.7 kΩ` PCB pull-ups reject stepper switching noise. |
| **DIP-05** | **Universal 16-pin StepStick PCB socket (reject L298N)** | Owner's OSOYOO Model-X (`L298N`) lacks `1.5 A` current chopping, `STEP/DIR`, and `1/16` microstepping; StepStick socket accepts `TMC2209`/`DRV8825`/`A4988`. |
| **DIP-06** | **Open-channel `2.0 mm` PETG copper-tape PCB (no `M600` pause)** | Avoids sticking tape on a `75 °C` bed or trapping solder shorts; pins protrude `0.8–1.0 mm` proud for `1.5 s` iron touch; 3 zip-tie slot pairs isolate cable pull. |
| **DIP-07** | **2-stage zero-drift copper-tape slitting jig** | Trough 1 (`6.55 mm`) splits `6.35 mm` tape into `3.17 mm` halves; Trough 2 (`3.40 mm`) captures the `3.17 mm` half on both edges to cut `1.58 mm` quarters without drift. |
| **DIP-08** | **Stationary `-x` origin limit switch (`SINGLE_SWITCH 1`)** | Uses owner's single `20.25 × 19.83 mm` switch stationary on `-x` `top_bar_m` (zero extra moving cart wire), with step-counter `+x` soft limit (`+228.25 mm`) and `switch_mount` baked directly into `complete_project_kobra_s1.3mf`. |
