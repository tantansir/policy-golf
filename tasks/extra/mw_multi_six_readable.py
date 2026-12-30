"""One program for all six tasks: reach, push, pick-place, button-press-topdown, window-open, window-close.
Readable version of multi_six.py (92 bytes). Same behaviour.

    target  = the goal if the gripper has closed (opening < 0.5), otherwise object 1
    e       = target - hand
    x       = 99 * e_x
    y       = 99 * (e_x + e_y)
    z       =  2 * (e_x + e_y + e_z)          running sum: aim above the target while it is far away
    gripper = close (+1) if hand_z * opening**9 < 0.06 + obs[7], else open (-1)

What this does in each task:
  reach, push, pick-place (object 1 is the puck, obs[7] is about 0):
      the hand moves over the puck at full speed and comes down slowly (vertical gain 2), so the puck
      is between the fingers when they arrive. The gripper closes when the hand is at the bottom
      (z < 0.06 with the gripper open, opening**9 about 1) and stays closed afterwards
      (opening**9 is about 0.001 once the fingers hold the puck). A closed gripper switches the target
      to the goal, and the puck is carried there. Reach is solved as a side effect: the fingertips
      arrive at the goal together with the puck.
  button-press-topdown (object 1 is the button top, obs[7] = 0.707 in this task only):
      the test is true from the first step, so the gripper closes and the target becomes the "goal",
      the hole 9 cm below the button top. The running sum makes the hand climb while the button is far
      ahead and come down at the end, on the button, which is pushed down.
  window-open, window-close (object 1 is a point next to the handle bar, obs[7] = 0):
      the hand never goes below z = 0.06, so the gripper never closes and the target stays that point.
      With gain 99 the controller is nearly bang-bang, the hand oscillates around the point and knocks
      the bar, which is next to it on the side the window has to move to.
The same bang-bang gain shakes the puck while it is carried; this is why reach (487/500) and pick-place
(494/500) are below 99% on development seeds 0-499, while the other four tasks are at 499/500 or better.
No memory: the stage is read from the gripper opening obs[3].
"""
XY_GAIN = 99
Z_GAIN = 2


def play(obs):
    hand = obs[0:3]
    opening = obs[3]                      # 1 = open, about 0.45 when holding the puck, 0.3 when empty and closed
    target = obs[36:39] if opening < 0.5 else obs[4:7]
    ex, ey, ez = target - hand
    close = hand[2] * opening ** 9 < 0.06 + obs[7]
    return [XY_GAIN * ex, XY_GAIN * (ex + ey), Z_GAIN * (ex + ey + ez), 1 if close else -1]
