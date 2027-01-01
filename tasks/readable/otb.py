"""otb, readable version of otb.py (340 bytes): one program for the 14 tasks of OnTimeBench. It returns exactly the same action.

It is called as play(o, i); i is the number of the task in the order of the benchmark:
  0 harmonic_grasp   1 conveyor_grasp   2 translating_grasp   3 rotating_grasp   4 occluded_grasp     take an object that moves
  5 moving_receptacle   6 rotating_receptacle                                                         put the held block into a moving tray
  7 wire_passage   8 full_wire_passage                                                                lead a ring along a bent wire
  9 ball_capture   10 ball_capture_on_table   11 slider_capture   12 can_capture                      catch what comes down a ramp
  13 post_impact_grasp                                                                                take a puck after a blow

Observation o (33 numbers, robot base frame, metres; the layout is fixed in ontime.py), as far as it is used here:
  o[0:3]    position of the gripper (between the finger tips), one control step old
  o[3:7]    quaternion x y z w of the gripper; it points down, so o[3] is the cosine of half its turn about the vertical, and o[5], o[6] show its tilt
  o[7]      position of a finger: .04 open, 0 closed
  o[9:12]   position of the target, exact and current: the object, the tray or the entry of the wire
  o[14]     sine of half the angle by which the target is turned about the vertical
  o[32]     number of the control step; there are 20 per second
Action: move x, y, z in metres (clipped to +-0.1 per step), rotation vector x, y, z in rad (clipped to +-0.5), gripper (only the sign counts: + closes,
0 holds, - opens). A command of d makes the arm travel at about 5 * d metres per second. An answer is applied one control step after its observation.

The program keeps no memory between steps. The short version computes the lists of all four rules in every step and returns the one of its task.
"""

HEIGHTS = b"PScZGO_dXH]OJ9PP"                         # 16 heights of the hand along the wire, as characters: 80 83 99 90 71 79 95 100 88 72 93 79 74 57 80 80


def play(o, i):
    x, y, z = o[0], o[1], o[2]                        # gripper
    target_x, target_y, target_z = o[9], o[10], o[11]
    hand_turn, tilt_a, tilt_b, finger = o[3], o[5], o[6], o[7]
    target_turn, step = o[14], o[32]

    if i < 7:
        # Rule 1, grasping and placing. Follow the target in the plane. The targets travel towards +y, and .005 makes up for a part of the lag.
        placing = i > 4
        dx = (target_x - x)*1.2
        dy = (target_y - y)*1.4 + .005
        # The speed in height is a clock: down until step 41 (2 seconds), then up, faster and faster. Three times slower for placing.
        dz = (step - 41)/850/3**placing
        # Turn with the target. For the trays the hand has to make a quarter turn first: target_turn + hand_turn is zero when block and slot are in line.
        # The gain i*i/20 is 0 for harmonic_grasp, where turning does harm, .45 for rotating_grasp, and 1.25 and 1.8 for the trays.
        turn = (target_turn + placing*hand_turn)*i*i/20
        # Every turning command starts from the measured pose, so the hand would slowly tilt; these two numbers hold it upright.
        # Grasping opens the fingers on the way down and closes them on the way up. Placing does the opposite: it holds the block and lets go at step 41.
        return [dx, dy, dz, .06 - tilt_a, tilt_b, turn, dz*(.5 - placing)]

    if i < 9:
        # Rule 2, the wires. Constant speed along the wire, y kept at the wire, the height from a table with one entry for 6 steps.
        # In wire_passage the ring is already in the hand, so it is 13.5 steps ahead of full_wire_passage (i*9/4 entries).
        entry = int(step/6 - i*9/4) % 16
        # The fingers stay open for 6 steps, then hold the handle, and let go at step 89, behind the end of the wire.
        return [.0204, target_y - y, HEIGHTS[entry]/440 - z, 0, 0, 0, step % 89 - 6]

    if i < 13:
        # Rule 3, the ramps. Line up in x and wait. The way travelled is compared with the time that has passed: a fast object triggers earlier,
        # so the fingers meet it at the same place for every slope. The can needs 3 steps less lead.
        can = i > 11
        close = target_y*125 + 34 - 3*can > step
        # Height as a speed: .03//finger is 0 while the fingers are more than 3 cm from the middle and at least 1 once they have closed on something,
        # so the hand lifts what it holds. While the trigger is on it sinks by .05. target_z**4*9 counts only for the ball that falls from 30 cm
        # (.07 there, nothing for objects on the table): the hand goes up to meet it.
        dz = .03//finger - close/20 + target_z**4*9
        # The can lies askew, so the hand turns while it waits.
        return [target_x - x, 0, dz, 0, 0, -can/4, close]

    # Rule 4, the puck. The grip point is the puck, moved sideways in x by its turn. The height goal is the height of the table (-.1) times a sawtooth of the
    # clock: from 0 down to the table within 70 steps, then it jumps back to 0 and lifts the puck. The hand turns as for the trays.
    # The fingers close when the hand, which follows the puck, passes y = 0.
    goal = o[9:12]*[1 + target_turn/9, 1, step/70 % 1]
    return [*(goal - o[:3]), 0, 3*tilt_b, target_turn + hand_turn, y]
