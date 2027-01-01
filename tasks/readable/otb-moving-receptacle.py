"""moving_receptacle, readable version of moving_receptacle.py (51 bytes). It returns exactly the same action.

The hand starts with a cube on a handle between its fingers. An open tray (opening 60 x 60 mm, 8 mm of play on each side) moves in y at 0.03 to
0.06 m/s. The cube has to come to rest in the tray without touching the fingers.

Observation o (33 numbers, robot base frame, metres; the layout is fixed in ontime.py), as far as it is used here:
  o[0:3]    position of the gripper (between the finger tips), one control step old; start (0.457, 0, 0.099)
  o[9:12]   position of the target, exact and current
Action: move x, y, z in metres (clipped to +-0.1 per step), rotation vector x, y, z in rad (clipped to +-0.5), gripper (only the sign counts: + closes,
- opens). A move of d makes the arm travel at about 5.3 * d metres per second. An answer is applied one control step after its observation.

The program keeps no memory between steps.
"""


def play(o):
    gripper = o[0:2]
    tray = o[9:11]

    # In the plane: follow the tray. With the factor 2 the cube is on average 2.4 mm behind the centre of the tray when it reaches the rim.
    dx, dy = (tray - gripper)*2

    # Height: sink at about 2 cm/s all the time. The cube reaches the rim after about 1.2 seconds; by then the hand is above the tray.
    dz = -.004

    # Fingers: closed while the hand is above the height of the robot base, open below it. The hand passes this height when the
    # cube is about 8 mm above the floor of the tray, already below the rim.
    grip = o[2]

    return [dx, dy, dz, 0, 0, 0, grip]
