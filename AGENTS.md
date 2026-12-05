# Notes for agents

- The owner's rule: **nothing new to buy**. Design around the parts on his machine (a frame of
  25.5 mm square profile with one slot a face, 8 mm rods on SK8s, SC8UU blocks, KP08s, NEMA 17, a
  closed HTD 8M 20 mm belt, AS5600 or a 600 P/R optical encoder, his own driver and controller)
  and plain M3/M4/M5 screws with M5 T-nuts for the frame's slots. Everything else is printed.
  `BOM.md` lists it all. The frame was taken as 2020/2040 from photos until his calipers
  (REPORT.md, M7): never take a profile's size from a photo.
- His photos are in `git_ignore_this/` and stay private: the folder is in `.gitignore`; never
  commit or publish them, or any picture taken from them.
- The frame's length and width, the rods' spacing and the belt come from his measuring photos;
  the belt's 175 teeth from his own count (it is stamped 1400 mm), the frame's 319 mm height from
  his tape (`REPORT.md`, M5, O1, O2). If he re-measures anything, put it in `scripts/params.py`
  and run `python scripts/build_all.py`. Every other dimension follows from them. Don't count
  teeth from a photo: one read 180 for this belt (M5).
- The rest of his hardware is in at catalogue sizes (`DESIGN.md`, "Measure first"): the SC8UU's
  screw holes, the SK8's and KP08's heights, the KP08's bolts, the switch boards. Before he prints
  a part that bolts to one, ask him to measure it with calipers, and mark a near-symmetric part
  with which way it goes on: the first carriage plate did not go on its blocks (REPORT.md, R12, R13).
  A catalogue size comes from the part's own maker's drawing, with its link in `params.py`, never
  from "the usual" one: the motor's shaft was taken as 24 mm (its sheet: 20), the KP08's bolts as
  M5 (its table: 4.8 mm holes, M4), and both were printed (REPORT.md, Q1, Q2). What he has not
  measured goes into `tracker.md`'s "Measure before printing" (`make_tracker.py`).
- `params.SENSOR` is the angle sensor on the machine (the optical encoder). The gate's clash and
  bolt checks, the mass model, the BOM and the to-print project follow it, the other sensor's
  parts are still checked, and the `firmware` check fails when `USE_ENCODER` in `pendulum.ino`
  disagrees. The fitted sensor's screws are in `hardware.option_bolts()`, not in
  `assembly.json`: `make_viewer.py` passes them and `params.SENSOR` to the viewer, which starts on
  the fitted sensor and shows either set with its sensor switch (REPORT.md, Q6).
- The gate has twelve checks; it writes its result to `viewer/gate.json` on every run and the viewer
  shows that file, never a typed-in count. Put a new rule into the check it belongs to. Each print file must be one closed solid (`parts`); a screw into a slot or a blind
  thread must stop short of its floor or end, the depths in `params.py` (`bolts`).
- Parts print without supports: the gate's `overhang` check slices each print-ready part and fails
  on anything that starts in mid-air, reaches more than 3 mm out held on one side, or bridges more
  than 34 mm. Fix the shape (45° gussets, chamfers) or the print orientation; don't turn supports on.
  Its `air` check reads each part's and plate's G-code and fails a line far over air or a wall
  laid in mid-air (nothing under it, nothing of its own layer beside it yet), as the thrust stand's
  crank printed the walls of a hole over its bearing seat. Walls print inner ones first, as in the
  slicer's stock S1 preset: outer first, every hole in a bridged ceiling did that (REPORT.md, R1).
  A hole over a deep pocket starts in two one-layer steps (`pendulum_hub`, `belt_clamp`); a bridged
  face that is a fit gets `BRIDGE_SAG` of room; a part taller than the square root of its first
  layer's area gets a brim.
- `3mf/complete_project_kobra_s1.3mf` is every plate, PETG and PLA, in one project for his one
  printer (his choice: not one project per material).
- `3mf/to_print_kobra_s1.3mf` is his print list: `scripts/make_to_print.py` leaves out the parts
  he keeps (`HAVE`: every copy not in `TO_PRINT`), puts parts he may not need on OPTION beds
  (`MAYBE`: none now) and takes the fitted sensor's parts (`params.SENSOR`). When he says what he
  has, edit those, set `tracker.md`'s Status column to match, and rebuild; the gate fails when the
  project is stale. It holds both materials (filament 1
  PLA, 2 PETG, one material per bed, PETG beds first); `--verify` checks each bed against the same
  bed sliced with its own material's presets, and the gate audits the file (`audit()`).
- After any change to `scripts/` or `slicer_profiles/`, run `python scripts/build_all.py`
  (rebuild, re-slice, re-simulate, verify; `--no-slice` without the slicer).
  `python scripts/check_parts.py` must pass before anything is printed; CI runs it on every push.
- Generated, never edit by hand: `parts/` (STLs, `assembly.json`, `sim.json`, the STEP), `3mf/`,
  `gcode/`, `BOM.md`, `viewer/manifest.json`, `renders/`. In `tracker.md` edit only the Status
  column. The gate fails when any of them is stale. `fixes/` holds one-off printed fixes for parts
  printed before a design change (`make_fixes.py`); it is not part of the machine or the gate.
- The belt is the point of the redesign: pulleys and clamp in one plane (y = 0), both axles at one
  height, flanges on both sides, a toothed clamp, a tensioner that also squares the idler
  (`DESIGN.md`, "How the belt runs now"). The gate's `belt` check holds that; keep it passing
  rather than loosening it.
- The pendulum must turn a full circle at every cart position (swing-up needs it): the gate's
  `pendulum` check sweeps it. Anything added to the cart's front must stay out of that disc.
- Control numbers come from `scripts/sim.py`, which weighs the sliced parts. After changing a
  pendulum or carriage part, `build_all.py` re-runs it; update `DESIGN.md`'s Control section if
  the gains or times move.
- The controller exists twice, line for line: `sim.py`'s `Controller` and
  `firmware/pendulum/controller.h`. Change both together; the gate's `firmware` check replays
  simulated runs through the C++ (g++/clang++, or WSL's g++ on Windows; CI has g++) and fails on
  any difference in command or mode. `firmware/pendulum/config.h` is generated by
  `make_firmware.py` from `params.py` and `sim.json`: never edit it. Pins and the two direction
  settings live at the top of `pendulum.ino`.
- New controller numbers: `python scripts/tune_controller.py` (all cores, minutes) searches over
  `sim.ROBUST` (model error x corners, plus 24 random runs) and `hard_runs()`. Before pasting
  candidates into `CANDIDATES`, check them on scenarios they were not tuned on with
  `python scripts/check_unseen.py 1000 <seed> <candidates.jsonl>`: the best on the tuning runs has
  failed 1 in 5 unseen ones (REPORT.md, P3-P6), and a candidate that passed all of one thousand
  failed 4 of the next, so check on more than one seed, against the one in `sim.CANDIDATES` on the same
  runs (3387 of 3400 over seeds 777, 999 and 4242, 1000 runs each, and 31337, 400, with the
  cart at its real weight: REPORT.md, Q5; two of the 13 cross the force budget by under 0.1 N),
  and read how the failures end: never up
  is harmless, the cart past the soft limit is not, and a candidate with two more passes was
  dropped for one such run. A candidate must also pass the nudged runs
  it prints: one failing there fails the gate after a re-slice (P17, P18). After a change that
  tightens the force budget every random candidate fails on it: start the tuner from candidates
  that pass with `DRIVE`'s safety at 1 (its fourth argument). The bounds (delay, pivot friction,
  upright error, drive current, friction) are in `params.py`; each one is a premortem finding, so
  loosen none without the check on the machine that justifies it.
- The motor is the owner's: a 34 mm NEMA 17 rated 0.8 A a phase (label 42HB34F08AB, read from a
  photo; its resistance and inductance in `params.MOTOR` are its class's, to confirm: two motors
  carry that label, 0.84 A and 5.75 Ω or 1.33 A and 2.2 Ω, and one coil's resistance tells which:
  REPORT.md, Q3), run at 1.0 A peak (Vref 1.00 V on his TMC2209). The design first assumed a 1.7 A one at 1.5 A: this
  one ran hot (REPORT.md, P18). On the machine the cart followed a tenth to a quarter of what was
  commanded, for a reason still open: the firmware's `p` test (strokes at 60-120 % of the run's
  acceleration, the switch counting lost steps) must pass before any controller change is blamed
  or tried. The telemetry's x and v are commanded, not measured: the pendulum's motion tells what
  the cart really did, and the firmware now uses it (`KickCheck` in `controller.h`, the `d`
  test's nudge: REPORT.md, Q13). The ordered checks for the bench are in REPORT.md, "Bench
  procedure for P18"; nothing there has been run yet, so write no result into the report that
  the owner has not sent.
- "Balanced" is not "still": a candidate that passes every run can still hunt. The pivot's
  stick-slip sets the hunting (`sim.hunting`, REPORT.md P16): an observer and friction compensation
  barely move it, but stiff angle and speed gains (large q on v and theta, small on x) delay its
  onset, so `tune_controller.py` ranks passing candidates by it. The rest is the pivot
  (`PIVOT_FRICTION_GOAL`, the firmware's `f` test, whose estimator `PivotTest` the C++ test checks on
  simulated swings). The gate bounds the hunting at the goal: keep it passing rather than raising
  `sim.HUNT_LIMIT`.
- The machine's numbers come from the owner's photos and measurements (REPORT.md, M1-M6, O1, O2):
  `FRAME_H` 319 (his tape), `BELT_TEETH` 175 (his count). `BELT_TEETH`
  sets the pulleys' spacing, and the travel stops follow it.
- Firmware compile check (not in CI): arduino-cli with the `arduino:avr` and `esp32:esp32` cores and
  FastAccelStepper; it builds for `arduino:avr:uno`, `arduino:avr:nano` and `esp32:esp32:esp32`
  with both sensors (`USE_ENCODER` 0 and 1) and no warnings in its own files. The Nano build with
  the AS5600 and two switches (`SINGLE_SWITCH 0`) has 156 bytes of its flash left (30564 of 30720;
  his build, encoder and one switch: 28034), with FastAccelStepper 2.0.2, which
  `firmware/platformio.ini` pins: new firmware text must come out of old text.
- Renders: after a geometry change, `python scripts/capture.py` (headless Edge, a few minutes)
  re-renders `renders/*.png` and the README's GIFs; `--gif` redoes only the animations. Check a
  GIF has more than one frame: Pillow merges identical frames into one.
- When a finding is fixed or a new one is found, update `REPORT.md` (status table and text) in
  the same commit.
- CI runs the gate on Linux; it was built on Windows. Anything the gate recomputes and compares
  exactly (plate layouts and their stamps, the tracker, the manifest) must come out the same on
  both: round floats before comparing or hashing, and break exact ties (round parts turned 45°
  or 135°) by a fixed preference, not by float noise (`plates.py`, `_rot`). The gate prints a
  GitHub error annotation for each failed check, readable without the run's log.
- Pushing to GitHub over HTTPS: very large packs get reset on this network. Push in commits of
  about 20 MB or less (the G-code folders are the large part).
