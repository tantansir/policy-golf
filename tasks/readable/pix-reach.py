"""pix-reach, commented version of pix-reach.py (same action at every step).

BLIND: neither the picture nor the hand position is used, only a step counter.
The goal can be anywhere in a box of 20 x 10 x 25 cm, and the test is passed at the first step at which the finger tips are within 5 cm
of it. The program does not look for the goal. It drives the finger tips through the whole box in 500 steps: left and right and up and
down with two different periods, so that the lines of one pass fall between those of the pass before, while the hand moves forward
more and more slowly."""

n = 2                               # the clock, module-level state (common.py loads a fresh copy for every episode)


def play(o):
    global n
    n += .12
    # Commands are clipped to -1..1 (1 cm per step), so a saw tooth from -4 to 4 is "full speed one way, then full speed the other way".
    x = n % 8 - 4                   # left for about 33 steps, then right for 33 steps; the hand swings between x = -0.14 and 0.14
    y = 1 / n                       # forward, slower and slower: the hand is at y = 0.75 at step 100, 0.80 at 200, 0.86 at 400
    z = -n % 9 - 5                  # up for 33 steps, down for 42 steps; the hand swings between 0.05 (its lowest height) and 0.33
    return x, y, z, 0               # the gripper stays open, it plays no role
