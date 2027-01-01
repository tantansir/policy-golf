"""full_wire_passage of OnTimeBench, the 86-byte program written out. Gives exactly the same actions as full_wire_passage.py.

Task: take a wand with a ring out of a cradle and move the ring along a bent wire that turns about its long axis, then let go behind the wire.
The program looks at two measured values, the sideways position and the height of the hand, and at the clock. It does not look at the wire.

    forward    always the same command, .022 m (about 10 cm/s)
    sideways   to y = -.02 m, the line of the wire
    height     to a height that comes from a list of 12 numbers, one for every 7 control steps (0.35 s)
    fingers    close after step 7, open at step 80
"""
FORWARD = .022              # m per command
WIRE_Y = -.02               # m, robot base frame
STEPS_PER_HEIGHT = 7        # one control step is 50 ms
SCALE = 380                 # the heights are stored as letters: height in m = code of the letter / 380
CLOSE_AFTER = 7             # steps 0..7: fingers stay open, from step 8 on they close
RELEASE = 80                # from this step on they open again

HEIGHTS = [                 # code, height of the hand in m, steps, what happens
    69,                     # .182   0- 6   rise: the palm has to be higher than the handle before the hand moves over it
    69,                     # .182   7-13   fingers start to close while the hand moves forward
    73,                     # .192  14-20   a little higher: lifts the wand off the cradle while the fingers grip it (step 18)
    88,                     # .232  21-27   the ring slides out of the cradle (step 22): jump up over the first bend
    66,                     # .174  28-34   down
    66,                     # .174  35-41   lowest point of the wire
    84,                     # .221  42-48   up
    87,                     # .229  49-55   highest point
    68,                     # .179  56-62   down
    65,                     # .171  63-69   second low point
    84,                     # .221  70-76   up to the end of the wire
    106,                    # .279  77-83   past the end: pull the ring up, so that it is 45 mm away from the wire, then let go
]


def play(o):
    """o: observation of ontime.py (o[1] = y of the hand, o[2] = height of the hand, o[-1] = number of the control step)"""
    y, z, step = o[1], o[2], o[-1]
    target_height = HEIGHTS[int(step / STEPS_PER_HEIGHT)] / SCALE
    gripper = step % RELEASE - CLOSE_AFTER          # only the sign counts: negative opens, zero holds, positive closes
    return [FORWARD, WIRE_Y - y, target_height - z, 0, 0, 0, gripper]
