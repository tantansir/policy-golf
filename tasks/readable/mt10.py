"""mt10, commented version of mt10.py (same action at every step). One program for the ten tasks of MT10; it is not told which
task it is in.

The hand goes to the object, closes the fingers when it has arrived, and moves the object to the goal as soon as the fingers have
stopped. No memory: the observation contains the opening of the fingers at this step and at the previous one."""


def play(o):
    hand, obj, goal = o[:3], o[4:7], o[36:39]
    d = (obj - hand).cumsum()                   # errors in x, in x+y and in x+y+z: the hand stays high while the object is ahead of it
    arrived = d @ d < 0.002
    held = arrived and 0.002 > o[21] - o[3]     # the opening has changed by less than 0.002 since the last step: the fingers are on something
    step = d * [9, 9, 3] + (goal - obj) * [2, 9, 9] * held      # slow in x, so that a peg is lined up before its tip reaches the wall
    return [*step, arrived]
