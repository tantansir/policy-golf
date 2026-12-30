"""rs-NutAssemblySquare, readable version of rs-NutAssemblySquare.py. It returns the same action
(the short file writes the gain 6 as 1667 * 0.06 * 0.06 = 6.0012; nothing else differs).

Observation o (23 numbers):
  o[0:3]    gripper position
  o[3:7]    gripper quaternion (x, y, z, w). A gripper that points straight down with yaw a has
            (x, y, z, w) = (cos(a/2), sin(a/2), 0, 0); non-zero z, w mean that the gripper is tilted
  o[7:9]    finger positions (o[7] positive, o[8] negative); o[7]-o[8] is the total opening:
            about 0.079 open, 0.030 closed on the nut handle, 0.042 at reset
  o[9:12]   nut position in the gripper frame (zero in the very first observation; not used)
  o[12:16]  nut quaternion in the gripper frame; with the gripper pointing down and the nut flat,
            (o[12], o[13]) = (-cos(D/2), sin(D/2)) where D = nut yaw - gripper yaw
  o[16:19]  nut position in the world: centre of the square hole (the nut lies at z = 0.83 on the table)
  o[19:23]  nut quaternion (x, y, z, w); flat nut: z = sin(yaw/2), w = cos(yaw/2)
Action: dx, dy, dz, rotation about the world x, y, z axes, gripper command (positive closes, only the sign matters).

Fixed geometry used as constants: the square peg stands at (0.23, 0.10) and its top is at z = 0.95.
The handle is a 3.2 cm wide bar along the nut's own x axis; the grasp point is 6 cm from the hole centre.
The hole is 4.55 cm wide and the peg 3.2 cm, so the nut has to be turned to within about 15 degrees of square.

Plan, read from the observation at every step (no memory):
  nut low  -> turn the fingers across the handle, come down on the handle, close, lift
  nut high -> carry the hole centre over the peg while turning the nut square, then let go; the nut falls onto the peg.
"""

PEG = (.23, .1)


def play(o):
    nut = o[16:18]
    nut_z = o[18]
    qz, qw = o[21], o[22]
    cos_yaw = 1 - 2 * qz * qz          # nut yaw from its quaternion
    sin_yaw = 2 * qz * qw
    opening = o[7] - o[8]              # total finger opening
    above = nut_z - o[2]               # nut height minus gripper height (negative while the gripper is above)

    high = nut_z > .97                 # a flat nut then clears the top of the peg (0.95) by 1 cm
    to_peg = PEG - nut                 # horizontal error of the hole centre

    # Horizontal.
    if high:
        dx, dy = to_peg * 20           # servo the hole centre onto the peg
    else:
        handle = nut + (.06 * cos_yaw, .06 * sin_yaw)
        dx, dy = (handle - o[:2]) * 20     # servo the gripper onto the handle

    # Vertical, the smaller of two rules.
    #   fingers open:    4*above - 0.03  approaches the nut's height and then rests on the table with a very light push
    #                    (a hard push makes the fingertips stick to the table, and then they cannot close)
    #   fingers closed on the handle (opening < 0.033): the same plus 1, i.e. lift at full speed
    #   9 - 9*nut_z:     slows the lift down and holds the nut centre near z = 1.0
    holding = opening < .033
    dz = min(holding + 4 * above - .03, 9 - 9 * nut_z)

    # Keep the gripper pointing straight down. The controller only takes rotation increments, so a tilt that
    # builds up while the arm moves is never undone by itself; a tilted gripper carries a tilted nut, which jams on the peg.
    # The world-frame tilt is read from the quaternion's z, w components and turned back.
    x, y, z, w = o[3:7]
    level_x = 9 * (x * w - y * z)
    level_y = 9 * (x * z + y * w)

    # Yaw.
    if high:
        # 3*sin(2*yaw): turns the nut (with the gripper) to yaw = +90 or -90 degrees, whichever is nearer.
        # The hole is then square to the peg and the handle points sideways, which keeps the arm within reach.
        yaw = 6 * sin_yaw * cos_yaw
    else:
        # 3*sin(2*D): turns the gripper until its fingers are across the handle (D = 0 or 180 degrees).
        yaw = 3 * ((o[12] - 1j * o[13]) ** 4).imag

    # Gripper: close when the gripper is less than 4 mm above the nut's height (fingertips almost on the table).
    # The finger term widens that window to about 3 cm once the fingers have closed, so lifting cannot reopen them.
    # Let go when the hole centre is within 3 mm of the peg axis.
    release = to_peg @ to_peg < 9e-6
    grip = above + .044 - o[7] - release

    return [dx, dy, dz, level_x, level_y, yaw, grip]
