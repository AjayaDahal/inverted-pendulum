# 05 — Manufacturing & Slicing

- **Slicer profiles:** [`slicer_profiles/`](../slicer_profiles/) (Kobra S1 machine, PLA/PETG process & filament presets; inner walls first, no supports, `0.2 mm` layers) + [`pcb/profiles/machine_kobra_x.json`](../pcb/profiles/machine_kobra_x.json).
- **Mechanical plates:** [`3mf/`](../3mf/) and [`gcode/`](../gcode/) (`complete_project_kobra_s1.3mf`, `to_print_kobra_s1.3mf`, `s1_pla_plates/`, `s1_petg_plates/`).
- **PCB & Jig PETG plates:** [`pcb/pendulum_pcb_kobra_s1_petg.3mf`](../pcb/pendulum_pcb_kobra_s1_petg.3mf) and [`pcb/pendulum_pcb_kobra_x_petg.3mf`](../pcb/pendulum_pcb_kobra_x_petg.3mf).
- **One-off fixes:** [`fixes/`](../fixes/) via `scripts/make_fixes.py`: `sc8uu_shims_pla.3mf` (also Plate 8 `OPTION` inside `3mf/complete_project_kobra_s1.3mf`) and `tray_spacers_pla.3mf` for the electronics tray printed before 2026-12-04 ([REPORT.md](../REPORT.md), `Q8`).
- **Docs:** [`SLICING.md`](../SLICING.md) and [`tracker.md`](../tracker.md).
