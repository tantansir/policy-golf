"""Readable twin of adroit-hammer.py (same arithmetic; the actions were compared step by step along real episodes).

Task: AdroitHandHammer-v2. A simulated Shadow hand on an arm that can only pitch and yaw must pick up a hammer and drive a
nail into a board. The hammer always starts at the same place; only the height of the nail changes from episode to episode.
Success: the nail is within 1 cm of its final depth in more than 25 of the 200 steps.

Action: 26 position targets in [-1, 1] over the range of each actuator; the harness clips larger values.
  0 arm pitch (+ is down)   1 arm yaw (+ is left)   2 wrist sideways   3 wrist up/down   4..20 fingers   21..25 thumb

Rule
  1. Reach: the arm presses the open hand down on the handle, which lies across the fingers under the palm.
  2. Grasp: every finger and thumb joint gets the same command, 9 * (angle of the middle finger) - 0.9. In the air the angle is
     zero and the hand stays open. The small push at landing bends the finger a little, the command grows with the angle, and the
     hand closes by itself about ten steps later. The finger works as the clock of the program, so no step counter is needed.
  3. Strike: once the middle finger has closed around the handle (angle above 0.7 rad) the arm switches to the second posture:
     up, to the right, with the wrist turned. The hammer swings into the nail about 40 steps after the start.
     The height of the nail sets how far the arm pitches up.
State: none.
"""

REACH = [1, -.2, 1, .8]                             # arm down, slightly to the right; wrist ready for the swing


def play(obs):
    finger = obs[9]                                 # angle of the middle finger's base joint (MFJ2), 0 = straight
    nail_height = obs[44]
    strike = [-3 * nail_height, -1, -1, 0]          # arm up by an amount that depends on the nail, then right, wrist turned
    arm = strike if finger > .7 else REACH
    grip = 9 * finger - .9
    return arm + [grip] * 22
