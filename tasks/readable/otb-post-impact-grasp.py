"""Grasp a T-shaped puck on a conveyor belt after a striker has hit it (OnTimeBench, post_impact_grasp). The same program as post_impact_grasp.py, written out.

The puck rides on a belt along +y, is struck from the left or from the right at y = -0.13 m, turns by 18 to 88 degrees and then rides on with a fixed yaw angle. Its stem (24 mm wide, pointing
to -y in its own frame) is the only place where the fingers fit: they have to close along the puck's own x axis, about 35 mm behind its centre. After a hold of 50 ms it has to be lifted by 5 cm.
No states and no plan: every step the hand is told how far it is from a target that follows from the pose of the puck and the clock."""


def play(o):
    hand_x, hand_y, hand_z = o[0], o[1], o[2]                  # grip point between the finger tips (robot frame, m)
    hand_half_cos = o[3]                                       # cos(a / 2), a = direction in which the fingers close (90 degrees at the start)
    hand_tilt = o[6]                                           # 0 when the hand points straight down
    puck_x, puck_y, puck_z = o[9], o[10], o[11]                # centre of the puck; x = 0.56 on the middle of the belt, puck_z = -0.1 on the belt
    puck_half_sin = o[14]                                      # sin(yaw / 2): positive after a strike from the left, negative after one from the right
    step = o[32]                                               # 20 steps per second

    # Sideways: the stem lies 0.56 / 9 * sin(yaw / 2) = about 0.035 * sin(yaw) beside the centre, on the side to which the puck has turned.
    target_x = puck_x * (1 + puck_half_sin / 9)
    # Along the belt: simply the centre. The arm follows a moving target about 25 mm behind, and behind the centre is where the stem is.
    target_y = puck_y
    # Height: a slow saw tooth of the clock. From 0 down to -0.1 m (the belt) in 70 steps, far above the puck during the strike and around the stem from step 55 on;
    # at step 70 it jumps back to 0: this is the lift of 10 cm.
    target_z = puck_z * (step / 70 % 1)

    # Keep the hand upright: turning commands are relative to the measured pose, so small errors would add up to a tilt of 30 degrees.
    turn_y = 3 * hand_tilt
    # Turn about the vertical axis until cos(a / 2) = -sin(yaw / 2), that is a = yaw + 180 degrees: the fingers close along the x axis of the puck.
    # Before the strike the yaw is 0, so the hand waits at 180 degrees and both strike directions need at most 88 degrees more, one to the left, one to the right.
    turn_z = puck_half_sin + hand_half_cos

    # Fingers: open while the hand is at y < 0, close as soon as it has passed y = 0 (they also close at the start, which does no harm: they are open again long before the strike).
    grip = hand_y
    return [target_x - hand_x, target_y - hand_y, target_z - hand_z, 0, turn_y, turn_z, grip]
