"""mw-coffee-pull, commented version of mw-coffee-pull.py (same action at every step)."""


def play(o):
    hand_x, hand_y, hand_z, opening = o[0], o[1], o[2], o[3]
    if opening < 0.6:                       # the fingers hold the mug
        x, y = o[36], o[37]                 # drag it to the goal
    else:
        x, y = o[4], o[5]                   # go over the mug
    grip = 1 if hand_z < 0.1 else 0         # close the fingers once they are around the mug
    return (x - hand_x) * 9, (y - hand_y) * 9, -0.1, grip   # sink 1 mm per step all the time
