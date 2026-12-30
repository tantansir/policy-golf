"""One program for three tasks: button-press-topdown, window-open, window-close.
Readable version of multi_button_windows.py (40 bytes). Same behaviour.

e = (object - hand) for x, y, z, and (quaternion entry - gripper opening) as a fourth number.
The action is the running sum of e, times a gain of 99:
    x: e_x                      go to the object in x
    y: e_x + e_y                go to the object in y (the x error is added, it vanishes quickly)
    z: e_x + e_y + e_z          aim ABOVE the object by the remaining horizontal distance,
                                so the hand rises while it is far and comes down at the end
    gripper: the sum of all four
Button: the object is the button top, 45 cm ahead in y, so the hand first climbs at full speed and then
descends on the button; the sum is positive at the start, the gripper closes, and the closed fingers
land on the cap and push it down (the hand position is 4.5 cm above the fingertips, so e_z stays negative).
Windows: the object is a point next to the handle bar. With gain 99 the controller is nearly bang-bang and
the hand oscillates by one to two centimetres around that point; the bar is next to it on the side the window
has to move to, so the swings knock the bar in the right direction until the window is open or closed.
The gripper stays open (fourth number negative).
"""
GAIN = 99


def play(obs):
    e = obs[4:8] - obs[0:4]
    ax = e[0]
    ay = e[0] + e[1]
    az = e[0] + e[1] + e[2]
    grip = e[0] + e[1] + e[2] + e[3]
    return [GAIN * ax, GAIN * ay, GAIN * az, GAIN * grip]
