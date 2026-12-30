"""PushT from pixels: readable version of pusht-pixels.py (360 bytes). It returns exactly the same action.

Input : obs["pixels"]     96x96x3 uint8 picture of the 512x512 arena (one picture pixel = 16/3 arena units)
        obs["agent_pos"]  position of the pusher, arena units
Output: target position [x, y] of the pusher, arena units.

No neural network and no learned weights: one colour threshold, three moments of the block's pixels, and a pushing rule
with five contact points. Positions are complex numbers x + i*y (y points down, as in the picture).
A function of the current observation only; nothing is remembered between steps.

The 353-byte program in tasks/frontier differs in two places only, marked "353:" below.
"""
import numpy as np

# ---------------------------------------------------------------------------------------------------------------------
# Geometry of the T in its own "stem frame".
# Origin = centroid of the block's pixels. Real axis = along the stem, from the bar toward the end of the stem.
# Imaginary axis = along the bar. In this frame the outer face of the bar is at real = -41, the two ends of the bar at
# imag = +-60 and the end of the stem at real = 79.
#
# For each contact: the APPROACH point (where the centre of the pusher waits, 35 units outside the face; the pusher has
# radius 15, so it touches the face after moving 20 units in) and the outward NORMAL of that face.
HALF = [(-76 + 60j, -1),    # back of the bar, at its end : pushes along +stem and turns the block
        (-26 + 95j, 1j),    # end face of the bar         : pushes along the bar
        (114 + 0j, 1)]      # end of the stem             : pushes along -stem (the mirror copy of this one is a duplicate)
APPROACH = np.array([q for q, _ in HALF] + [np.conj(q) for q, _ in HALF])   # second half = mirror image (other bar end)
NORMAL = np.array([m for _, m in HALF] + [np.conj(m) for _, m in HALF])

GOAL_CENTROID = 227 + 285j     # where the pixel centroid lies when the block sits on the goal
GOAL_STEM = 1j ** 1.5          # direction of the stem on the goal = exp(i * 135 degrees)

BLOCK_MAX_CHANNEL = 185        # block pixels (interior 143,163,184; outline 119,136,153) are the only ones whose largest
                               # channel is below 185 (white 255, goal green 238, pusher blue 225/255, wall 211+)
OVERSHOOT = 2                  # push every contact 2 units past its estimated target (see play)


def estimate_pose(pixels):
    """Centroid c and stem direction u (a unit complex number) of the block, from the picture alone."""
    block = pixels.max(axis=2) < BLOCK_MAX_CHANNEL
    z = (np.argwhere(block) + .5) @ [16j / 3, 16 / 3]      # (row, col) -> x + i*y of each block pixel, arena units
    c = z.mean()
    d = z - c
    coarse = abs(d) @ d        # sum |d|*d : points along the stem (the stem is the long arm); about 2 degrees of noise
    cube = d * d @ d           # sum d**3  : equals K * u**3 with K > 0. Its phase is 3x the stem angle, so the angle is
                               #             known to about 0.3 degrees, but only up to a third of a turn.
    # Cube root on the branch nearest to the coarse direction, then normalised to length 1.
    # 353: no normalisation; the result is divided by the constant 290 instead, which leaves |u| = 1.01 +- 0.01
    #      (with the exponent .33 instead of 1/3 the length of the cube root is about 294 near the goal).
    u = coarse * (cube / coarse ** 3) ** .33
    u /= abs(u)
    return c, u


def play(obs):
    pixels, agent = obs["pixels"], obs["agent_pos"]        # the short program unpacks obs.values() in this order
    c, u = estimate_pose(pixels)

    V = (agent @ [1, 1j] - c) / u                          # pusher in the stem frame

    # N[k]: how far approach point k still has to move inward (against its normal) to be where it is when the block is
    # on the goal. Positive = this contact needs pushing.
    goal_points = GOAL_CENTROID + APPROACH * GOAL_STEM
    N = ((APPROACH - (goal_points - c) / u) / NORMAL).real

    # D[k]: angle from the pusher to approach point k, seen from the block centroid.
    D = np.angle(APPROACH / V)

    # Travelling: aim at the approach point turned back toward the pusher by D**3/11.5 radians, so that the pusher
    # circles the block at the radius of the approach point, never more than about 1.3 rad ahead of itself, and lands
    # exactly on the approach point (for small D the turn-back vanishes like D**3).
    travel = APPROACH * 1j ** (-D ** 3 / 18)               # 353: APPROACH * np.exp(D ** 3 / 12j)   (turn back D**3/12)

    # Pushing: only when the pusher is inside a disc of radius 14 centred 12 units inside the approach point (this disc
    # holds both the approach point and the touching position). Then the target moves in by N + 22 = 20 (to touch)
    # + N (to bring the contact to its goal) + OVERSHOOT. The overshoot is what makes a noisy pose estimate sufficient:
    # the block is always pushed through the goal, and the episode ends by itself the moment 95 % is covered.
    in_front = abs(V - (APPROACH - 12 * NORMAL)) < 14
    push = NORMAL * (N + 20 + OVERSHOOT) * in_front

    target = c + u * (travel - push)                       # back to arena coordinates, one candidate per contact

    # Choose the contact that needs the most pushing, discounted by how far round the block it is.
    k = np.argmax(N / (D * D + 2))
    return [target[k].real, target[k].imag]
