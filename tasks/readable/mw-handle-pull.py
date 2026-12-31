"""mw-handle-pull, commented version of mw-handle-pull.py (same action at every step).

Proportional control to the handle, with a running sum over the errors: the forward command also contains the sideways error, and the
vertical command contains all three. The gain is so high that the hand shakes around the handle, and every swing that comes up
from below lifts it a little further."""


def play(o):
    ex, ey, ez = o[4:7] - o[:3]             # handle minus hand
    grip = o[7] - o[3]                      # o[7] is 0 in this task: always negative, so the fingers stay open
    return [50 * ex, 50 * (ex + ey), 50 * (ex + ey + ez), 50 * (ex + ey + ez + grip)]
