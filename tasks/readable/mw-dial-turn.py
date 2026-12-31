"""Meta-World dial-turn, commented version of mw-dial-turn.py (38 bytes): play=lambda o:[*(o[4:7]-o[:3])*6+.1,1]
A proportional controller with gain 6 whose target is the marker on the rim of the dial shifted by .1/6 = +1.7 cm."""


def play(obs):
    hand_x, hand_y, hand_z = obs[0], obs[1], obs[2]
    marker_x, marker_y, marker_z = obs[4], obs[5], obs[6]  # a point 5 cm from the axis that turns with the dial
    dx = (marker_x - hand_x) * 6 + .1     # aim 1.7 cm to the right of the marker
    dy = (marker_y - hand_y) * 6 + .1     # aim 1.7 cm behind the marker
    dz = (marker_z - hand_z) * 6 + .1     # the marker is at height 0: down until the hand touches the knob
    return dx, dy, dz, 1                  # gripper closed
