"""Peg-insert-side (Meta-World v3): readable version of the 66-byte program

    play=lambda o:(*(o[4:7]-o[:3],o[36:]-o[4:7])[o[3]<.44]*(1,9,9),.1)

Two proportional controllers and one test. The gripper closes all the time with a weak constant effort, so slowly
(about 70 steps) that the hand is already around the peg when the fingers arrive. The finger opening tells the stage:
open -> move the hand to the peg; closed on the peg -> move the peg to the hole. The gain along the peg axis (x) is
9 times smaller than the others, so the peg is lifted and lined up with the hole before its tip reaches the wall.
No memory between steps.
"""


def play(obs):
    hand = obs[0:3]
    gripper = obs[3]          # finger opening: 1.0 open, about 0.40 when holding the peg, 0.30 closed on nothing
    peg = obs[4:7]            # the peg's grasp point
    hole = obs[36:39]         # goal point, 6.6 cm inside the hole

    if gripper < .44:         # fingers have stopped on the peg
        error = hole - peg    # carry: bring the grasp point to the goal point (the peg tip enters the hole on the way)
    else:
        error = peg - hand    # reach: go to the peg; the table height limit stops the hand at grasping height
    dx, dy, dz = error * (1, 9, 9)   # slow along the peg, fast sideways and vertically
    return dx, dy, dz, .1            # weak, constant closing effort
