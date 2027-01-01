"""ball_capture, readable version of ball_capture.py (50 bytes). It returns exactly the same action.

A ball rolls down a raised ramp and falls over its end. The hand waits beyond the end with the fingers pointing at the ramp, and the ball has to be caught
in the air. The slope of the ramp differs from scene to scene.

Observation o (33 numbers, robot base frame, metres; the layout is fixed in ontime.py), as far as it is used here:
  o[0]         position of the gripper across the ramp, one control step old
  o[9], o[11]  position of the ball across the ramp and in height, exact and current
  o[32]        number of the control step; there are 20 per second
Action: move x, y, z in metres (clipped to +-0.1 per step), rotation vector x, y, z in rad (clipped to +-0.5), gripper (only the sign counts: + closes,
0 holds, - opens). A command of d makes the arm travel at about 5 * d metres per second. An answer is applied one control step after its observation.

The program keeps no memory between steps.
"""


def play(o):
    across = o[9] - o[0]                 # line up with the ball

    # Go up with the fourth power of the height of the ball. From a steep ramp the ball starts higher, so the hand gets higher, and it also arrives
    # earlier, so the hand has less time to rise. The two effects cancel, and the hand is at the right height for every slope.
    up = o[11]**4*7

    # Close for the first three steps and hold from then on: the gap between the fingers is then 5.2 cm, less than the 6 cm of the ball.
    # The ball lands on the two fingers as on rails, and no moment has to be met.
    close = o[32] < 3

    # The short version writes the three motions twice, [..]*2. They then also act as a small rotation, which does no harm and saves two bytes.
    motion = [across, 0, up]
    return motion + motion + [close]
