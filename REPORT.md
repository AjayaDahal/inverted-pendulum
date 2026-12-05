# Design review: the machine as built (v0) and this design (v1)

The owner's machine was photographed (25 photos, not published) with an NEC 19 in and an LG 22 in
monitor behind it for scale; the KP08 (55 mm), SK8 (42 mm) and NEMA 17 (42.3 mm) fixed the scale
better than the monitors. `scripts/asbuilt.py` models it (parts/as_built/, the viewer's "as built"
mode) and `scripts/check_parts.py` checks this design. The photos show an aluminium profile frame
(read as 2020 with 2040 top end bars; his calipers later gave 25.5 mm square throughout, M7),
two 8 mm rods on SK8 supports, a printed carriage plate on four SC8UU blocks, two KP08
pillow blocks, a NEMA 17, two printed pulleys and an HTD belt (read then as 5M, about 15 mm). The
structure was unfinished, and the belt did not run properly. A second set of 20 photos, with a
tape and calipers on the machine, then measured it: the model's frame, rods and belt were wrong,
and the design was rebuilt to the measurements (M1-M4). A third set (6 photos) showed the belt
laid flat and the idler off the machine on its axle (M5, M6).

<img src="renders/00_v0_vs_v1.png" alt="Left: the machine as built with findings A1-A9 marked. Right: this design">

## Current status

| | Finding | Severity | Status |
|---|---|---|---|
| A1 | Idler on two thin rods held at one end | blocking: no belt tension, the belt walks | fixed in v1 (axle held at both ends) |
| A2 | Idler position set by a row of holes | major: no real tension | fixed in v1 (two tension screws) |
| A3 | Motor and idler located from different posts | blocking: belt not in one plane | fixed in v1 (one plane, y = 0) |
| A4 | Pulleys at different heights, the motor's single-flanged | major | fixed in v1 (flanged both sides, same height) |
| A5 | Belt link: ladder bar and a hex key | blocking: slip and backlash | fixed in v1 (stiff column, toothed jaw) |
| A6 | Pivot over the cart's middle | blocking for swing-up | fixed in v1 (pendulum in front of the frame) |
| A7 | No shaft, hub, arm or sensor mount | missing | added in v1 |
| A8 | One limit switch, no hard stops | major | fixed in v1 (bumpers + stationary −x origin switch + ±228 mm step-counter soft limit) |
| A9 | Loose electronics and leads | minor | fixed in v1 (tray, clips, strain relief) |
| G1-G9 | Found by the gate while designing v1, and by the owner's slicer | | all fixed (below) |
| M1-M7 | The measuring photos: frame, rods and belt not as modelled; the belt's teeth and the idler from the third set; then the frame's profile, by calipers | major: the parts would not have fitted | fixed: design rebuilt to the measurements (below) |
| O1-O4 | Open: to confirm on the real machine | | O1, O2 closed (the frame's height and the belt's teeth, measured); O4 closed (a printed shaft); O3: the optical encoder is the one fitted (`params.SENSOR`, Q6), its sizes still to measure (below) |
| P1-P19 | Premortem: how the finished machine could still fail; then the first runs on it | | fixed in the design, controller or firmware; P3, P9-P16 also need a check on the machine; P18 open: the drive dies under a second into a run and stays dead (its analysis from the design side and the bench procedure: Q1, Q3, Q12, Q13, below); P19 fixed: `s` let the cart coast (below) |
| R1-R16 | Printing: an audit of the 3MFs and G-code and a premortem of the prints, before the first one; then the first carriage plate, which did not go on its blocks and then would not clamp; then multi-plate GUI grid offset | P1 print: walls laid in mid-air (the thrust stand's crank fault); a printed plate that did not fit; 3MF multi-plate boundary error in Anycubic Slicer Next GUI | R1-R5, R16 fixed and gated, R11 done; R7-R10 are checks at print time; R12, R13 open: measurements from the owner (SC8UU & endstop PCB done; the rest listed in `tracker.md`, "Measure before printing"); R14 a check at assembly; R15 fixed, shims for the printed plate (below) |
| SW-1–SW-5 | Stationary −x origin switch mount & single-switch homing premortem | mechanical wall, overhang crush, pin rocking, homing runaway & serial newline abort | all fixed in `switch_mount` & `pendulum.ino`, gated (below) |
| Q1-Q24 | 2026-12-04 independent premortem: the bought parts against their makers' drawings, the print files as meshes, every screw, the machine as built (optical encoder), P18 from the design side, the copper-tape board. Nothing in it was run on the machine | Q1 blocks the drive: the pulley's set screw sits on the tip of the motor's 20 mm shaft. High: the KP08s take M4, not M5 (Q2); two motors under one label (Q3); a TMC2209 that switches a coil off and stays off (Q12). The cart is 0.16 kg heavier than modelled (Q5) | fixed in the CAD, the gate and the firmware: Q1, Q2, Q4-Q6, Q8-Q10, Q12, Q13, Q18-Q20, Q22-Q24. For the owner: the measurements in `tracker.md`; print the motor pulley again and rework four printed parts; the bench procedure for P18; Q3, Q7, Q11, Q14, Q16, Q17 (below) |

## As built (v0)

**A1. The idler's axle is two thin rods held at one end.** A printed bracket with a row of holes on
the idler-end back post holds the axle: two steel rods of about 1.7 mm, taped together (the idler
off the machine, M6), reaching about 140 mm to the pulley. A taut belt pulls the idler with twice
its tension (both runs): 30 N at the 15 N this design uses. As a cantilever, those rods bend for
good at 2-7 N (mild to spring steel) after deflecting 12-40 mm, so they cannot hold the belt taut,
and the pulley tilts and steers the belt towards one flange and off. *v1:* the idler turns on a
sleeve on an M4 x 50 axle held at both ends, 32 mm apart, by two sliders in the cheeks of a saddle
that wraps the top end bar (`idler_mount`, `idler_slider`, `idler_sleeve`). Under 30 N the M4
(core 3.14 mm, taken as simply supported: the clamped sleeve makes it stiffer) bends 0.02 mm and is
stressed to 79 MPa, a quarter of a grade 4.8 screw's yield; the pulley sits between the supports, so
it does not tilt. An M5 x 50 would give 0.008 mm and 38 MPa: either does, and the M4 leaves the
printed sleeve a 1.7 mm wall (1.2 mm round an M5; an M5 fits once the sliders and sleeve are
drilled 5.2 mm).

**A2. Tension in 6 mm steps.** The axle goes in one of the bracket's holes: no fine tension, no lock,
no way to square the axle. *v1:* each slider has its own M3 tension screw from an outboard lug, so
the axle can be pulled out evenly (tension) or one side more (squaring: the belt runs centred);
the axle bolt then clamps the sliders' flanges against the cheeks.

**A3. Nothing puts the pulleys and the clamp in one plane.** The motor hangs from one post on spacers,
the idler from another post on its own bracket, the belt link from the plate: three separately
located parts. *v1:* the belt's plane is the frame's centre line (y = 0). Both pulleys hang from the
top end bars at the same height, spaced for the closed loop, both mounts take their place from the
same kind of saddle on the bars, and the belt clamp hangs from the carriage's centre. The gate
checks it (`belt`).

**A4. Pulleys at different heights, the motor's with one flange.** The printed pulleys are 20-tooth
8M; the idler has a flange on each side (M6), the motor pulley one, and in the photos the runs
slope. *v1:* new 20-tooth HTD 8M pulleys with a flange on each side (the front
one pressed on after assembly), both axles at z 242, so both runs are level and parallel to the rails;
1 mm between the belt and each flange.

**A5. The belt link slips.** A hollow bar with a ladder of slots hangs from the plate, and a hex key
through a slot holds the belt. No tooth is engaged: the link slips under load and has backlash, and
a thin-walled bar on two screws flexes. Both matter for balancing: the controller's cart position
is the stepper's, and any slip or play is error it cannot see. *v1:* `belt_clamp`, a box column
(40 x 24 mm, 3 mm walls) on four M3 screws from the plate down to the upper run, with a flat ceiling
on the belt's back and `clamp_jaw` underneath: HTD 8M tooth seats in phase with the belt's teeth,
four M3 screws. Open belt ends or a closed loop both clamp.

**A6. The pivot over the cart's middle cannot swing up.** In the latest photos the two KP08s stand in
line on the plate's back half. A pendulum on that axis sits over the carriage, between the rails: it
cannot hang past the plate or the rods, so it can only ever be balanced from upright, by hand. *v1:*
`pivot_bridge` carries both KP08s forward so the arm turns in a plane 8 mm in front of the frame's
front face: a full turn is clear at every cart position, the tip 83 mm above the desk when hanging.

**A7. Missing:** pivot shaft, hub, arm, angle sensor mount. *v1:* 8 mm x 115 mm shaft (offcut or M8
bolt), `pendulum_hub` (split clamp), `pendulum_arm` (20 x 10 mm, 300 mm to the tip), `pendulum_tip`,
AS5600 on an adapter on the sensor tower with `magnet_cap` on the shaft's end, or a 600 P/R optical
encoder on the tower's back with `coupler`.

**A8. No hard stops, one switch.** The carriage's SC8UU blocks run into the SK8 supports. *v1:*
`rod_bumper` collars stop the SC8UU blocks at +-238 mm; a stationary `switch_mount` on the −x top
end bar holds the owner's single `20.25 × 19.83 mm` switch tripping 4 mm before (−234), while
`SINGLE_SWITCH 1` guards both ends to +-228 mm via the step counter (`CFG_X_SOFT`).

**A9. Loose electronics.** The driver board, controller and leads lie on the desk; the sensor lead
from the moving cart has no strain relief. *v1:* `electronics_tray` hooked to the back long member,
zip-tie bridges at the plate's back edge, `cable_clip`s in the frame's slots.

**Kept as is:** the frame, rods, SK8 supports, SC8UU blocks, KP08s, motor and belt; the black wedge
parts on the idler-end front post (their purpose is not clear from the photos; nothing in v1
touches them). The pulleys sit near where yours were, spaced for your closed loop (O2).

## Found by the gate while designing v1, and by the owner's slicer

| | What | Fix |
|---|---|---|
| G1 | The AS5600 adapter reached 6 mm into the bridge (738 mm3) | adapter starts above the bridge; its screws moved up |
| G2 | The -x switch block's locating lip hit the motor mount's saddle (140 mm3) | lip replaced by a key in the bar's top slot |
| G3 | Clamp screws M3 x 12, arm screws and tip pin M3 x 16 too short for their nuts | M3 x 16, M3 x 20, M3 x 20 |
| G4 | Catching the pendulum at 25 deg sent the cart 280-440 mm: past the stops | swing-up aims slightly above the top and the LQR takes over within 10 deg: worst case 80-90 mm |
| G5 | A bang-bang swing-up lurched the cart at the start and never settled on the top | tanh-softened energy pumping with cart centring (`sim.py`) |
| G6 | The pulley's set screw would have pressed on the round of the shaft | the bore's flat and the motor's flat both face the screw (+x) |
| G7 | With supports off, three parts printed in mid-air (the owner's slicer flagged the idler mount): the idler mount's web 29 mm out from its saddle, the clamp's flare 9 mm out across the belt, the coupler's flex slots | a 45° gusset holds the web (the idler saddle now bolts through its outer face only), the flare tapers on all four sides, the coupler prints on its side; the gate's `overhang` check now slices every part |
| G8 | The coupler's set-screw nut pockets were sealed inside it | each opens to the side |
| G9 | With the 25.5 mm end bars (M7), the idler mount's 45° web gusset reached 2.1 mm past the saddle's top, the face it prints on: the part stood on the gusset's edge, the slicer refused it and the `overhang` check found islands | the gusset is cut at the saddle's top |

## Checked against the measuring photos

The first model scaled the frame from catalogue parts and monitors in the photos. The second set
of photos put a tape and calipers on the machine. Read from them:

| | The model had | The photos show | Now |
|---|---|---|---|
| M1 | Frame 560 x 280 mm | 686 x 193 mm (tape along a long member and an end bar, photos 9-15) | the design's frame: every part follows it |
| M2 | Rods 180 mm apart | 114 mm between centres (calipers over both rods read 122.09, photo 17; the tape gives about 125 with parallax) | SC8UU holes slotted +-8 mm, so 98-130 fit |
| M3 | HTD 5M belt, 15 mm wide | HTD 8M, 20 mm (calipers read 20.0-20.6; the teeth 8 mm apart against the caliper's scale, photo 22); a closed loop (the owner) | 20-tooth 8M pulleys, a 21 mm clamp channel with 8M seats, the axles spaced for the loop; the idler's sliders tension it, and the belt goes on before the idler's axle and the motor pulley's front flange (DESIGN.md, "Assembly order": the order written for an open belt could not fit a loop) |
| M4 | Limit-switch blocks at y = 50 on the end bars | with the rods 114 apart the SK8s sit at y 36-78 there | blocks at y = 20 |
| M5 | A loop of 175 teeth (1400 mm), assumed from where the old pulleys sat | 175: the owner's count, and the belt is stamped 1400 mm at 8 mm pitch. The photos of the loop laid flat (4, 8 of the third set) had been read as 180, counted from the tooth pattern round the unwrapped loop: about 3 % off, from the loop's perspective; built in for a day, then corrected | `BELT_TEETH` 175: the axles 620 mm apart. A photo cannot count teeth to one: count by hand |
| M6 | Idler with one flange on a 4 mm rod | 20-tooth 8M, about 58 mm flanges on both sides, on two ~1.7 mm rods taped together (photos 6, 7, 9) | A1 and A4 corrected; it can stay the idler if it fits the cheeks (`make_to_print.py`, `MAYBE`) |
| M7 | 2020 posts and members, 2040 top end bars on edge (read from the photos) | 25.5 mm square profile throughout, one slot a face, the slot 5.9 mm wide; slide-in M5 T-nuts (his calipers and photos, 2026-11-11, after the first motor and idler mounts would not go on their bars) | the saddles 25.7 mm across with one row of M5s at the slot; the mounts reach 15.5 mm further down to keep the pulleys 97 mm under the rods, so the printed belt clamp still fits; the motor saddle ends 27 mm from the post, 2 mm short of his 25 x 25 corner brackets (measured 2026-11-13; 25 had been reserved, so it would have touched them). Reprint the motor and idler mounts and the electronics tray; the stops move in 3 mm (`EXT`). Never take a profile's size from a photo |

What follows from them: the frame is 126 mm longer, so the cart travels +-238 mm (was +-178). The
pendulum's plane moves 43.5 mm back with the narrower frame, and the plate narrows to 160 mm (was
226). A closed loop fixes the pulleys' spacing: 175 teeth (1400 mm, M5) puts each axle 20 mm
inboard of its end frame's centre line, so the motor and idler mounts carry them on webs under the end bars. The
8M belt (0.18 kg) moves with the cart, and the 20-tooth pulley gives 9.8 N for the motor's torque
(was 10.4 with the 5M): the old controller then failed 20 of its 48 runs on the force budget. It
was re-tuned and checked again on scenarios it was not tuned on (DESIGN.md, "Control").

The photos could not give the frame's height (no photo measured it); the owner's tape since has
(O1). The belt is
stamped with its 1400 mm pitch length (the photos showed only its batch number, "113C020189"), and
the owner counted its 175 teeth (M5).

## Open: to confirm on the real machine

**O1. The frame's height.** Closed: 319 mm from the desk to the top of the end bars, the owner's
tape with its hook on the desk, against an end bar (photos of 2026-11-08; two more, with the tape
about 50 mm in front of a rod, read its axis about 10 mm high, as parallax from above makes it).
It had been the 300 mm estimate: everything rises 19 mm, no printed part changes, and the
pendulum's tip clears the desk by 83 mm (64 at 300). The gate re-checks every
clearance (DESIGN.md, "Measure first").

**O2. The belt's tooth count.** Closed: a closed HTD 8M loop, 20 mm wide (M3), of 175 teeth, the
owner's count, and stamped 1400 mm (M5). The design is built for it; the tensioner takes +-2.5
teeth. A different belt: set `BELT_TEETH` and run `build_all.py`. The gate fails if the loop cannot
fit inside the end frames (over about 185 teeth: then cut it once and clamp both ends).

**O3. The angle sensor.** The design takes an AS5600 board (corner holes 18-26 mm apart) and its
6 x 2.5 mm diametric magnet, or a 600 P/R optical encoder (38 mm, 6 mm shaft, M3 on 28-32 mm).
The encoder is the one fitted (`params.SENSOR`, 2026-12-04: Q6); its sizes are its maker's, not
yet his calipers' (`tracker.md`, "Measure before printing").

**O4. The shaft.** Closed: printed (`pivot_shaft`, PLA, 2026-11-17; he wanted no metal part to
find). This note had said printing was not an option through the KP08s' set screws. A flat along
the shaft answers that: it is the print face, the set screws bear on it and key the shaft instead
of crushing a round, and printed lying down with all walls, every filament runs the shaft's length.
7.9 mm, 0.1 under the bearings' bore: snug, sand it if it will not go in. In use it is barely
loaded: the pendulum's weight and swing stress it about 1 MPa. What breaks it is a push across the
pendulum's plane: 6.7 MPa per newton at the tip, so about 8 N against some 50 MPa along PLA's
filaments (a steel shaft takes about 40 N). Hold the pendulum by its hub. A steel 8 mm rod still fits.

## Premortem: how it could still fail

Imagined the finished machine on the desk, printed, wired and refusing to balance, then went
looking for why, with the frame's size and the belt left aside (O1, O2). Each cause below was
checked with numbers: most against the simulation, which now models them (`scripts/sim.py`), the
rest on paper. The first version of the controller failed most of them in simulation.

| | Could fail because | Found by | Status |
|---|---|---|---|
| P1 | The motor runs out of force | torque-speed model | fixed: drive point, budget in every run |
| P2 | The idler's plain bearing drags | friction model | fixed: 15 N tension, grease |
| P3 | The swing-up never starts, or stalls below the top | pivot friction in the sim | fixed: kick, new pump law; check: free-swing test |
| P4 | The catch saturates and the cart runs away | delay corners | fixed: catch on the divergent mode |
| P5 | Delay between the angle and the motor | delay corners | fixed: modelled, balance law predicts |
| P6 | An upright calibration error parks the cart off-centre | offset corners | fixed: integral action |
| P7 | The magnet sits on the steel shaft | geometry | fixed: 5 mm plastic spacer |
| P8 | No firmware; the usual stepper library is too slow | step-rate budget | fixed: firmware, replayed by the gate |
| P9 | The sensor lead glitches | wiring review | fixed in firmware; check: wiring |
| P10 | A broken switch wire means no stop | wiring review | fixed: normally closed wiring |
| P11 | The frame walks on the desk | force budget | check: clamp it |
| P12 | The T-nuts cannot get into the bars | assembly review | check: tracker |
| P13 | Rods out of parallel bind the cart | assembly review | check: assembly step 5 |
| P14 | The driver overheats or a supply spike kills it | wiring review | check: heatsink, capacitor |
| P15 | The pendulum hits something or someone | geometry | check: keep-out zone |
| P16 | Balanced, the pendulum hunts | settled state in the sim | fixed: pivot goal, `f` test, gate bound; check: free the pivot |
| P17 | A robustness run on a knife edge | the gate, after the printed shaft | fixed: narrower catch, checked on unseen and nudged runs |
| P18 | The motor is smaller than assumed, and on the machine the cart does not follow | the owner's telemetry of the first swing-ups | model and controller fixed for the real motor; **open:** why the cart follows a tenth to a quarter of what is commanded (`p` test); from the design side: Q1, Q3, Q12, and the bench procedure (2026-12-04) |
| P19 | `s` and two faults stop the cart with next to no deceleration | the owner's telemetry: the step count ran on 1.1 m after `s` | fixed: full braking, checked on the board |

**P1. The motor runs out of force.** The old check took half the holding torque (8.4 N at the
belt) against what the motion asks plus 1 N of friction, and the worst case already asked
8.6 N. A stepper's force depends on its driver's current and falls with speed: an A4988 left at
a typical 1 A gives 6.5 N (20-tooth 8M pulley), and at 12 V the force collapses above about
0.9 m/s. *Fix:* the model
now has the motor's torque-speed curve at the driver's current and supply (`params.MOTOR`,
`DRIVE`: 1.5 A, the 19 V laptop brick, 80 % of the torque relied on), against the motion plus
the friction at the cart, in every run; the controller's acceleration limit (3.54 m/s² with the
8M drive) comes out of that budget and every run keeps 0.88 N in hand. Setting the driver:
DESIGN.md, "Electronics and firmware". The motor in `params` was not the owner's: P18 (now 1.0 A,
2.96 m/s², 0.84 N in hand).

**P2. The idler drags.** The idler turns on its PETG sleeve, a plain bearing that both belt runs
load. At the 35-40 N the old instructions asked for, a dry sleeve takes 3.7 N of the motor's
force. *Fix:* 15 N of tension (the belt only has to stay taut under the motor's largest pull,
about 4 N a side), set by sag (100 g hung mid-span: 10 mm), and grease on the sleeve: 0.7 N,
counted in the budget with the rails and the belt (1.8 N in all).

**P3. The swing-up never starts, or stalls.** Energy pumping pushes in proportion to the swing, so
from rest it does nothing, and two KP08s with their seals let the pendulum come to rest a few
degrees off vertical. The old simulation started 3 deg off vertical with no pivot friction. With
friction added, the old law never left rest, and a stronger acceleration law ran the cart off
its travel before the pendulum was up. *Fix:* a kick when the pendulum rests near hanging, and a
pump that sets the cart's *speed* in proportion to -sin(theta) (saturated): its acceleration
pumps energy in like the classic law, while the cart's speed and travel stay bounded. Every run
now starts hanging still. *Check:* pivot friction must stay under about 2.5 mN m. At 5 mN m no
swing-up fits in the travel (the pendulum gets half way). The firmware's `f` test measures it
(P16 sets a lower goal).

**P4. The catch saturates.** Catching inside an angle and speed window took the pendulum while it
was still moving fast away from upright; the cart saturated, hit its speed limit and ran off the
end (seen in the delay corners). *Fix:* catch when theta + omega / w0 is small, the pendulum
coasting into the top: little left to correct.

**P5. Delay.** The step generator plans ahead (10 ms in the firmware), and the loop adds up to a
period: 8-20 ms from reading the angle to the motor moving. *Fix:* the model has it, and the
balance law predicts the state over the commands still on their way to the motor.

**P6. Upright calibration error.** Upright is taken as hanging + 180 deg; the sensor's
non-linearity can make that a degree off, and the old LQR then parked the cart about 40 mm off
centre per degree (-2 deg and a push reached the soft limit). *Fix:* integral action on the cart
position; every run has +-1 deg.

**P7. The magnet sits on the steel shaft.** It was 1.4 mm from the shaft's end: steel pulls the
field in, and the angle reads weaker and less linear. *Fix:* 5 mm of plastic between them (the
sensor tower moves back 3.6 mm); the firmware checks the AS5600's magnet status before it runs.

**P8. No firmware, and the usual stepper library is too slow.** A typical sketch with AccelStepper
manages about 4,000 steps/s on an Uno; the cart needs up to 20,000 (1 m/s at 1/16 step). A wrong
motor direction or angle sign makes it fail at once. *Fix:* `firmware/pendulum` (Uno / Nano or
ESP32, FastAccelStepper, built for all three): homing checks the motor's direction against the
switches, the `d` test checks the angle's sign, and it stops on a failed sensor read, a switch or
the soft limit. Its controller is `sim.py`'s, line for line; the gate replays simulated runs
through the compiled C++ and requires the same commands.

**P9. The sensor lead glitches.** I2C over half a metre of flexing lead beside the motor wires
can corrupt reads or hang the bus. *Fix:* a bus timeout, and any failed read stops the cart.
*Check:* SDA and SCL twisted with ground, away from the motor leads, 100 kHz on a long lead; the
AS5600's DIR pin tied to GND (floating on some boards, it flips the direction at random).

**P10. A broken switch wire means no stop.** *Fix:* the firmware expects normally closed
switches, so a broken wire reads as pressed and stops it.

**P11. The frame walks on the desk.** The cart's pushes reach 5.4 N on the frame, about
what a 3.6 kg frame on a smooth desk holds by friction. *Check:* clamp the frame to the desk.

**P12. The T-nuts.** The saddles bolt into the side faces of the top end bars. Drop-in T-nuts go
in from the side; slide-in ones mean loosening one end of each bar. *Check:* `tracker.md`.

**P13. Rods out of parallel.** The plate bolts rigidly to four blocks: rods that are not parallel
bind at one end, adding friction the budget does not have. *Check:* slide the cart by hand before
fitting the belt (DESIGN.md, assembly step 5).

**P14. Driver heat and supply spikes.** The driver needs its heatsink; without a
47-100 uF capacitor at the driver, spikes on the motor supply can kill it. The current is the
motor's to set, not the driver's: 1.5 A, as this said, is 1.8 times the rated heat of the motor
on the machine, which ran hot (P18). *Check:* DESIGN.md, "Electronics and firmware".

**P15. The pendulum hits something.** Its tip sweeps a 600 mm circle in front of the frame, out
to x +-544 mm, at up to 4 m/s. *Check:* keep that disc clear while it runs (DESIGN.md,
"Pendulum").

**P16. Balanced, the pendulum hunts.** The first premortem pass checked that every run stays
balanced, not how still. At the pivot friction the nominal run then had (1.25 mN m), the
pendulum never settled: a 0.8 Hz cycle of 3.5 deg and 44 mm of cart travel, peak to peak, and
7 deg and over 90 mm at 2.5 mN m. Without friction it holds within 0.15 deg. While the pivot's
bearings stick, the pendulum moves with the cart and the balance law walks the cart until they
break free. Other LQR weights, no integral action, a model-based observer, even the true rate,
and friction compensation each changed it by 10 % at most: 2.9 deg and 36 mm per mN m.
Rubber-sealed KP08 inserts are often 1-2 mN m. *Fix:* a goal for the pivot, 0.5 mN m
(`params.PIVOT_FRICTION_GOAL`), which the nominal run now uses and at which the gate bounds the
hunting (1 deg, 15 mm); the firmware's `f` test measures the friction from a free swing and
says what hunting to expect (the gate checks its estimator on simulated swings: within 0.05 mN m),
and re-centres hanging on the true vertical, which friction would otherwise leave off by up to
friction / m g l (1.9 deg at 2.5 mN m). The re-tune for the 8M drive (M3) then showed the gains
do matter after all, for the onset: weighting the cart's speed and the angle heavily and its
position lightly lets the pivot stick less. With those gains it hunts 0.1 deg at 0.5 mN m, 0.9
at 1 and 4.1 at 2.5 (the first controller: 1.2, 2.8 and 7.2), and `tune_controller.py` now ranks
candidates by it. *Check:* free the pivot (DESIGN.md, "Pendulum": seals off, grease out, a drop
of oil, blocks in line) and run `f` before the first run.

**P17. A robustness run sat on a knife edge.** The printed shaft (O4) left the pendulum the same
for the controller: the steel shaft's 45 g sat on the axis, so m l and J moved 0.02 %. Yet run 34
of the 48 failed: caught 35 deg from the top, the balance law drove the cart into its 1 m/s limit
and lost it. The old masses rebuilt to the same digits failed it too: the steel shaft had passed
it by luck, and the frame's shorter travel (M7) had already taken its worst cart excursion from
187 to 200 mm. The catch let in states too far from the top. *Fix:* catch narrowed from 37.6 deg
and 0.145 rad to 35 deg and 0.12 rad. It passes all 48, all 260 random scenarios none was tuned
on, and the 48 again with J, m and the cart's mass nudged by up to 0.5 % (a re-slice's worth), the
cart within 181 mm. A local re-tune that passed the 48 did worse on the 260 (258) and was dropped.

**P18. The motor is smaller than assumed, and on the machine the cart does not follow.**
(2026-12-03, the first swing-ups on the machine.) The swing stalled 70 deg from hanging and the
motor ran hot. The telemetry gives the cart's commanded motion only (a stepper has no feedback),
but the pendulum is an accelerometer: its model matched the machine (natural frequency 6.5-6.7
rad/s measured, 6.69 modelled; pivot friction 1.14 mN m by the `f` test, 1.1-1.25 from free
decay), so the pendulum's motion gives the cart's. Fitted over 2 s windows of a 33 s run, the cart
delivered 26 % of the commanded motion in the first 2 s, 4-18 % for the next 22 s, and none in the
last 9 s, where the pendulum only coasts down. A stepper that keeps step delivers all of it: this
one lost steps on every stroke, from the first kick, and then stopped altogether. Three things
came out of it.

*The motor.* `params` had a 40 mm, 1.7 A, 0.40 N m NEMA 17 at 1.5 A (the 17HS4401 class, never
checked against the machine). The owner's is a 34 mm one rated 0.8 A a phase (label 42HB34F08AB,
read from his photo: to confirm, with a coil's resistance), about 0.26 N m. 1.5 A peak in it is
1.8 times its rated heat. *Fix:* `MOTOR` and `NEMA17` are that motor (resistance and inductance
from its class, on the weak side), `DRIVE` is 1.0 A peak (0.71 A RMS, 78 % of its rated heat:
Vref 1.00 V on a TMC2209), `V_MAX` 0.8 m/s (the winding sheds current above 0.6 m/s at 19 V). On
that curve the controller kept 0.26 N in hand on the 48 runs instead of 0.88, and ran out of force
on 18 of 1000 runs it was not tuned on. The new one asks for 2.96 m/s² instead of 3.54 and keeps
0.84 N.

*The tuning runs.* Candidates tuned on the 48 alone stalled below the top on 3 to 5 of 308 runs
they were not tuned on: a pendulum both light and short on a stiff pivot has more friction against
its own m g l than any of the 48 (P3 again). The best of a second search then failed run 32 for 3
in 10 nudges of 0.5 % in the masses (P17 again). *Fix:* `tune_controller.py` tunes on the 48 plus
`hard_runs()`, and the candidate in `sim.py` was also tuned on the 48 nudged three times over;
`scripts/check_unseen.py` is the check on runs none was tuned on (the notes had asked for it, with
no script). It passes 3393 of 3400 random runs (five never get up, two take the cart to 217 mm,
inside the soft limit) and the 48 nudged 23 times over. No candidate passes every run of thousands:
the one before, on the motor it assumed, passes 998 of 1000, and a candidate that passed all of a
first thousand failed 4 of the next. How a failure ends matters more than the count: a candidate
that passed 3395 was dropped because one of its five ran the cart to 265 mm, past the soft limit.

*Open: why the cart does not follow.* The motor's size does not explain it. On the model this
motor at 1.0 A still gives 9.0 N up to 0.6 m/s, and the controller that stalled asks for 7.0 N at
most: short of margin, not a cart that follows a quarter. What else can take the torque, most likely first: the
TMC2209 in StealthChop, which a carrier on its own starts in and which loses torque when the
motion changes abruptly (SpreadCycle is the stronger mode: `JP_MS3`, pcb/README.md); the trimpot,
never measured; a microstep jumper not making contact (1/32 or 1/64 scales the motion by a half or
a quarter, and the first 2 s fitted 0.26 and 0.30); the pulley's set screw slipping on a hot
shaft; a joint in a coil's path (four wiring faults were found during bring-up: the switch's path and
the encoder's channel B open on the copper-tape board, and twice a motor lead, the motor buzzing
one way). *Fix in the firmware:* every `h` after
the first prints how far the cart was from where the steps put it, and `p` is a drive test: a
stroke each way at 60, 80, 100 and 120 % of the run's acceleration, a homing after each. *Check:*
`p` loses no steps (DESIGN.md, "First power-on"), and after `h` the cart stands 234 mm from where
the switch clicked.

*The first test of the new firmware (2026-12-03, evening).* Vref at about 0.9 V (the owner's
meter), the firmware above. `h` stepped its whole 488 mm stroke and found no switch. Jogged from
the host in 10 mm moves at 50 mm/s, 2000 mm commanded towards −x and then 2100 mm towards +x, the
switch never read pressed and the pendulum's encoder did not move one count; the owner saw the
motor turn "very slowly, barely". That rules the microstep jumper out as the whole cause: at 1/64,
the smallest scale the driver has (a quarter), 1906 mm commanded crosses the whole travel. At jog
speed a stepper with both phases driven either steps or holds, so a phase is missing: a coil's
path open or the coils paired wrongly at the plug (two motor-lead faults were found before), or a
dead output in the driver (the motor's leads were pulled while it was wired up). Not yet checked:
that the switch reads pressed by hand. *Check, power off:* at the motor's plug two pairs of pins
read the same few ohms and nothing across pairs; each pair lands on 1A/1B and 2A/2B; then another
driver. With the motor on (after any jog) the cart must not move under a firm push.

*The first run after the owner's repair (same evening; what he repaired is not known).* Jogs
moved the pendulum by degrees again. `r`: for the first 0.6 s the cart delivered about 0.8 of the
commanded motion (a real stroke, to 478 mm/s); from 0.9 s on, nothing: the pendulum coasted down
at the pivot's friction rate (1.5 deg a half swing, 1.7 by the `f` test's 1.14 mN m), and the
controller's later kicks from rest moved it by not one count. Minutes later jogs still did
nothing, before and after `o` (the driver's enable taken high, then low): so not a stall, which
picks up again at the next reversal, and not the TMC2209's short-circuit latch, which an enable
cycle clears. The drive dies in the first hard stroke and stays dead until what he did is done
again: a joint that opens (a motor lead, twice before), or the supply. *Check, with the motor
dead:* 19 V across C1; the motor energised (after a jog) limp or humming; and what the repair was.

*From the design side (2026-12-04, at the desk).* The pulley's set screw sits on the tip of this
motor's shaft (Q1), which fits all three tests; two motors carry its label, one with half the force
at this Vref (Q3); a TMC2209 can switch a coil off until it is re-enabled (Q12). The firmware now
stops a run whose kick leaves no swing, `d` measures whether the cart follows, and the driver is
re-armed before every homing and run (Q13, Q12). The ordered checks are in "Bench procedure for
P18", below. Still open.

**P19. `s` let the cart coast.** (2026-12-03, from the same telemetry.) After the first `s` the
commanded position ran on from +17 to −86 mm in 3 s, after the second it ran 1.1 m, the board
still saying homed. The run sets the stepper's acceleration to each command, and the library's
`stopMove()` slows at the acceleration last set: between kicks that is next to nothing. With the
motor alive the cart would have gone slowly into an end stop. The soft-limit and sensor faults
stopped the same way. *Fix:* `halt()` sets the run's full acceleration before stopping (`s`, a
sensor fault); past the soft limit, 10 mm from the end stop, the steps stop at once and the cart
must be homed again, as on the limit switch. *Checked* on the board, the driver off: six runs
stopped at 6 to 55 mm/s with commands of 0.01 to 0.34 m/s², the count stood within 2.2 mm.

Two ideas of the owner's, for after `p` passes. Pumping harder when the swing stalls: the pump law
already does all the motor can, and past that a stepper gives less, not more. A weight at the
pendulum's tip (he has a steel ball): 40 g there would take the pivot friction's share of m g l
from 1.5 % to 0.6 %, which helps both the swing-up and the hunting, at the cost of two and a half
times the pendulum's pull on the cart; to be tuned with the ball's diameter and mass.

## Printing: audit and premortem

Before the first print the owner asked for a deep audit of the 3MF files and a premortem of the
prints: does any part need supports, do the settings make sense, how could a print fail? He
remembered the thrust stand, whose crank printed the walls of a hole over its bearing seat and
filled the seat with strands. Method: every extrusion of every part's G-code, whatever the slicer
calls it, was checked against the layer below with a check written for it (the vtol-plane audit's
method, now the gate's `air` check): each stretch over air is followed along its path (is it
anchored at its ends? did a line of its own layer go down beside it first?), and the layers where
it found something were drawn. The processes and filaments were compared key by key with the
installed slicer's own Kobra S1 presets, the projects read plate by plate, each part's height
measured against its first layer, and each fix tried on scratch slices before it was built in.

**The answer: no part needs supports. But six printed the thrust stand's fault, a hole's walls
laid in mid-air over a pocket (R1), and the gate could not see it (R2).** Both are fixed with the
rest below, and every file is re-sliced.

| | Finding | Fix | Status |
|---|---|---|---|
| R1 | **Walls laid in mid-air over pockets, as the thrust stand's crank failed, in six parts.** Where a hole runs up through a bridged ceiling, the slicer printed the hole's walls with nothing under them and nothing beside them yet. Worst: the hub's two arm screws, whose four loops each went down 10 mm above the floor of the socket the arm slides into. Also over the hub's nut pockets, the clamp's jaw-nut slots (0.3 mm of room over a 2.4 mm nut), the carriage plate's and the pivot bridge's M5 nut pockets (19 mm loops), the switch block's M5 counterbore and the motor mount's M3 counterbores: 29 runs that fail the rule in R2, and 1.1 m of wall laid in mid-air across all the parts. Cause: the process printed each outer wall first. It came from the VTOL project's preset, itself from an older Anycubic S1 preset; the installed slicer's own preset prints inner walls first. | Inner walls first and the precise wall off, as in the installed slicer's preset (`make_slicer_profiles.py`): a hole's walls now go down beside the bridge lines printed before them. Same grams, same times. The hub's socket is too deep for that alone (its holes' loops would hang 10 mm over the socket's floor), and the clamp's jaw-nut slots too tight for it (on its plate, turned, the loops round the jaw screws still lay 3.2 mm over the 0.3 mm of room above each nut): their holes now start over the socket or slot in two one-layer steps, a slot right across and then a square, so each layer bridges between held edges (`pendulum_hub`, `belt_clamp`). Tried and dropped: the slicer's own "partially bridged" hole bridging, which left loops crossing its slot, 11-20 mm long and held at one end. After: 134 mm of wall laid in mid-air across all the parts (from 1,087), all of it short, close to the layer below or anchored at both ends. | fixed, gated |
| R2 | **The gate could not see R1.** The `overhang` check rasterises the mesh, and there a ring of hole walls over a pocket is part of a ledge or a bridge inside its limits: a 1.4-2.8 mm ledge over the nut pockets and counterbores, a 20 mm bridge over the hub's socket. | New `air` check: every part's and every plate's G-code, line by line against the layer below (a plate turns its parts and prints them together, and its lines differ a little from the part's own file). Any line more than 3 mm from the layer below, whatever the slicer calls it, spans at most 34 mm between two anchors; no wall is laid in mid-air unless it runs at most 1 mm, stays within 1 mm of the layer below, is a stub of at most 3 mm held at one end, or bridges between two anchors. The old files fail it in all six parts (29 runs); the new ones pass: spans over air up to 31.8 mm (the idler windows), no line held at one end or none more than 2.2 mm out (the switch block's counterbore), and the longest wall laid in mid-air a 20 mm edge of the hub's first step, anchored at both ends. It adds about two minutes to the gate. | fixed, gated |
| R3 | **Bridged faces that are fits.** The idler mount prints upside down, so the edge each slider rests on is the last thing printed over its window: a 32 mm PETG bridge with 0.2 mm of room. Half a millimetre of sag, usual for PETG over that span, would jam the slider at mid-travel. The hub's arm socket the same way: its front face is a 20 mm bridge, 0.2 mm off the arm. | `BRIDGE_SAG`: room for 0.025 mm of sag per mm of span under each, the face on a layer boundary. The windows' lower edges sit 1.0 mm lower (the tension screws, threaded into the sliders, hold them at their height), the socket's front face 0.6 mm further out (the arm screws pull it onto the arm). | fixed |
| R4 | **The saddles had no room on the bars.** Their cheeks stood exactly 20.0 mm apart for the 20 mm top end bars; a printed gap comes out a little small. | `SADDLE_FIT`: 0.1 mm each side; the bolts pull the cheeks onto the bar. | fixed |
| R5 | **Slender parts without a brim.** The idler sleeve stands 26 mm tall on 33 mm² of first layer, the tip cap 26 mm on 367 mm², the magnet cap 16 mm on 186 mm²: levers the nozzle can pry off the bed. Only the three tallest parts had a brim. | A 5 mm brim on every part taller than the square root of its first layer's area (six; the gate's `bed` check holds the rule); the plates keep their 6 mm gap from the brims, and the brims 10 mm inside the bed. | fixed, gated |
| R6 | **Does any part need supports?** | No. The longest bridges are the idler windows' 32 mm (anchored at both ends; at most 34), and nothing held at one end or none lies more than 2.2 mm out from the layer below, in the parts' files or on the plates. Every part's first layer sits on the bed, and nothing starts in mid-air. | verified |
| R7 | **A two-material project selects filament 2 for PETG.** A PETG plate in the complete or the to-print project starts with `T1`. Sent with PLA mapped to filament 2 (or from a USB stick to a printer whose second spool is PLA), it prints the PETG plate in PLA at 255 °C, or the reverse. | `tracker.md` and `SLICING.md`: map filament 2 to the PETG spool when sending; the single-material plate files (`3mf/s1_<material>_plates/`) avoid the question. | check at print time |
| R8 | **Wet PETG** strings into the nut pockets and holes and bridges badly. | `tracker.md`: dry the spool first. | check at print time |
| R9 | **A warm chamber on the long PLA plates** (8.7 h for the second) softens PLA and can clog the nozzle. The PLA preset runs the S1's exhaust fan at 60 %. | `tracker.md`: open the lid if the chamber still warms. | check at print time |
| R10 | **Fits only a print shows.** The front flanges press onto their pulleys' bosses (12.0 mm on 12.0, a press fit by design), the motor pulley's D bore is 5.15 mm for the 5 mm shaft, the magnet cap's bore 8.1 mm for the 8 mm shaft, and each saddle must slide onto its bar. | `tracker.md`: test-fit each before assembly; ream or file rather than force. | check at print time |
| R11 | **One project per printer** (the owner's request): there were two complete projects, one per material. | `3mf/complete_project_kobra_s1.3mf`: every plate, PETG and PLA, in print order, with the to-print project's two filaments (1 PLA, 2 PETG) and each object's own settings (`make_projects.py`). `--verify` slices each plate of it and compares it with that plate's own G-code (grams, bed and nozzle temperatures); the gate audits it plate by plate. One difference, found on the way: in a two-filament project the slicer holds the PETG to the PLA's flow limit (8 mm³/s, not 10), so a PETG plate there prints the same lines about 9 % slower than its own file (6.6 h against 7.2 h for the belt drive): harmless, and `tracker.md` keeps the plates' own times. | done, gated |
| R12 | **The first carriage plate did not go on its blocks** (the owner, 2026-11-11: 106 g of PLA). The premortem asked how a print could fail, not whether a part fits the hardware it bolts to. The plate's SC8UU hole pattern (18 mm along the rod, 24 across, M4) is the catalogue's, never measured on his blocks (R13), and nothing on the plate shows which way it goes on: it is 150 x 160 mm, and its four hole groups sit almost as far apart one way as the other. In his photo the slots seem to run along a rod; on the machine they run across the rods. His old plate, photographed on the machine, has the same groups (about 18 along by 24 across, centred on the rods). His calipers then gave the blocks' holes 18.3 mm apart along the rod and 23.8 across (2026-11-11): the catalogue's within 0.3 mm, which the plate's 4.5 mm holes and +-8 mm slots take, so the hole pattern was not the fault. | Marks engraved 0.6 mm in the top face: a line over each rod and an arrow to the front edge (`carriage_plate`); `DESIGN.md`, assembly step 5, and `tracker.md` say which way it goes. To confirm: the printed plate turned 90 degrees from the photo. The plate is now drawn to the measured holes (`params.SC8UU`). | open: owner to check |
| R13 | **Hardware numbers never measured.** The measuring photos gave the frame, the rods' spacing and the belt; every other part of his hardware went into the design at catalogue sizes, and the premortem did not ask him to check them. Those a printed part depends on: the SC8UU's screw holes (`carriage_plate`: fixed along the rod; measured 2026-11-11, 18.3 x 23.8 mm), the SK8's rod height and the SC8UU's 11 mm (the plate's height, so where the clamp's jaw meets the belt), the KP08's 42 mm bolt spacing and 15 mm shaft height (`pivot_bridge`: fixed M5 holes; in his photo of the old plate its KP08 holes look nearer 39 mm apart, a photo's reading, not a measurement), and the limit-switch board's holes (measured: 20.25 x 19.83 mm PCB, 14.37 mm pitch; `switch_mount` has +-3 mm X-trim slots). Standard or adjustable enough: the NEMA 17 (`motor_mount`), the AS5600's pads (18-26 mm), the encoder's (28-32 mm). | `DESIGN.md`, "Measure first": each with what to measure. `tracker.md`: measure before printing the carriage plate and the pivot bridge, or print the part's first 2 mm (the slicer's cut tool, about 10 g) and lay it on the blocks. | open: owner to measure (SC8UU & endstop PCB done) |
| R14 | **The plate slides across the rods with every screw tightened** (the owner, 2026-11-11, the red plate on the right way round, four screws a block). The slots that take the rods' spacing (+-8 mm) leave it held across the rods only by the screws' clamp, and the screws never clamp it (R15): it went the full 8 mm forward, every screw against the back end of its slot. Clamped, it holds: the loads across the rods are small (the pendulum swings along them). | R15's fix. Then `DESIGN.md`, assembly step 5, and `tracker.md`: the plate centred (every screw mid-slot, each edge 23 mm past the nearer rod's centre), tightened crosswise while held. Now that the rods are measured, shorter slots (+-2 mm) would also stop it wandering: a change for the next print of the plate, if wanted. | check at assembly |
| R15 | **The M4 screws bottom out before they clamp the plate.** The counterbores were 4.2 mm deep in the 8 mm plate, so an M4 x 10 reaches 6.2 mm into the SC8UU, and its blind thread is shorter: the screw stops on the end of the thread with its head off the counterbore's floor. The old 6 mm plate's M4 x 10 went 4 mm deep and held. The `bolts` check took the block's holes as deep as any screw. | `carriage_plate`: 2 mm counterbores, so an M4 x 10 goes 4 mm into the block (the head stands 2 mm proud, clear of the bridge's flanges); `params.SC8UU["thread"]` = 4 until measured, and the `bolts` check fails a screw longer than a blind thread. For the red plate: `fixes/sc8uu_shims_pla.3mf` (`make_fixes.py`, also Plate 8 OPTION in `3mf/complete_project_kobra_s1.3mf`), twenty 2.4 mm shims, one under each head in its counterbore, leave 3.8 mm in the block. | fixed in the design; shims for the printed plate |
| R16 | **Multi-plate `.3mf` objects shifted off Plates 2, 4, and 5 in Anycubic Slicer Next GUI ("An object is laid over the boundary of the plate").** `make_projects.plate_grid()` spaced plates at `1.2 × printable_area` (`250 × 250 → 300 × 300 mm`), which matched Anycubic Slicer Next's CLI default when `--verify` ran headless with an empty datadir. In the GUI, however, Anycubic Slicer Next spaces Kobra S1 plates by `1.2 ×` the physical buildplate model (`262 × 274 → 314.4 × 328.8 mm`), shifting every non-first plate by `-14.4 mm/col` in X and `+28.8 mm/row` in Y — pushing `idler_pulley` (Plate 2), `pivot_bridge` (Plate 4), and `pendulum_arm` (Plate 5) past the bed boundary. | `make_projects.py`: set `PLATE_SIZE = (262.0, 274.0)` (`314.4 × 328.8 mm` grid), pass `--cur-bed-plate-width 262 --cur-bed-plate-depth 274` in `slice_plate()` so CLI `--verify` uses the exact GUI plate spacing, and extend `audit()` (run in `check_parts.py` on every CI push) to transform every object's actual mesh vertices + brim against `plate_grid()` and fail if any object lies outside `[1, 249] mm` or exceeds `printable_height`. Verified in headless Anycubic Slicer Next GUI (`Slice all`: 8/8 plates clean, 0 errors). | fixed, gated |

Checked and kept: the bed temperature is set for every plate type (PETG 75 °C, PLA 60 °C, the
textured PEI plate selected); PETG at 255 °C and at most 10 mm³/s, fan 40-90 %, off for the first
three layers; PLA 210 °C (220 °C first layer); 0.8 mm retraction, 1 mm wipe, 0.4 mm z-hop; bridges
at 30 mm/s and 90 % flow; 4 walls, 5 top and bottom layers, gyroid infill (25 % PLA, 35 % PETG);
no supports and no arc moves; every object labelled, so one failed part can be cancelled alone.
The other differences from the installed slicer's preset (thin-wall detection, monotonic solid
infill, 0.075 mm elephant-foot compensation among them) are the VTOL project's, proven on the
thrust stand.

## Origin switch (`−x`) premortem (`SW-1`–`SW-5`)

| | Finding | Fix | Status |
|---|---|---|---|
| SW-1 | **Thin wall between the M5 counterbore and M3 PCB slots** on `switch_mount` when adapted to the measured `20.25 × 19.83 mm` board (`14.37 mm` hole pitch). | `Ø 9.7 mm` M5 counterbore + `2.0 mm` outboard PCB offset leave `1.89 mm` nominal (`1.04 mm` minimum) solid wall between the counterbore and slots (`structure.py`). | fixed, gated |
| SW-2 | **Microswitch body crush at `−X_STOP`** if the carriage plate's edge reaches the switch housing at `−238.25 mm`. | Positioned with `1.55 mm` outboard gap at `−238.25 mm` hard stop and `±3.0 mm` X-trim slots for fine trip adjustment. | fixed, gated |
| SW-3 | **Through-hole JST & microswitch solder pins rocking** the PCB on a flat seat. | Separated open-ended `2.4 mm` relief slot clears the 3 switch legs and JST pins without compromising the `Ø 9.7 mm` M5 counterbore seat. | fixed, gated |
| SW-4 | **Homing runaway with a single switch** if `DIR_HIGH_MOVES_PLUS` is reversed (`+x` has no hardware switch). | `home()` under `SINGLE_SWITCH 1` uses a bounded move (`2 × CFG_X_SWITCH + 20 mm`) and accepts serial abort (`s`). | fixed |
| SW-5 | **Serial Monitor line endings (`\r`/`\n`) immediately aborting `home()`.** Sending `h` + Enter leaves `\r`/`\n` in the UART buffer; checking `if (Serial.available())` unconditionally aborted homing on the first iteration. | `home()` ignores `\r`, `\n`, and `' '` while still aborting immediately on `s` (or any non-whitespace character) in `firmware/pendulum/pendulum.ino`. | fixed |

## 2026-12-04 independent premortem (`Q1`–`Q24`)

Asked for with P18 open: a second look at the whole machine by someone who had not designed it,
most of it printed and built, the drive dying in the run. The gate checks the design against
itself, so this went looking for what the design takes on trust:

- every size the CAD takes for a bought part, against its maker's drawing ("The bought parts
  against their makers' drawings", below, with the sources);
- every print file as a mesh (is it one closed solid?), and every screw as a solid against every
  part, the holes it passes and the thread it ends in;
- the machine as it is built, with the optical encoder (`USE_ENCODER 1`), not the one drawn with
  the AS5600, which is the one the gate checked and weighed;
- P18 from the design side: mechanics, motor and driver, firmware (the stepper library's source,
  the interrupts' load from the disassembly);
- the copper-tape board ([pcb/README.md](pcb/README.md), section 6).

**Nothing in this section was run on the machine.** Every number is from a drawing, the CAD, the
simulation or the firmware's host test, and says which. What only the machine can answer is in
"Bench procedure for P18".

Before any change: the gate 12/12; the firmware's host test passing (9000 control periods of 3
runs replayed, 16 free swings); the Nano build 28,040 of 30,720 bytes (encoder, one switch) and
30,542 (AS5600, two switches). After: the gate 12/12 with the rules below added to its checks;
the host test passing with 12 simulated kicks added; 28,034 and 30,564 bytes.

Severity: BLOCKER stops the machine working; HIGH probably does; MEDIUM costs a reprint, an
evening or accuracy; LOW is a nuisance.

| | Severity | Finding, and the evidence | Status |
|---|---|---|---|
| Q1 | BLOCKER for the drive | **The motor pulley's set screw sits on the tip of the motor's shaft.** The design took the usual 24 mm shaft and put the screw 12.5 mm from the pulley's back face. The sheet for the motor's label (42HB34F08AB-01) gives 20 ±1 mm from the face, and the plate and the gap take 8 of them: the shaft ends 12 mm inside the pulley (11 to 13), the 3 mm screw spans 11 to 14. It bears on the tip's edge or on nothing. The D bore is drawn 0.15 mm loose and is PETG on a warm shaft: what takes up that play and keeps the pulley from walking is the screw. A pulley that grips after the screw is tightened and lets go in the first hard strokes is what P18's third test looks like ("P18 from the design side"). | FIXED in `scripts/params.py` (`NEMA17`: shaft 20 ±1, flat 15) and `scripts/structure.py` (`set_screw_z`: the screw 4 mm or more from the tip of the shortest shaft, 7.0 mm from the back face; its nut drops in from the back face); the gate's `belt` check now holds it (`set_screw_faults`). OWNER: measure the shaft (tracker.md), then print `motor_pulley` and one `pulley_flange` again (`3mf/to_print_kobra_s1.3mf`, bed 1) |
| Q2 | HIGH | **The KP08s' feet take M4, and the bridge was drawn for M5.** Their maker's table: bolt holes `s1` 4.8 mm, for M4. The bridge had 5.5 mm holes, M5 × 16 and M5 nut pockets; the vitamin drew slots 6.5 mm wide, so the gate saw nothing. Blocks sold as KP08 come 15 mm and 18 mm high ([NopSCADlib](https://github.com/nophead/NopSCADlib/blob/master/vitamins/pillow_blocks.scad) lists both, with M4 too): the height needs his calipers as well. (The pivot is assembled, so he has got round it; how is not known.) | FIXED in `params.KP08` (`hole` 4.8, `bolt` M4), `structure.pivot_bridge` (4.5 mm holes, M4 nut pockets), `vitamins.kp08` (round holes), `hardware.py`, BOM (4 × M4 × 16); the gate's `bolts` check now fails a screw that does not pass the hole of the part it holds. OWNER: the printed bridge is kept (rework below); measure the holes and the height |
| Q3 | HIGH | **Two different motors carry the label 42HB34F08AB.** The -01 sheet: 0.84 A, 5.75 Ω, 9.3 mH, 2.8 kg cm. Olimex's SM-42HB34F08AB: 1.33 A, 2.2 Ω, 2.5 mH, 22 N cm. On the model the first gives 9.1 N at the cart at 1.0 A and 19 V; the second 4.6 N at that Vref, less than a run asks for (up to 5.1 N on the 48 runs), and 6.9 N at 1.5 A, which would do. `params.MOTOR` is the first, within its class. That the motor ran hot at 1.5 A fits the first (12.9 W in its windings against 4.9 W), no more than that. | OWNER: one coil's resistance, motor unplugged (5.8 Ω or 2.2 Ω). If 2.2: set `MOTOR`, `NEMA17["torque"]` and `DRIVE` in `params.py` to that sheet and run `build_all.py`; the gate's `sim` check then says whether the controller still has its force |
| Q4 | MEDIUM | **The motor's four screws may stop on the end of its threads before they clamp it.** The sheet: M3, 4 mm deep. An M3 × 8 through the 7 mm plate with heads sunk 3.2 mm reaches 4.2 mm. A motor that is not clamped rocks under the belt's 30 N. | FIXED in `structure.py` (`CB_MOTOR` 2.8: the screws reach 3.8 mm, the heads stand 0.2 mm proud, 0.8 mm from the pulley's flange) and the gate (`bolts`: thread depths from `params`, 0.2 mm spare; `belt`: the heads' room). OWNER: the printed mount is kept (rework below); measure the thread |
| Q5 | MEDIUM | **The cart is 0.16 kg heavier than the model had it.** The model weighed the AS5600's 4 g board, never the encoder that is fitted (100 g by its maker), and took the SC8UUs at 40 g (56 g each by Samick) and the KP08s at 65 g (70 g). Moving mass 0.90 → 1.05 kg. Same controller, simulated: all 48 runs still pass, the force in hand falls from 0.84 to 0.30 N. On 3400 random runs it was not tuned on (seeds 777, 999, 4242: 1000 each; 31337: 400) it passes 3387 where it passed 3392 with the old masses: nine never get up (four with the old weights), two cross the 80 % line of the motor's curve by under 0.1 N (none), two end with the cart too far or the pendulum down (four). | FIXED in `params.py` (`SC8UU`, `KP08`, `LPD3806` masses, `MASS_VITAMINS_CART`) and `sim.mass_model`; `sim.json`, `config.h` and DESIGN.md follow. The controller is not retuned: `p` on the machine comes first (AGENTS.md), and "Left open" says when |
| Q6 | MEDIUM | **The gate checked a machine that is not the one built.** Its clash check left the encoder and its coupler out, its mass model and BOM took the AS5600, and nothing tied the firmware's `USE_ENCODER` to the CAD. | FIXED: `params.SENSOR` (`"encoder"`) is the sensor on the machine; `check_parts.all_solids` and `check_clash` take it (55 solids, the other sensor's parts checked too), `sim.mass_model`, `make_bom.py` and `make_to_print.py` follow it, the `bolts` check takes its four screws (`hardware.option_bolts`) and the `firmware` check fails when `USE_ENCODER` disagrees |
| Q7 | MEDIUM | **The encoder's own friction is above the pivot's goal.** Its maker gives a starting torque of up to 1.5 mN m; the goal for the whole pivot is 0.5 and the `f` test read 1.14. Freeing the KP08s (P16) cannot get below what the encoder takes. Its shaft is rated for 10 N across: a coupler forced onto shafts out of line loads it and adds drag. | OWNER: fit the coupler with the KP08s' bolts loose, then tighten them with the shaft turning; `f` with the coupler on and with it off tells the encoder's share. If the hunting matters (about 1.4° and 27 mm at 1.14 mN m, simulated), the AS5600 is the frictionless one. `params.LPD3806` records the figure |
| Q8 | MEDIUM | **The tray's two M5 × 10 stop on the slot's floor.** Their heads were sunk 2.8 mm into the tray's 4.8 mm wall: the screw reaches 8 mm into a slot taken as 6 mm deep (not measured). The gate had no depth for a slot. | FIXED in `structure.electronics_tray` (heads on the wall's face: 5.2 mm in), `params.SLOT_DEPTH`, `SLOT_LIP`, `TNUT_T` and the gate's `bolts` check (a T-nut screw takes most of the nut and stops short of the floor). For the printed tray: `fixes/tray_spacers_pla.3mf` (`make_fixes.py`), or M5 × 8. OWNER: measure the slot |
| Q9 | LOW | **`cable_clip` was two bodies.** Its loop rested on its base along one line (a cylinder on a plane): two solids in the print file, joined in the print by one bead of plastic at best. | FIXED in `structure.cable_clip` (`CLIP_SINK`: the loop 1 mm into the base); the gate's `parts` check now fails a print file that is not one closed solid |
| Q10 | LOW | **`switch_mount`'s key met its bolt hole in two knife edges** (the key as wide as the hole): an edge shared by four faces, which a slicer may close either way. | FIXED in `structure.switch_mount` (the key ends 1 mm short of the bolt), before the part is printed; same gate rule |
| Q11 | MEDIUM | **The switch block's T-nut has to get into a slot that is closed off.** It sits in the −x end bar's top slot between the two SK8s, whose own nuts are in that slot: a slide-in nut does not pass them. | OWNER: a drop-in (roll-in) nut; or take that SK8's two screws out, slide its nuts along, put the block's nut in and re-check that the cart runs free end to end (P13). On the tracker's list |
| Q12 | HIGH | **A TMC2209 can switch a coil off and stay off.** Its data sheet (rev. 1.09, 6.5, 15.2): in StealthChop, the mode a carrier starts in, "a motor stall or a sudden change in the motor velocity may lead to the driver detecting a short circuit or to a state of automatic current regulation, from which it cannot recover"; the bridge stays off until the driver is disabled and enabled again. The firmware enabled it once and never again. (P18's third test cycled the enable by hand and the drive stayed dead: so this was not all of it, unless the enable does not reach the driver; the bench procedure asks.) | FIXED in `pendulum.ino` (`motorOn`: before every homing and every run the enable goes high for 5 ms, then low, and the motor stands 150 ms). OWNER: SpreadCycle from the start (pcb/README.md, `JP_MS3`), and `DIAG` with a meter when it is dead |
| Q13 | MEDIUM | **The firmware could not tell a dead drive from a live one.** A stepper has no feedback; in P18's third run the controller went on kicking a drive that had died. The pendulum is the cart's accelerometer: a kick from rest leaves it swinging 6.5° wide (simulated; 4.5° or more at any pivot friction to 2.5 mN m). | FIXED: `KickCheck` in `controller.h` (under 0.3 of that swing 0.6 s after a kick began: `FAULT: a kick, and no swing: the cart is not moving (d)`), checked by `controller_test.cpp` on 12 simulated kicks (a cart giving 0.7 of the kick or more passes, one giving a fifth or none stops) and on the replayed runs; `d` now needs only `c`, nudges the cart 20 mm and prints the swing beside what a cart that follows gives (3.2–5.0°) |
| Q14 | MEDIUM | **Heat at the motor, and PETG on it.** At 1.0 A peak the -01 winding turns 5.7 W into heat for as long as the driver is on. An estimate, not a measurement: a 34 mm NEMA 17 standing free rises some 50 °C on that. The mount's plate and the pulley's bore are PETG, which creeps from about 70 °C. | OWNER: the motor's case after ten minutes of `r` (a thermometer; or a finger, which can stay on 50 °C and not on 60). Hotter than that: `o` whenever it stands idle, and a fan on it |
| Q15 | LOW | **The belt is taken 5.6 mm thick; an HTD 8M is 6.0 by the catalogue** (5.6 is the GT2 and CTD belts'). The clamp's jaw takes 5.0 to 6.2. The pulleys' grooves are one 3.02 mm arc, wider than the standard groove: as drawn the tooth sits with 0.34 mm of play each side; printed 0.25 mm tight a side it rides 0.13 mm high (computed). | No change. OWNER: the belt's thickness; the printed pulley's diameter over its teeth (49.6 ±0.2) and the belt lying in its grooves (tracker.md) |
| Q16 | LOW | **A KP08's insert has two set screws; the printed shaft has one flat.** The second screw bears on the round of a PLA shaft and pushes it off-centre. | DESIGN.md, assembly step 8: tighten the one on the flat; the other only until it touches |
| Q17 | MEDIUM | **The printed board's weak point is mechanical, not electrical.** Tracks and creepage are ample (every strip at least twice the IPC-2221 width for its current, 30 mW at most in one). What fails is a header held by its solder on foil alone: so the four joints that opened. | FIXED in `scripts/make_pcb.py` (`copper_check` in the DRC). OWNER: [pcb/README.md](pcb/README.md), section 6, `PCB-8`–`PCB-16`: glue the headers, wire along the motor and supply strips, solder the microstep links |
| Q18 | LOW | **The AS5600 wants the shaft within 0.25 mm of its centre**, not "about 0.5" (ams, for a 6 mm magnet). | FIXED in `params.AS5600` (`axis_tol`), DESIGN.md and the tracker (only if the AS5600 is fitted) |
| Q19 | LOW | **`tracker.md` said "to print" for every plate** of a machine that is built. `make_tracker.py` opened the file for writing before it read the Status column back from it: every rebuild wiped the one column that is his to edit. | FIXED in `scripts/make_tracker.py` (`main`: read, then write). The column is set from `make_to_print.py`'s list of what he has (its note said all but `switch_mount`): his to correct |
| Q20 | LOW | **The stepper library was not pinned.** A build took the newest FastAccelStepper, and one firmware variant has 156 bytes of flash left. | FIXED in `firmware/platformio.ini` (2.0.2, the version built and read here) |
| Q21 | — | **Checked and as designed:** the SK8 and SC8UU, the pulleys' pitch and outside diameters, the encoder's body and shaft, the AS5600's air gap, the tensioner's travel, the interrupts' load, the belt's resonance, braking into the supply (below). | — |
| Q22 | LOW | **The encoder takes two screws, not three, and M3 × 8, not × 6.** Its lowest hole is level with the bridge's top face, which is in that screw's way; through the 5 mm tower an M3 × 6 holds by two threads. | FIXED in `hardware.option_bolts`, the BOM and DESIGN.md |
| Q23 | LOW | **The idler saddle has two M5, and the text said four** (from when the bar was taken as a 2040 with two slots). Two are enough: the belt pulls the outer cheek onto the bar. | FIXED in DESIGN.md |
| Q24 | LOW | **`clamp_jaw`'s file held two loose slivers**, 0.02 mm thick, at its ends. The slicer dropped them (same grams). | FIXED in `structure.clamp_jaw`; same gate rule as Q9 |

### The bought parts against their makers' drawings

| Part | The design takes | Its maker's table | Result |
|---|---|---|---|
| SC8UU | 34 × 30 × 22 mm, axis 11 under the top face, holes 18.3 × 23.8 (his calipers), M4 | Samick: W 34, L 30, H 22, h 11, K 18, J 24, M4, 56 g ([bearingsize.info](https://bearingsize.info/catalogue-online/linear-bearings/bearing-sc8uu-samick-obj177997.html)) | as designed; its weight was 40 g (Q5). The thread's depth is not in the table: to measure |
| SK8 | axis 20 above its foot, 42 wide, 14 along the rod, 32.8 high, 5.5 mm holes 32 apart | the same ([xemstudio.com](https://www.xemstudio.com/objects/sk-shaft-supports/), from the maker's table) | as designed |
| KP08 | axis 15, holes 42 apart, **M5**, 65 g | Mädler: h 15, e 42, **s1 4.8 mm (M4)**, a 55, w 29, 70 g ([maedlernorthamerica.com](https://maedlernorthamerica.com/partshop/ball-pillow-block-bearing-kp-08-bore-8mm-material-zinc-die-cast-pn-62560800/)) | Q2 |
| NEMA 17, label 42HB34F08AB | 42.3 square, holes 31, boss 22 × 2, shaft 5 with a flat 4.5 across; **shaft 24**; threads as deep as any screw | 42HB34F08AB-01: the same, but **shaft 20 ±1**, flat 15 long, **M3 4 deep**, 34 long, 0.84 A, 5.75 Ω ([Kjell & Company](https://www.kjell.com/globalassets/mediaassets/735026_90776_datasheet.pdf)); SM-42HB34F08AB: 1.33 A, 2.2 Ω, shaft 21 ([Olimex](https://www.olimex.com/Products/Robot-CNC-Parts/StepperMotors/SM-42HB34F08AB/)) | Q1, Q3, Q4 |
| HTD 8M, 20 teeth | pitch Ø 50.93, outside Ø 49.56; belt 5.6 thick, teeth 3.38 | 50.93 and 49.56; belt 6.0 high, teeth 3.4 (Pfeifer: [pulleys](https://www.pfeiferindustries.com/documents/(8mm%20HTD)%20Timing%20Belt%20Pulley%20PD%20and%20OD.pdf), [belts](https://www.pfeiferindustries.com/documents/Timing%20Belt%20Tooth%20Profiles%20and%20Pitches.pdf)) | pulleys as designed; the belt's thickness: Q15 |
| 600 P/R encoder (LPD3806) | 38 mm body, 6 × 13 shaft, 20 × 5 boss, M3 on a 28–32 circle; no weight, no friction | 38–39 mm, 6 × 13, boss 20 × 4.85, M3; 100 g, starting torque to 1.5 mN m, 10 N across the shaft ([maker's listing](https://www.made-in-china.com/showroom/jn-syjm/product-detailtsLnXSdoEaWV/China-Lpd3806-600bm-G5-24c-Ab-Two-Phase-5-24V-600-Pulses-Incremental-Optical-Rotary-Encoder.html), [DFRobot](https://wiki.dfrobot.com/Incremental_Photoelectric_Rotary_Encoder_-_400P_R_SKU__SEN0230)) | it fits; Q5, Q7, Q22 |
| AS5600 | air gap 1.5, the shaft on the chip "within about 0.5" | gap 0.5–3 mm, within 0.25 mm for a 6 mm magnet ([ams](https://files.seeedstudio.com/wiki/Grove-12-bit-Magnetic-Rotary-Position-Sensor-AS5600/res/Magnetic%20Rotary%20Position%20Sensor%20AS5600%20Datasheet.pdf)) | the gap as designed; Q18 |
| TMC2209 | MS1 and MS2 high: 1/16; the `MS3` position: `SPREAD` | 1/16 as taken; on BIGTREETECH's V1.2 that position is `PDN` and `SPREAD` is a solder link ([data sheet](https://media.githubusercontent.com/media/slimcdk/esphome-custom-components/master/esphome/components/tmc2209/docs/TMC2209_datasheet_rev1.09.pdf), [schematic](https://github.com/bigtreetech/BIGTREETECH-TMC2209-V1.2)) | Q12; pcb/README.md says which |
| Limit-switch board; the frame's slot and T-nuts | his calipers for the board and the slot's 5.9 mm; the lever's click 5.5, the slot 6 deep with a 2 mm lip, nuts 4 thick | no drawing: neither maker is known | to measure (tracker.md) |

Every size in this table that he has not measured is in `tracker.md`, "Measure before printing"
(`scripts/make_tracker.py`), with the parameter it goes into.

Also checked, and kept (Q21; estimates and readings of the code, not measurements). *The
tensioner:* its sliders travel ±10 mm; the belt's length tolerance, a tape's error on the frame's
length and pulleys printed 0.2 mm small need about ±3. *The interrupts* (from the Nano build's
disassembly): the encoder's takes about 250 processor cycles (16 µs), the stepper library's at
most 182; stacked, about 32 µs, where the fastest steps of a run (14 kHz) come 71 µs apart: no
encoder count is lost. *Resonance:* the cart on the belt as a spring sits above 100 Hz, the
control's fastest pole at 5 Hz; the rotor's own resonance (about 20 Hz with the cart's mass on
it) is crossed near 16 mm/s, where the driver microsteps. *Braking:* a braking cart returns at
most about 1 W to the supply while the windings turn 5.7 W into heat, so the 19 V does not rise.
*The force:* the 48 runs need 5.1 N at most and stay inside the 80 % of the motor's curve the
design relies on, with less in hand than before (Q5). *Thin walls* (every layer of every print
file, opened by 0.4 mm): none under 0.8 mm, two perimeters, in the three parts still to print; in
the printed ones only the coupler's two flexures, 0.8 mm by design, and a feather edge at each
end of the clamp jaw's toothed ridge.

### P18 from the design side

P18 is still open: only the bench closes it. What the design can say, most likely first (an
analysis, not a diagnosis):

1. **The pulley on the shaft (Q1).** All three tests fit a pulley that turns on its shaft. It
   grips while the set screw's edge still bites, lets go under hard reversals (the first run: a
   quarter of the motion, then a tenth, then none), and stays loose until someone tightens it,
   which would be "the owner's repair" before the third (0.8 of the motion for 0.6 s, then
   nothing, and still nothing minutes later, enable cycled or not). In the second the cart did
   not move one count over 2 m of jogs while he saw the motor turn "very slowly, barely": a
   healthy motor turns 22° for each 10 mm jog, a third of a turn a second. P18 read that as a
   missing phase; a shaft turning in its pulley looks the same from the cart. It does not fit if
   the shaft itself stood or only twitched: steps 8 and 17 below tell the two apart.
2. **The winding (Q3).** The 1.33 A motor at Vref 1.0 V has half the force: it loses steps in
   every hard stroke (the first test). It cannot explain a drive dead at jog speed.
3. **The driver's latch (Q12).** One coil off after a stall: the motor buzzes and barely
   turns. The third test's enable cycle should have cleared it.
4. **A joint (Q17).** Four have opened already; a motor strip's joint that opens when the header
   is nudged is a phase that comes and goes.
5. **The supply.** A laptop brick that trips stays off until unplugged; 19 V across `C1` tells.

Ruled out at the desk: the step timing and the interrupts' load, the belt's resonance, braking
into the supply, and a plain lack of force (Q21, Q5).

What the firmware now does about it: it stops a run whose kick leaves no swing instead of
kicking on (Q13); `d` gives a number for "does the cart follow" without homing; the driver is
re-armed before every homing and run (Q12). None of it has run on the machine.

### Bench procedure for P18

In this order: each step is cheaper than the next, and rules one cause in or out. Write down what
each shows.

**Power off.**

1. *The winding.* Motor unplugged: the resistance of each coil at its plug. Two pairs of pins
   read the same and nothing reads across pairs or to the motor's case. About 5.8 Ω: the motor
   the design counts on. About 2.2 Ω: the other (Q3).
2. *The coils' paths.* Motor plugged in, the driver in its socket: the same resistance, within
   0.3 Ω, between the socket's `2B` and `2A` pins and between `1A` and `1B`. More, or a reading
   that jumps when the motor's plug is nudged: a joint (`PCB-10`).
3. *The pulley.* The calipers' depth rod down the pulley's bore from its front face to the
   shaft's tip. The set screw's hole is 12.5 mm down: a tip at 12.5 mm or deeper has no shaft
   under the screw. With the pulley's back flange 1 mm off the mount's plate the shaft is 33 mm
   less the reading: 13 mm down is the sheet's 20 mm shaft (Q1), 9 mm the 24 mm one the pulley
   was drawn for. Leave the set screw in: out, its nut can move in its slot and is out of reach.
4. *The motor's screws.* Try to rock the motor in its mount; look for a gap under a screw's head
   (Q4).
5. *The board:* `PCB-11` and `PCB-13` (continuity of the grounds and the logic supply; no bridge
   to `VMOT`).

**Power on, nothing moving.**

6. 19 V across `C1`; 4.6 to 5.0 V between the driver's `VDD` (`VIO`) and `GND` pins; Vref 1.00 V
   on a TMC2209 with the 5.8 Ω motor.
7. `i`: the switch reads ok, and PRESSED by hand. `m`: the encoder's counts follow the pendulum.
8. `+` (a jog energises the motor), then push the cart with one finger, a few hundred grams. It
   stands: the drive holds. It gives in jumps of 3.2 mm (four full steps) under that little: the
   motor is weak, so current or winding (a hard push always wins: a TMC2209 holds with reduced
   current). It gives smoothly or scraping while the motor holds: the pulley turns on the shaft
   (Q1). It rolls freely: the motor is not powered (driver, enable, supply or a joint).
9. `o`, then push again: now it must roll freely. If it still holds, the enable does not reach
   the driver, and the firmware cannot re-arm it (Q12).
10. *The cart's friction*, motor off (`o`): a thread from the cart over the end bar with a bag on
    it, filled until the cart, once started, keeps moving. Its weight is the friction: the model
    has 1.8 N (180 g), and the unpowered motor adds its own drag (taken as 0.5 to 0.9 N, usual
    for its size): about 250 g in all. Over 350 g: the rods (P13), the idler's sleeve (P2) or the
    belt's tension.

**Tests, in this order.**

11. `c` (pendulum hanging still), then `d`: `nudge swing` inside the range it prints (3.2 to
    5.0°). Under half the lower figure: the cart does not follow even a short, slow move; go to
    step 15.
12. `h`: it homes; the ruler says 234 mm from the switch's click to the middle (half or a quarter
    or twice: the microstep links, `PCB-12`).
13. `p`: `steps lost: 0.0 mm` after each of the four strokes. Lost at 100 % or below with the
    5.8 Ω motor and Vref at 1.00 V: SpreadCycle (Q12), then the pulley (Q1).
14. `f`, then `t` and `r`, the telemetry saved. If it stops with `FAULT: a kick, and no swing`,
    the drive has died: touch nothing and go on to step 15.

**With the drive dead** (no power cycle, no hand on the wiring until it is measured):

15. 19 V across `C1`? No: the supply has tripped.
16. 5 V between the driver's `VDD` and `GND` pins? No: `PCB-11`.
17. `+`, then push the cart. It holds: the motor has its torque and the fault is after it, so
    look down the pulley's bore from the front with a torch while jogging: does the shaft's tip
    turn while the pulley stands (Q1)?
18. It does not hold: the driver's `EN` pin (0 V after a jog?), then its `DIAG` pin. `DIAG` high:
    the driver has switched itself off; `o`, then `+`: if that brings it back, it is the latch
    (Q12), and SpreadCycle is the cure.
19. `EN` and `DIAG` low and no torque: power off and repeat step 2. An open pair is a joint or the
    plug (`PCB-10`).
20. All of it in order: another driver. And write down what brought it back.

After the drive holds through `p` and a run: the motor's temperature (Q14), the `f` test with
and without the coupler (Q7), and P3, P9–P16's checks as before.

### Printed parts: keep with a rework, or print again

| Part | As printed | Keep it with | Print again? |
|---|---|---|---|
| `motor_pulley`, and the front flange glued to it | the set screw 12.5 mm from the back face, on the shaft's tip (Q1) | nothing that lasts: a new hole further back has no nut slot, and a thread cut in PETG creeps on a warm shaft | **yes**, with one `pulley_flange`: `3mf/to_print_kobra_s1.3mf`, bed 1 (32 g, 1.5 h). Measure the shaft first |
| `pivot_bridge` | 5.5 mm holes and M5 nut pockets for the KP08s (Q2) | M4 × 16 and M4 nuts: an M4 nut turns in an M5 pocket, so hold it with pliers while tightening, or fix it with a drop of CA. Or drill the KP08s' feet to 5.2 mm (zinc, a hand drill) and keep the M5s | no |
| `motor_mount` | the screws' heads sunk 3.2 mm (Q4) | check that the motor is clamped (step 4). If the screws stop first: file half a millimetre off each tip | no |
| `electronics_tray` | its M5 heads sunk 2.8 mm (Q8) | a ring under each head: `fixes/tray_spacers_pla.3mf` (four, 0.5 g, 3 minutes); or M5 × 8 | no |
| `cable_clip` × 3 | the loop on its base along a line (Q9) | a drop of CA where the loop meets the base, if one comes off | no |
| `carriage_plate` (the red one) | 4.2 mm counterbores (R15) | the shims, as before | no |
| `coupler` | 1.1 to 1.7 mm of PETG over each nut, two 0.8 mm flexures | its two set screws snug, no more (some 70 N of screw force breaks the wall over a nut, by a bending estimate); never lever on the encoder with it | no |
| `pivot_shaft` in the KP08s | one flat, two set screws a block (Q16) | the screw on the flat tight, the other only touching | no |
| `clamp_jaw` | two slivers in its file that the slicer dropped (Q24) | nothing | no |

Still to print: `switch_mount` (bed 2 of the same project, 13 g, 0.6 h), after the tracker's
measurements for it (Q11).

### What the gate holds now

Still twelve checks. The new rules for the closed solids, the set screw, the KP08s' bolts, the
motor's screws and the tray's each failed on the design as it was, when tried. `parts`: every print
file is one closed solid (Q9, Q10, Q24). `clash`: the machine with the sensor that is fitted, and
the other sensor's parts (Q6). `belt`: the motor's shaft, at both ends of its sheet's tolerance,
goes 10 mm or more into the pulley; the set screw sits on the flat with its whole end, 2.5 mm or
more from the tip; the motor's screw heads keep 0.7 mm from the flange (Q1, Q4). `bolts`: a
T-nut screw takes most of the nut and stops short of the slot's floor; a screw into a bought
part's blind thread stops short of its end, the depth from `params`; a screw passes the hole of
the bought part it holds; the fitted sensor's screws (Q2, Q4, Q8, Q22). `firmware`:
`USE_ENCODER` agrees with `params.SENSOR`; the kick check on simulated kicks (Q6, Q13).
`make_pcb.py`'s DRC: the copper against each net's current (Q17).

### Left open

- **P18**, until the bench procedure has been run.
- **The measurements** in `tracker.md`, "Measure before printing": each is a catalogue figure
  until then. The motor's shaft comes first: the new pulley is drawn for the sheet's 20 mm.
- **The controller is not retuned** for the heavier cart (Q5): it passes the gate with 0.30 N in
  hand, and AGENTS.md's rule is that `p` passes on the machine before the controller is touched.
  If `p` loses steps at 100 % with the drive otherwise healthy, or once the cart's friction is
  measured (step 10): `tune_controller.py`, which now weighs the real cart (a lower
  `DRIVE["safety"]` asks it for more force in hand), then `check_unseen.py`.
- **`pcb/`'s files were not regenerated**: the board's geometry is unchanged, only the DRC grew.
- **The renders** were re-captured (`scripts/capture.py`, headless Chrome on Linux), all but
  `11_labelled.png`: in the new capture two of its labels lay on top of each other, and at its
  scale the changed holes do not show, so the old picture is kept.
- **The viewer did not draw the encoder's two screws or the coupler's** (it drew every screw in
  `assembly.json` with the AS5600). Closed the same day with the viewer's move to the shared viewer
  standard: `make_viewer.py` passes `hardware.option_bolts()` and `params.SENSOR`, and the viewer
  starts on the fitted sensor and switches both sets of screws with its sensor switch. Its gate
  pills and counts now come from `viewer/gate.json`, which the gate writes; they were typed in.
- **G-code:** the files changed here were sliced with Anycubic Slicer Next 2.0.0.7 on Linux; of
  the rest, all but one plate (`pla_1_carriage_plate`, already 2.0.0.7) with 2.0.0.3 (SLICING.md).
