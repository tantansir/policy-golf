"""mw-coffee-push, commented version of mw-coffee-push.py (same action at every step)."""


def play(o):
    hand_x, hand_y, hand_z, opening = o[0], o[1], o[2], o[3]
    if opening < 0.7:                       # the fingers have closed on the mug
        x, y = o[36], o[37]                 # drag it to the goal
    else:
        x, y = o[4], o[5]                   # go over the mug
    return (x - hand_x) * 9, (y - hand_y) * 9, -0.3, 0.05   # sink 3 mm per step and close slowly, all the time
