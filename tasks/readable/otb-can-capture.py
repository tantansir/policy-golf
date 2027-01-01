"""Catch a can that rolls down a ramp onto a table and lift it (OnTimeBench, can_capture). The same program as can_capture.py, written out.

The can (radius 24 mm, 90 mm long) lies across the ramp and rolls along +y. The ramp is 5 to 15 degrees steep, so it arrives at very different times and speeds. The hand waits above the
foot of the ramp; at the right moment it drops around the can, closes, and lifts as soon as the fingers feel the can between them. No state is kept between the calls."""


def play(o):
    hand_x, hand_y = o[0], o[1]                                # grip point between the finger tips (robot frame, m)
    finger = o[7]                                              # position of one finger: 0.04 open, 0.024 when the can is between the fingers
    can_x, can_y = o[9], o[10]                                 # centre of the can; the ramp ends at y = -0.06
    step = o[32]                                               # 20 steps per second

    # The moment to grasp: distance rolled against time passed. A fast can is ahead of this line early and far up the ramp, a slow one only near the foot,
    # so the lead time fits every ramp angle and friction. It turns false again later; the fingers then hold their last command.
    now = can_y * 110 + 28 > step
    reach = now / 16                                           # 0 while waiting, 0.0625 afterwards; used three times

    target_x = can_x                                           # stay above the can sideways
    target_y = reach                                           # wait at y = 0, then move 6 cm along with the can
    lift = 0.03 // finger                                      # 0 while the fingers are open, 1 when they are closed to less than 30 mm each
    move_z = lift - reach                                      # wait at the present height (0), go down (-0.0625 per command), or lift (+1, clipped to 0.1)
    turn_z = -0.2                                              # turn slowly all the time: the fingers start at 136 degrees and pass 90 degrees (along y) at the moment of the grasp
    grip = reach                                               # positive: close, 0: hold
    return [target_x - hand_x, target_y - hand_y, move_z, 0, 0, turn_z, grip]
