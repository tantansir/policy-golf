"""Put the lid on a box.
Readable version of mw-box-close.py (76 bytes); it returns the same action. No memory: function of the current observation.
obs: [0:3] hand xyz, [3] gripper opening (1 = open), [4:7] object xyz, [36:39] goal xyz. action: dx, dy, dz, gripper effort.
Same two stages; the vertical gain is 27/8 while approaching and 27 while carrying. The hand height is multiplied by 0.7, so the
hand stops at goal height / 0.7 and the lid clears the box.
"""


def play(obs):
    hand, opening, obj, goal = obs[0:3], obs[3], obs[4:7], obs[36:39]
    if opening > 0.4:                      # still open: go to the object, sideways fast, close slowly
        target, gain = obj, 8
    else:                                   # closed on something: go to the goal, sideways slowly, hold firmly
        target, gain = goal, 1
    ex, ey, ez = target - hand
    return [gain * ex, gain * ey, 27 / gain * (target[2] - 0.7 * hand[2]), 1 / gain]
