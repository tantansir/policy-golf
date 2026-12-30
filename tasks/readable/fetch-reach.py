"""FetchReach-v4, readable version of fetch-reach.py (identical behaviour).

Observation handed to play(): 16 numbers
    obs[0:3]  gripper position (achieved goal)
    obs[3:6]  goal position
    obs[6:9]  gripper position again, then finger state and velocities

Action: 4 numbers in [-1, 1]. The environment places a motion-capture target 5 cm * action away from the gripper
and the arm follows about 65 % of that within the step, so one unit of action moves the gripper about 3.2 cm.
The 4th number (gripper opening) is ignored in this task.

Rule: action = goal - gripper, in metres, with no gain at all. Every step then removes about 3.2 % of the remaining
error, so after 50 steps 0.9675**50 = 19 % of the initial error is left. The largest possible initial error is
the cube corner sqrt(3) * 0.15 = 0.26 m, which leaves 0.050 m; all other goals end inside the 5 cm tolerance.

The golfed file writes this as obs[3:7] - obs[0:4]: both slices are shifted by one extra element so that the
result has the 4 entries the environment demands; the 4th entry (gripper x minus goal x) is never used.
"""


def play(obs):
    goal = obs[3:6]
    gripper = obs[0:3]
    move = goal - gripper                 # metres; clipped to [-1, 1] by the harness, never reaches the limit
    ignored = obs[6] - obs[3]             # the 4th action entry, unused because the gripper is blocked
    return [move[0], move[1], move[2], ignored]
