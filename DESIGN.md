# Design

Every number here comes from `scripts/params.py` (geometry) and `parts/sim.json` (dynamics); the
gate (`scripts/check_parts.py`) checks them. Coordinates: x along the rails (+x = idler end, −x =
motor end), y from the front (−) to the back (+), z up from the desk; origin at the centre of the
frame's footprint.

## Key numbers

| | |
|---|---|
| Frame (yours) | 686 × 193 × 319 mm high (your tape and photos), all of 25.5 mm square profile, one slot a face (your calipers) |
| Rails (yours) | 2 × 8 mm rods (675 mm or longer) on SK8 supports, 114 mm apart (calipers), axes 339 mm above the desk |
| Carriage | 4 × SC8UU under a 150 × 160 × 8 mm printed plate; 1.05 kg moving, belt, spinning parts and the optical encoder included |
| Travel | ±238 mm to the bumpers (477 mm), −x origin switch trips at −234, firmware keeps to ±228 |
| Belt | yours: HTD 8M, 20 mm, a closed loop of 175 teeth (1400 mm: your count, and its stamp); both pulleys 20 teeth (pitch Ø 50.93 mm, 160 mm per turn), axles 242 mm up, 620 mm apart |
| Belt length | the axles' spacing follows `BELT_TEETH`; the tensioner then takes 1380–1420 mm (±2.5 teeth); a loop over about 1480 mm (185 teeth) cannot fit inside the end frames |
| Motor | your NEMA 17 (34 mm, 0.8 A a phase; a coil's resistance to confirm which of two it is) at 1.0 A peak and 19 V: 9.0 N at the cart up to 0.6 m/s, 6.8 N at 0.8 (torque-speed model), 80 % of it relied on; 20.0 steps/mm at 1/16 microstep |
| Friction | rails 0.8 N, belt 0.3 N, greased idler 0.7 N at 15 N belt tension: 1.8 N at the cart; pivot: goal 0.5 mN m |
| Pivot | printed 7.9 × 115 mm PLA shaft (a flat for the set screws) in 2 × KP08, 70 mm apart, axis 385 mm up; the arm turns 8 mm in front of the frame |
| Pendulum | 20 × 10 mm PLA arm, 300 mm from the axis to the tip; 75 g turning (the encoder's coupler on the shaft), CG 103 mm out, 1.71 × 10⁻³ kg m² about the axis |
| Sensor | a 600 P/R optical encoder on a printed coupler (the one fitted: `params.SENSOR`), or an AS5600 (12 bit) with a diametric magnet held 5 mm off the shaft's end |
| Control (model) | kick, swing-up, catch, LQR with integral action: upright in 3.6 s (≤ 6.0 s over 48 robustness runs), cart within ±188 mm; balanced, it hunts 0.1° at the pivot's goal friction |
| Firmware | `firmware/pendulum`: Arduino Uno / Nano or ESP32, FastAccelStepper 2.0.2, 200 Hz (`USE_ENCODER 1`, `SINGLE_SWITCH 1`) |
| Prints | 22 part files, 7 plates, no supports: PLA 367 g / 14.4 h, PETG 235 g / 9.6 h; only the parts you still need (the motor pulley again, a flange, the switch block): `3mf/to_print_kobra_s1.3mf` |

## Measure first

Your measuring photos (tape and calipers) gave the frame's length and width, the rods' spacing
and the belt; you counted the belt's teeth, taped the frame's height and put calipers on the
profile and the SC8UU's holes. If any of it changes, put it in `scripts/params.py`, then run
`python scripts/build_all.py`; the gate re-checks every clearance. The rows marked *not measured*
are catalogue or typical sizes: measure them before printing the parts that bolt to them
(REPORT.md, R13). On 2026-12-04 each was checked against its maker's drawing (REPORT.md, "The
bought parts against their makers' drawings"): three were wrong (the motor's shaft, the KP08s'
bolts, the motor's threads); `tracker.md`, "Measure before printing", is the list to tick:

| Name | What | Now | Source, and the slack in the design |
|---|---|---|---|
| `FRAME_H` | desk to the top of the top end bars | 319 | your tape, hook on the desk; everything is placed from the bars |
| `BELT_TEETH` | the closed belt's teeth | 175 | your count; it is stamped 1400 mm at 8 mm pitch. The axles' spacing follows, the tensioner takes ±2.5 teeth |
| `FRAME_L` | length between the end frames' outer faces | 686 | tape; the stops and switches follow it |
| `FRAME_W` | width across the posts' outer faces | 193 | tape; bridge slides ±10 mm: 173–213 wide fit |
| `EXT`, `SLOT` | the profile; its slots' opening | 25.5 square, 5.9 | your calipers (2026-11-11); the saddles and the slot keys follow them |
| `SLOT_LIP`, `SLOT_DEPTH`, `TNUT_T` | the slot's lip (face to its underside) and depth (face to its floor); your T-nuts' thickness | 2, 6, 4 | not measured: they set each M5's length (× 10 in the saddles, the tray and the clips, × 12 in the switch block). Too long, and it stops on the slot's floor before it clamps: the gate now fails such a screw (REPORT.md, Q8) |
| `BRACKET` | the top corner brackets' legs, along the end bars and down the posts | 25 × 25 | yours (2026-11-13): the motor saddle ends `BRACKET_CLEAR` (2 mm) short of them, 27 mm from the post |
| `X_SK8_IN` | the SK8s' inner faces apart, along a rod | 646.5 | from the frame, not measured: the bumpers sit against them, and the stops and switches follow |
| `ROD_SPACING` | rod centre to rod centre | 114 | calipers (122 over the rods' outer faces); SC8UU holes slotted ±8 mm: 98–130 fit |
| `ROD_L` | rod length | 675 | at least this, to reach through both SK8s |
| `BELT` | pitch and width; thickness over the teeth | HTD 8M, 20; 5.6 | calipers: 20.0–20.6 mm wide; its teeth 8 mm apart. The thickness is not measured: an HTD 8M's catalogue gives 6.0 (5.6 is a GT2's); the clamp's jaw takes 5.0–6.2 (REPORT.md, Q15) |
| `SC8UU` | one block's screw holes, centre to centre: along the rod, across it | 18.3, 23.8 (M4) | your calipers (2026-11-11): the catalogue's 18 × 24 within 0.3 mm. `carriage_plate`: fixed along the rod, ±8 mm across |
| `SC8UU` | how deep its M4 thread goes (screw an M4 into a bare block until it stops; 10 minus what still shows) | 4 | not measured: the old 6 mm plate's M4 × 10 went this deep and held. The plate's counterbores are 2 mm so the screws go no deeper (REPORT.md, R15) |
| `SK8`, `SC8UU` | rod centre above the end bar's top; the block's top face above the rod centre | 20, 11 | their makers' tables, not measured (on the machine: the plate's underside 31 mm above the end bar); they set the plate's height, so where the clamp's jaw meets the belt and the switch meets the plate |
| `NEMA17` | the motor's shaft from its face (not the boss) to its tip; the flat's length from the tip, and across it; how deep its M3 threads go; its body, face to back | 20 ±1; 15, 4.5; 4; 34 (40 kept as room) | its sheet (42HB34F08AB-01), not measured. The pulley's set screw is placed from the shaft's length: drawn for 24 mm, it sat on the tip (REPORT.md, Q1). The screws' counterbores follow the threads' depth (Q4). A round shaft does not go into the pulley's D bore |
| `MOTOR` | one coil's resistance, the motor unplugged | 6.8 Ω in the model (its class, on the weak side); 5.75 by its sheet | not measured: about 2.2 Ω is a 1.33 A motor sold under the same label, with half the force at Vref 1.0 V (REPORT.md, Q3) |
| `KP08` | bolt holes centre to centre, and their diameter; base to shaft centre; width along the shaft, collar included | 42, 4.8 (for M4); 15; 19 | its maker's table, not measured; some are 18 high. `pivot_bridge`: fixed M4 holes (they were M5, which the feet do not take: REPORT.md, Q2); the AS5600 wants the shaft within 0.25 mm of its chip's centre |
| `ENDSTOP` | the limit-switch board's size and two holes, centre to centre; the lever's tip from the switch's body at the click | 20.25 × 19.83, 14.37; 5.5 | your calipers (board & pitch); the click point is not measured. `switch_mount`: ±3 mm X-trim slots |
| `LPD3806` | the optical encoder: its body; its boss; its shaft; the circle its M3 holes are on | 38; 20 × 5; 6 × 13; 28–32 | its maker's listing, not measured: the tower's window and slots, the coupler's bore (REPORT.md, Q7, Q22) |
| `AS5600` | the magnet's diameter and thickness | 6, 2.5 | catalogue, not measured: `magnet_cap`'s pocket (only if the AS5600 is fitted) |

## How the belt runs now

<img src="renders/05_belt_plane_cut.png" alt="Cut on the belt plane: motor pulley at the left, idler at the right, the clamp column from the carriage down to the upper run">

The belt is a vertical loop in **one plane, the frame's centre line (y = 0)**, round two equal
pulleys whose axles sit at the **same height (z 242)**, so both runs are level and parallel to the
rails, and the clamp grips the upper run in that same plane, under the carriage's centre (no twist
on the carriage). The pulleys hang from the top end bars, spaced for your closed loop:
`BELT_TEETH` sets the axles' spacing (620 mm for 175 teeth), so each sits 20 mm inboard of its end
frame's centre line, near where yours were.

**Motor end** (`motor_mount`, PETG). A saddle wraps the −x top end bar from below: a cheek on each
of its side faces (two M5 + T-nuts each, in its one slot) and a web under it, reaching in to the
motor; it ends 27 mm from the back post, 2 mm short of your 25 mm corner bracket. The motor
hangs under the web, its
face on a 7 mm plate with the four M3 × 8 heads sunk 2.8 mm, between two side walls and on a
floor: it cannot twist under belt pull. The screws reach 3.8 mm into the motor, whose threads are
4 mm deep by its sheet (sunk 3.2 mm, as first drawn, they stopped on the threads' end before they
clamped it: REPORT.md, Q4); their heads stand 0.2 mm proud, 0.8 mm from the pulley's back flange.
The shaft points forward to the pulley; the body sits behind (+y), clear of the carriage.

**Pulleys** (`motor_pulley`, `idler_pulley`, PETG). 20 teeth, HTD 8M grooves (circular, 3.5 mm deep),
22 mm toothed width for the 20 mm belt, a 30 mm flange printed on each and a second flange
(`pulley_flange`) pressed on the front boss after assembly, so the belt has a flange on both sides
with 1 mm to spare. The motor pulley has a D bore whose flat faces a radial M3 × 12 set screw,
7 mm from the pulley's back face: the motor's shaft is 20 mm long by its sheet and ends 12 mm
inside the pulley, and the screw must bear on the flat with its whole end, 4 mm or more from the
tip (drawn for a 24 mm shaft it sat on the tip: REPORT.md, Q1). Its head is sunk below the teeth;
its nut drops into a slot from the back face, the motor's side. Tighten it before pressing the
front flange on. The idler turns on `idler_sleeve`.

**Idler end** (`idler_mount`, `idler_slider` × 2, PETG). The same saddle on the +x top end bar,
bolted through its outer cheek only (two M5 into T-nuts in the bar's outer slot; the belt pulls
that cheek onto the bar). Its web reaches
in 29 mm to two cheeks either side of the idler, held by a 45° gusset from the saddle's inner
cheek, so the web prints (upside down) without supports. Each cheek has a window in which a slider
runs along x (its lower edge, printed last as a 32 mm bridge, has 1 mm of room for the bridge's
sag; the tension screw holds the slider at its height); the M4 × 50 axle passes slider – sleeve –
slider (an M5 × 50 fits too, once the sliders' holes and the sleeve's bore are drilled out to
5.2 mm). An M3 × 30 from an outboard lug
into each slider pulls it out. A closed loop cannot be tightened at the clamp: the idler does it,
and every millimetre the sliders move out takes up 2 mm of belt. Their ±10 mm of travel takes
loops of 1380–1420 mm (175 ± 2.5 teeth).

1. Grease the sleeve (a drop of any grease or oil: it is a plain bearing). Leave the axle nut
   finger-tight. Turn both tension screws evenly, a quarter turn at a time once the slack is out,
   until 100 g hung from the middle of the lower run pulls it down a further 10 mm (200 g: 20 mm).
   Measure from where the run hangs without the weight: its own weight already sags it about 4 mm.
   That is 15 N: enough, as the belt only has to stay taut under the motor's largest pull (~5 N
   each side); more only loads the idler's plain bearing, which the motor then has to drag
   (REPORT.md, P2).
2. Run the cart by hand from end to end. If the belt creeps towards one flange, give that side's
   screw a quarter turn more (the axle squares itself to the belt) and repeat.
3. Tighten the axle nut: it clamps the sliders' flanges against the cheeks. The sleeve takes the
   clamping, so the pulley still turns freely. Check the 100 g test again after the first hour of
   running, while the belt beds in.

**Clamp** (`belt_clamp` PLA, `clamp_jaw` PETG). The upper run is 81 mm below the carriage plate, so
the clamp is a box column (40 × 24 mm, 3 mm walls, flared into the jaw seat on all four sides: 45°
along the belt, 31° across) on four M3 × 16
from the plate's top. The belt lies in a 21 mm channel under a flat ceiling on its back; the jaw
comes up from below with HTD 8M tooth seats in phase with the belt's teeth (nearly 9 along its
70 mm) and pulls up on four M3 × 12 into nuts in the column's side walls. Your closed loop passes
straight through (an open belt would go in from both ends, about 30 mm each). Nothing slips and
there is no play between the cart and the belt.

**Lower run** passes 31 mm under the jaw's screw heads. The cart never reaches the pulleys: the
SC8UU blocks stop on the bumpers first.

## Carriage

<img src="renders/08_carriage.png" alt="Carriage: plate on four SC8UU blocks, the pivot bridge with both KP08s, the sensor tower, the hub and arm in front">

- `carriage_plate` (PLA, 8 mm): four SC8UU blocks underneath (16 × M4 × 10 in 2 mm counterbores, so
  each goes 4 mm into its block's blind thread; holes
  slotted ±8 mm in y so the plate fits rods 98–130 mm apart without binding: set the blocks on the
  rods, then tighten). Four M5 nuts in pockets underneath take the bridge; four M3 counterbores take
  the clamp. Two zip-tie bridges at the back edge hold the sensor lead. It is nearly square: the
  lines engraved in its top face go over the rods and its arrow points to the front.
- `pivot_bridge` (PLA): carries both KP08s in line (4 × M4 × 16 through their 4.8 mm holes, M4 nuts
  in pockets underneath; a bridge printed before 2026-12-04 has M5 pockets: REPORT.md, Q2), the
  front one over the plate's front edge. Its side flanges are slotted ±10 mm (4 × M5 × 20): slide it
  until the arm turns 8 mm in front of the frame's front face. At its back end the 5 mm **sensor
  tower** stands on the shaft's axis.

## Pendulum

- `pivot_shaft` (PLA): 7.9 × 115 mm, 0.1 under the KP08s' 8 mm bore, chamfered ends. It prints
  lying on a flat along its underside, all walls, so every filament runs its length; the KP08s'
  set screws (and the magnet cap's) bear on that flat and key it. It carries the swing easily, but
  not a push across it: about 8 N sideways at the tip breaks it, so hold the pendulum by its hub
  when you move the machine. A steel 8 mm rod or an M8 bolt's plain shank fits the same way.
- `pendulum_hub` (PETG): split below the bore, one M3 × 20 pinch screw; the arm in a 25 mm socket
  with 2 × M3 × 20 through. The socket's front face prints as a bridge, so it stands 0.8 mm off the
  arm (0.2 elsewhere), room for that bridge's sag: the two screws pull it onto the arm.
- `pendulum_arm` (PLA, prints diagonally): 20 × 10 mm, its 20 mm in the plane it swings in;
  `pendulum_tip` caps it (M3 × 20 pin; room for washers if you want more tip mass: re-run `sim.py`
  with the new mass).
- It turns a full circle at every cart position: the hub, arm and tip stay in front of the frame
  (y −118 to −100) and the tip clears the desk by 83 mm when it hangs (gate: `pendulum`).
- **Pivot friction** decides how still it balances. While the pivot's bearings stick, the pendulum
  moves with the cart, so a balanced pendulum hunts once the pivot's friction passes about
  0.5 mN m: 1.0° and 20 mm peak to peak at 1 mN m, 4.4° and 101 mm at 2.5 (REPORT.md, P16). The
  swing-up copes with up to 2.5 mN m; the goal is 0.5 mN m (0.1°, 2 mm). Two KP08 inserts with
  rubber seals are often 1-2 mN m, and the optical encoder's own bearings take up to 1.5 mN m by
  its maker (REPORT.md, Q7: the `f` test with the coupler on and off tells its share), so before
  the first run:
  - free the inserts: pry the seals off (a small screwdriver under the lip), wash the grease out
    with isopropyl alcohol, one drop of light oil;
  - loosen the KP08 bolts and re-tighten them with the shaft turning (the two blocks in line, and
    the encoder's coupler on: its shaft takes 10 N across at most); the set screws must not push
    the shaft off-centre: each insert has two, and only the one facing the shaft's flat is
    tightened, the other turned in until it touches;
  - measure with the firmware's `f` test (lift the pendulum 30-40°, let go): it prints the
    friction and the hunting to expect, and re-centres hanging on the true vertical. By eye,
    0.5 mN m is about 20 full swings from 30° before it stops; 2.5 mN m, 4.
- **Keep clear:** the arm sweeps a 600 mm circle in front of the frame at any cart position: x
  ±544 mm, 63 to 670 mm above the desk, and its tip reaches 4 m/s. Nothing in that disc while it
  runs; keep the power switch in reach.

## Angle sensor

<img src="renders/09_sensor.png" alt="Sensor tower: the AS5600 board on its adapter, facing the magnet cap on the shaft's end">

**AS5600 (the design's first choice; not the one fitted).** `magnet_cap` (PETG) goes on the shaft's back end (M3 × 8 set screw, on the
shaft's flat) with the 6 × 2.5 mm diametric magnet glued in its pocket, on the axis, 5 mm of
plastic away from the shaft's end: that matters with a steel shaft, whose steel close behind the
magnet pulls its field in, and the reading gets weaker and less linear (REPORT.md, P7); the
printed shaft does not. `as5600_mount` (PLA) bolts to the
tower's front face (2 × M3 × 12, nuts in the tower's back) and carries the board on four raised,
slotted pads (M2.5 self-tapping, or M3, in the board's corner holes, 18–26 mm apart), chip
towards the magnet, 1.5 mm air gap (0.5 to 3 by its data sheet), the shaft's axis within 0.25 mm
of the chip's centre. Solder its header facing forward (or use the side pads), and
tie its DIR pin to GND: left floating on some boards, it flips the angle's direction at random.

**600 P/R optical encoder (the one fitted: `params.SENSOR`).** Leave out the cap and the adapter;
bolt the encoder to the tower's back face (2 × M3 × 8 into its two upper holes on a 28–32 mm
circle, its boss through the tower's window; its third hole is level with the bridge's top face
and takes no screw, and an M3 × 6 through the 5 mm tower would hold by two threads) and join the
shafts with `coupler` (PETG, slotted beam coupling: it takes up the misalignment between the
KP08s and the encoder's bearings). Its two M3 × 8 set screws go snug, no more: 1.1 to 1.7 mm
of PETG holds each nut. Fit it with the KP08s' bolts loose and tighten those with the shaft turning. The
encoder's bearings add their friction to the pivot's ("Pendulum"). The viewer's "600 P/R Encoder"
switch shows it (on at load, since it is the sensor that is fitted); the gate checks the machine with it fitted, and the AS5600's parts as well.

## Travel ends and homing

`rod_bumper` collars (4, PETG, M3 × 12 clamp) sit against the SK8s' inner faces (further in, if a
short belt brings the pulleys in): the SC8UU blocks stop on them at ±238 mm. A single stationary
`switch_mount` on the −x top end bar (one M5 × 12 into a T-nut, keyed in the bar's top slot,
inboard of the SK8: the nut is a drop-in one, or goes in past that SK8's own nuts with its two
screws out; REPORT.md, Q11) holds your `20.25 × 19.83 mm` mechanical endstop (`14.37 mm` M3 hole pitch,
±3 mm X-trim slots) level with the plate; its roller trips at −234 mm, leaving 1.55 mm outboard
clearance to the switch body at the −238 mm hard stop.

Homing (`SINGLE_SWITCH 1`): move −x slowly (bounded stroke; send `s` to abort) to the −x switch,
back off 5 mm, set x = −229 (the trip point plus the back-off); then centre. The firmware guards
both ends to ±228 mm using the step counter (`CFG_X_SOFT`).

## Control

The model (`scripts/sim.py`) is the cart-pole of this machine: cart 0.84 kg (the optical encoder's
100 g and the blocks at their makers' weights on it: REPORT.md, Q5) + belt 0.18 kg + motor
rotor and pulleys 0.03 kg reflected = 1.05 kg; pendulum 75 g with its CG 103 mm from the axis and
1.71 × 10⁻³ kg m² about it (sliced masses, screws). Natural frequency 6.7 rad/s. The
firmware runs the same controller (`firmware/pendulum/controller.h`, line for line: the gate
replays simulated runs through it and requires the same commands).

- **Input = cart acceleration,** at most 2.96 m/s², speed at most 0.8 m/s. A stepper sets motion,
  not force: the force each run needs (the motion plus 1.8 N of friction at the cart) is checked
  at every step against the motor's torque-speed curve at 1.0 A and 19 V (9.0 N up to 0.6 m/s,
  6.8 N at 0.8: this motor's winding sheds current above 0.6 m/s), 80 % of it relied on. The
  runs need 5.1 N at most, and the margin never falls below 0.30 N (0.84 N on the lighter cart
  the model had until 2026-12-04; the controller is the same). The firmware's `p` test checks the
  real drive against that ("Electronics and firmware").
- **Start:** when the pendulum has rested near hanging for 0.25 s, a kick: 2.6 m/s² for 100 ms
  one way, then the other.
- **Swing-up:** the cart's speed is set to
  v = −0.72 tanh(3.73 (E − E_ref)/(m g l)) tanh(9.5 sin(θ + 0.172 θ̇)) m/s, fading to nothing
  near the travel ends, and tracked with u = 4.4 (v − ẋ) − 16.2 x. Its acceleration then pumps
  energy in like the classic law (it follows −θ̇ cos θ), while the cart's speed and travel stay
  bounded. E_ref is 0.103 m g l above the upright rest energy, to make up for pivot friction.
  The law already adapts: it pumps for as long as the energy is short, however long that takes.
  What it cannot do is ask the motor for more than it has: past that a stepper loses steps and
  gives less, not more (REPORT.md, P18).
- **Catch:** within 40° of upright while θ + θ̇/ω₀ is under 0.066 rad: the pendulum is coasting
  into the top, so little is left to correct and the cart does not saturate (0.145 rad let in a
  state the cart could not recover from: REPORT.md, P17).
- **Balance:** LQR with integral action on [x, ẋ, θ, θ̇, ∫x] (θ = 0 up, positive towards +x),
  Q = diag(26.5, 144, 491, 2.38, 2.55), R = 0.209: **u = −K s, K = [−19.0, −33.3, −122.3, −17.1,
  −3.49]** (SI units, u in m/s²), on the state predicted over the 4 commands (20 ms) still on their
  way to the motor. The integral takes up an error in the upright calibration. Back to the
  swing-up past 45°.
- **Rate:** θ̇ from successive readings through a first-order filter (α = 0.76 per 5 ms). One
  AS5600 count in a period reads as 0.31 rad/s (one count of the 600 P/R encoder: 0.52), so the
  command ripples while it balances (about 1.2 m/s² RMS, 5.5 N peak to peak at the belt): a hum,
  inside the force budget (the plot below).
- **Pivot friction:** balanced, the pivot's stick-slip makes the pendulum hunt once its friction
  passes about 0.5 mN m: 0.1° and 2 mm peak to peak at 0.5 mN m, 1.0° and 20 mm at 1, 4.4° and
  101 mm at 2.5. Stiff angle and speed gains put that onset late (the first controller hunted
  1.2°, 2.8° and 7.2° there); an observer and friction compensation hardly change it. The pivot
  has a goal, 0.5 mN m, the gate holds the hunting there to 1° and 15 mm, and the firmware's `f`
  test measures the real pivot ("Pendulum"): 1.14 mN m on the machine so far, so about 1.4° and
  27 mm of hunting until the pivot is freed.
- **Result:** from hanging still at the goal friction, upright in 3.6 s, the cart within ±147 mm.
  It must work on 48 robustness runs: pendulum mass and inertia ±20 %, CG ±15 %, cart +20 %; delay
  from the angle reading to the motor 8–20 ms; pivot friction 0–2.5 mN m; upright error ±1°;
  AS5600 or the 600 P/R encoder; each run from hanging still, with a 0.7 rad/s push once it
  balances. Every run swings up by 6.0 s, holds and recovers, the cart within ±188 mm of ±228. On
  3400 random scenarios none was tuned on (`scripts/check_unseen.py`; seeds 777, 999 and 4242,
  1000 runs each, and 31337, 400), 3387 did: nine never got up, two needed up to 0.1 N more than
  the 80 % of the motor's curve relied on, and two ended with the cart too far out (218 mm at
  most, inside the soft limit) or the pendulum down. On the lighter cart the model had until
  2026-12-04 it was 3392 of the same runs (REPORT.md, Q5). The 48 with the masses nudged by
  0.5 % all pass, on the three nudged sets that script runs. No candidate has passed every run of thousands (the controller
  before this one: 998 of 1000, on the larger motor it assumed); one that passed two more runs was
  dropped for how one of its failures ended, the cart at 265 mm, past the soft limit.

<img src="renders/52_sim_swingup.png" alt="Simulated run from hanging still: kick, swing-up, catch, push; pendulum angle, cart position, force needed and available">

## Electronics and firmware

`electronics_tray` (PLA) lies on the desk behind the frame, hooked to the back long member (2 ×
M5 into T-nuts in its outer slot), with M3 slots for the stepper-driver carrier and the
controller and zip-tie slots. Run the motor and switch leads along the frame in `cable_clip`s
(M5 + T-nut into any slot). Take the sensor lead from the carriage's zip-tie bridges up and over in
a loose loop to the tray: allow 400 mm of slack for the full travel.

| Wiring | Arduino Uno / Nano | ESP32 |
|---|---|---|
| Driver STEP / DIR / EN | 9 / 8 / 7 (STEP on 9 or 10 only) | 25 / 26 / 27 |
| Origin limit switch −x, normally closed to GND (optional +x) | 4 (opt. 5) | 32 (opt. 33) |
| AS5600 SDA / SCL | A4 / A5 (board on 5 V) | 21 / 22 (board on 3.3 V) |
| or the 600 P/R encoder A / B | 2 / 3 | 18 / 19 |

- **Driver:** 1.0 A peak, 1/16 microstepping (A4988: MS1-MS3 high; TMC2209: MS1 and MS2 high),
  its heatsink on, and a 47-100 µF capacitor across its motor supply if the carrier has none. The
  current is set for the motor, a 34 mm NEMA 17 rated 0.8 A a phase (label 42HB34F08AB): 1.0 A
  peak is 0.71 A RMS, 78 % of its rated heat. Set it with the trimpot, reading Vref between its
  screw and GND with the 19 V on: TMC2209 1.00 V (the volts read as peak amps; never above
  1.13 V); A4988 Vref = 8 × R_sense × 1.0 A, so 0.54 V with 0.068 Ω sense resistors and 0.80 V
  with 0.1 Ω (read yours); DRV8825 0.50 V. At 1.5 A, as this said for a larger motor, it runs
  hot; below about 0.9 A it runs short of force (REPORT.md, P1, P18). Measure one coil first, the
  motor unplugged: about 5.8 Ω is that motor; about 2.2 Ω is a 1.33 A motor sold under the same
  label, which has half the force at this Vref (REPORT.md, Q3). Run a TMC2209 in SpreadCycle
  from the start ([pcb/README.md](pcb/README.md), `JP_MS3`): in StealthChop, the mode it starts
  in on its own, a stall can make it switch a coil off until it is disabled and enabled again
  (its data sheet; REPORT.md, Q12). The firmware does that before every homing and every run.
- **Supply:** the 19 V laptop brick. At 12 V this motor loses force above about 0.3 m/s.
- **Switches** wired normally closed: a broken wire then reads as pressed and stops the cart.
- **Sensor lead:** SDA and SCL each twisted with a ground, away from the motor wires; over about
  30 cm, set `I2C_HZ` to 100000 at the top of `pendulum.ino`.
- **Firmware:** `firmware/pendulum` (Arduino IDE or arduino-cli; library FastAccelStepper 2.0.2
  from the Library Manager; or PlatformIO, which pins that version: `pio run -d firmware -e nano
  -t upload`, the boards in `firmware/platformio.ini`). It builds for the Uno, Nano and ESP32. `config.h` is generated from this
  design (`scripts/make_firmware.py`); your wiring and the two direction settings are at the top
  of `pendulum.ino`. An STM32 board does not run FastAccelStepper.

**First power-on** (serial monitor at 115200; one letter per command, `?` lists them):

1. `i`: the −x origin switch reads ok; press it by hand and it reads PRESSED (flip
   `SINGLE_SWITCH_ACTIVE_HIGH` in `pendulum.ino` if inverted).
2. `m`: the sensor report: with the 600 P/R encoder (`USE_ENCODER 1`), turning the pendulum by
   hand changes the counts smoothly; with an AS5600 (`USE_ENCODER 0`), magnet found, AGC
   mid-range. Any key stops the report.
3. Clamp the frame to the desk (REPORT.md, P11). Pendulum hanging, nothing in its circle.
4. `c`: with the pendulum hanging still: this is its zero, every session.
5. `d`: nudges the cart 20 mm and back; it needs no homing. It checks the angle's direction (if
   it is reversed it says so, set `ANGLE_SIGN` to -1, and uses the right one until reset) and
   prints `nudge swing ... deg; a cart that follows: 3.2-5.0 deg`: the pendulum is the cart's
   accelerometer, and a stepper has no other feedback. Under half the lower figure the cart does
   not follow: find out why before going on (REPORT.md, "Bench procedure for P18").
6. `h`: homes slowly to the −x switch (bounded stroke; send `s` to abort). If it heads for +x
   instead, send `s` to stop and set `DIR_HIGH_MOVES_PLUS` to false. It stops at x = 0, the
   middle: 234 mm from where the switch clicked. Measure that once with a ruler: half of it (or a
   quarter, or twice) means the driver is not at 1/16 microstepping (a jumper not making contact).
   Every later `h` prints `steps lost`: how far the cart was from where the steps put it. Over
   1 mm, the motor lost steps since the last homing.
7. `p`: the drive test. A stroke each way at 60, 80, 100 and 120 % of the run's acceleration, up
   to its top speed, a homing after each (about a minute in all). `steps lost: 0.0 mm` after every one: the
   drive gives what the model counts on (the 100 % stroke takes about the force of a run's hardest
   moment, the 120 % one the reserve). Steps lost at 100 % or below: `r` cannot work, and no
   controller setting makes it. Then, in this order: Vref (above), the TMC2209's mode, the pulley's
   set screw on the motor shaft's flat, the belt's tension, every joint in the motor leads.
8. `f`: lift the pendulum 30-40° and let go. It prints the pivot's friction (goal 0.5 mN m) and the
   hunting to expect, and re-centres hanging on the true vertical. Over 2.5 mN m, free the pivot
   first ("Pendulum").
9. `r`: kicks, swings up and balances. `s` stops; `t` streams telemetry (ms, x mm, v mm/s, angle,
   command, mode) to plot. It stops by itself on a limit switch or past the soft limit (home again
   after either), when the sensor fails to answer, or when a kick from rest leaves the pendulum
   where it hung (`FAULT: a kick, and no swing: the cart is not moving (d)`: the drive has died,
   and `d` shows it; REPORT.md, Q13).

## Assembly order

1. **Print** `petg_1_belt_drive` (the frame is measured, above) and check the saddles on the bars.
2. **Motor end.** Drop four T-nuts into the −x top end bar's side slots, slide the saddle up under
   the bar, bolt it (M5 × 10). Motor into the U from behind, four M3 × 8 from the front: they
   must clamp the motor before they stop in its threads (try to rock it).
3. **Motor pulley.** M3 nut into its slot from the back face, pushed to the slot's end, and the
   set screw started in it: once the pulley is on the shaft the nut is out of reach, so later
   loosen that screw, never take it out. Pulley onto the shaft with the screw on the flat, its
   back flange 1 mm from the mount's plate (the shaft then ends 12 mm inside it); tighten. Leave
   its front flange off: the closed belt goes on over the front first.
4. **Idler end.** Two T-nuts into the +x top end bar's outer face, the saddle up under the bar,
   two M5 × 10 through its outer cheek. Sliders into the cheeks' windows, tension screws
   in from the lugs a few turns only, so the sliders sit fully in (the most slack). Idler: sleeve
   into the pulley, front flange on. Leave the axle out: the belt must go round the pulley first.
5. **Carriage.** SC8UU blocks on the rods; plate on them, its engraved lines over the rods and its
   arrow to the front, so the slots run across the rods (16 × M4 × 10, four per block, loose).
   Until they are tight the plate slides ±8 mm across the rods: centre it, every screw in the
   middle of its slot (each plate edge 23 mm past the nearer rod's centre), then slide the cart end
   to end and tighten crosswise, a little at a time, holding the plate. It must then run end to end
   with a light push and not tighten anywhere: if it binds near one end, the rods are not parallel;
   move an SK8 (REPORT.md, P13). Bumpers on the rods against the SK8s.
6. **Belt and clamp.** Nuts into the column's flange pockets and side slots; column under the plate
   (4 × M3 × 16 from the top). The idler pulley inside the belt loop, held between the cheeks;
   the M4 × 50 through slider – sleeve – slider, nut finger-tight (the cheeks, the web and the
   axle make a ring the belt passes through, so the axle goes in after the belt). The loop's other
   end onto the motor pulley from the front, then its front flange on (a drop of CA). Upper run
   into the clamp's channel, teeth in the seats, jaw up from below (4 × M3 × 12). An open belt:
   both ends in the channel.
7. **Tension** (above).
8. **Pivot.** M4 nuts into the bridge's pockets; KP08s on (M4 × 16, loose); bridge on the plate
   (M5 × 20, washers), slid so the arm will turn 8 mm in front of the frame. Shaft through both
   KP08s from the front, hub on its front end, the coupler (or the magnet cap) on its back end;
   turn the shaft until one set screw of each KP08 faces its flat and tighten that one, the other
   only until it touches; the coupler's (or the cap's) set screw on the flat too, then the hub's
   pinch screw. Arm into the hub (2 × M3 × 20), tip on.
9. **Sensor.** The encoder on the tower's back face (2 × M3 × 8), its shaft in the coupler, set
   screws snug; then the KP08s' bolts, tightened with the shaft turning. (Or the AS5600 on the
   adapter, adapter on the tower, 1.5 mm from the magnet.) Free the pivot ("Pendulum", pivot
   friction).
10. **Switches, tray, clips, leads.** Then the first power-on ("Electronics and firmware").
