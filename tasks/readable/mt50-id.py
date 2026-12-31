"""mt50-id, commented version of mt50-id.py (same action at every step). One program for the 50 tasks of MT50, called with the
number i of the task.

Every task is solved in the same way: go to the object, close the fingers slowly, and go to the goal once their opening shows that
the object is held. The table has two characters for each task: number i is for the way to the object, number i + 50 for the way to
the goal. A character is a number between 32 and 126; all gains are remainders of it."""
TABLE = b'~;g?G.G///3p;#*^Cg/3g//7"77"G773o3o#soC{7G/OG";77#C}}y/M/G3zC1|7Ccg?"CcGGI~OOy=O&CfCf%KfcGO=gRs=:[OS'
ROWS = 50


def play(o, i):
    row = i
    a, b = TABLE[row], TABLE[row + ROWS]        # settings for the way to the object, and for the way to the goal
    held = o[3] < (a + b) % 17 / 42 + 0.4       # the fingers (1 = open) have closed so far that the object is between them
    n = b if held else a
    target = o[4:7]                             # position of the object
    if held:
        past = o[0] < 0.14 < o[11]              # only stick-pull: first reach the thermos, a second object at x > 0.14
        target = o[11:14] if past else o[36:39] # otherwise the goal
    x, y, z = target - o[:3]
    g = n % 4
    vx = x * g * g                              # gain 0, 1, 4 or 9
    vy = y * (g * g + n % 5)
    vz = z * (9 - n % 7) + (x * x + y * y) * (n & 28) * 2 + (n % 11 - 4) / 7     # rise with the horizontal distance; constant offset
    effort = n // 32 / 20                       # close slowly on the way to the object
    if held:
        effort += 1                             # then hold with full force
    if held and i == 0:
        vx += 1                                 # assembly: the hand holds the ring by its handle, 11 cm beside the centre
    if i == 39:
        vx -= 1 / 3                             # stick-pull: stop 4 cm short, the thermos hangs on the stick in front of the hand
    return [vx, vy, vz, effort]
