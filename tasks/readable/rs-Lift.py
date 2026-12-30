"""rs-Lift, readable version of rs-Lift.py (49 bytes). It returns exactly the same action.

Observation o (19 numbers):
  o[0:3]    gripper position
  o[3:7]    gripper quaternion
  o[7:9]    finger positions; o[7] is about 0.040 fully open, 0.021 at reset, and 0.020 to 0.031 closed on the cube
            (the cube is 4.0 to 4.4 cm wide and is gripped at whatever angle it lies)
  o[9:12]   cube position
  o[12:16]  cube quaternion
  o[16:19]  cube position minus gripper position
Action: dx, dy, dz, three rotation numbers (kept at zero), gripper command (positive closes, only the sign matters).
A unit position action moves the gripper about 1.25 cm per step.

The program keeps no memory between steps. The stage is read from the finger opening:
open fingers mean "still reaching", fingers stopped by the cube mean "holding".
"""


def play(o):
    to_cube = o[16:19]          # cube minus gripper
    finger = o[7]

    # Horizontal: proportional move toward the cube.
    dx, dy = 9 * to_cube[:2]

    # Vertical: the sign depends only on the finger opening.
    #   fingers open (0.040)            -> 2 - 57*0.040 = -0.26, a slow descent until the fingertips rest on the table
    #   fingers stopped by the cube (0.020 to 0.031) -> +0.86 to +0.23, lift
    # The descent has to be gentle: with a hard push on the table the fingertips stick and cannot close.
    dz = 2 - 57 * finger

    # Gripper: close once the gripper is lower than the cube centre, which only happens when the fingertips
    # are on the table and the pads are level with the cube. While the cube is held the difference stays positive.
    grip = to_cube[2]

    return [dx, dy, dz, 0, 0, 0, grip]
