"""Move a cube from one bin to the other.
Readable version of mw-bin-picking.py (77 bytes); it returns the same action. No memory: function of the current observation.
obs: [0:3] hand xyz, [3] gripper opening (1 = open), [4:7] object xyz, [36:39] goal xyz. action: dx, dy, dz, gripper effort.
Same two stages. The vertical command contains the x and y errors: an arch over the bin walls.
"""


def play(obs):
    hand, opening, obj, goal = obs[0:3], obs[3], obs[4:7], obs[36:39]
    if opening > 0.58:                      # still open: go to the object, sideways fast, close slowly
        target, gain = obj, 8
    else:                                   # closed on something: go to the goal, sideways slowly, hold firmly
        target, gain = goal, 1
    ex, ey, ez = target - hand
    return [gain * ex, gain * ey, 3 * ex + 2 * ey + 2 * ez, 0.6 / gain]
