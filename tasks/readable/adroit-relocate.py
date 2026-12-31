"""Readable twin of adroit-relocate.py (same arithmetic; the actions were compared step by step along real episodes).

Task: AdroitHandRelocate-v2. A simulated Shadow hand on an arm must pick up a ball from the table and carry it to a target in
the air. Ball and target change from episode to episode. Success: the ball is within 10 cm of the target in more than 25 of
the 200 steps.

Action: 30 position targets in [-1, 1] over the range of each actuator; the harness clips larger values.
  0 arm sideways (+ is -x)   1 arm up   2 arm forward   3 arm pitch (+ is down)   4 arm yaw   5 arm roll   6, 7 wrist   8..29 fingers, thumb

Rule
  1. error = palm minus ball, or palm minus target once the middle finger has closed (angle above 0.7 rad), which means that the
     ball is in the hand.
  2. Sideways and forward: proportional-derivative control, 10 * error + 75 * (error - previous error). The derivative is needed:
     the slides of the arm are underdamped, and without it the hand swings past the ball or past the target.
  3. Height: the wanted height above the ball or target grows with the squared distance. The hand therefore stays up until it is
     over the ball, and it lifts the ball before moving sideways. The vertical slide and the pitch both follow this height error.
  4. Fingers, thumb and wrist share one command that rises smoothly from open to closed as the palm gets within about 8 cm.
  5. A constant roll of the hand keeps the ball in the middle of the closing fingers.
State: the previous error vector.
"""

previous = 0


def play(obs):
    global previous
    error = obs[30:33]                              # palm minus ball
    grip = .7 - 99 * error @ error
    if obs[13] > .7:                                # middle finger closed: carry the ball
        error = obs[33:36]                          # palm minus target
    side, forward, _ = 85 * error - 75 * previous
    previous = error
    height = error[2] - error @ error
    return [side, -9 * height, -forward, height + .1, 0, -.3] + [grip] * 24
