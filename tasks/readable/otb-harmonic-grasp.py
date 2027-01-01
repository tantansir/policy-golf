"""harmonic_grasp, readable version of harmonic_grasp.py (68 bytes). It returns exactly the same action.

A block of 60 x 36 x 44 mm drifts in y at 0.025 to 0.125 m/s, swings in x by up to 35 mm at up to 0.7 Hz and turns at up to 1.2 rad/s. The hand does
not follow the turn: even the diagonal of the block (70 mm) fits between the open fingers (79 mm).

Observation o (33 numbers, robot base frame, metres; the layout is fixed in ontime.py), as far as it is used here:
  o[0:3]    position of the gripper (between the finger tips), one control step old; start (0.457, 0, 0.099)
  o[7]      distance of a finger from the middle: 0.021 at the start, 0.040 open, 0.018 to 0.035 closed on the block, depending on its angle
  o[9:12]   position of the target, exact and current
Action: move x, y, z in metres (clipped to +-0.1 per step), rotation vector x, y, z in rad (clipped to +-0.5), gripper (only the sign counts: + closes,
- opens). A move of d makes the arm travel at about 5.3 * d metres per second. An answer is applied one control step after its observation.

The program keeps no memory between steps. The stage is read from the finger opening.
"""


def play(o):
    gripper = o[0:3]
    block = o[9:12]
    finger = o[7]
    to_block = block - gripper

    # Fingers not fully open: go up at full speed (the 1 is clipped to 0.1). This is true while the hand holds the block, and also
    # in the first steps, because the fingers start half open. The little climb at the start gives the hand time to get
    # above the block before it comes down.
    lift = finger < .033

    # Otherwise go straight to the centre of the block. The gain of 3 follows the swing in x closely.
    dx, dy, dz = to_block*3 + [0, 0, lift]

    # Fingers: close when the hand is at most 2 cm above the centre of the block. While the block is held, this stays true.
    grip = to_block[2] + .02

    return [dx, dy, dz, 0, 0, 0, grip]
