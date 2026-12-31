# Meta-World push-wall: catch the puck between the fingers and drag it around the left end of the wall (67-byte rule, commented).
def play(obs):
    hand = obs[:2]
    held = obs[3] < 0.6              # the gripper opening: 1 = open, below 0.6 = closed on the puck
    target = obs[-3:][:2] if held else obs[4:6]     # the goal once the puck is held, the puck before that
    error = target - hand
    # Row vector times matrix: x speed = 9 * (x error - y error), y speed = 9 * (y error). As long as the goal is far
    # ahead (large y error) the hand also moves left, which takes it past the end of the wall; the shift fades out
    # as the y error goes to zero, so that hand and puck end at the goal.
    move = error @ [[9, 0], [-9, 9]]
    return [*move, -1, 0.2]          # press down all the time, close weakly all the time
