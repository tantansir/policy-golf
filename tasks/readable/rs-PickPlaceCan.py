"""rs-PickPlaceCan, readable version of rs-PickPlaceCan.py. It returns exactly the same action.

Observation o (23 numbers):
  o[0:3]    gripper position
  o[3:7]    gripper quaternion
  o[7:9]    finger positions; o[7] is about 0.040 open, 0.0255 closed on the can, 0.021 at reset
  o[9:12]   can position in the gripper frame; the gripper points down, so o[11] is (gripper height - can height)
            (these seven relative numbers are all zero in the very first observation)
  o[12:16]  can quaternion in the gripper frame
  o[16:19]  can position in the world (the can is 8 cm tall, its centre rests at z = 0.86 on the bin floor)
  o[19:23]  can quaternion
Action: dx, dy, dz, three rotation numbers (kept at zero), gripper command (positive closes, only the sign matters).

Fixed geometry used as constants: the bin walls end at z = 0.90; the can's target compartment is
0.11 < x < 0.29, 0.29 < y < 0.52 (inner faces). Success needs the can centre inside it, below z = 0.90,
and the gripper more than 4.2 cm away from the can centre, so the can is dropped from above the walls.

No memory between steps: the finger opening tells "reaching" from "holding", the can height tells
"lifting" from "carrying", and the can's y coordinate tells when to let go.
"""

DROP_POINT = (.15, .35)        # a point of the target compartment that the arm reaches comfortably


def play(o):
    can = o[16:19]
    finger = o[7]
    height_above_can = o[11]

    # Horizontal target for the gripper: the can, or the drop point once the can's bottom is 2 cm above the walls.
    carried_high = can[2] > .96
    if carried_high:
        dx, dy = (DROP_POINT - o[:2]) * 9
    else:
        dx, dy = (can[:2] - o[:2]) * 9

    # Vertical: the smaller of two rules.
    #   2.5 - 70*finger : -0.28 with open fingers (descend), +0.7 with the fingers stopped by the can (lift)
    #   9 - 9*can_z     : slows the lift down and stops it when the can centre is at z = 1.0
    dz = min(2.5 - 70 * finger, 9 - 9 * can[2])

    # Gripper: close when the gripper is less than 2 cm above the can centre. The finger term widens this
    # window to 3.4 cm once the fingers have closed on the can, so the first centimetre of lifting cannot reopen them.
    # Open (release) when the can has crossed y = 0.32, i.e. it is inside the target compartment.
    release = can[1] > .32
    grip = .06 - height_above_can - finger - release

    return [dx, dy, dz, 0, 0, 0, grip]
