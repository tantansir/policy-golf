"""pix-peg-insert-side: readable version of the 142-byte program

    def play(o):P,a=o.values();s=a[3]<.44;q=sum((P@[s-.5,1-s*9,-1]>9).nonzero());return len(q)/180*(1-s)-.3,*([16+s-q[-1]/12.7,s*1.5]-a[1:3]*9),.1

Two stages, told apart by the gripper opening: open -> go to the peg; closed on the peg (opening below 0.44) -> go to the hole.
The gripper closes all the time with a small constant effort, so slowly (about 70 steps) that the hand is around the peg
before the fingers arrive.

One colour mask per stage, with the same line of code:
  stage 1: bright green pixels = the peg;    stage 2: dark red pixels (no green, no blue) = the front face of the box.
The last pixel of the mask in reading order (lowest row, rightmost pixel in it) is the near end of the peg, or the lower
right corner of the face. Both stay visible most of the time, while the arm hides much of the peg and of the box.
In this camera view, lines of constant y (depth, away from the robot) run along the diagonals row + column = constant, so
the sum row + column of that single pixel gives y (largest error over 400 first pictures: 3 cm for the peg, where the closing
fingers centre it anyway, and 1.3 cm for the hole).

Sideways the peg need not be measured exactly, because it can be gripped over a wide part of its length: the number
of green pixels (more when the peg is nearer to the camera, that is at larger x) sets the sideways speed of stage 1. In
stage 2 the hand moves to the left at 3 mm per step until the peg is in the hole; height and y are corrected at up to 1 cm
per step and are right before the tip arrives. A function of the current picture and hand state only; nothing is remembered.
"""


def play(obs):
    picture = obs["pixels"]
    hand_y, hand_z, opening = obs["agent_pos"][1], obs["agent_pos"][2], obs["agent_pos"][3]
    holding = opening < .44                         # False (0): reaching for the peg; True (1): the fingers have stopped on it

    if holding:
        score = picture @ [.5, -8, -1]              # high only where green and blue are almost zero: the face of the box
    else:
        score = picture @ [-.5, 1, -1]              # high only where green dominates red and blue: the peg
    rows, columns = (score > 9).nonzero()
    diagonal = rows[-1] + columns[-1]               # row + column of the last pixel of the mask

    if holding:
        dx = 0. - .3                                # constant speed to the left, into the hole
        dy = 16 + 1 - diagonal / 12.7 - hand_y * 9  # = 9 * (y of the hole - hand y);  y of the hole = 1.889 - diagonal / 114.3
        dz = 1.5 - hand_z * 9                       # = 9 * (0.167 - hand z): lift to the height of the hole
    else:
        dx = len(rows) / 180 - .3                   # the more green pixels, the further right the peg lies
        dy = 16 + 0 - diagonal / 12.7 - hand_y * 9  # = 9 * (y of the peg - hand y);   y of the peg = 1.778 - diagonal / 114.3
        dz = 0. - hand_z * 9                        # down to the table (the hand stops at its lower limit of 0.05)
    grip = .1                                       # weak, constant closing effort
    return dx, dy, dz, grip
