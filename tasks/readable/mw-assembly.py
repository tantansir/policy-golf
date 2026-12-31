"""mw-assembly, commented version of mw-assembly.py (same action at every step).
The wrench always starts at the same place, with its handle under the point x = 0.13, y = 0.6; only the peg moves between episodes."""


def play(o):
    hand_x, hand_y, hand_z, opening = o[0], o[1], o[2], o[3]
    peg_x, peg_y, peg_z = o[36], o[37], o[38]
    if opening < 0.6:                       # the fingers hold the handle: carry the wrench to the peg
        goal_x, goal_y, goal_z = peg_x, peg_y, peg_z
    else:                                   # still closing: wait on the table at the handle
        goal_x, goal_y, goal_z = 0, 0.6, 0
    dx = (goal_x - hand_x) * 8 + 1          # +1 is 0.125 m: the ring is 0.13 m to the left of the handle
    dy = (goal_y - hand_y) * 8
    dz = (goal_z - hand_z) * 8 + dy * 2         # stay high while the peg is still far in y, so the ring comes down over the peg from above
    return dx, dy, dz, 0.3                  # the fingers close all the time, slowly at first contact
