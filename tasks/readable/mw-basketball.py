"""Bring a ball to just above a basketball hoop.
Readable version of mw-basketball.py (86 bytes); it returns the same action. No memory: function of the current observation.
obs: [0:3] hand xyz, [3] gripper opening (1 = open), [4:7] object xyz, [36:39] goal xyz. action: dx, dy, dz, gripper effort.
Same two stages. The y command contains minus the height error: as long as the ball is far below the hoop the hand
backs away from it, so it does not get caught under the ring. The vertical command contains the y error, which lifts the ball above the ring.
"""


def play(obs):
    hand, opening, obj, goal = obs[0:3], obs[3], obs[4:7], obs[36:39]
    if opening > 0.72:                      # still open: go to the object, sideways fast, close slowly
        target, gain = obj, 8
    else:                                   # closed on something: go to the goal, sideways slowly, hold firmly
        target, gain = goal, 1
    ex, ey, ez = target - hand
    return [gain * ex, gain * ey - ez, 8 * ey + 5 * ez, 0.5 / gain]
