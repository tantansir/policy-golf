"""rs-NutAssemblyRound, readable version of rs-NutAssemblyRound.py (129 bytes). It returns the same action.

Observation o (23 numbers). object-state holds these keys in this order:
  o[0:3]    robot0_eef_pos: gripper position
  o[3:7]    robot0_eef_quat (x, y, z, w)
  o[7:9]    robot0_gripper_qpos: o[7] is 0.040 open, 0.021 at reset, 0.011 closed on the nut wall
  o[9:12]   RoundNut_to_robot0_eef_pos: nut position in the gripper frame; o[11] is about (gripper height - nut height); zero in the first observation
  o[12:16]  RoundNut_to_robot0_eef_quat (not used)
  o[16:19]  RoundNut_pos: centre of the hole in the world (z = 0.83 on the table)
  o[19:23]  RoundNut_quat (x, y, z, w); flat nut: z = sin(yaw/2), w = cos(yaw/2)
Action: dx, dy, dz, three rotation numbers (kept at zero), gripper command (positive closes, only the sign matters).

Fixed geometry: the round peg stands at (0.23, -0.10), radius 2 cm, top at z = 0.95. The hole's inner radius is about 3.1 cm,
the ring wall is 2.25 cm thick and its middle lies 4.2 cm from the centre. One finger goes into the hole and one outside, and they
pinch the ring wall. The ring looks the same from every side, so no turning is needed; the only thing to avoid is the handle.
No memory between steps: the finger opening tells "reaching" from "holding".
"""


def play(o):
    nut = o[16:19]
    holding = o[7] < .015

    if holding:
        # Lift and carry at the same time: servo the hole centre to a point 15 cm above the peg top.
        error = (.23, -.1, 1.1) - nut
    else:
        # The fingers open along y, so the grasp point is about 4 cm from the centre along y, on the side away from the handle.
        # At reset the quaternion has z >= 0, so w > 0 means that the handle points to +y.
        handle_points_to_plus_y = o[22] > 0
        side = .04 - handle_points_to_plus_y / 12
        error = nut - o[:3] + (0, side, 0)

    # The lower vertical gain makes the sideways motion finish before the fingers reach the nut.
    dx, dy, dz = error * (9, 9, 3)

    # Close when the gripper is within 1 cm of the nut's height; the finger term widens this window once the fingers have closed.
    # Open when the hole centre has passed x = 0.22; the nut then falls onto the peg.
    release = o[16] > .22
    grip = .05 - o[11] - o[7] - release

    return [dx, dy, dz, 0, 0, 0, grip]
