"""slider_capture, readable version of slider_capture.py (66 bytes). It returns exactly the same action.

A flat block slides down a low ramp onto the table. The hand waits in front of it and has to grip the sliding block and lift it.

Observation o (33 numbers, robot base frame, metres; the layout is fixed in ontime.py), as far as it is used here:
  o[0], o[2]   position of the gripper across the path of the block and in height, one control step old
  o[9], o[10]  position of the block across and along its path, exact and current; o[10] runs from -0.35 to 0, where the hand waits
  o[32]        number of the control step; there are 20 per second
Action: move x, y, z in metres (clipped to +-0.1 per step), rotation vector x, y, z in rad (clipped to +-0.5), gripper (only the sign counts: + closes,
0 holds, - opens). A command of d makes the arm travel at about 5 * d metres per second. An answer is applied one control step after its observation.

The program keeps no memory between steps.
"""


def play(o):
    across = o[9] - o[0]                 # line up with the block

    # As for the ball on the table: wait 9.1 cm below the robot base while the block is on its way, lift once it has arrived (o[10] >= 0).
    height_goal = o[10]//1/11
    dz = height_goal - o[2]

    # Close when the way travelled, in centimetres, is further than the clock has counted. A fast block passes this line earlier in its way than a slow
    # one, so the fingers start the same time before it arrives, whatever the slope and the friction are.
    close = o[10]*99 + 30 > o[32]

    motion = [across, 0, dz]             # written twice in the short version: the same numbers as a small rotation, two bytes shorter
    return motion + motion + [close]
