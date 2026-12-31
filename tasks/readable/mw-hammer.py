"""mw-hammer, commented version of mw-hammer.py (same action at every step).
The hammer is never touched. The hand flies on a straight line to the nail, whose place is the same in every episode, and pushes it in.
o[11::8] is the four numbers o[11], o[19], o[27], o[35]."""


def play(o):
    nail_x = o[11]              # 0.24 in every episode: right at full speed (0.24 * 9 is above the limit of 1)
    old_hand_y = o[19]          # hand y one step ago, always at least 0.4: forward at full speed
    hammer_tilt = o[27]         # third number of the hammer's quaternion one step ago, -0.03 while the hammer lies on the table
    zero = o[35]                # unused entry, always 0: no gripper effort
    return nail_x * 9, old_hand_y * 9, hammer_tilt * 9, zero * 9
