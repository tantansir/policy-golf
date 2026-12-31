"""mw-coffee-button, commented version of the 24-byte program  play=lambda o:o[36::-12]
The slice reads the observation backwards in steps of 12: entries 36, 24, 12, 0."""
import numpy as np


def play(o):
    dx = o[36]       # goal x, which equals the button's x: open-loop sideways drift
    dy = o[24]       # height of the button in the previous frame, always about 0.3: moderate speed forward
    dz = o[12]       # empty slot of the second object, always 0: keep the height
    effort = o[0]    # x of the hand: a small number that hardly moves the gripper
    return np.array([dx, dy, dz, effort])
