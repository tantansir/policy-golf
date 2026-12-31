"""mw-handle-press, commented version of the 26-byte program  play=lambda o:o[4:8]-o[:4]"""
import numpy as np


def play(o):
    hand, opening = o[:3], o[3]
    handle, empty = o[4:7], o[7]          # o[7] is an empty quaternion slot, always 0 in this task
    move = handle - hand                  # proportional control to the handle with gain 1
    effort = empty - opening              # -opening: keep the gripper open
    return np.array([*move, effort])
