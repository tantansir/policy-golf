"""Meta-World window-close, readable version of mw-window-close.py (28 bytes). Same behaviour.

Object 1 is the site "handleCloseStart", a point 2.4 cm to the right of the handle bar (the window starts open).
The action is (site / hand - 1) for x, y, z, which equals (site - hand) / hand: a proportional controller whose
gain is 1 / (hand coordinate), about 5 in x and z and about 1.5 to 2.5 in y. No gain constant is written.
The fourth number is 0 / opening - 1 = -1 (the fourth observation of object 1 is 0 in this task): gripper open.

What happens (observed in the traces, seed 0): the hand goes to the x of the site, then creeps forward in y.
After about 110 steps it meets the handle and the window starts to move. From then on the hand stays in contact
with the handle about 1.2 cm short of the site, the site moves away with the window, and the proportional term
keeps pushing until the window is closed (about 280 steps).

It relies on all three hand coordinates being positive. In particular the hand starts at x = +0.0045:
with a start at x <= 0 the sign of the x gain would be wrong. In this task the window is always at x = 0
and the handle between x = 0.05 and 0.21, so the hand stays at positive x.
"""


def play(obs):
    hand_and_gripper = obs[0:4]      # hand x, y, z and gripper opening
    site_and_zero = obs[4:8]         # handle site x, y, z and a quaternion entry that is 0 in this task
    return site_and_zero / hand_and_gripper - 1
