"""Every number of the inverted pendulum (mm, kg, s, N). Change a number here, then run
`python scripts/build_all.py`.

Coordinates: x along the rails (+x = idler end, -x = motor end), y from the front (-) to the
back (+), z up from the desk. The origin is the centre of the frame's footprint on the desk. The
cart's home is x = 0; the pendulum angle is 0 upright and positive leaning towards +x.

The frame, rails, bearings, motor and belt are the owner's own (no purchases). The frame's length
and width, the rod spacing and the belt (HTD 8M, 20 mm, a closed loop) were read from his
measuring photos (tape and calipers, 2026-11-06); the belt's 175 teeth are his own count (it is
stamped 1400 mm), the frame's height his tape from the desk (2026-11-08), and its profile (25.5 mm
square) and the SC8UU's holes his calipers (2026-11-11). The rest is at catalogue sizes, not
measured (DESIGN.md, "Measure first"). Every printed part that touches the frame is adjustable
over the remaining error.
"""
import math

# ---------------------------------------------------------------- frame (photos 9-15: tape)
FRAME_L = 686.0          # outer length along the rails (end frames' outer faces)
FRAME_W = 193.0          # outer width
FRAME_H = 319.0          # top of the posts and of the top end bars: tape from the desk (2026-11-08)
EXT = 25.5               # profile: 25.5 mm square, one slot a face (his calipers, 2026-11-11; the design had 2020/2040)
SLOT = 5.9               # slot opening (calipers 5.91)
BAR_H = EXT              # top end bars: the same square profile
X_END = FRAME_L / 2 - EXT / 2            # 330.25: centre plane of each end frame
Y_POST = FRAME_W / 2 - EXT / 2           # 83.75: post centre lines
Z_BAR = (FRAME_H - BAR_H, FRAME_H)       # 293.5..319: top end bars
Z_BAR_SLOTS = (FRAME_H - BAR_H / 2,)     # slot centre on each side face of a top end bar
X_BAR_IN = X_END - EXT / 2               # 317.5: inner face of each top end bar
X_BAR_OUT = X_END + EXT / 2              # 343: outer face
BRACKET = 25.0                           # corner brackets: 25 x 25 legs, along the bars from the posts (his, 2026-11-13)
BRACKET_CLEAR = 2.0                      # the motor saddle's end to the bracket's end
Y_FRONT = -FRAME_W / 2                   # -96.5: the frame's front face

# ---------------------------------------------------------------- linear guide (owner's)
ROD_D = 8.0
ROD_SPACING = 114.0                      # centres: calipers across both rods (photo 17) read 122 - 8
Y_ROD = ROD_SPACING / 2
# SK8: Wangong's SK series table (https://www.xemstudio.com/objects/sk-shaft-supports/): centre height 20, width 42,
# 14 along the rod, 32.8 high, 2 x 5.5 mm holes 32 apart for M5. As the design had them (REPORT.md, Q21).
SK8 = dict(w=42.0, h_total=32.8, t=14.0, h=20.0, bolt=32.0)
Z_ROD = FRAME_H + SK8["h"]               # 339
X_SK8_IN = X_END - SK8["t"] / 2          # 323.25: SK8 inner faces
ROD_L = 2 * (X_END + SK8["t"] / 2)       # 674.5: at least this, to reach through both SK8s
# SC8UU: Samick's catalogue (https://bearingsize.info/catalogue-online/linear-bearings/bearing-sc8uu-samick-obj177997.html):
# 34 wide, 30 long, 22 high, rod 11 below the mounting face, 4 x M4 holes 24 x 18, 56 g. The catalogue's thread is
# 8 deep (NopSCADlib, SCS8UU L1), yet an M4 x 10 stopped about 6 mm into the owner's (REPORT.md, R15): `thread`
# stays what held on his old plate until he measures it.
SC8UU = dict(l=30.0, w=34.0, h=22.0, h_axis=11.0, hole_l=18.3, hole_w=23.8,   # holes: his calipers (2026-11-11)
             thread=4.0,   # M4 thread depth: not measured; the old 6 mm plate's M4 x 10 went this deep and held
             mass=0.056)   # kg (Samick); the model had 40 g (REPORT.md, Q5)
BEARING_X = 60.0                         # SC8UU centres at x_cart +-60
Z_PLATE0 = Z_ROD + SC8UU["h_axis"]       # 350: carriage plate underside (SC8UU mounting faces)
PLATE_T = 8.0
Z_PLATE1 = Z_PLATE0 + PLATE_T            # 358
PLATE_X = BEARING_X + SC8UU["l"] / 2     # 75: half-length, flush with the SC8UU ends
PLATE_Y = 80.0                           # half-width: over the SC8UU blocks, behind the pendulum
SC_SLOT = 8.0                            # SC8UU holes slotted +-8 in y: rods 98..130 apart fit

# ---------------------------------------------------------------- motor, belt, pulleys
# The motor's label is 42HB34F08AB. Its maker's sheet for the 42HB34F08AB-01 (Kjell & Company's copy,
# https://www.kjell.com/globalassets/mediaassets/735026_90776_datasheet.pdf): 42.3 max square, 34 max long, holes
# 31 +-0.1 apart with M3 x 0.5 threads 4 deep, boss 22 x 2, shaft 5 dia and 20 +-1 from the face (Olimex's
# SM-42HB34F08AB: 21, https://www.olimex.com/Products/Robot-CNC-Parts/StepperMotors/SM-42HB34F08AB/), its flat
# 15 +-0.15 long from the tip and 4.5 +-0.15 across. The design had the usual 24 mm shaft and 4.5 mm threads, never
# checked: the pulley's set screw then sat on the shaft's very tip (REPORT.md, Q1, Q4). `length` stays 40: the room
# a longer motor needs. To measure: DESIGN.md, "Measure first".
NEMA17 = dict(side=42.3, length=40.0, hole=31.0, boss=22.0, boss_h=2.0, shaft=5.0, shaft_len=20.0, shaft_tol=1.0,
              flat=0.5, flat_len=15.0, thread=4.0, chamfer=4.0,
              torque=0.26, rotor=38e-7)   # N m holding torque, kg m^2: MOTOR below
# HTD 8M: pulley pitch and outside diameters are Pfeifer's (20 teeth: 50.93 and 49.56,
# https://www.pfeiferindustries.com/documents/(8mm%20HTD)%20Timing%20Belt%20Pulley%20PD%20and%20OD.pdf). Its table of
# belts (.../documents/Timing%20Belt%20Tooth%20Profiles%20and%20Pitches.pdf) gives an HTD 8M belt 6.0 mm high with
# 3.4 mm teeth; 5.6 is the CTD and GT2 belts' height. `thick` is not measured: the clamp's jaw takes 5.0-6.2
# (REPORT.md, Q15).
BELT = dict(pitch=8.0, width=20.0, thick=5.6, tooth_h=3.38, pld=0.686, kg_per_m=0.13)  # HTD 8M-20 (calipers: 20.0-20.6)
BELT_TEETH = 175                         # the closed loop's teeth: counted by the owner, stamped 1400 mm
TEETH = 20
PD = TEETH * BELT["pitch"] / math.pi     # 50.93 pitch diameter
R_TIP = PD / 2 - BELT["pld"]             # 24.78 tip circle of the pulley teeth
GROOVE_R, GROOVE_DEPTH = 3.02, 3.52      # HTD 8M groove (the 5M one x 8/5): circular arc, depth below the tip circle
TOOTH_W = BELT["width"] + 2.0            # 22: toothed width, belt + 2 mm
FLANGE_T = 1.5
R_FLANGE = 30.0
PULLEY_W = TOOTH_W + 2 * FLANGE_T        # 25
R_BELT_BACK = R_TIP + BELT["thick"] - BELT["tooth_h"]   # 27.0
Y_BELT = 0.0                             # belt centre plane = the frame's centre line
# The closed loop sets the axles' spacing; the pulleys sit symmetric about the frame's centre
BELT_LOOP = BELT_TEETH * BELT["pitch"]   # 1400: pitch-line length
C_NOM = (BELT_LOOP - math.pi * PD) / 2   # 620: axle spacing with the idler at its nominal position
X_MOTOR = -C_NOM / 2                     # -310: motor pulley
X_IDLER = C_NOM / 2                      # 310: idler, nominal: the drawings use it
IDLER_TRAVEL = (X_IDLER - 10.0, X_IDLER + 10.0)   # idler axle x range (belt tension)
SADDLE_T = 7.0                           # saddle cheeks and web around each top end bar
SADDLE_WEB = (Z_BAR[0] - 6.0, Z_BAR[0])  # 287.5..293.5: web under the bar
BELT_BELOW_ROD = 97.0                    # pulley axes under the rods, as on the 2040 bars: the printed belt clamp fits
Z_PULLEY = Z_ROD - BELT_BELOW_ROD        # 242: the mounts reach down from their webs to it
Z_RUN_LAND = Z_PULLEY + R_TIP            # upper run's tooth-side face (teeth hang below)
Z_RUN_BACK = Z_PULLEY + R_BELT_BACK      # upper run's back
Z_RUN_TIPS = Z_RUN_LAND - BELT["tooth_h"]
Z_LOW_LAND = Z_PULLEY - R_TIP            # lower run (teeth up)
BELT_LOOP_RANGE = tuple(2 * (x - X_MOTOR) + math.pi * PD for x in IDLER_TRAVEL)
CLAMP_BITE = 30.0                        # belt length each open end has in the clamp
BELT_OPEN_CUT = BELT_LOOP + 2 * CLAMP_BITE - 70.0 + 20.0   # open belt: loop + both bites - clamp + spare

# motor mount: the motor's face on a plate at y 13.5..20.5, body behind it (+y), shaft forward
MOTOR_PLATE_Y = (PULLEY_W / 2 + 1.0, PULLEY_W / 2 + 8.0)
Y_MOTOR_FACE = MOTOR_PLATE_Y[1]

# idler mount: cheeks either side of the pulley with windows for the axle sliders
AXLE_D = 4.0                             # M4 x 50 (an M5 x 50 fits once the sliders and sleeve are drilled 5.2)
IDLER_JOURNAL_R = 3.9                    # the idler turns on its PETG sleeve: a plain bearing of this radius
CHEEK_T = 6.0
CHEEK_Y = (PULLEY_W / 2 + 0.5, PULLEY_W / 2 + 0.5 + CHEEK_T)   # 13..19
SLIDER = dict(x=12.0, z=22.0, axle_dz=-4.0, screw_dz=6.0)       # axle 4 below, screw 6 above its centre
TENSION_SCREW = "M3"

# ---------------------------------------------------------------- carriage: belt clamp
CLAMP = dict(len=70.0, col_x=40.0, col_y=24.0, wall=3.0, chan=BELT["width"] / 2 + 0.5, side=21.0, jaw_base=5.0,
             flange=(60.0, 32.0, 6.0), screw_x=26.0, screw_y=16.0)   # chan: the belt channel's half-width

# ---------------------------------------------------------------- travel
BUMPER_W = 10.0                          # rod collars: the SC8UU blocks stop on them
BUMPER_OD = 20.0
# Stops against the SK8s, or further in if the pulleys sit inboard (a short belt): the clamp keeps
# 3 mm from the nearer pulley's flange
X_STOP = min(X_SK8_IN - BUMPER_W - PLATE_X, C_NOM / 2 - R_FLANGE - CLAMP["len"] / 2 - 3.0)   # 238.25
X_BUMPER = X_STOP + PLATE_X              # bumpers' inner faces: the SC8UU ends at the stops
X_SWITCH = X_STOP - 4.0                  # limit switches trip 4 mm before the stops
X_SOFT = X_SWITCH - 6.0                  # 228.25: software limit the controller keeps to

# ---------------------------------------------------------------- pivot, pendulum, sensor
ARM_GAP = 8.0                            # arm to the frame's front face
ARM_T, ARM_W = 10.0, 20.0                # arm section: thickness along y, width along x
Y_ARM = Y_FRONT - ARM_GAP - ARM_T / 2    # -109.5
HUB = dict(len=18.0, r=15.0, socket=25.0)
Y_HUB = (Y_ARM - HUB["len"] / 2, Y_ARM + HUB["len"] / 2)   # -118.5..-100.5
# KP08: Maedler's table for the KP 08 (https://maedlernorthamerica.com/partshop/ball-pillow-block-bearing-kp-08-
# bore-8mm-material-zinc-die-cast-pn-62560800/): 55 long, 13 wide, bolt holes 42 apart and 4.8 mm across (M4: an M5
# does not go through), base 5 thick, shaft 15 above the base, 29 high, inner ring 11.5 long with its set screws
# 3.5 from one end, 70 g. The design had 6.5 mm slots for M5 bolts, a 5.5 mm base and 65 g, never checked
# (REPORT.md, Q2). `ring_w` is the room the layout keeps along the shaft for each block, not the ring's length.
KP08 = dict(l=55.0, j=42.0, a=13.0, base_t=5.0, h=15.0, top=29.0, ring_w=19.0, ring_od=15.0, ring_l=11.5, hole=4.8,
            bolt="M4", mass=0.070)
Y_KP_F = Y_HUB[1] + 1.5 + KP08["ring_w"] / 2        # -89.5: front pillow block
KP_SPACING = 70.0
Y_KP_R = Y_KP_F + KP_SPACING                        # -19.5: rear pillow block
BRIDGE_T = 12.0
BRIDGE_X = 32.0                                     # half-width of the pivot bridge
Z_BRIDGE1 = Z_PLATE1 + BRIDGE_T                     # 370
Z_SHAFT = Z_BRIDGE1 + KP08["h"]                     # 385: pivot axis
SHAFT_D = 8.0
# the pivot shaft is printed (PLA): 0.1 under the KP08s' 8 mm bore; a flat along it is its print face
# and takes the set screws
PIVOT_SHAFT = dict(d=7.9, flat=0.5, chamfer=0.6)
TOWER_T = 5.0
Y_SHAFT_END = Y_KP_R + KP08["ring_w"] / 2 + 9.0      # -1: 9 mm behind the rear KP08 for the cap's grip
SHAFT_L = 115.0
Y_SHAFT_START = Y_SHAFT_END - SHAFT_L               # -116
ARM_L = 300.0                                       # pivot axis to the arm's tip
TIP = dict(len=24.0, wall=2.4)                      # tip cap over the arm's end
# AS5600 (ams datasheet v1-06, https://files.seeedstudio.com/wiki/Grove-12-bit-Magnetic-Rotary-Position-Sensor-AS5600/
# res/Magnetic%20Rotary%20Position%20Sensor%20AS5600%20Datasheet.pdf): air gap 0.5-3 mm typ., the magnet's axis
# within 0.25 mm of the package's centre for a 6 mm magnet, SOIC-8 at most 1.75 high. The board's size and holes
# and the magnet are the usual module's, not measured.
AS5600 = dict(board=23.0, pcb=1.6, chip=1.5, standoff=6.0, magnet_d=6.0, magnet_t=2.5, gap=1.5,   # adapter 3 + pads 3
              gap_range=(0.5, 3.0), axis_tol=0.25, mass=0.004)
MAGNET_SPACER = 5.0                                 # plastic between the shaft's end and the magnet (needed with a steel shaft)
Y_MAGNET = Y_SHAFT_END + MAGNET_SPACER + AS5600["magnet_t"]                                   # magnet face
Y_TOWER = Y_MAGNET + AS5600["gap"] + AS5600["chip"] + AS5600["pcb"] + AS5600["standoff"]   # 17.1
Y_BRIDGE = (Y_KP_F - KP08["a"] / 2 - 1.5, Y_TOWER + TOWER_T)   # -97.5..22.1
BRIDGE_SLIDE = 10.0                                 # the bridge slides +-10 in y: frames 173..213 wide fit
BRIDGE_BOLT_Y = (-PLATE_Y + 12.0, Y_KP_R)           # bridge to plate: 2 x M5 a side, near each KP08
CAP = dict(y0=Y_SHAFT_END - 8.0, y1=Y_MAGNET, r=9.0)                # magnet cap on the shaft end
# 600 P/R encoder (LPD3806-600BM-G5-24C class; its maker's listing, https://www.made-in-china.com/showroom/jn-syjm/
# product-detailtsLnXSdoEaWV/China-Lpd3806-600bm-G5-24c-Ab-Two-Phase-5-24V-600-Pulses-Incremental-Optical-Rotary-
# Encoder.html: 100 g, starting torque 1.5 mN m, 10 N radial on the shaft, open-collector A and B; DFRobot's SEN0230
# of the same family, https://wiki.dfrobot.com/Incremental_Photoelectric_Rotary_Encoder_-_400P_R_SKU__SEN0230:
# body 39 x 36.5, shaft 6 x 13, boss 20 x 4.85, M3 holes). `friction` is the most its own bearings and seal may
# add to the pivot's (REPORT.md, Q7).
LPD3806 = dict(d=38.0, length=35.5, shaft=6.0, shaft_len=13.0, boss_d=20.0, boss_h=5.0, pcd=(28.0, 32.0),
               mass=0.100, friction=0.0015)
# The angle sensor on the machine: "encoder" (the owner's 600 P/R one, with `coupler`) or "as5600" (with
# `magnet_cap` and `as5600_mount`). The print list, the model's masses and the gate's clash check follow it;
# the firmware's USE_ENCODER is set by hand (pendulum.ino) and the gate compares the two (REPORT.md, Q5, Q6).
SENSOR = "encoder"
SENSOR_PARTS = {"as5600": ("magnet_cap", "as5600_mount"), "encoder": ("coupler",)}
SENSOR_VITAMINS = {"as5600": ("as5600", "magnet"), "encoder": ("lpd3806",)}
COUPLER = dict(y0=Y_SHAFT_END - 8.0, y1=Y_TOWER - 1.0, r=9.0)

# ---------------------------------------------------------------- limit switches, cables, electronics
ENDSTOP = dict(pcb=(20.25, 19.83, 1.6), hole_dy=14.37, hole_x_off=3.2,
               sw=(12.8, 5.8, 6.5), sw_overhang=2.0, lever=5.5)
Y_SWITCH = 20.0                          # on the top end bar, inboard of the SK8 (y 36..78)
TRAY = dict(x=150.0, y=110.0, t=3.0)

# ---------------------------------------------------------------- printing and fits
BED = 250.0                              # Kobra S1
D_M3, D_M4, D_M5 = 3.4, 4.5, 5.5         # clearance holes
# The frame's slots, face to floor, the lip's thickness and a T-nut's: not measured (DESIGN.md, "Measure first").
# The frame model cuts its slots SLOT_DEPTH deep; a screw into a T-nut must reach the nut and stop short of the
# floor (REPORT.md, Q8).
SLOT_DEPTH, SLOT_LIP, TNUT_T = 6.0, 2.0, 4.0
D_M3_TAP = 2.6                           # M3 screwed straight into printed plastic
NUT = {"M3": (5.5, 2.4), "M4": (7.0, 3.2), "M5": (8.0, 4.0)}     # across flats, thickness
HEAD = {"M3": (5.6, 3.0), "M4": (7.0, 4.0), "M5": (8.5, 5.0)}    # socket head diameter, height
FIT = 0.2                                # clearance on printed bores and pockets
LAYER = 0.2                              # the slicer's layer height (first layer too): steps that must print as bridges sit on it
SADDLE_FIT = 0.1                         # each saddle cheek off its top end bar's face: a 20.0 mm printed gap comes out tight
BRIDGE_SAG = 0.025                       # mm per mm of span: extra room under a bridged face that is a fit (REPORT R3)
DENSITY = {"pla": 1.24, "petg": 1.27}    # g/cm^3, solid

# ---------------------------------------------------------------- dynamics (sim.py)
G_ACC = 9.81
CTRL_HZ = 200                            # control loop
# motor: the owner's is a 34 mm, 0.8 A NEMA 17 (label 42HB34F08AB), not the 40 mm, 1.7 A, 0.40 N m
# one first assumed (REPORT.md, P18). Its label gives the current; holding torque (NEMA17), winding
# resistance and inductance are that class's (34 mm motors wound for 0.4 A and 1.3 A, scaled to
# 0.8 A), on the weak side, until he measures a coil's resistance. NEMA17's length stays 40: the
# room a longer motor needs.
# Two data sheets carry that label (REPORT.md, Q3). The 42HB34F08AB-01's (Kjell & Company's copy, NEMA17 above):
# 0.84 A, 5.75 ohm, 9.3 mH, 2.8 kg cm (0.275 N m): these numbers, a little on the weak side. Olimex's
# SM-42HB34F08AB (NEMA17 above): 1.33 A, 2.2 ohm, 2.5 mH, 22 N cm: at DRIVE's 1.0 A that one gives half the force
# (4.6 N at the belt), less than a run needs. A coil's resistance tells which he has: about 5.8 ohm or about 2.2.
MOTOR = dict(i_rated=0.8, r=6.8, l=9e-3, pole_pairs=50)
# driver current (A peak per phase; on a TMC2209 carrier Vref in volts is this number, and the rms
# is 0.71 of it: 1.0 A peak heats the motor 78 % as much as its rated 0.8 A in both phases), supply
# (V: the laptop brick in the photos gives 19), and the fraction of the torque at speed relied on
# (microstep ripple, resonance). The firmware's p test checks the real drive against it (P18)
DRIVE = dict(i_set=1.0, volts=19.0, safety=0.8)
BELT_TENSION = 15.0                      # N per run (DESIGN.md, "How the belt runs now")
# Coulomb friction at the cart, N: four SC8UU (seals), the belt flexing round the pulleys; idler
# journal friction coefficient, PETG on PETG with a drop of grease (dry: ~0.3, twice the drag)
FRICTION = dict(rails=0.8, belt=0.3, idler_mu=0.15)
A_MAX = 3.2                              # m/s^2: the most a controller may ask for; the force budget decides
V_MAX = 0.8                              # m/s cart speed limit (300 rpm): above 0.6 the motor's inductance sheds current at 19 V
STEPS_PER_REV = 200 * 16                 # 1/16 microstepping
STEP_RATE_MAX = 40000.0                  # steps/s: FastAccelStepper on an ATmega328P manages ~50k
# What the controller must survive (sim.py, CORNERS): delay from reading the angle to the motor moving
# (the step generator plans 10 ms ahead, plus the loop), Coulomb friction at the pivot (two KP08s:
# the firmware's f test measures it), upright calibration error (sensor non-linearity)
ACT_DELAY = (0.008, 0.020)               # s
PIVOT_FRICTION = 0.0025                  # N m: the swing-up is checked up to this
# Balanced, the pivot's stick-slip makes the pendulum hunt (about 3 deg and 37 mm peak to peak per
# mN m): the goal for the pivot, and the sim's nominal run (DESIGN.md, "Pendulum")
PIVOT_FRICTION_GOAL = 0.0005             # N m
ANGLE_OFFSET = 1.0                       # deg
# What rides on the cart besides the printed parts and their screws (kg): the bearing blocks at their catalogue
# weights and the angle sensor that is fitted (SENSOR). The model had 40 g blocks and always the 4 g AS5600 board:
# 0.17 kg less than the machine with its optical encoder (REPORT.md, Q5).
MASS_VITAMINS_CART = dict(sc8uu=4 * SC8UU["mass"], kp08=2 * KP08["mass"], screws=0.040,
                          **{SENSOR: {"as5600": AS5600["mass"], "encoder": LPD3806["mass"]}[SENSOR]})
STEEL = 7.85                             # g/cm^3
