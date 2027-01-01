"""occluded_grasp, readable version of occluded_grasp.py (55 bytes). It returns exactly the same action.

The cube on the belt of conveyor_grasp, with a canopy beside the belt that hides it from the camera. The program reads the exact pose and never
comes near the canopy, so the program for conveyor_grasp is used unchanged.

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
    dx, dy = target - gripper

    # Height: a straight line in time. It starts at -.07 (sink quickly), slows down, passes zero near step 35, when the
    # hand is down at the object, and then rises slowly, so that the fingers have time to close before the lift.
    dz = step/500-.07

    # Fingers: the same number. Negative while the hand comes down (open), positive from step 36 on (close and keep closed).
    grip = dz

    return [dx, dy, dz, 0, 0, 0, grip]
