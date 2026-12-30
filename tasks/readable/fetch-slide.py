"""FetchSlide, readable version of fetch-slide.py (same arithmetic, same constants, same behaviour).

The rule in words
-----------------
1. Friction in this simulator is not isotropic. MuJoCo's pyramidal friction cone makes the puck decelerate
   independently along the two diagonals p = x + y and q = x - y, each at mu*g. A puck launched with diagonal
   velocities (vp, vq) therefore stops after diagonal distances vp^2/(2 mu g) and vq^2/(2 mu g), plus about 3 cm
   of slow creep per diagonal. The strike velocity that stops the puck on the goal is the signed square root of
   the remaining diagonal distances (minus 3 cm each).
2. The gripper (two closed fingers, a 27 mm x 30 mm rectangle seen from above) flies above the puck to a "ready
   pose" behind it: the finger corner that points along the strike direction is placed so that the line from
   that corner through the puck centre is the strike direction, with a gap of 15 mm times the strike strength.
3. There it descends until only the lowest 9 mm of the fingers overlap the top of the puck (gripper z = 0.443),
   waits until the puck, which rocks with a three-step period, leans the same way as in every other episode
   (roll angle negative), and then drives straight through the puck for two steps with an action magnitude that
   is linear in the needed speed. After that it only follows the puck from behind, and strikes again (gently)
   if the puck comes to rest short of the goal within reach.

No memory is kept between steps: the action is a function of the current observation only.

Observation layout (gymnasium FlattenObservation of FetchSlide-v4, 31 numbers):
  o[0:3] puck position, o[3:6] goal position, o[6:9] gripper position, o[9:12] puck position again,
  o[12:15] puck minus gripper, o[15:17] fingers, o[17:20] puck roll/pitch/yaw, o[20:23] puck velocity relative
  to the gripper (per 0.04 s step), o[23:26] puck angular velocity, o[26:29] gripper velocity, o[29:31] fingers.
"""

DIAG = [1, 1], [1, -1]            # (x, y) -> (x + y, x - y); applying it twice gives 2*(x, y)

CREEP = .03                       # m of slow creep at the end of a slide, per diagonal coordinate
STRENGTH_PER_SPEED = .67          # action magnitude per unit of "needed speed" u (u is in sqrt-metre units)
STRENGTH_OFFSET = .1              # ...minus this; a strike of strength a sends the puck about 0.72 m at a = 1
CORNER = [.0135, .015]            # half-size of the closed finger pair in x, y (m); folded into .03 and [.0165, .015] below
PUCK_RADIUS = .025
GAP_PER_STRENGTH = .015           # run-up gap between finger corner and puck, in m per unit strength
GAIN = 22                         # proportional gain: action per metre of position error
KICK_HEIGHT = .443                # gripper z during the strike (fingers overlap only the puck's top rim)
HOVER_SLOPE = .8                  # extra height per metre of horizontal distance to the ready pose


def play(o):
    # --- 1. the strike that makes the puck stop on the goal ------------------------------------------------
    to_goal = (o[3:5] - o[:2]) @ DIAG                      # remaining distance along the two diagonals
    # needed velocity along each diagonal: signed sqrt of the distance left after the creep allowance
    # (clipped at 1e-9 instead of 0 so that the direction below is always defined)
    v_diag = (abs(to_goal) - CREEP).clip(1e-9) ** .5 * to_goal / abs(to_goal)
    v = v_diag @ DIAG                                      # back to x, y (up to a constant factor)
    u = (v @ v) ** .5                                      # needed speed (arbitrary units)
    n = v / u                                              # unit strike direction
    a = STRENGTH_PER_SPEED * u - STRENGTH_OFFSET           # strike strength = action magnitude; <= 0 near the goal

    # --- 2. the ready pose: where the gripper must be, relative to the puck ---------------------------------
    # o[12:14] is puck minus gripper. At the ready pose it must equal
    #   sign(n) * CORNER + (PUCK_RADIUS + GAP_PER_STRENGTH * a) * n
    # i.e. the finger corner facing the puck lies on the line through the puck centre along n.
    # sign(n) * CORNER is written as .03*(n>0) - [.0165, .015]; this assumes n[0] > 0 (the goal is always
    # further from the robot than the puck): for n[0] > 0 the x term is .03 - .0165 = .0135, the y term is +-.015.
    e = o[12:14] - .03 * (n > 0) + [.0165, .015] - n * (PUCK_RADIUS + GAP_PER_STRENGTH * a)
    along = e @ n                                          # error along the strike direction (>0: still behind)
    lateral = e - along * n                                # error across the strike direction

    # --- 3. strike or approach? -------------------------------------------------------------------------------
    low_enough = .446 > o[8]                               # gripper has come down to the strike height
    # (a) start: within 2 mm of the ready pose, and the rocking puck leans to its "phase 0" side (roll < 0)
    start = o[17] < 0 < 4e-6 - e @ e
    # (b) continue: already driving through the puck (between 6 mm*a and 4 cm past the ready pose, within 6 mm of the line)
    go_on = -.04 < along < -.006 * a < 1 > lateral @ lateral / 4e-5
    striking = low_enough and (go_on or start)

    # approach: proportional control to the ready pose; strike: replace the along-track part by the strength a
    xy = GAIN * e + striking * (a - GAIN * along) * n
    # height: hover in proportion to the distance from the ready pose (clears the puck), strike at KICK_HEIGHT
    z = GAIN * (KICK_HEIGHT + HOVER_SLOPE * (e @ e) ** .5 * (1 - striking) - o[8])

    # --- 4. near the goal (a <= 0) do nothing in the plane and move a little up, out of the puck's way --------
    return *xy * (a > 0), z + (a < 0), 0
