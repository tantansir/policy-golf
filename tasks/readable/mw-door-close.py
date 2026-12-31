"""Meta-World door-close, commented version of mw-door-close.py (22 bytes): play=lambda o:o[19::5]
The slice picks entries 19, 24, 29 and 34 of the 39 numbers. They are the hand's y one step earlier, the door handle's
height one step earlier, and two entries that are always zero in this task."""


def play(obs):
    previous_hand_y = obs[19]        # about 0.60 at the start, 0.71 at the end
    previous_handle_height = obs[24]  # 0.15, the handle never changes height
    dx = previous_hand_y             # fast motion to the right (6 to 7 mm per step), towards the open door
    dy = previous_handle_height      # slow motion forward (1.5 mm per step)
    dz = obs[29]                     # empty entry, 0: stay at the starting height
    gripper = obs[34]                # empty entry, 0: no gripper effort
    return dx, dy, dz, gripper
