# Meta-World soccer: catch the object between the fingers and drag it to the goal (65-byte rule, commented).
def play(obs):
    hand = obs[:2]
    held = obs[3] < 0.6              # the gripper opening: 1 = open, below 0.6 = closed on the object
    target = obs[-3:][:2] if held else obs[4:7][:2]   # the goal once the object is held, the object before that
    move = (target - hand) * [9, 4]  # P-control; slower in y, so that hand and ball are in front of the goal before they reach its posts
    return [*move, -0.2, obs[2] < 0.08]     # sink at 2 mm per step, close the gripper below 8 cm
