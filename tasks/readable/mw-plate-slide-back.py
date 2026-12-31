# Meta-World plate-slide-back: go forward over the plate, sink on it, and drag it back (35-byte rule, commented).
# The plate always starts 15 cm in front of the hand; the goal is 15 cm nearer, up to 10 cm to the left or right.
def play(obs):
    height = obs[2]
    goal_x = obs[36]
    sideways = goal_x                # a slow drift towards the side of the goal (at most 1 mm per step)
    forward = 9 - 1 / height         # above 1/9 = 0.111 m this is positive: go forward; below it is negative: come back
    down = -1                        # always sink at full speed, so that the fingers press on the plate
    return (sideways, forward, down, 0)
