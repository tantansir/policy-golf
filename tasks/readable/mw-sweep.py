# Meta-World sweep: catch the cube between the fingers and drag it to the right (46-byte rule, commented).
def play(obs):
    hand_and_opening = obs[:4]       # hand x, y, z and gripper opening (1 = open, about 0.45 = closed on the cube)
    cube_and_one = obs[4:8]          # cube x, y, z and the first quaternion entry of the cube, which is 1 in this task
    # P-control of the hand to the cube. The fourth number is 15 * (1 - opening): once the fingers start to move,
    # the closing command grows by itself until the gripper is shut.
    action = (cube_and_one - hand_and_opening) * 15
    # obs[5::11] = entries 5, 16, 27, 38 = cube y (0.6 to 0.7), padding 0, a quaternion entry that is zero up to
    # rounding noise, goal z (about 0.01). Whole division by the opening gives for the first entry
    # 0 while the gripper is open and 1 once the opening is smaller than cube y: "push right when the cube is held".
    # The third entry is 0 or -1 depending on the sign of the noise: it can only add to the downward motion.
    gate = obs[5::11] // obs[3]
    return action + gate
