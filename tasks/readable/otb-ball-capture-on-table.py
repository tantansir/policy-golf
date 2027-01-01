"""ball_capture_on_table, readable version of ball_capture_on_table.py (65 bytes). It returns exactly the same action.

A ball rolls down a low ramp onto the table. The hand waits in front of it and has to grip the rolling ball and lift it.

Observation o (33 numbers, robot base frame, metres; the layout is fixed in ontime.py), as far as it is used here:
  o[0], o[2]   position of the gripper across the path of the ball and in height, one control step old
  o[9:12]      position of the ball, exact and current; o[10] runs from -0.35 to 0, where the hand waits
Action: move x, y, z in metres (clipped to +-0.1 per step), rotation vector x, y, z in rad (clipped to +-0.5), gripper (only the sign counts: + closes,
0 holds, - opens). A command of d makes the arm travel at about 5 * d metres per second. An answer is applied one control step after its observation.

The program keeps no memory between steps.
"""


def play(o):
    across = o[9] - o[0]                 # line up with the ball

    # o[10]//1 is -1 while the ball is on its way (o[10] < 0) and 0 once it has arrived. The height goal is therefore 7.7 cm below the robot base,
    # just above the table, and then the height of the base: wait low, and lift when the ball is there.
    height_goal = o[10]//1/13
    dz = height_goal - o[2]

    # The fingers need about 0.2 seconds, so they start before the ball arrives. The place alone would start them too late for a fast ball.
    # A fast ball comes from a steep ramp and is still high up when it is near, so the height is added.
    close = o[10] + 2*o[11] + .3

    motion = [across, 0, dz]             # written twice in the short version: the same numbers as a small rotation, two bytes shorter
    return motion + motion + [close]
