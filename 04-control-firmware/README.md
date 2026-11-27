# 04 — Control & Firmware

- **Plant & controller simulation:** [`scripts/sim.py`](../scripts/sim.py) (weighs sliced STL masses, runs `48` robustness corners + `260` random scenarios, checks motor torque-speed curve and pivot stick-slip hunting).
- **Controller tuning:** [`scripts/tune_controller.py`](../scripts/tune_controller.py).
- **Firmware:** [`firmware/pendulum/`](../firmware/pendulum/) (`pendulum.ino`, `controller.h`, generated `config.h` via [`scripts/make_firmware.py`](../scripts/make_firmware.py)).
  - Runs `FastAccelStepper` at `200 Hz` (`CTL_HZ`), compiled and verified bit-for-bit against `sim.py` via `check_firmware`.
  - Set `#define USE_ENCODER 1` in `pendulum.ino` for the `600 P/R` optical encoder.
