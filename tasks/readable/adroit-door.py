"""Readable twin of adroit-door.py (same arithmetic; the actions were compared step by step along real episodes).

Task: AdroitHandDoor-v2. A simulated Shadow hand on an arm must turn the latch of a door and pull the door open. The place of
the door changes from episode to episode. Success: the door is open by at least 1.35 rad in more than 25 of the 200 steps.

Action: 28 position targets in [-1, 1] over the range of each actuator; the harness clips larger values.
  0 arm forward/back   1 arm pitch (+ is down)   2 arm yaw (+ is left)   3 arm roll   4, 5 wrist   6..27 fingers and thumb

Rule: one linear feedback law, the same at every step.
  Forward: far from the handle (y negative) the arm moves forward. It is pulled back by the latch angle, so the pull starts as
           soon as the latch turns. Once the door is open by more than 1 rad the flag of the environment changes from -1 to +1
           and the forward command turns into a further pull. Without this the hand goes back to the handle and shuts the door.
  Pitch:   the arm is up while it is still behind the handle or below it, and comes down on the handle when it is above it.
           That push turns the latch.
  Yaw:     follows the handle sideways and swings to the right in proportion to the door angle, because the handle of an
           opening door moves to the right.
  Roll:    goes from fully turned to neutral as the hand reaches the handle.
  Hand:    fully open all the time. The arm does the work, the fingers never grasp.
State: none.
"""


def play(obs):
    latch, door = obs[27], obs[28]                  # angles in rad
    x, y, z = obs[35], obs[36], obs[37]             # palm minus handle: sideways, forward, up
    is_open = obs[38]                               # -1, or +1 when the door angle is above 1 rad
    forward = 8 * y * is_open - latch
    pitch = .5 + 8 * y + 7 * z
    yaw = 2 * x - door
    roll = 4 * y
    return [forward, pitch, yaw, roll] + [-1] * 24
