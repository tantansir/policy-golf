"""rotating_receptacle, readable version of rotating_receptacle.py (70 bytes). It returns exactly the same action.

The hand starts with a T-shaped block on a handle between its fingers. A T-shaped slot with 4 mm of play moves in y at 0.03 to 0.06 m/s and turns at up to
0.25 rad/s. The block starts a quarter turn away from the slot and has to come to rest in it without touching the fingers.

Observation o (33 numbers, robot base frame, metres; the layout is fixed in ontime.py), as far as it is used here:
  o[0:3]    position of the gripper (between the finger tips), one control step old; start (0.457, 0, 0.099)
  o[3:7]    quaternion x y z w of the gripper; it points down, so x = cos(45 deg + turn/2), y = sin(45 deg + turn/2), and z, w show its tilt
  o[9:12]   position of the target, exact and current
  o[12:16]  quaternion x y z w of the target; it turns about the vertical, so o[14] = sin(angle/2)
Action: move x, y, z in metres (clipped to +-0.1 per step), rotation vector x, y, z in rad (clipped to +-0.5), gripper (only the sign counts: + closes,
- opens). A move of d makes the arm travel at about 5.3 * d metres per second. An answer is applied one control step after its observation.

The program keeps no memory between steps.
"""


def play(o):
    gripper = o[0:2]
    slot = o[9:11]

    # In the plane: follow the slot, as in moving_receptacle.
    dx, dy = (slot - gripper)*2

    # Height: sink at about 2.5 cm/s all the time. The block reaches the rim after about 3.8 seconds, which leaves the time to turn the hand.
    dz = -.005

    # Turn: by 90 degrees plus the angle of the slot. At that angle o[3] = cos(90 deg + angle/2) = -sin(angle/2) = -o[14],
    # so the sum is zero exactly when block and slot are in line.
    quarter_turn = o[3] + o[14]
    turn = quarter_turn

    # Tilt: every turning command starts from the measured orientation, so small errors add up and the hand would lean by up to
    # 9 degrees at the end of the turn. In the final position o[5] = 0.064 + (lean about x)/2 and o[6] = -(lean about y)/2, so
    # these two terms take the lean out. .08 instead of 0.064 leaves a lean of about 2 degrees, which holds the
    # block 2.5 mm further forward than the hand and so makes up for a part of the lag (4.2 mm for the hand, 1.7 mm for the block).
    tilt_x = .08 - o[5]
    tilt_y = o[6]

    # Fingers: closed while the hand is above the height of the robot base, open below it. There the block is 2 mm below the
    # rim of the slot; it drops the remaining 3.5 cm.
    grip = o[2]

    return [dx, dy, dz, tilt_x, tilt_y, turn, grip]
