"""Meta-World window-open, readable version of mw-window-open.py (31 bytes). Same behaviour.
(The same 31 bytes also solve window-close.)

Object 1 is the site "handleOpenStart": a point 2.6 cm to the left of the vertical handle bar,
i.e. the place where a hand should stand to push the bar to the right.
The program is a proportional controller that drives the hand to that point with a gain of 99.
With this gain every axis saturates (the action is clipped to +-1) unless the error is below 1 cm,
so the controller is close to bang-bang. The hand lags its target by a few steps, hence it
overshoots and oscillates by one to two centimetres around the site. The handle is next to the site
on the side the window has to move to, so the swings in that direction hit it and knock the window
open step by step; the site moves with the window and the hand follows it.
With a gain of 9 the hand does not oscillate and only 8 of 60 seeds succeed.
The fourth number, 99 * (0 - gripper opening), is negative: the gripper stays open.
"""
GAIN = 99


def play(obs):
    hand_and_gripper = obs[0:4]      # hand x, y, z and gripper opening
    site_and_zero = obs[4:8]         # handle site x, y, z and a quaternion entry that is 0 in this task
    return (site_and_zero - hand_and_gripper) * GAIN
