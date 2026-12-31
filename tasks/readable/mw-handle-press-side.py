"""mw-handle-press-side, commented version of the 30-byte program  play=lambda o:(o[4:8]-o[:4])*9"""
import numpy as np


def play(o):
    hand, opening = o[:3], o[3]
    target, q = o[4:7], o[7]              # position of the handle or button; q = empty quaternion slot, always 0: the effort is negative and the gripper stays open
    move = (target - hand) * 9            # proportional control to the target with gain 9
    effort = (q - opening) * 9
    return np.array([*move, effort])
