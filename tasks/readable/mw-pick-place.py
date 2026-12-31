"""mw-pick-place, commented version of mw-pick-place.py (same action at every step).

The fingers close all the time with a small constant effort, which makes their opening a clock: the hand has time to reach the
puck before they are shut. The opening also says what to do next: above 0.6 the target is the puck, below it the puck is held and
the target is the goal. No memory."""


def play(o):
    hand = o[:3]
    held = o[3] < 0.6                       # 1 = open; the fingers have closed on the puck
    target = o[36:39] if held else o[4:7]   # the goal once the puck is held, the puck before that
    x, y, z = (target - hand) * 9
    return [x, y, z, 0.1]
