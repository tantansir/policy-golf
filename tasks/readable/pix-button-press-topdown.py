"""pix-button-press-topdown, commented version of pix-button-press-topdown.py (same action at every step).

BLIND: neither the picture nor the hand position is used, only a step counter.
The red cap of the button is 8.6 cm wide and the box stands somewhere in a field of 20 x 10 cm. The hand goes up and down like a
woodpecker, about nine times in 500 steps, and each time it comes down at another x. A finger that lands anywhere on the cap presses it all the way,
so a few well spread blows cover almost the whole field. It fails for some boxes at the right edge: 12 of the 13 failures on the held-out
seeds have the box at x > 0.087, where no blow lands."""

n = 1                               # the clock, module-level state (common.py loads a fresh copy for every episode)


def play(o):
    global n
    n += .15
    # Commands are clipped to -1..1 (1 cm per step), so a saw tooth is "full speed one way, then full speed the other way".
    x = n % 6 - 3                   # left and right, period 40 steps
    y = 2 / n                       # forward, slower and slower: hand at y = 0.71 at step 81, 0.81 at 189, 0.90 at 451
    z = -n % 8 - 4                  # up and down, period 53 steps; 4 swings in x take as long as 3 blows, so the x of the blows changes
    return x, y, z, 0               # gripper open
