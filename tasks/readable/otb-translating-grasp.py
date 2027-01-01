"""translating_grasp, readable version of translating_grasp.py (59 bytes). It returns exactly the same action.

A T-shaped block (bar 80 x 40 mm, stem 24 mm wide) slides over the table: 0.04 to 0.09 m/s in y and a swing of up to 30 mm in x. It keeps its
angle, which is at most 0.35 rad.

Observation o (33 numbers, robot base frame, metres; the layout is fixed in ontime.py), as far as it is used here:
  o[0:3]    position of the gripper (between the finger tips), one control step old; start (0.457, 0, 0.099)
  o[9:12]   position of the target, exact and current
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
    # The 3 cm do two things. In x they move the hand from the stem to one arm of the bar, which is 40 mm thick and fits
    # between the fingers. In y they make up for the lag of the hand behind the moving block (about 0.14 s times its speed).
    dx, dy = target - gripper+.03

    # Height: a straight line in time. It starts at -.07 (sink quickly), slows down, passes zero near step 32, when the
    # hand is down at the object, and then rises slowly, so that the fingers have time to close before the lift.
    dz = step/450-.07

    # Fingers: the same number. Negative while the hand comes down (open), positive from step 33 on (close and keep closed).
    grip = dz

    return [dx, dy, dz, 0, 0, 0, grip]
