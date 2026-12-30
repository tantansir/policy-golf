"""FetchPush-v4, readable version of fetch-push.py (101 bytes; identical arithmetic, identical behaviour).

Let e be the vector from the block to the goal and r the vector from the gripper to the block, and let
  w = e/|e| + r/|r|          (sum of the two unit vectors, |w|^2 = 2 + 2 cos(angle between e and r)).
The gripper is sent to the point  block - w/(17 |w|^2) * 2 :
  * 5.9 cm straight behind the block when r and e point the same way (|w| = 2),
  * further out and sideways as the angle grows (the distance is 5.9 cm / cos(angle/2)), which makes the
    gripper circle the block without touching it when it starts on the wrong side.
When the angle is below about 18 degrees (|w|^2 > 3.9) the target is shifted by e, to 5.9 cm behind the goal,
so the gripper pushes the block and stops when the block is 1 to 2 cm short of the goal.
"""


def play(obs):
    to_goal = obs[3:6] - obs[0:3]                      # e
    to_block = obs[12:15]                              # r
    w = to_goal / (to_goal @ to_goal) ** .5 + to_block / (to_block @ to_block) ** .5
    aligned = w @ w > 3.9
    move = (to_block + to_goal * aligned) * 17 - w * 2 / (w @ w)
    return [move[0], move[1], move[2], 0]
