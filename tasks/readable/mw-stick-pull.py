"""mw-stick-pull, commented version of mw-stick-pull.py (same action at every step)."""


def play(o):
    hand_x, hand_y, hand_z, opening = o[0], o[1], o[2], o[3]
    if opening > 0.5:                       # stick not held yet
        x, y, z = o[4], o[5], o[6]          # go to the stick
    elif hand_x < 0.14:                     # stick held, not yet through the handle
        x, y, z = o[11], o[12], o[13]       # go to the opening of the thermos handle
    else:                                   # stick inside the handle
        x, y, z = o[36], o[37], o[38]       # go to the goal; the stick drags the thermos along
    dx = (x - hand_x) * 9 - 0.3             # aim 3 cm to the left: the stick is held near its left end and sticks out to the right
    dy = (y - hand_y) * 9 - 0.1             # aim 1 cm short in y: makes up for the play of the stick inside the handle
    dz = (z - hand_z) * 9
    return dx, dy, dz, 0.2                  # the fingers close all the time
