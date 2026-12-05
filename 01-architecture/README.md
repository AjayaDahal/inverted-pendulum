# 01 — Architecture

Datum & coordinate system (`scripts/params.py`):
- **Origin:** Centre of the frame's footprint on the desk (`z = 0`).
- **Axes:** `+x` along the rails toward the idler end (`-x` toward motor end); `+y` front-to-back (`y = 0` is the belt plane, `y < 0` is the front where the pendulum turns); `+z` up from the desk.
- **Frame:** `686 × 193 × 319 mm`, `25.5 mm` square profile, `5.9 mm` slots, `8 mm` rods `114 mm` apart at `z = 339 mm`.
- **Belt drive:** Closed `175T` HTD 8M `20 mm` loop on `20T` pulleys (`z = 242 mm`, `620 mm` apart, `y = 0`), `belt_clamp` + `clamp_jaw` centred under the carriage.
- **Pendulum:** `300 mm` PLA arm (`75 g` with the encoder's coupler) turning `360°` at `y = -109.5 mm` (`8 mm` clear in front of the frame) on a `7.9 × 115 mm` PLA shaft in two `KP08` pillow blocks.

Full specification: [`DESIGN.md`](../DESIGN.md).
