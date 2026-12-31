"""mw-button-press-wall, commented version of the 24-byte program  play=lambda o:o[36::-11]
The slice reads the observation backwards in steps of 11: entries 36, 25, 14, 3."""
import numpy as np


def play(o):
    dx = o[36]       # goal x, which equals the button's x: open-loop sideways drift
    dy = o[25]       # first quaternion number of the button in the previous frame, always 1: full speed forward
    dz = o[14]       # empty slot of the second object, always 0: keep the height, just above the wall
    effort = o[3]    # gripper opening, positive: close the gripper
    return np.array([dx, dy, dz, effort])
