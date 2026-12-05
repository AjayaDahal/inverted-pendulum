# 06 — Testing & Validation

- **Automated Verification Gate (`12/12` PASS):** [`scripts/check_parts.py`](../scripts/check_parts.py)
  - `parts`, `bed`, `overhang`, `air`, `clash`, `travel`, `pendulum`, `belt`, `bolts`, `sim`, `firmware`, `files`.
- **PCB DRC & G-Code Check:** [`scripts/make_pcb.py`](../scripts/make_pcb.py) validates inter-net PETG wall clearance (`>= 0.78 mm`), M3 tray alignment, zip-tie slot clearance, and `over_air` G-code rules on both Kobra S1 & Kobra X plates.
- **Bench Commissioning:** Multimeter short/continuity check on PCB (with Nano & StepStick removed), then serial `115200` command sequence (`i`, `m`, `c`, `d`, `h`, `p`, `f`, `r`) in [`DESIGN.md`](../DESIGN.md#electronics-and-firmware). While the drive dies in the run (`P18`): the ordered bench procedure in [`REPORT.md`](../REPORT.md#bench-procedure-for-p18).
