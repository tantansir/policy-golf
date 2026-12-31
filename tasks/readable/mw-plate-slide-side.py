# Meta-World plate-slide-side: get to the right of the plate, sink, and shove it to the left (31-byte rule, commented).
# The hand starts right above the plate, at a height of 0.195 m. Only the height of the hand is read.
def play(obs):
    height = obs[2]
    sideways = 9 - 1 / height        # above 1/9 = 0.111 m this is positive: go right, off the plate; below it is negative: go left
    down = -1                        # always sink at full speed; the hand stops by itself near the table
    close = 1                        # close the gripper on the way, so that a compact fist shoves the plate
    return (sideways, 0, down, close)
