"""mw-stick-push, commented version of mw-stick-push.py (same action at every step).
The fingers close at a steady pace, so the finger opening (1 = open) serves as the clock of a fixed motion."""


def play(o):
    opening = o[3]
    stick_x = o[4]
    dx = 5.2 - 6 * opening + 3 * stick_x    # a little to the left while the fingers are open, to the right once they hold the stick
    dy = 0                                  # the hand starts at y = 0.6, in line with stick and thermos
    dz = 3 - 5 * opening                    # down while the opening is above 0.6, then up with the stick
    return dx, dy, dz, 0.2
