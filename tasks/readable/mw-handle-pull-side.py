"""mw-handle-pull-side, commented version of the 44-byte program  play=lambda o:(o[[2,5,4,3]]-o[[38,1,0,0]])*5
In the x-z plane the action is a rotation around the point (handle x, goal z)."""
import numpy as np


def play(o):
    hand_x, hand_y, hand_z, opening = o[0], o[1], o[2], o[3]
    handle_x, handle_y, goal_z = o[4], o[5], o[38]
    dx = 5 * (hand_z - goal_z)         # right while above the goal height, left (toward the handle) while below it
    dy = 5 * (handle_y - hand_y)       # line up sideways with the handle
    dz = 5 * (handle_x - hand_x)       # down while to the right of the handle, up once past it
    effort = 5 * (opening - hand_x)    # positive: close the gripper
    return np.array([dx, dy, dz, effort])
