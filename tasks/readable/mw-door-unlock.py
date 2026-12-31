"""Meta-World door-unlock, commented version of mw-door-unlock.py (33 bytes): play=lambda o:(o[4:8]-o[:4])*6-.1
A proportional controller (gain 6) whose target is the tip of the lock lever shifted by -0.1/6 = -1.7 cm on every axis."""


def play(obs):
    hand_x, hand_y, hand_z, opening = obs[0], obs[1], obs[2], obs[3]
    lever_x, lever_y, lever_z = obs[4], obs[5], obs[6]
    one = obs[7]                     # first quaternion entry of the door, always 1 here
    dx = (lever_x - hand_x) * 6 - .1
    dy = (lever_y - hand_y) * 6 - .1
    dz = (lever_z - hand_z) * 6 - .1
    gripper = (one - opening) * 6 - .1  # open until a contact moves the fingers, then it closes
    return dx, dy, dz, gripper
