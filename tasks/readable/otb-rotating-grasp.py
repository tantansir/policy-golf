"""rotating_grasp, readable version of rotating_grasp.py (65 bytes). It returns exactly the same action.

The T-shaped block of translating_grasp, which here also turns at 0.4 to 1.2 rad/s in either direction, so that it has turned by about 0.8 to 2.4 rad
when the fingers close.

Observation o (33 numbers, robot base frame, metres; the layout is fixed in ontime.py), as far as it is used here:
  o[0:3]    position of the gripper (between the finger tips), one control step old; start (0.457, 0, 0.099)
  o[9:12]   position of the target, exact and current
  o[12:16]  quaternion x y z w of the target; it turns about the vertical, so o[14] = sin(angle/2)
  o[32]     number of the control step, 20 per second (the short program writes o[-1])
Action: move x, y, z in metres (clipped to +-0.1 per step), rotation vector x, y, z in rad (clipped to +-0.5), gripper (only the sign counts: + closes,
- opens). A move of d makes the arm travel at about 5.3 * d metres per second. An answer is applied one control step after its observation.

The program keeps no memory between steps; the number of the control step is its only clock.
"""


def play(o):
    gripper = o[0:2]
    target = o[9:11]
    step = o[32]

    # In the plane: go to the object and stay with it.
    # The 2 cm move the hand from the stem towards one arm of the bar and make up for the lag behind the moving block.
    dx, dy = target - gripper+.02

    # Height: a straight line in time. It starts at -.08 (sink quickly), slows down, passes zero near step 36, when the
    # hand is down at the object, and then rises slowly, so that the fingers have time to close before the lift.
    dz = step/450-.08

    # Fingers: the same number. Negative while the hand comes down (open), positive from step 37 on (close and keep closed).
    grip = dz

    # Turn: no feedback from the hand. Turning in every step by a small share of sin(angle/2) of the block makes the hand
    # follow the block part of the way. That is enough, because the closing fingers line the block up by themselves.
    turn = o[14]/4

    return [dx, dy, dz, 0, 0, turn, grip]
