"""pix-door-open: readable version of the 42-byte program

    play=lambda o:o["pixels"][56,64::16,1]-70.

The whole action is read from four pixels of picture row 56 (columns 64, 80, 96 and 112, green channel). Each number is
"green value minus 70"; the harness clips it to -1..1, so every pixel works as a switch: brighter than 70 means +1, darker
means -1. At the start the four pixels show the wooden table (green 99), the shaded wall of the table (82 and 84) and the
white floor (214). The red arm has green values of about 12 to 58. Whenever the arm covers one of the pixels,
the corresponding motion turns around:

  column  64  sideways: right until the arm covers it (hand near x = 0.42, beyond the handle), then left: this is the pull
  column  80  depth: forward until the arm covers it (hand near y = 0.86), then back
  column  96  vertical: up until the arm covers it (hand near z = 0.45, above the handle), then down
  column 112  gripper: closes while the pixel is free, opens while the arm covers it (whether this matters was not tested)

The moving picture of the arm replaces the position measurement. Neither the hand position in o["agent_pos"] nor the
position of the door is used; until the first contact the path is the same in every episode.

Found by a search over (row, first column, step, channel, threshold) around programs that agree in sign with a working rule
that uses the hand position (frontier/pix-door-open_62.py: height -> right/left, sideways position -> up/down).
A function of the current picture only; nothing is remembered.
"""
ROW = 56
COLUMN_X, COLUMN_Y, COLUMN_Z, COLUMN_GRIP = 64, 80, 96, 112
GREEN = 1
THRESHOLD = 70.


def play(obs):
    picture = obs["pixels"]
    dx = picture[ROW, COLUMN_X, GREEN] - THRESHOLD          # not covered: right; covered: left (pull)
    dy = picture[ROW, COLUMN_Y, GREEN] - THRESHOLD          # not covered: forward (away from the robot); covered: back
    dz = picture[ROW, COLUMN_Z, GREEN] - THRESHOLD          # not covered: up; covered: down
    grip = picture[ROW, COLUMN_GRIP, GREEN] - THRESHOLD     # positive closes the gripper, negative opens it
    return dx, dy, dz, grip
