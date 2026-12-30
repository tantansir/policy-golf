"""rs-Stack, readable version of rs-Stack.py. It returns exactly the same action.

Observation o (32 numbers):
  o[0:3]    gripper position
  o[3:7]    gripper quaternion (x, y, z, w); for a gripper that points down, (x, y) is about (cos(yaw/2), sin(yaw/2))
  o[7:9]    finger positions; o[7] is about 0.040 open, 0.021 at reset, and 0.020 to 0.028 closed on cube A
            (the cube is gripped at whatever angle it lies, so its width between the fingers varies)
  o[9:12]   cube A position (the cube to pick up, 4 cm wide; its centre rests at z = 0.82)
  o[12:16]  cube A quaternion
  o[16:19]  cube B position (the base cube, 5 cm wide, top face at z = 0.85)
  o[19:23]  cube B quaternion
  o[23:26]  B minus A
  o[26:29]  A minus gripper
  o[29:32]  B minus gripper
Action: dx, dy, dz, rotation about x, y, z, gripper command (positive closes, only the sign matters).

Success in robosuite: A is above z = 0.84, A touches B, and the two finger pads do not both touch A.
The program therefore carries A over B and opens the fingers; A drops about 4 cm onto B.

No memory between steps. The stage is read from the observation: the finger opening tells "reaching" from
"holding", and the height of A tells "lifting" from "carrying".
"""


def play(o):
    a_to_b = o[23:25]                 # horizontal vector from A to B
    grip_to_a = o[26:29]              # A minus gripper
    a_height = o[11]
    finger = o[7]

    # Horizontal target: cube A until A is carried high enough to clear B (bottom of A 1 cm above B), then cube B.
    lifted = a_height > .88
    if lifted:
        dx, dy = 9 * a_to_b           # move A over B
    else:
        dx, dy = 9 * grip_to_a[:2]    # move the gripper over A (this is about zero while A is held)

    # Vertical: one linear rule in the finger opening and the height of A.
    #   fingers open (0.040), A on the table  -> -0.27: slow descent until the fingertips rest on the table
    #   fingers stopped by A (0.026)          -> positive, and zero when A reaches z = 0.91, so A is held at that height
    #                                            (between 0.89 and 0.97 for the other grip widths)
    dz = 6.5 - 5.5 * a_height - 57 * finger

    # Yaw: the fingers open along the gripper's y axis. If B lies mostly in the y direction from A, a finger
    # would land on B (this happened in 5 of 72 episodes), so the gripper turns by 90 degrees, which is the
    # quaternion y component 0.7; otherwise it stays at 0. Written out: 5 * (0.7 * b_is_along_y - o[4]).
    b_is_along_y = a_to_b[1] ** 2 > a_to_b[0] ** 2
    yaw = b_is_along_y * 3.5 - o[4] * 5

    # Gripper: close when the gripper is at most 1 cm above the centre of A; open when A is within 1 cm of B
    # horizontally (that is the release above B).
    over_b = a_to_b @ a_to_b < 1e-4
    grip = grip_to_a[2] + .01 - over_b

    return [dx, dy, dz, 0, 0, yaw, grip]
