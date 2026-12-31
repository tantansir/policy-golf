"""rs-PickPlaceCan, readable version of rs-PickPlaceCan.py (95 bytes). It returns the same action.

Observation o (23 numbers):
  o[0:3]    gripper position;  o[3:7] gripper quaternion
  o[7:9]    finger positions; o[7] is about 0.040 open, 0.0255 closed on the can, 0.021 at reset
  o[9:12]   can position in the gripper frame; o[11] is about (gripper height - can height); zero in the first observation
  o[12:16]  can quaternion in the gripper frame
  o[16:19]  can position in the world (its centre rests at z = 0.86);  o[19:23] can quaternion
Action: dx, dy, dz, three rotation numbers (kept at zero), gripper command (positive closes, only the sign matters).
The bin walls end at z = 0.90. The target compartment is 0.11 < x < 0.29, 0.29 < y < 0.52.
No memory between steps: the finger opening tells "reaching" from "holding".
"""


def play(o):
    holding = o[7] < .03
    # While holding, the target height of 2 m is never reached; it keeps the can rising while it moves toward the compartment.
    target = (.2, .4, 2) if holding else o[16:19]
    # The lower vertical gain lets the sideways motion finish before the fingers reach the can.
    dx, dy, dz = (target - o[:3]) * (9, 9, 2)
    # Close when the gripper is less than 2 cm above the can centre (3.4 cm once the fingers have closed).
    # Open when the can has crossed y = 0.3; it falls into the compartment.
    release = o[17] > .3
    grip = .06 - o[11] - o[7] - release
    return [dx, dy, dz, 0, 0, 0, grip]
