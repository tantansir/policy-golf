"""mw-peg-unplug-side, commented version of mw-peg-unplug-side.py (same action at every step)."""


def play(o):
    dx = (o[4] - o[0]) * 9                  # plug minus hand
    dy = (o[5] - o[1]) * 9
    dz = (o[6] - o[2]) * 9
    close = (o[7] - o[3]) * 9               # o[7] is the first number of the plug's quaternion, 1 while it is level: 1 - opening, so closing speeds itself up
    # dx + dy: stay to the right of the plug until the hand is level with it in y (the plug is always at larger y than the hand)
    # close + dx: dx is negative during the approach and keeps the fingers open until the hand has arrived
    return dx + dy, dy + dy, dz + dy, close + dx
