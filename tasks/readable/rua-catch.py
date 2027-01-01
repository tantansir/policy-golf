"""Readable version of rua-catch.py (101 bytes). Same behaviour, action for action.

Task: BASKET-RECOVER-01 "Catch Balls" of RUABench in our STATE version (rua.py): the program reads the poses and velocities of the objects. The rules of
the benchmark forbid that, so this is not an entry for its leaderboard.
    obs[8]            time in s since the start of the episode
    obs[9 + 13 * k:]  ball k (k = 0 to 4 in the order of release), obs[74:] the basket; each 13 numbers, of which
                      [0:3] is the position in the frame of the robot base and [7:10] the velocity, in m and m/s
Action: position of the hand (3), direction of the hand as a quaternion w, x, y, z (4), opening of the gripper in m (clipped to 0 .. 0.08).

Facts used
    A launcher rolls one ball across the table every 10 s, at 3, 13, 23, 33 and 43 s. The balls are 3.6 cm thick and roll at 0.14 to 0.33 m/s.
    The arm follows a moving target about 0.4 s late, so the target is put 0.4 s ahead of the ball.
    With the hand 6.7 cm above the height of the robot base the finger tips are 6 mm above the table.

The program is a clock with a period of 10 s, one period per ball. p = seconds since the last multiple of 10 s:
    0 to 3    the hand waits above the basket, gripper open; the ball of the period before drops into the basket at p = 0
    3 to 6    the ball of this period rolls: the hand flies to it and travels with it
    5.5       the gripper closes on the ball while both move
    6 to 10   the hand lifts the ball and carries it above the basket
Three balls in the basket end the episode, usually at 30.6 s."""


def play(obs):
    T = obs[8] / 10                                # time in periods of 10 s; the whole part is the number of the ball
    chase = .3 < T % 1 < .6                        # the ball of this period is rolling
    k = int(T) if chase else 5                     # thing to go to: the ball, or number 5, the basket
    b = obs[9 + 13 * k:]
    x, y = b[:2] + b[7:9] * .4                     # where it will be in 0.4 s (the basket stands still)
    z = .4 - chase / 3                             # 0.067 m with the ball between the fingers, 0.4 m above the basket
    turn = 0, 5, 3, 0                              # hand straight down, turned by 62 degrees: the fingers close mostly across the path of the ball
    open_ = T % 1 < .55                            # 1 means fully open (the value is clipped to 0.08 m), 0 means closed
    return [x, y, z, *turn, open_]
