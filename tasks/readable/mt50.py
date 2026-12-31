"""mt50, commented version of mt50.py (same action at every step). One program for the 50 tasks of MT50; it is not told which task it
is in.

The rule is the one of mt50-id. The row of the table is computed from the first observation: the height of the object, the height of
the goal, the orientation of the object and the place of a second object. These numbers differ from task to task (a door handle lies
at 0.15 m, a drawer handle at 0.09 m, a puck at 0.02 m), so they work as an implicit label of the task. This is a property of the
simulated scenes. Five tasks draw the height of the goal at random between 5 and 30 cm; every height above 4 cm counts as 4 cm, so
each of them stays on one row."""
TABLE = b'~&//**;***?7{AgA^;:#p7A7GO&;"AAA#A73:jCsAAC}ggCCiCccc}GA}Ac}}%1OAOGR}}yAAA%AOC}##IAA'
ROWS = 42
first = []


def play(o):
    if not first:
        first.extend(o)                         # keep the first observation: first[6] = height of the object, first[38] = height of the goal,
                                                # first[7] = first number of its orientation, first[11] = x of a second object (0 if there is none)
    row = int(first[6]*121+min(first[38],.04)*313+round(first[7]*2)*25+first[11]*3+3)%42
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
    if held and row == 0:
        vx += 1                                 # assembly: the hand holds the ring by its handle, 11 cm beside the centre
    if row == 12:
        vx -= 1 / 3                             # stick-pull: stop 4 cm short, the thermos hangs on the stick in front of the hand
    return [vx, vy, vz, effort]
