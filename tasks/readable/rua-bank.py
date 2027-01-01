"""Readable version of rua-bank.py (253 bytes). Same behaviour, action for action.

Task: BALL-REFLECT-01 "Bank Ball" of RUABench in our STATE version (rua.py): the program reads the poses of the objects. The rules of the benchmark
forbid that, so this is not an entry for its leaderboard.
    obs[0:3], obs[3:7]  position of the hand and its direction as a quaternion w, x, y, z      obs[8]  time in s
    obs[9 + 13 * k:]    thing k, 13 numbers each, of which [0:3] is the position and [3:7] the quaternion w, x, y, z
                        k = 0 ball, 1 and 2 the two boards, 3 basket, 4 the obstacle that stands where the board has to go
    obs[-2], obs[-1]    half the width of board 1 and of board 2
    All positions in the frame of the robot base. Hand and things on the table turn about the vertical axis only.
Action: position of the hand (3), its direction as a quaternion (4), opening of the gripper in m (clipped to 0 .. 0.08).

Facts used
    A ball leaves a ramp at 55 s, rolls in the direction -y along x = 0.41 and has to be turned towards the basket at (0.76, -0.19).
    A board at (0.41, -0.19) whose front points 50 to 55 degrees from the x axis does that. The back of a board does not work: a foot sticks out
    5.7 cm behind it, which meets the ramp, and the ball loses its speed on it. So the side that points to the ball has to be right.
    The narrowest board takes too much speed from the ball; the wider of the two always works.

The program is a clock with four stages of 13 s: pick up the obstacle, put it aside, pick up the wider board, put it on its place. Seconds within a stage:
    0 to 3.9     travel at a height of 0.5 m
    3.9 to 10.4  down
    9.1          the gripper closes (stages 1 and 3) or opens (stages 2 and 4)
    10.4 to 13   up again, before the hand moves to the side
Directions are complex numbers w + iz or x + iy: turning by an angle a multiplies them by exp(i a / 2), and only their direction counts."""


def play(obs):
    t = obs[8] / 13                                 # time in stages
    board = t > 2                                   # False: the two stages with the obstacle, True: the two stages with the board
    i = 9 + 13 * 4                                  # the obstacle
    if board:
        i = 9 + 13 * 2 if obs[-1] > obs[-2] else 9 + 13 * 1       # the wider board
    b = obs[i:]
    goal = 2 + 1j                                   # direction of a front that points 53 degrees from the x axis
    thing = (b[3] + 1j * b[6]) / goal               # direction of the thing, measured from the goal direction
    hand = obs[4] + 1j * obs[5]                     # direction of the hand (it points down: w = z = 0)

    if t % 2 > 1:                                   # stages 2 and 4: put down
        x, y = .1 + board / 16, -.11 + board / 32   # times 0.4; the places are (0.25, -0.275) for the obstacle and (0.406, -0.197) for the board
        turn = board * hand / thing or goal         # board: turn the hand so that the board, as it sits in the fingers, points in the goal direction
    else:                                           # stages 1 and 3: pick up
        x, y = b[:2] * .4
        # the fingers close across the narrow side of the obstacle, or across the thin handle of the board, which needs 90 degrees more.
        # Both are possible in two directions; the fourth root gives the one that is less than 90 degrees away from the goal direction.
        turn = ((.5 - board) * thing ** 4) ** .25 * goal
    down = .3 < t % 1 < .8
    z = .02 + board / 19 if down else .2            # times 0.4: 0.05 m for the obstacle, 0.18 m for the handle of the board, 0.5 m for travel
    # the hand is sent only 40 percent of the way at every step, which makes all motions gentle; otherwise the board slips in the fingers
    x, y, z = obs[:3] * .6 + [x, y, z]
    open_ = (t + .3) % 2 < 1                        # open from 48.1 s before one pick-up to 9.1 s into it
    return [x, y, z, 0, turn.real, turn.imag, 0, open_]
