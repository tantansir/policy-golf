"""Readable twin of adroit-pen.py (same arithmetic; the actions were compared step by step along real episodes).

Task: AdroitHandPen-v2. A simulated Shadow hand lies palm up with a pen across the palm and must turn the pen to a target
orientation. The hand cannot move away, it has only two wrist joints and the fingers. The target changes from episode to
episode, the start is always the same. Success: the pen is near the palm and within about 18 degrees of the target
(similarity above 0.95) in more than 20 of the 200 steps.

Action: 24 position targets in [-1, 1] over the range of each joint; the harness clips larger values.
  0 wrist sideways   1 wrist up/down   2..18 fingers (4 index, 4 middle, 4 ring, 5 little)   19..23 thumb

Rule
  1. For the first 34 steps the hand takes the posture STAND, which lifts the pen from the palm and stands it up.
  2. Then it changes to the posture HOLD, in which the fingers hold the pen upright.
  3. From then on the pen itself steers the hand. obs[42] and obs[43] are the sideways and the forward component of the remaining error
     (axis of the pen minus axis of the target). The program adds them up. The sideways sum moves all joints along the direction LEAN,
     which leans the pen to one side or the other, and the forward sum turns the wrist up or down. When the error is zero the sums no
     longer change, so the pen stops at the target and stays there.
The three rows of numbers come from an evolutionary search in the simulator.
State: a step counter and the two sums.
"""
STAND = [  35,   34,   73,   57,   42,  122,   78,   84,   82,   50,   99,   54,
           77,   81,   69,  119,   42,   63,   52,   93,   90,   41,   68,   62]      # a number c in these rows stands for c / 40 - 2
HOLD = [  80,   82,   98,   86,   98,  104,  119,   86,   97,   33,   59,   74,
          112,   99,  101,   82,  103,   96,   85,  116,   80,   75,  119,  107]
LEAN = [ 125,   80,  123,   99,   81,   41,   38,   33,   95,   38,  107,  121,
          125,  102,   52,  121,  125,   49,   98,   33,   65,   84,  106,  122]
step, sideways, forward = 0, 0., 0.


def play(obs):
    global step, sideways, forward
    step += 1
    if step <= 34:
        return [c / 40 - 2 for c in STAND]
    sideways += obs[42] / 37
    forward += obs[43] / 37
    action = [h / 40 - 2 + sideways * (l / 40 - 2) for h, l in zip(HOLD, LEAN)]
    action[1] += forward
    return action
