# 04 — Control & Firmware

- **Plant & controller simulation:** [`scripts/sim.py`](../scripts/sim.py) (weighs sliced STL masses, runs `48` robustness runs, checks the motor's torque-speed curve and pivot stick-slip hunting).
- **Controller tuning:** [`scripts/tune_controller.py`](../scripts/tune_controller.py), then [`scripts/check_unseen.py`](../scripts/check_unseen.py) on scenarios none was tuned on.
- **Firmware:** [`firmware/pendulum/`](../firmware/pendulum/) (`pendulum.ino`, `controller.h`, generated `config.h` via [`scripts/make_firmware.py`](../scripts/make_firmware.py)).
  - Runs `FastAccelStepper` at `200 Hz` (`CTL_HZ`), compiled and verified bit-for-bit against `sim.py` via `check_firmware`.
  - `#define USE_ENCODER 1` and `#define SINGLE_SWITCH 1` are enabled by default in `pendulum.ino`.
  - Toggle `t` over USB serial (`115200` baud) to stream 25 Hz CSV telemetry (`ms,x_mm,v_mm_s,angle_deg,u_m_s2,mode`; `mode`: `0` swing-up, `1` balance, `-1` idle, `-2` fault) directly to the live 3-D Digital Twin in [`viewer/`](../viewer/).
