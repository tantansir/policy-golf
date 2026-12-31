"""Meta-World lever-pull, commented version of mw-lever-pull.py (33 bytes): play=lambda o:[*o[4:7]/o[:3]-1,1]
lever/hand - 1 = (lever - hand)/hand: a proportional controller to the tip of the lever whose gain on each axis is
1/(hand coordinate)."""


def play(obs):
    hand_x, hand_y, hand_z = obs[0], obs[1], obs[2]
    lever_x, lever_y, lever_z = obs[4], obs[5], obs[6]
    dx = lever_x / hand_x - 1             # large gain, because hand_x is small (it starts at 0.005)
    dy = lever_y / hand_y - 1             # gain about 2
    dz = lever_z / hand_z - 1             # gain about 4
    return dx, dy, dz, 1                  # gripper closed
