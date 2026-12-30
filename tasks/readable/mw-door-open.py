"""Door-open (Meta-World v3): readable version of the 43-byte program

    play=lambda o:(o[[2,5,4,3]]-o[[6,1,0,6]])*9

One rotation rule around the door handle, in the vertical plane that contains the pulling direction (x):
  left of the handle  -> rise,        above the handle -> move right,
  right of the handle -> sink,        below the handle -> move left (this is the pull that swings the door open).
In depth (y) the hand simply follows the handle. The hand therefore flies over the handle, comes down on its far side
and drags it back; the same four lines do the approach, the hooking and the pull.
"""


def play(obs):
    hand_x, hand_y, hand_z, gripper = obs[0], obs[1], obs[2], obs[3]
    handle_x, handle_y, handle_z = obs[4], obs[5], obs[6]

    dx = (hand_z - handle_z) * 9     # higher than the handle: go right; lower: go left (pull)
    dy = (handle_y - hand_y) * 9     # keep level with the handle in depth
    dz = (handle_x - hand_x) * 9     # handle still to the right: rise; handle to the left: sink
    grip = (gripper - handle_z) * 9  # always positive (opening >= 0.3, handle height 0.15): keep the gripper closed
    return dx, dy, dz, grip
