"""Lift a puck out of a hole and bring it to a goal in the air.
Readable version of mw-pick-out-of-hole.py (51 bytes); it returns the same action. No memory: function of the current observation.
obs: [0:3] hand xyz, [3] gripper opening (1 = open), [4:7] object xyz, [36:39] goal xyz. action: dx, dy, dz, gripper effort.
The gripper closes all the time with a weak constant effort; the closing (about 30 steps) is the clock.
"""


def play(obs):
    hand, opening, obj, goal = obs[0:3], obs[3], obs[4:7], obs[36:39]
    holding = opening < 0.5
    target = goal if holding else obj
    dx, dy, dz = 9 * (target - hand)
    return [dx, dy, dz, 0.2]
