"""pix-pick-place, commented version of pix-pick-place.py (same action at every step). A function of the current picture and hand position only.

The first half is the same as in pix-push: go to the brightest pixel of the puck while the gripper closes. In the second half the pixel of
the blue goal ball gives a line of sight. One camera does not tell how far away the ball is, but the goals lie between y = 0.8 and 0.9, so
the hand takes x and height from the pixel (as if y were 0.85) and then moves slowly along y through the whole range. The test is passed
when the puck comes within 7 cm of the goal."""

GAIN = 9


def play(o):
    picture, hand = o["pixels"], o["agent_pos"]      # 128 x 128 x 3, and x, y, z, opening of the gripper (1 = open)
    holding = hand[3] < .6                           # the opening is about 0.44 with the puck between the fingers

    # Puck: pure dark red (87..115, 0, 0). Goal: pure blue (0, 0, up to 255). The remainder by 235 makes the bright red dots on the finger
    # tips (mostly 240..255) nearly black, so that they are not taken for the puck. The number matters: with 225 a floor tile of
    # colour (224, 225, 224) turns into (224, 0, 224) and wins.
    dim = picture % 235
    i = (dim @ [1, -9, holding]).argmax()            # red - 9 * green + (blue once the puck is held); i = 128 * row + column

    if not holding:
        x = 2 - i % 65 / 16.4                        # GAIN times the table position under the pixel, see pix-push_readable.py
        y = 8.5 - i % 63.3 / 12
        z = 0                                        # down to the lowest height of the hand
        grip = 9 + 5 / i                             # stays open for about 25 steps, then shuts quickly
    else:
        x = 4.3 - i % 64 / 9                         # i % 64 is the column of the pixel (the goals lie in columns 27 to 48)
        y = 9.5 * hand[1]                            # with - 9 * hand[1] below: forward at half of its own y, 3 to 5 mm per step
        z = 7 - i / 1450                             # i / 128 is the row of the pixel: higher in the picture means higher in space
        grip = 9                                     # 9 - 9 * opening is positive: keeps holding
    return [x, y, z, grip] - hand * GAIN
