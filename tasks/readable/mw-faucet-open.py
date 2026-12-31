"""Meta-World faucet-open, commented version of mw-faucet-open.py (27 bytes): play=lambda o:o[19::6]*17-9
The slice picks entries 19, 25, 31 and 37: the hand's y one step earlier, a quaternion entry that is always 1, an entry
that is always 0, and the goal's y. Nothing about the position of the faucet handle is used."""


def play(obs):
    previous_hand_y = obs[19]
    one = obs[25]
    zero = obs[31]
    goal_y = obs[37]                      # 0.80 to 0.85
    dx = previous_hand_y * 17 - 9         # left while the hand is in front of y = 9/17 = 0.529, right beyond it
    dy = one * 17 - 9                     # = 8, clipped to 1: always forward
    dz = zero * 17 - 9                    # = -9, clipped to -1: always down (the hand ends up sliding on the table)
    gripper = goal_y * 17 - 9             # > 4, clipped to 1: close
    return dx, dy, dz, gripper
