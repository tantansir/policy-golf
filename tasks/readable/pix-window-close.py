"""pix-window-close, commented version of pix-window-close.py (same action at every step). The program is given a picture and does not use it.

The hand drives forward all the time until the window frame stops it. Its own y tells how far it has come: at first it moves to the right,
past the handle, and once it is deeper than y = 0.6 it turns to the left and pushes the window shut."""


def play(o):
    y = o["agent_pos"][1]                       # the hand's own position, forward
    return [3 - 5 * y, 1, 0, 0]                 # right while y < 0.6, left afterwards; always forward
