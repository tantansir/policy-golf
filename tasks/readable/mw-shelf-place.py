"""Put a block on a shelf.
Readable version of mw-shelf-place.py (64 bytes); it returns the same action. No memory: function of the current observation.
obs: [0:3] hand xyz, [3] gripper opening (1 = open), [4:7] object xyz, [36:39] goal xyz. action: dx, dy, dz, gripper effort.
One number, gain = 8 or 1, holds the stage: it selects the target, the sideways gain and the gripper effort. In the
carrying stage the sideways motion is slow, so the block is lifted before it reaches the shelf.
"""


def play(obs):
    hand, opening, obj, goal = obs[0:3], obs[3], obs[4:7], obs[36:39]
    if opening > 0.5:                      # still open: go to the object, sideways fast, close slowly
        target, gain = obj, 8
    else:                                   # closed on something: go to the goal, sideways slowly, hold firmly
        target, gain = goal, 1
    ex, ey, ez = target - hand
    return [gain * ex, gain * ey, 5 * ez, 1 / gain]
