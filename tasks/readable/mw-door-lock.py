"""Meta-World door-lock, commented version of mw-door-lock.py (33 bytes): play=lambda o:(o[4:8]-o[:4])*4-.2
A proportional controller (gain 4) whose target is the tip of the lock lever shifted by -0.2/4 = -5 cm on every axis."""


def play(obs):
    hand_x, hand_y, hand_z, opening = obs[0], obs[1], obs[2], obs[3]
    lever_x, lever_y, lever_z = obs[4], obs[5], obs[6]
    one = obs[7]                     # first quaternion entry of the door, always 1 here
    dx = (lever_x - hand_x) * 4 - .2  # aim 5 cm to the left of the lever tip, which is still over the lever
    dy = (lever_y - hand_y) * 4 - .2  # aim 5 cm in front of it
    dz = (lever_z - hand_z) * 4 - .2  # aim 5 cm below it: this is what presses the lever down
    gripper = (one - opening) * 4 - .2  # slightly negative (open) until the contact moves the fingers, then it closes
    return dx, dy, dz, gripper
