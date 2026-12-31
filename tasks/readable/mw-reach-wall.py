"""Go to the goal behind a low wall.
Readable version of mw-reach-wall.py (40 bytes); it returns the same action. No memory: function of the current observation.
obs: [0:3] hand xyz, [3] gripper opening (1 = open), [4:7] object xyz, [36:39] goal xyz. action: dx, dy, dz, gripper effort.
The error is divided element by element by obs[1:4] = (hand y, hand z, opening). The gripper stays open (opening = 1), so the gains
are about 1.5 in x, 2 to 20 in y and 1 in z: the hand moves forward over the wall before it comes down to a low goal.
"""


def play(obs):
    hand, goal = obs[0:3], obs[36:39]
    dx, dy, dz = goal - hand
    return [dx / hand[1], dy / hand[2], dz / obs[3], 0]
