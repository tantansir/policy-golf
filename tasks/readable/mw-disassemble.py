"""mw-disassemble, commented version of mw-disassemble.py (same action at every step)."""


def play(o):
    hand_x, hand_y, hand_z, opening = o[0], o[1], o[2], o[3]
    handle_x, handle_y, handle_z = o[4], o[5], o[6]
    dx = (handle_x - hand_x) * 9            # stay above the handle of the wrench
    dy = (handle_y - hand_y) * 9
    dz = 0.9 - opening                      # open fingers (1.0): sink 1 mm per step; closed on the handle (0.5): rise 4 mm per step
    grip = 1 if hand_z < handle_z * 3 else 0  # true when the hand is low enough around the handle, and still true when the handle is lifted
    return dx, dy, dz, grip
