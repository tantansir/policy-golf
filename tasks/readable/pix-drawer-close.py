"""pix-drawer-close, commented version of pix-drawer-close.py (same action at every step).

Open loop: neither the picture nor the hand position is used. The hand always starts at (0.00, 0.60, 0.20), just above the front
board of the pulled-out drawer, wherever the drawer stands between x = -0.1 and 0.1. One constant push is therefore enough.

[-1,1]*2 is the list [-1, 1, -1, 1]."""


def play(o):
    left = -1       # a drift to the left that is not needed; it is there because the list is written as [-1,1]*2
    forward = 1     # pushes the front board back, about 1 cm per step
    down = -1       # keeps the finger tips on the board
    close = 1       # the fingers close and make one solid tip
    return [left, forward, down, close]
