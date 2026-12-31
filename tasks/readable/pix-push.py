"""pix-push, commented version of pix-push.py (same action at every step). A function of the current picture and hand position only.

One pixel is enough: while the gripper is open it is the brightest pixel of the puck, afterwards the brightest pixel of the goal ball.
Puck and goal both lie on the table, so the same formula turns the pixel into a table position. The grasp allows an error of about
1.5 cm in x (the finger pads are 3 cm wide) and 2.3 cm in y (the free space on each side of the puck between the open fingers)."""

GAIN = 9


def play(o):
    picture, hand = o["pixels"], o["agent_pos"]      # 128 x 128 x 3, and x, y, z, opening of the gripper (1 = open)

    # 1. Colours. The puck is a pure dark red (87..115, 0, 0), the goal a pure green (0, 190..254, 0). Everything else contains blue or
    #    is black. The red dots on the finger tips are as pure as the puck but brighter (mostly 240..255): the remainder by 235
    #    makes them nearly black.
    dim = picture % 235
    holding = hand[3] < .6                           # the opening is 1 at the start and about 0.44 with the puck between the fingers
    score = dim @ [1, holding, -9]                   # red + (green once the puck is held) - 9 * blue
    i = score.argmax()                               # number of the best pixel, counted along the rows: i = 128 * row + column

    # 2. From the pixel to the table. Because 128 = 2 * 65 - 2, the remainder i % 65 is column - 2 * row plus a constant, and x is
    #    nearly a linear function of just that combination. In the same way i % 63.3 is column + 1.4 * row plus a constant and gives y.
    x = 2 - i % 65 / 16.4                            # GAIN times the x of the thing under the pixel
    y = 8.5 - i % 63.3 / 12
    z = 0                                            # the hand stops by itself at its lowest height, 5 cm above the table

    # 3. The gripper as a clock. The command is 9 + 5/i - 9 * opening. At first the opening reads exactly 1 and the command is only
    #    5/i = 0.0005. As soon as the reading drops below 1 the command grows with the closing, and the fingers shut within some 10 steps.
    #    This leaves about 25 steps for the way to the puck.
    grip = 9 + 5 / i
    return [x, y, z, grip] - hand * GAIN
