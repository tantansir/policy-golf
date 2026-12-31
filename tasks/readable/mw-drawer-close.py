"""mw-drawer-close, commented version of mw-drawer-close.py (same action at every step).

A constant action. The hand moves forward and down at full speed, runs into the open drawer and pushes it shut. The program does not
look at the observation at all."""


def play(o):
    left, forward, down, close = -1, 1, -1, 1
    return [left, forward, down, close]
