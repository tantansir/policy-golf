"""pix-drawer-open: readable version of the 66-byte program

    def play(o):P,a=o.values();return 2-P[58].mean()/59,a[2]*7-1,-.1,0

Only the sideways position of the drawer changes between episodes. It is read from the mean brightness of picture row 58
(all 128 columns, all three channels). The row crosses the bright floor, the green drawer, the arm and the wooden table; a
drawer at larger x (nearer to the camera) hides more of the bright floor, so the mean falls almost linearly with x: in the
first picture from 125.5 at x = -0.1 to 119.1 at x = +0.1. When the arm enters the row the mean drops by another 3 to 11,
which shifts the speed to the right; the constants were chosen with this effect included. The number is used as the
sideways speed, and the hand has covered the distance when the finger comes down.

The rest is the open-loop motion of the state-based program: the hand sinks 1 mm per step and its height is the clock.
Above z = 1/7 = 0.143 it moves forward over the handle bar, below it moves back, and the finger behind the bar pulls the
drawer out. A function of the current picture and hand position only; nothing is remembered.
"""


def play(obs):
    picture = obs["pixels"]
    hand_z = obs["agent_pos"][2]

    row_brightness = picture[58].mean()     # 119 to 126 at the start, 107 to 123 while the arm crosses the row
    dx = 2 - row_brightness / 59            # sideways speed: about -0.07 for x = -0.1, about +0.17 for x = +0.1
    dy = hand_z * 7 - 1                     # forward while higher than 0.143, backward (pull) once lower
    dz = -.1                                # sink 1 mm per step
    grip = 0                                # gripper stays open
    return dx, dy, dz, grip
