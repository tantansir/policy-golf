"""mw-button-press, commented version of the 27-byte program  play=lambda o:o[4:8]-o[35:]
The action is the difference of two unrelated slices of the observation.
o[4:7] is the button (x, y, z), o[7] is the first quaternion number of the button (always 1).
o[35] is an unused quaternion slot of the previous frame (always 0), o[36:39] is the goal (x, y, z)."""
import numpy as np


def play(o):
    button_x, button_y, button_z, quat_w = o[4], o[5], o[6], o[7]
    unused, goal_x, goal_y, goal_z = o[35], o[36], o[37], o[38]
    dx = button_x - unused        # = button x: open-loop sideways drift, proportional to where the button is
    dy = button_y - goal_x        # about 0.6 to 0.8: forward
    dz = button_z - goal_y        # about -0.65: down
    effort = quat_w - goal_z      # about 0.88: close the gripper
    return np.array([dx, dy, dz, effort])
