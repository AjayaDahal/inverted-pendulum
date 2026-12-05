# Requirements (`RIP-01` – `RIP-12`)

Every mechanical, electrical, and control requirement is verified automatically by [`scripts/check_parts.py`](../scripts/check_parts.py) and [`scripts/make_pcb.py`](../scripts/make_pcb.py).

| ID | Requirement | Target / Limit | Verified By |
|---|---|---|---|
| **RIP-01** | Nothing new to buy for frame/drive | Reuse `686 × 193 × 319 mm` frame, `8 mm` rods, `SK8`, `SC8UU`, `KP08`, NEMA 17, `175T` HTD 8M belt | `BOM.md`, `params.py` |
| **RIP-02** | Coplanar belt drive | Motor, idler, and clamp on `y = 0`, `z = 242 mm`, flanged both sides, toothed jaw in phase | `check_belt` |
| **RIP-03** | Full pendulum clearance | `300 mm` arm turns `360°` at every cart position (`±238 mm`), `83 mm` tip clearance above desk | `check_pendulum`, `check_travel` |
| **RIP-04** | Support-free FDM printing | Zero islands, cantilevers `<= 3 mm`, bridges `<= 34 mm`, zero mid-air hole walls | `check_overhang`, `check_air` |
| **RIP-05** | Fastener engagement | All 65 fastener joints (106 pieces) and the fitted sensor's 4 engage nuts/threads without bottoming in blind `SC8UU` or motor threads or on a T-slot's floor, and pass the holes of the bought parts they hold | `check_bolts` |
| **RIP-06** | Swing-up & balance robustness | Swing up from hanging in `<= 6.0 s`, survive `±20%` inertia, `8–20 ms` delay, `0–2.5 mN·m` pivot friction | `check_sim` |
| **RIP-07** | Low-hunting pivot settle | Balanced hunting `<= 1° / 15 mm` at `0.5 mN·m` goal friction | `check_sim`, `f` test |
| **RIP-08** | Bit-identical C++ controller | `firmware/pendulum/controller.h` matches `sim.py` across 9,000 replayed steps | `check_firmware` |
| **RIP-09** | Stale-file consistency | STLs, G-code, `3mf`, `BOM.md`, `tracker.md`, `viewer/manifest.json` match scripts | `check_files` |
| **RIP-10** | Single-sided copper-tape PCB DRC | Zero crossings, inter-net PETG walls `>= 0.78 mm`, M3 holes aligned with `electronics_tray` | `make_pcb.py` (`run_drc`) |
| **RIP-11** | Copper-tape PCB solderability | `2.0 mm` total thickness (`1.4 mm` floor + `0.6 mm` walls) so header pins protrude `0.8–1.0 mm` proud | `make_pcb.py` |
| **RIP-12** | Dual-printer PETG PCB plates | Single-plate Kobra S1 (`250 mm`) and Kobra X (`260 mm`) `.3mf` + `.gcode` pass `over_air` | `make_pcb.py` (`_check_gcode_air`) |
