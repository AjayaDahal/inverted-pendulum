# 3D-Printed Copper-Tape PCB & Slitting Jig

A single-sided **PETG copper-tape carrier PCB** (`120 × 90 × 2.0 mm`: `1.4 mm` solid floor + `0.6 mm` channel walls) designed to bolt directly onto your already-printed [`electronics_tray`](../DESIGN.md#electronics-and-firmware) (`104 × 80 mm` M3 pattern matching rows 0 & 4) using four M3 screws and standoffs.

- **Controller:** Arduino Nano (classic ATmega328, USB toward the top edge)
- **Sensor:** 600 P/R QSYZAIL optical encoder (`D2 = A`, `D3 = B`, with two external 2.2–4.7 kΩ pull-ups `R1`/`R2`)
- **Stepper Driver:** Universal 16-pin Pololu StepStick socket (**TMC2209**, **DRV8825**, or **A4988**)
- **Print files (all 4 PETG parts on one plate):**
  - **Anycubic Kobra S1:** [`pendulum_pcb_kobra_s1_petg.3mf`](pendulum_pcb_kobra_s1_petg.3mf) / [`pendulum_pcb_kobra_s1_petg.gcode`](pendulum_pcb_kobra_s1_petg.gcode) (`72.5 g PETG, 169 min`)
  - **Anycubic Kobra X:** [`pendulum_pcb_kobra_x_petg.3mf`](pendulum_pcb_kobra_x_petg.3mf) / [`pendulum_pcb_kobra_x_petg.gcode`](pendulum_pcb_kobra_x_petg.gcode) (`72.5 g PETG, 175 min`)

---

## 1. Cost-Effective Stepper Drivers (Amazon)

Because your current OSOYOO Model-X (L298N) lacks current-chopping, `STEP/DIR`, and 1/16 microstepping, you need a 16-pin Pololu StepStick carrier. Both options below drop directly into `U2`:

| Option | Amazon Link | Why Choose It |
|---|---|---|
| **Teyleten Robot TMC2209 V2.0 (5-Pack + Heatsinks)** | https://www.amazon.com/dp/B09BK57KNY | **Best value & coolest on PETG:** StealthChop makes the NEMA 17 silent, runs cooler than DRV8825/A4988, 1/16 microstepping with jumpers |
| **BIGTREETECH TMC2209 V1.3 (6-Pack + Heatsinks)** | https://www.amazon.com/dp/B08WZFK9KT | Well-known 3D-printer brand, same footprint and 1/16 standalone mode |
| **Budget alternative: DRV8825 + Heatsink 5-pack** | Search `"HiLetgo DRV8825"` or `"KeeYees DRV8825"` on Amazon | Cheapest option (~$8–10 for 5), works identically in the same socket |

---

## 2. StepStick Jumper & Current Setup (`U2`)

Before powering on, set the jumpers on `JP_MS`, `JP_RST`, and `JP_VDD` for **1/16 microstepping**, and the motor current with the driver's trimpot (`Vref`). The current is the motor's, not the driver's: the motor on this machine is a 34 mm NEMA 17 rated **0.8 A** a phase (label `42HB34F08AB`), so the design runs it at **1.0 A peak = 0.71 A RMS** ([`scripts/params.py`](../scripts/params.py), `DRIVE`). This table first gave 1.5 A, for a 1.7 A motor: 1.8 times this motor's rated heat. The motor did run hot on the machine; what the trimpot was set to then was not measured ([REPORT.md](../REPORT.md), P18).

| Driver | `JP_MS1` | `JP_MS2` | `JP_MS3` | `JP_RST` (RST–SLP) | `JP_VDD` (VDD–5V) | `Vref` for 1.0 A peak |
|---|---|---|---|---|---|---|
| **TMC2209** | **ON** | **ON** | **OFF** = StealthChop, **ON** = SpreadCycle *(see below)* | **OFF** *(DIAG/INDEX)* | **ON** | **1.00 V** ($I_{\text{RMS}} = 0.71 \times V_{\text{ref}}$, so the volts read as peak amps; never above **1.13 V**, the motor's 0.8 A RMS) |
| **DRV8825** | **OFF** | **OFF** | **ON** | **ON** | **OFF** *(3.3 V internal; never short to 5 V)* | **0.50 V** ($I_{\max} = 2 \times V_{\text{ref}}$) |
| **A4988** | **ON** | **ON** | **ON** | **ON** | **ON** | **0.54 V** ($0.068\,\Omega$) or **0.80 V** ($0.10\,\Omega$): $V_{\text{ref}} = 8 \times R_{\text{sense}} \times I_{\max}$ |

> **Important:** Do **not** fit the `JP_VDD` jumper on a **DRV8825** (its `FAULT` pin sits at the `VDD` position), and do **not** fit `JP_RST` on a **TMC2209** (its `DIAG`/`INDEX` pins sit there).

**Setting `Vref`:** 19 V on, the Nano on USB, the motor plugged in and standing still. Black probe on any `GND`, red probe on the trimpot's metal screw (or the `VREF` pad beside it). Turn the screw a little at a time with a small screwdriver and read again: which way lowers it differs between carriers. Never unplug the motor with the 19 V on.

**TMC2209, `JP_MS3`:** on carriers that follow the SilentStepStick pinout the pin at the `MS3` position is `SPREAD`: open or low is StealthChop (silent), high is SpreadCycle (louder, and the stronger of the two when the cart accelerates hard). Read the silk on yours: if that pin is marked `SPREAD` (or `SPRD`) and the firmware's `p` test loses steps, fit `JP_MS3` and run `p` again. If it is marked `PDN` or `UART`, leave `JP_MS3` off: high there only switches off the driver's standstill current reduction, and the motor runs hotter standing still.

---

## 3. Visuals & 3D Render

![3D Render of PCB, Slitting Jig, and Burnisher](pcb_render_3d.png)

| Solder / Copper-Tape Side (Print Face Up) | Component Side (Print Bed Side) |
|---|---|
| ![Solder side](pcb_solder_side.png) | ![Component side](pcb_component_side.png) |

---

## 4. Copper-Tape Cut List (Only 3 Widths Total)

Use the **2-stage zero-drift slitting jig** (`tape_slit_base` + `tape_slit_guide`, with 10 mm ruler ticks along the front edge) to cut everything from your `6.35 mm` (1/4") tape roll (full strip breakdown in [`cut_list.json`](cut_list.json)):

- **Uncut `6.35 mm` (`149 mm` total):**
  - `T01` (`VMOT` bus): `19 mm`
  - `T03` (`GND` central spine): `67 mm`
  - `T04` (`GND` bottom bus): `63 mm`
- **`1/2-slit 3.17 mm` (`75 mm` total — Trough 1, 1 notch):**
  - `T05` (`GND` power-in): `18 mm`
  - `T06` (`GND` left bus, 1 fold): `57 mm`
- **`1/4-slit 1.58 mm` (`928 mm` total — drop a `3.17 mm` half-strip into Trough 2, 2 notches):**
  - Short stubs (`T02`, `T07–T13`, `T18–T23`, `T25–T27`): `11–22 mm` each
  - Motor coils (`T14–T17`): `4 × 24 mm`
  - `5V_L` (`T24`, 1 fold): `52 mm`
  - Signal runs (1 continuous folded strip each): `T28 EN` (`100 mm`), `T29 STEP` (`68 mm`), `T30 DIR` (`68 mm`), `T31 SW+` (`93 mm`), `T32 SW-` (`75 mm`), `T33 ENC_B` (`73 mm`), `T34 ENC_A` (`66 mm`)

---

## 5. Build Steps & Premortem Checklist

1. **Print in PETG** (`pendulum_pcb_kobra_s1_petg.3mf` or `pendulum_pcb_kobra_x_petg.3mf`).
2. **2-stage tape slitting (zero sideways drift):**
   - Feed `6.35 mm` tape (backing on) into **Trough 1 (1 notch)** → slice into two `3.17 mm` halves.
   - Drop a `3.17 mm` half into **Trough 2 (2 notches)** — it fits snugly on both sides so the strip cannot wander — and slice into two `1.58 mm` quarters.
3. **Lay & burnish copper strips (`T01`–`T34`):**
   - Fold corners at 45° inside `T06`, `T24`, `T28–T34` instead of cutting and splicing.
   - Burnish firmly with `tape_burnisher`, overlap T-junctions (`T01/T02`, `T03/T04`, `T05–T13`) by ~3 mm, and **solder every overlap** (never trust adhesive alone on `VMOT`, `GND`, or motor coils).
4. **Poke pinholes from the component side** with a sewing needle or sharp pin so the foil forms a tight copper collar around each pin instead of tearing.
5. **Insert & solder components (fast iron, 1–1.5 s per pin):**
   - Solder `JW1–JW3`, `R1/R2` (2.2–4.7 kΩ), and `C1` (47–100 µF ≥ 25 V, check engraved `+` mark!) first.
   - Plug the Nano & StepStick into the female headers **before** tacking the headers down (keeps rows square), tack corner pins, verify flush seating, then solder the rest.
   - Secure the `19 V`, `J_MOTOR`, and `J_ENC` wire bundles through the 3 pairs of `ZIP` slots.
6. **Multimeter test BEFORE plugging in Nano or StepStick:**
   - Check open circuit (`OL`) between `VMOT`–`GND`, `5V`–`GND`, `VMOT`–`5V`, and adjacent `2B/2A/1A/1B` pins.
   - Verify continuity from every header pin to its destination pin.
7. **Firmware:** Set `#define USE_ENCODER 1` in [`firmware/pendulum/pendulum.ino`](../firmware/pendulum/pendulum.ino).
