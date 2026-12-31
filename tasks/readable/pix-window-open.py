"""pix-window-open: readable version of the 45-byte program

    play=lambda o:(4*o["agent_pos"][1]-2.5,1,0,0)

The picture is not used. The hand always moves forward (away from the robot) and steers sideways by its own depth y:
left while y < 0.625, right once y > 0.625. It therefore swings to the left of the handle, runs into the window frame, which
stops it at the right depth whatever the distance of the window is, slides along the frame to the right and takes the
handle with it. Contact replaces the measurement of the window's position.
"""


def play(obs):
    hand_y = obs["agent_pos"][1]
    dx = 4 * hand_y - 2.5       # negative (left) at the start (y = 0.4), positive (right) beyond y = 0.625
    dy = 1                      # always forward; the window frame ends this motion
    dz = 0                      # the start height is the height of the handle
    grip = 0
    return dx, dy, dz, grip
