"""wire_passage, readable version of wire_passage.py (63 bytes). It returns exactly the same action.

The hand holds a wand with a ring, and the ring sits on a wire with two bends up and two bends down that turns slowly about its long axis. The ring has to
travel to the other end and may hardly touch the wire.

Observation o (33 numbers, robot base frame, metres; the layout is fixed in ontime.py), as far as it is used here:
  o[0], o[2]   position of the gripper along the wire and in height, one control step old
Action: move x, y, z in metres (clipped to +-0.1 per step), rotation vector x, y, z in rad (clipped to +-0.5), gripper (only the sign counts: + closes,
0 holds, - opens). A command of d makes the arm travel at about 5 * d metres per second. An answer is applied one control step after its observation.

The program keeps no memory between steps.
"""


def play(o):
    along, height = o[0], o[2]

    # Constant speed along the wire, about 10 cm/s, so the passage takes 2.7 seconds.
    dx = .02

    # The bends of the wire are 12.5 to 15 cm apart. 1j**k has the angle k * 90 degrees, so its imaginary part is a sine of k, and with
    # k = 29 * along + 1 one period is 4/29 = 13.8 cm. The hand follows this sine, 2.5 cm up and down about the height of 20 cm.
    wave = (1j**(29*along + 1)).imag
    dz = .2 - height + wave/40

    # The turn of the wire is ignored: the ring is 6 cm wide inside and the wire 8 mm thick, which leaves enough room for the angles that occur.
    # The gripper number is 0: the wand is fixed in the hand in this task.
    return [dx, 0, dz, 0, 0, 0, 0]
