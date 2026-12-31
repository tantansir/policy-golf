# Meta-World push-back: catch the object between the fingers and drag it to the goal (55-byte rule, commented).
def play(obs):
    hand = obs[:2]
    held = obs[3] < 0.6             # the gripper opening: 1 = open, below 0.6 = closed on the object
    target = obs[-3:][:2] if held else obs[4:7][:2]   # the goal once the object is held, the object before that
    move = (target - hand) * 9       # P-control in x and y
    return [*move, -0.3, 0.1]        # sink slowly and close very slowly: the hand must travel 25 cm to the puck first
