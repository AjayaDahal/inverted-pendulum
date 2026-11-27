# 02 — Parametric CAD

Every printed part and hardware vitamin is generated deterministically in Python (`build123d`) from [`scripts/params.py`](../scripts/params.py).

| Path | Purpose |
|---|---|
| [`scripts/params.py`](../scripts/params.py) | Single source of truth for dimensions, tolerances, motor/belt data, and robustness bounds |
| [`scripts/cad.py`](../scripts/cad.py) | `build123d` primitives, stadium slots, hex pockets, HTD 8M pulley teeth & clamp grooves |
| [`scripts/structure.py`](../scripts/structure.py) | All 22 printed mechanical parts (PLA & PETG) |
| [`scripts/vitamins.py`](../scripts/vitamins.py), [`scripts/hardware.py`](../scripts/hardware.py) | Frame, rails, bearings, motor, belt, switches, sensors, and fastener engagement audit |
| [`scripts/asbuilt.py`](../scripts/asbuilt.py) | As-built `v0` model and audit markers (`A1–A9`) |
| [`scripts/make_pcb.py`](../scripts/make_pcb.py) | `2.0 mm` PETG copper-tape PCB, 2-stage slitting jig, burnisher, DRC, and STL/PNG/3MF outputs |
| [`parts/`](../parts/) | Generated `assembly/`, `print_ready/`, `vitamins/`, `as_built/`, and `inverted_pendulum_v1.step` |
