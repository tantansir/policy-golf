"""Readable twin of adroit-pen.py (same arithmetic; the actions were compared step by step along real episodes).

Task: AdroitHandPen-v2. A simulated Shadow hand lies palm up with a pen across the palm and must turn the pen to a target
orientation. The hand cannot move away, it has only two wrist joints and the fingers. The target changes from episode to
episode, the start is always the same. Success: the pen is near the palm and within about 18 degrees of the target
(similarity above 0.95) in more than 20 of the 200 steps.

Action: 24 position targets in [-1, 1] over the range of each joint; the harness clips larger values.
  0 wrist sideways   1 wrist up/down   2..18 fingers (4 index, 4 middle, 4 ring, 5 little)   19..23 thumb

Rule
  1. The target axis picks one of five stored motions: obs[36] says whether the pen has to lean left, stand upright or lean
     right, obs[37] whether it has to lean forward or back.
  2. A motion has two hand postures. The first one stands the pen up: the thumb lifts its right end. At a fixed step the
     hand changes to the second posture, which leans the pen to the wanted side.
  3. Meanwhile the wrist turns in both directions at constant speed. The hand turns under the pen, and the pen moves slowly
     through the forward tilts of that group of targets. It stays within the tolerance of each of them for more than 20 steps.
The program passes through the target orientation, it does not hold the pen there. The numbers come from an evolutionary search
in the simulator. Because the start is always the same, each motion replays identically, and the success rate is the share of
targets that lie on the paths of the five motions.
State: a step counter.
"""

# value of a table entry c as a joint target: c / 40 - 2. Order of the motions: index 0, 1, 2, then -2 and -1 counted from the end.
MOTIONS = [
    dict(  # middle, target leans forward or upright
     first=[ 41,  40,  56,  45,  44, 120, 103,  87,  80,  51, 114,  54,
       79,  76,  68, 120,  59,  51,  49,  96,  95,  56,  40,  51],
     second=[ 67,  90, 114,  95,  98,  84, 120,  73,  73,  41,  54,  76,
      109, 117, 106,  84, 100,  69,  72, 114,  78,  74, 115,  94],
     wrist_speed=(81, 75), switch=41),
    dict(  # middle, target leans back (y below the limit)
     first=[ 40,  40,  49,  45,  40, 120, 119,  75, 120,  60, 120,  82,
       94,  45,  56, 120,  48,  41,  50,  99,  98,  59,  44,  65],
     second=[ 54,  91, 109,  81, 119,  78, 109,  63,  81,  42,  66,  81,
      109,  96,  91,  85, 105,  77,  95, 114,  74,  76, 120,  79],
     wrist_speed=(80, 81), switch=66),
    dict(  # right
     first=[ 41,  41,  54,  44,  49, 111, 119,  70, 109,  65, 120,  88,
       80,  56,  62, 120,  60,  48,  51, 101,  73,  61,  43,  52],
     second=[ 75,  60,  57,  54,  74, 116,  52,  97,  50,  88,  71,  83,
       54,  95,  96,  65,  45, 101,  74, 113,  93,  81, 104,  63],
     wrist_speed=(82, 81), switch=78),
    dict(  # left, target leans forward or upright
     first=[ 40,  40,  72,  40,  45, 118, 111,  70,  88,  96, 120,  79,
       88,  57,  56,  91,  51,  42,  54,  99,  99,  76,  43,  62],
     second=[ 62,  98, 118, 120, 115,  79, 115,  52,  63,  72,  40,  93,
      117, 107,  95,  87, 120,  71, 114, 107,  83,  83, 120,  88],
     wrist_speed=(82, 76), switch=44),
    dict(  # left, target leans back (y below the limit)
     first=[ 40,  40,  73,  47,  44, 116, 111,  79,  89,  97, 117,  78,
       90,  54,  53,  91,  51,  41,  55, 100,  97,  75,  43,  61],
     second=[ 65,  97, 120, 115, 116,  79, 114,  60,  52,  87,  47,  96,
      114, 106,  96, 102, 119,  73, 114, 108,  84,  85, 118,  88],
     wrist_speed=(84, 81), switch=44),
]

step = 0


def play(obs):
    global step
    step += 1
    side = round(obs[36] * 1.3)                     # -1 left, 0 middle, 1 right (rarely -2 or 2 at the edge)
    leans_back = obs[37] < -.2
    motion = MOTIONS[min(2 * side + leans_back, 2)]
    since_switch = step - motion["switch"]
    posture = motion["second"] if since_switch >= 0 else motion["first"]
    action = [c / 40 - 2 for c in posture]
    for i in (0, 1):
        action[i] += max(since_switch, 0) * (motion["wrist_speed"][i] - 80) / 400
    return action
