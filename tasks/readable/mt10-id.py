"""mt10-id, commented version of mt10-id.py (same action at every step). One program for the ten tasks of MT10, called with the
number i of the task in the order of the benchmark.

The fingers close all the time with a small constant effort. The hand goes to the object from above, and when the fingers have closed
on something and their opening no longer changes, the object is moved towards the goal. The number is used in one place only: the
peg (task 7) moves nine times more slowly in x than in y and z, so it is lined up before its tip reaches the wall."""


def play(o, i):
    hand, obj, goal = o[:3], o[4:7], o[36:39]
    d = (obj - hand).cumsum()                   # errors in x, in x+y and in x+y+z: the hand stays high while the object is ahead of it
    held = 0.9 > o[3] > o[21] - 0.002           # the opening is below 0.9 and has changed by less than 0.002 since the last step
    step = d * [9, 9, 2.5] + (goal - obj) * [8 - i % 8, 9, 9] * held
    return [*step, 0.08]
