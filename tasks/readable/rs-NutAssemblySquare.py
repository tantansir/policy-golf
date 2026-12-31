"""rs-NutAssemblySquare, readable version of rs-NutAssemblySquare.py (186 bytes). It returns the same action.

Observation o (23 numbers):
  o[0:3]    gripper position
  o[3:7]    gripper quaternion (x, y, z, w); pointing straight down with yaw a: (x, y) = (cos(a/2), sin(a/2))
  o[7:9]    finger positions (o[7] positive, o[8] negative); o[7]-o[8] is the total opening: 0.079 open, 0.042 at reset, 0.021 closed on the nut wall
  o[9:12]   SquareNut_to_robot0_eef_pos: nut position in the gripper frame; o[11] is about (gripper height - nut height); zero in the first observation
  o[12:16]  SquareNut_to_robot0_eef_quat: nut quaternion in the gripper frame; (o[12], o[13]) = (-cos(D/2), sin(D/2)), D = nut yaw - gripper yaw
  o[16:19]  SquareNut_pos: centre of the square hole in the world (z = 0.83 on the table)
  o[19:23]  SquareNut_quat (x, y, z, w); flat nut: z = sin(yaw/2), w = cos(yaw/2)
Action: dx, dy, dz, rotation about world x, y, z, gripper command (positive closes, only the sign matters).

Fixed geometry: the square peg stands at (0.23, 0.10), its top at z = 0.95. The nut is a square frame of four walls, each 2.1 cm thick,
with a handle on its own +x side. The program does not use the handle. One finger goes into the hole and one outside, and they
pinch a wall next to the handle. Closing presses the wall flat against the finger pads, so afterwards the nut is square to the gripper.
No memory between steps: the finger opening tells "reaching" from "holding".
"""


def play(o):
    nut = o[16:19]
    qz, qw = o[21], o[22]
    reaching = o[7] - o[8] > .03

    if reaching:
        # Grasp point: 4 cm from the hole centre, at a right angle to the handle: 0.04*(sin(yaw), -cos(yaw)).
        # (o[20], the third number of the reversed slice o[22:19:-1], is about zero for a flat nut.)
        # The point is 1 cm below the nut, so the fingertips end up resting lightly on the table.
        side = (.08 * qz * qw, .08 * qz * qz - .04, .08 * qz * o[20] - .01)
        error = side + nut - o[:3]
        # 3*sin(2*D): turn the gripper until its fingers close across the wall (D = 0 or 180 degrees)
        yaw = 3 * ((o[12] - 1j * o[13]) ** 4).imag
    else:
        # Lift and carry at the same time: servo the hole centre to a point 15 cm above the peg top.
        error = (.23, .1, 1.1) - nut
        # -3*sin(4*a): turn the gripper, and the nut with it, to the nearest multiple of 90 degrees
        yaw = 3 * ((o[3] - 1j * o[4]) ** 8).imag

    # The lower vertical gain makes the sideways and turning motion finish before the fingers reach the nut.
    dx, dy, dz = error * (9, 9, 3)

    # Close when the gripper is within 5 mm of the nut's height. The finger term widens this window once the fingers have closed.
    # Open when the hole centre has reached x = 0.228, 2 mm before the peg axis; the nut then falls onto the peg.
    release = o[16] > .228
    grip = .045 - o[11] - o[7] - release

    return [dx, dy, dz, 0, 0, yaw, grip]
