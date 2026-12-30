"""Drawer-open (Meta-World v3): readable version of the 35-byte program

    play=lambda o:(o[4],o[2]*7-1,-.1,0)

The hand sinks at a constant slow rate, and its height is used as a clock: above z = 1/7 = 0.143 it moves forward
(over the handle bar), below it moves backward (one finger is then behind the bar and pulls the drawer out).
Sideways it moves at a speed proportional to the drawer's sideways position, so that it is above the handle when the
finger comes down. No distance to the handle is ever computed in the forward direction: that part is open loop and
relies on the drawer always standing at the same depth (y) and height.
"""


def play(obs):
    hand_z = obs[2]
    handle_x = obs[4]        # sideways position of the drawer handle (the hand starts at x = 0)

    dx = handle_x            # sideways speed proportional to the offset: the hand has travelled it after 100 steps
    dy = hand_z * 7 - 1      # forward while higher than 0.143, backward (pull) once lower
    dz = -.1                 # sink 1 mm per step
    grip = 0                 # gripper stays open
    return dx, dy, dz, grip
