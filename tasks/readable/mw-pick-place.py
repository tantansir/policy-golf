"""Meta-World pick-place, readable version of mw-pick-place.py. Same behaviour.
The same file also solves mw-push and mw-reach unchanged (same scene: a puck and a goal).

Rule: the hand is driven by a proportional controller to a target point.
  target = the puck while the gripper is open, the goal once the gripper has closed (opening < 0.5).
  The horizontal gain is 9 and the vertical gain is 2, so the hand is above the puck long before it
  has come down to it; this replaces an explicit "hover, then descend" stage.
  The gripper closes when the hand is less than 4 cm above its target, otherwise it opens.
  While the hand descends on the puck this happens only at grasp height (the hand cannot go lower
  than z = 0.05); once the target is the goal the condition stays true, so the puck is held.
No memory: the stage is read from the gripper opening obs[3].
"""
GAINS = [9, 9, 2]          # x, y, z
CLOSED = 0.5               # gripper opening below this means "closed on something"
NEAR = 0.04                # close when the hand is less than this far above the target


def play(obs):
    hand = obs[0:3]
    puck = obs[4:7]
    goal = obs[36:39]
    target = goal if obs[3] < CLOSED else puck
    err = target - hand
    grip = err[2] > -NEAR                     # True -> effort 1 (close), False -> effort 0 (open)
    return [*err * GAINS, grip]
