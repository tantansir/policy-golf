"""Drawer-close (Meta-World v3): readable version of the 23-byte program

    play=lambda o:o[2:6]-.3

The action is four consecutive observation entries minus 0.3. Nothing is aimed at the drawer: the motion is a fixed
push that works because the hand always starts right above the front board of the pulled-out drawer.
Same arithmetic as the short program, so the two give identical actions.
"""


def play(obs):
    hand_z = obs[2]      # about 0.195 at the start
    gripper = obs[3]     # finger opening: 1.0 = fully open, about 0.3 = fully closed
    handle_x = obs[4]    # where the drawer stands across the table, between -0.1 and 0.1
    handle_y = obs[5]    # 0.58 at the start (drawer pulled out); 0.70 or more counts as closed

    dx = hand_z - 0.3    # about -0.1: a slow drift to the left, a by-product of the slice trick
    dy = gripper - 0.3   # +0.7 at first, falls to 0 as the gripper closes: a forward push that stops by itself
    dz = handle_x - 0.3  # between -0.4 and -0.2: press down, so that the fingertip stays on the drawer front
    grip = handle_y - 0.3  # +0.28 or more: close the gripper slowly; the closing fingers are the clock of the push
    return dx, dy, dz, grip
