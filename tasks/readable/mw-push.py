"""Meta-World push, readable version of mw-push.py. Same behaviour.

The puck is not pushed: it is caught between the fingers and dragged along the table.
  Horizontal: proportional controller (gain 9) to the puck while the gripper is open,
              to the goal once the gripper has closed (opening < 0.5).
  Vertical:   a constant slow descent (action -0.2, i.e. 2 mm per step) down to the lowest hand height,
              slow enough that the hand is above the puck before the fingers reach it.
  Gripper:    closes when the hand is below z = 0.08 (the fingers are then around the puck).
No memory: the stage is read from the gripper opening obs[3].
"""
GAIN = 9
DESCENT = -0.2
CLOSED = 0.5
LOW = 0.08


def play(obs):
    hand_xy = obs[0:2]
    puck_xy = obs[4:6]
    goal_xy = obs[36:38]
    target_xy = goal_xy if obs[3] < CLOSED else puck_xy
    ax, ay = (target_xy - hand_xy) * GAIN
    return [ax, ay, DESCENT, obs[2] < LOW]
