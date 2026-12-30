"""Meta-World button-press-topdown, readable version of mw-button-press-topdown.py (30 bytes). Same behaviour.
(The same 30 bytes also solve window-close.)

Object 1 is the top of the button. The program is a proportional controller with gain 9 that drives
the hand straight to that point; the same subtraction also produces the gripper command.

What happens physically (observed in the traces, seed 0; I can describe it but not derive it):
  1. The hand rises to the height of the button top and approaches from the front with the gripper open.
  2. The leading finger runs into the side of the button cap and is pushed back, so the measured
     gripper opening falls.
  3. The fourth number is 9 * (0.707 - opening), where 0.707 is a quaternion entry of the button body
     that is constant in this task. When the opening falls below 0.707 the command turns positive
     and the gripper closes on the edge of the cap.
  4. The fingers first lift the cap by about 2 cm (the hand follows it up), then slip over its edge and
     push it down; the hand keeps following the button top, so the press continues to the bottom.
This takes about 250 steps on average and depends on contact details and on the soft joint limit of
the button. multi_button_windows.py (40 bytes) presses in about 60 steps by coming down on the button
from above, which is the mechanism one would design on purpose.
"""
GAIN = 9


def play(obs):
    hand_and_gripper = obs[0:4]        # hand x, y, z and gripper opening (1 = open)
    button_and_quat0 = obs[4:8]        # button top x, y, z and the constant 0.707
    return (button_and_quat0 - hand_and_gripper) * GAIN
