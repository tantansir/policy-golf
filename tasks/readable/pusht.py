"""Readable version of pusht.py (257 bytes). It returns exactly the same action on every state (checked step by step along episodes).

PushT, state observation: play(obs) gets [pusher x, pusher y, block x, block y, block angle] and returns the pusher's target [x, y].
Nothing is imported: every step is arithmetic on complex numbers (x = real part, y = imaginary part), and a rotation by an
angle t is written 1j ** (t * .64), because 1j ** a is a rotation by a quarter turn times a, and .64 is about 2 / pi.

The rule in words
  1. Work in the T's own frame, with its centre of mass as the origin. The bar is 120 x 30, the stem 30 x 90, and the centre of
     mass lies on the stem axis, 45 units from the outer edge of the bar. In this frame the bar occupies y from -45 to -15 and
     the stem ends at y = 75.
  2. There are five ways to push the T. Each is a straight push line with a "ready point": the place 24 units in front of the
     spot where the pusher (radius 15) touches the T. From the ready point the pusher drives in along the inward normal.
        back of the bar, near its right or left end     ready points  60-84j and -60-84j   push towards +y
        end of the bar, right or left                   ready points  99-30j and -99-30j   push towards the stem axis
        end of the stem                                 ready point   114j                 push towards -y
  3. For every push line compute how far the T must still be pushed along it to reach the goal (the "need"). It is the
     distance, measured along the push direction, between a point riding on the T and the same point of a T lying on the goal.
  4. Take the push line with the largest need.
  5. If the pusher is close to that line's ready point in angle, as seen from the centre of mass (within about 0.21 rad),
     command the spot where the pusher would stand if the T were already at the goal. The pusher drives in and stops exactly
     where the need becomes zero. Otherwise command the ready point turned back round the centre of mass towards the pusher,
     so that the pusher travels round the T and not through it. The turn is u ** c: the fraction c of the way back to the
     pusher, where c is one third of the angular distance, so the step forward stays below about one radian.
  There is no memory: the action depends on the current observation only.

pusht_hold.py (283 bytes) is the same rule with two additions, for episodes that are not ended at the first success:
  - the need of the push line the pusher is currently working on counts double, so a push is finished before the pusher leaves;
  - a sixth candidate "stay where you are" wins when every need is below 1 unit (0.5 for the line being worked on).
  Its ready points are 20 units in front of the touching spot, the back ones 1 unit further out to cancel a small bias of u ** c.
"""

GOAL_COM = 224 + 288j      # centre of mass of the T at the goal: (256+256j) + 45j * 1j**.5 = 224.2+287.8j, rounded
GOAL_TURN = 1j ** .5       # the goal angle, 45 degrees, as a unit complex number
GAP = 24                   # distance from the ready point to the spot where the pusher touches the T
NEAR = .07                 # "at the ready point": one third of the angular distance (chord on the unit circle) is below this


def push_lines():
    """(ready point, outward normal) of the push lines, in the T's frame. The stem line appears once per side, which is harmless."""
    for side in (1, -1):
        yield 60 * side - 84j, -1j     # back of the bar: the pusher touches at 60*side-60j, under the corner 60*side-45j
        yield 99 * side - 30j, side    # end of the bar: the pusher touches at 75*side-30j, the face is at x = 60*side
        yield 114j, 1j                 # end of the stem: the pusher touches at 90j, the face is at y = 75


def play(obs):
    pusher_x, pusher_y, block_x, block_y, angle = obs
    turn = 1j ** (angle * .64)                                   # the block's angle as a unit complex number
    com = block_x + 1j * block_y + 45j * turn                    # the block's centre of mass in the arena
    best = None
    for ready, normal in push_lines():
        # Where the ready point would be if the T lay on the goal, seen in the T's present frame, minus where it is now.
        # Its component along the normal is minus the need; GAP more takes the pusher from the ready point to the T's surface.
        advance = (((ready * GOAL_TURN + GOAL_COM - com) / turn - ready) / normal).real - GAP
        u = (pusher_x + 1j * pusher_y - com) / turn / ready      # the pusher in the T's frame, relative to the ready point (1 = on it)
        c = abs(u / abs(u) - 1) / 3                              # one third of the angular distance between pusher and ready point
        at_ready = c < NEAR
        target = ready + normal * advance * at_ready             # drive in when at the ready point, else aim at the ready point
        z = com + turn * target * u ** c                         # turned back towards the pusher; in arena coordinates
        candidate = (advance, z.real, z.imag)
        if best is None or candidate < best:                     # the most negative advance is the largest need
            best = candidate
    return best[1:]
