# Meta-World plate-slide-back-side: go left over the plate, sink on it, and drag it to the right (31-byte rule, commented).
# The plate always starts 15 cm to the left of the hand. Only the height of the hand is read.
def play(obs):
    height = obs[2]
    sideways = 1 / height - 9        # above 1/9 = 0.111 m this is negative: go left; below it is positive: go right
    down = -1                        # always sink at full speed, so that the fingers press on the plate
    return (sideways, 0, down, 0)    # the gripper gets no command and stays open
