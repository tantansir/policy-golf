"""Meta-World reach, readable version of mw-reach.py (31 bytes). Same behaviour.

The action is the vector from the hand to the goal, in metres, with no gain.
One unit of action moves the hand target by 1 cm, so the hand closes 1% of the remaining
distance per step and the error decays as exp(-t/100). Success needs the fingertip centre
(4.5 cm below the hand position) within 5 cm of the goal, so driving the hand itself to
the goal is enough: the final fingertip distance is about 4.5 cm.
The gripper effort is 0 (it plays no role in this task).
"""


def play(obs):
    hand = obs[0:3]
    goal = obs[36:39]
    dx, dy, dz = goal - hand
    return [dx, dy, dz, 0]
