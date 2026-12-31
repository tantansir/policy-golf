"""Meta-World faucet-close, commented version of mw-faucet-close.py (28 bytes): play=lambda o:12-o[1::12]*23
The slice picks entries 1, 13, 25 and 37: the hand's y, an entry that is always 0, a quaternion entry that is always 1,
and the goal's y. Nothing about the position of the faucet handle is used."""


def play(obs):
    hand_y = obs[1]
    zero = obs[13]
    one = obs[25]
    goal_y = obs[37]                      # 0.80 to 0.85
    dx = 12 - hand_y * 23                 # right while the hand is in front of y = 12/23 = 0.522, left beyond it
    dy = 12 - zero * 23                   # = 12, clipped to 1: always forward
    dz = 12 - one * 23                    # = -11, clipped to -1: always down (the hand ends up sliding on the table)
    gripper = 12 - goal_y * 23            # < -6, clipped to -1: open
    return dx, dy, dz, gripper
