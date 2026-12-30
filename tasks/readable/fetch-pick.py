"""Readable version of fetch-pick.py (66 bytes). Same behaviour, action for action.

Task: FetchPickAndPlace-v4 through gymnasium's FlattenObservation (31 numbers).
    obs[0:3]    block position
    obs[3:6]    goal position
    obs[6:9]    gripper position
    obs[12:15]  block position minus gripper position
    obs[15]     opening of one finger: 0.05 fully open, about 0.024 when closed on the 5 cm block, 0 when shut on nothing
Action: dx, dy, dz of the gripper and the finger command (positive opens, negative closes), each clipped to [-1, 1].

Measured dynamics (seed 0): one unit of action moves the gripper about 3.2 cm per step with almost no lag;
the fingers open in 1 to 2 steps and close onto the block in 2 steps under a saturated command.

The program has no memory and no stages. Which part of the task the arm is in is read from two observed numbers:
the finger opening (is the block held?) and the height of the gripper above the block (may the fingers close?).
"""


def play(obs):
    block, goal, grip = obs[0:3], obs[3:6], obs[6:9]
    block_minus_grip_z = obs[14]   # -0.11 at the start, about -0.015 once the fingers straddle the block
    finger = obs[15]

    # Where to go. A finger opening below 3 cm means the fingers are closed on the block, so the target is the goal.
    # Otherwise the target is the block. (The fingers start shut, so the very first step also heads for the goal;
    # the fingers open during that step and the rule corrects itself.)
    holding = finger < .03
    target = goal if holding else block

    # How fast. Proportional control with gain 9 sideways and 4 vertically. The gripper is therefore above the block
    # before it has come down to it, which replaces a separate "hover, then descend" stage. In most episodes the open
    # fingers then pass on both sides of the block. When the block is far to the side and the goal lies on the
    # opposite side, a finger can still land on the block and tip it over; the same rule then grasps it again.
    move = (target - grip) * (9, 9, 4)

    # Fingers. 1/z + 60 changes sign at z = -1/60: it is positive (open) while the gripper is more than 1.7 cm above
    # the block centre and strongly negative (close hard) once it is lower. The reciprocal makes the switch sharp,
    # so the command is saturated on the first closing step and the block stays gripped during the lift.
    # If z becomes positive (gripper below the block centre, which only happens when the block lies on the table)
    # the command opens the fingers.
    fingers = 1 / block_minus_grip_z + 60

    return [*move, fingers]
