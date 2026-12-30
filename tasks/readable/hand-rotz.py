"""Readable twin of hand-rotz.py (same arithmetic, same actions; checked step by step along episodes).

Task: Shadow hand, palm up, a block lies on it; turn the block about the vertical axis to a target angle
(HandManipulateBlockRotateZ-v1, 100 steps, success = orientation within 0.1 rad of the target at the last step).
Action: 20 absolute joint targets in [-1, 1] (-1 and +1 are the two ends of each joint range).

Rule
  1. e = sin(d / 2), where d is the signed angle from the target to the block, read from the two quaternions.
     The environment compares the quaternions without taking an absolute value, so d ranges over a full turn
     in either direction (-2 pi .. 2 pi) and e keeps the sign of d over that whole range.
  2. If -0.1 < e < 0.02 (the block is within about 0.2 rad below or 0.04 rad above the target) or the step counter
     has passed 94: open the hand flat, hold the palm level, and move the wrist yaw by an amount proportional
     to e. The block lies flat on the hand and turns with it. This fine adjustment has a range of about 0.3 rad.
  3. Otherwise run a periodic gait with a period of 10 steps. Every joint follows
     centre + b*cos(phase) + a*sin(phase). There is one gait for each turning direction, and each turns the
     block by roughly half a radian per cycle. Both are ratchets on the wrist yaw, found by CMA-ES in the
     simulator (the numbers below are the search result, rounded to 1/25):
       GAIT_PLUS   the wrist pitches up and tosses the block lightly onto the finger bases while the wrist yaw
                   winds one way (the block does not follow); then the hand drops, the block lands flat on the
                   palm, the thumb strikes its side and the wrist yaw swings back, carrying the block.
       GAIT_MINUS  the wrist yaw winds one way while the hand drops and the block lies loosely on the palm
                   (it hardly follows); then the thumb squeezes the block against the fingers and the wrist yaw
                   swings back with the block held.

State: one step counter t (the harness imports the module afresh for every episode, so it starts at 0).
It gives the gait its phase and tells the program when the episode is about to end. Nothing else is remembered.
"""

# (centre, cos amplitude, sin amplitude) for each joint, in units of 1/25 of the action range
GAIT_PLUS = [   # used when the block must turn towards larger yaw (e < 0)
    (  14,  -30,   34),   #  0 WRJ1
    (  27,    5,   36),   #  1 WRJ0
    (   1,    6,  -13),   #  2 FFJ3
    ( -25,    0,    0),   #  3 FFJ2
    ( -25,    0,    0),   #  4 FFJ1
    (  25,    0,    0),   #  5 MFJ3
    ( -25,    0,    0),   #  6 MFJ2
    ( -23,   -5,   -1),   #  7 MFJ1
    (  -4,  -12,  -14),   #  8 RFJ3
    ( -27,    3,    3),   #  9 RFJ2
    ( -39,   17,    9),   # 10 RFJ1
    (  -8,   -4,    1),   # 11 LFJ4
    (  -5,   -2,    3),   # 12 LFJ3
    ( -25,    0,    0),   # 13 LFJ2
    (  -1,    3,    2),   # 14 LFJ1
    (  11,   21,  -22),   # 15 THJ4
    (  -5,    4,   -8),   # 16 THJ3
    (  17,   -7,   -8),   # 17 THJ2
    ( -10,    6,   15),   # 18 THJ1
    ( -17,    3,    5),   # 19 THJ0
]
GAIT_MINUS = [  # used when the block must turn towards smaller yaw (e > 0)
    (  10,   47,    0),   #  0 WRJ1
    (  21,    3,  -22),   #  1 WRJ0
    (  16,   -3,   -2),   #  2 FFJ3
    ( -24,   14,   -4),   #  3 FFJ2
    (  -5,  -12,  -26),   #  4 FFJ1
    ( -11,  -16,  -30),   #  5 MFJ3
    ( -34,  -11,   -2),   #  6 MFJ2
    ( -44,  -35,  -14),   #  7 MFJ1
    (   7,   11,    2),   #  8 RFJ3
    ( -25,    0,    0),   #  9 RFJ2
    ( -24,    0,    0),   # 10 RFJ1
    (  14,   -8,    7),   # 11 LFJ4
    (  10,   -1,   -2),   # 12 LFJ3
    ( -22,    0,    0),   # 13 LFJ2
    ( -29,   -4,  -11),   # 14 LFJ1
    (  23,    3,   -3),   # 15 THJ4
    (  -1,   15,  -17),   # 16 THJ3
    ( -16,    4,   -9),   # 17 THJ2
    (   4,  -16,    6),   # 18 THJ1
    (   9,   -3,    2),   # 19 THJ0
]

t = 0


def play(obs):
    global t
    t += 1
    # obs[3:7] block quaternion (w, x, y, z), obs[10:14] target quaternion. For rotations about z:
    # e = sin((yaw_block - yaw_target) / 2); success needs |yaw_block - yaw_target| < 0.1 at the last step.
    e = obs[6] * obs[10] - obs[3] * obs[13]

    if -.1 < e < .02 or t > 94:
        # fine adjustment: obs[14] is the wrist yaw angle; 3*obs[14]+.5 is roughly its position in action units,
        # so the target is "where the wrist is now, plus a correction". Wrist pitch .35 makes the palm level,
        # and -1 on every other joint opens the hand flat.
        return [3 * obs[14] + .5 + 4 * e, .35] + [-1] * 18

    if e > 0:
        gait = GAIT_MINUS
        z = 1j ** (t * 0.4)      # e^(i*phase), period 10 steps
    else:
        gait = GAIT_PLUS
        z = 1j ** (t * 0.4)      # e^(i*phase), period 10 steps
    return [(c + b * z.real + a * z.imag) / 25 for c, b, a in gait]
