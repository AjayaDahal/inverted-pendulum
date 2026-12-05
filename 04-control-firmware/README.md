# 04 — Control & Firmware

- **Plant & controller simulation:** [`scripts/sim.py`](../scripts/sim.py) (weighs sliced STL masses, runs `48` robustness runs, checks the motor's torque-speed curve and pivot stick-slip hunting).
- **Controller tuning:** [`scripts/tune_controller.py`](../scripts/tune_controller.py), then [`scripts/check_unseen.py`](../scripts/check_unseen.py) on scenarios none was tuned on.
- **Firmware:** [`firmware/pendulum/`](../firmware/pendulum/) (`pendulum.ino`, `controller.h`, generated `config.h` via [`scripts/make_firmware.py`](../scripts/make_firmware.py)).
  - Runs `FastAccelStepper` at `200 Hz` (`CTL_HZ`), compiled and verified bit-for-bit against `sim.py` via `check_firmware`.
  - `#define USE_ENCODER 1` and `#define SINGLE_SWITCH 1` are enabled by default in `pendulum.ino`; the gate fails when `USE_ENCODER` disagrees with `params.SENSOR`.
  - A stepper has no feedback, so the pendulum serves as the cart's accelerometer: `KickCheck` (`controller.h`) stops a run whose kick leaves no swing, and `d` nudges the cart and prints the swing beside what a cart that follows gives. The driver's enable is cycled before every homing and run (`motorOn`), which clears a `TMC2209`'s short-detection latch ([REPORT.md](../REPORT.md), `Q12`, `Q13`).
  - `firmware/platformio.ini` pins `FastAccelStepper 2.0.2`: the Nano build with the AS5600 and two switches has 156 bytes of flash left.
  - Toggle `t` over USB serial (`115200` baud) to stream 25 Hz CSV telemetry (`ms,x_mm,v_mm_s,angle_deg,u_m_s2,mode`; `mode`: `0` swing-up, `1` balance, `-1` idle, `-2` fault) directly to the live 3-D Digital Twin in [`viewer/`](../viewer/).
