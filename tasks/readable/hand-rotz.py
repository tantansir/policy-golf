"""Readable twin of hand-rotz.py (same arithmetic; the actions were compared step by step along real episodes).

Task: HandManipulateBlockRotateZ-v1. The Shadow hand lies palm up and must turn a block about the vertical axis to a
target angle; success = orientation within 0.1 rad of the target at step 100.
Action: 20 joint targets in [-1, 1], where -1 and +1 are the two ends of each joint range; the harness clips them.

Rule
  1. e = 20 * sin(d / 2), d = yaw of the block minus yaw of the target, from the two quaternions. d covers -2 pi .. 2 pi,
     because the environment treats q and -q as different orientations.
  2. If |e| < 1 (|d| below about 0.10 rad): open the fingers flat, level the palm (wrist pitch .4) and use e as the
     wrist yaw target. The block lies on the palm and is carried by the wrist; the more it is off, the further the wrist turns.
  3. Otherwise play a periodic gait, one per turning direction. Joint target = centre + a*cos(phase) + b*sin(phase).
     Wrist, thumb and fingers all swing. The numbers come from CMA-ES in the simulator, scored on the complete closed-loop
     program with the numbers already rounded to 1/25.
State: the complex number z = exp(i*phase). It keeps turning during rule 2 and is never reset, so the phase is continuous
when the program changes between the two gaits and the flat hand. Period: 4/.46 = 8.7 steps for GAIT_PLUS, 4/.35 = 11.4 for GAIT_MINUS.
"""

# (centre, cosine swing, sine swing) in units of 1/25
GAIT_PLUS = [   # e < 0: the block has to turn towards larger yaw
    (   4,  -36,   33),  # WRJ1 (wrist yaw)
    (  26,    5,   36),  # WRJ0 (wrist pitch)
    (   4,    8,  -15),  # FFJ3
    ( -44,  -10,    0),  # FFJ2
    ( -44,   -1,   -1),  # FFJ1
    (  35,    0,    0),  # MFJ3
    ( -43,    6,  -11),  # MFJ2
    ( -20,   -5,   10),  # MFJ1
    (   3,  -10,  -20),  # RFJ3
    ( -27,    2,   -3),  # RFJ2
    ( -34,   16,   11),  # RFJ1
    (  -2,   -7,    7),  # LFJ4
    ( -11,   -2,    0),  # LFJ3
    ( -44,   10,  -13),  # LFJ2
    (   7,    5,    8),  # LFJ1
    (  18,   31,  -22),  # THJ4 (thumb)
    (   1,    7,  -12),  # THJ3
    (  15,  -13,  -13),  # THJ2
    ( -11,    2,   17),  # THJ1
    ( -16,    0,   11),  # THJ0
]
GAIT_MINUS = [  # e > 0: the block has to turn towards smaller yaw
    (   4,   47,   -7),  # WRJ1 (wrist yaw)
    (  20,   11,  -24),  # WRJ0 (wrist pitch)
    (  15,  -13,   -4),  # FFJ3
    ( -28,   15,  -10),  # FFJ2
    ( -15,  -14,  -32),  # FFJ1
    (  -3,  -20,  -36),  # MFJ3
    ( -34,  -22,  -15),  # MFJ2
    ( -44,  -28,   -6),  # MFJ1
    (   7,    5,    5),  # RFJ3
    ( -31,    0,   -3),  # RFJ2
    ( -20,    6,    5),  # RFJ1
    (  11,   -6,   14),  # LFJ4
    (   8,    5,   -9),  # LFJ3
    ( -17,  -15,  -13),  # LFJ2
    ( -31,    1,   -7),  # LFJ1
    (   9,   -4,  -14),  # THJ4 (thumb)
    (   0,   12,  -28),  # THJ3
    ( -22,   -2,   -4),  # THJ2
    (   1,  -23,   10),  # THJ1
    (  -3,  -14,    4),  # THJ0
]

z = 1


def play(obs):
    global z
    # obs[3:7] = block quaternion (w, x, y, z), obs[10:14] = target quaternion
    e = 20 * (obs[6] * obs[10] - obs[3] * obs[13])
    z *= 1j ** (.35 if e > 0 else .46)
    if -1 < e < 1:
        return [e, .4] + [-1] * 18
    gait = GAIT_MINUS if e > 0 else GAIT_PLUS
    return [(c + a * z.real + b * z.imag) / 25 for c, a, b in gait]
