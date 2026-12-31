"""Carry a puck over a wall to a goal.
Readable version of mw-pick-place-wall.py (67 bytes); it returns the same action. No memory: function of the current observation.
obs: [0:3] hand xyz, [3] gripper opening (1 = open), [4:7] object xyz, [36:39] goal xyz. action: dx, dy, dz, gripper effort.
The vertical command uses the SUM of the three errors: while the goal is still far ahead in y the hand is asked to be
higher by that distance, which makes an arch over the wall; the extra height vanishes at the goal.
"""


def play(obs):
    hand, opening, obj, goal = obs[0:3], obs[3], obs[4:7], obs[36:39]
    holding = opening < 0.6
    target = goal if holding else obj
    ex, ey, ez = target - hand
    return [4 * ex, 4 * ey, 9 * (ex + ey + ez), 0.1]
