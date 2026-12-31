"""rs-Door, readable version of rs-Door.py (75 bytes). It returns the same action.

Observation o (23 numbers). object-state holds these keys in this order:
  o[0:3]    robot0_eef_pos: gripper position
  o[3:7]    robot0_eef_quat
  o[7:9]    robot0_gripper_qpos: finger positions
  o[9:12]   door_pos
  o[12:15]  handle_pos
  o[15]     hinge_qpos: door angle in radians (success is > 0.3)
  o[16:19]  door_to_eef_pos: door minus gripper
  o[19:22]  handle_to_eef_pos: handle minus gripper
  o[22]     handle_qpos: angle of the lever in radians (0 at rest, at most 1.57; the latch is on by default in robosuite)
Action: dx, dy, dz, three rotation numbers (kept at zero), gripper command (positive closes, only the sign matters).

The door stands at about y = -0.34 and opens toward +y. Its lever is a horizontal bar along x with its pivot at the +x end.
The gripper starts in front of the lever and slightly below it. The fingers open along y, so they can straddle the bar from above.
No memory between steps.
"""


def play(o):
    to_handle = o[19:22]
    lever = o[22]

    # x: aim 4.4 cm from the handle point toward the pivot, so the lever turns far with a small vertical movement
    dx = 9 * to_handle[0] + .4

    # y: go over the lever; once it is turned by about 1 radian the ninth power becomes large and the gripper pulls the door open
    dy = 9 * to_handle[1] + lever ** 9

    # z: up while the gripper is more than 4 cm in front of the lever, down when it is over it (this also pushes the lever down);
    # the pull/9 term eases the downward push once the lever is turned by about 1.3 radians, so the fingers do not slide off it
    pull = lever ** 9
    dz = pull / 9 - 4 - 99 * to_handle[1]

    # gripper: open while it is above the handle point, closed when it is below
    grip = to_handle[2]

    return [dx, dy, dz, 0, 0, 0, grip]
