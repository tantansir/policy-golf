"""h1-stand: the robot stands still for 20 s. No clock and no memory: two measured numbers are enough.
Every action is a joint target, -1 and 1 being the ends of the joint's range and 0 its middle."""


def play(o):
    tilt = o[5]             # y part of the pelvis quaternion: half of the forward tilt in rad
    forward = o[26]         # forward speed of the pelvis, m/s

    hip = -forward          # when the body drifts forward, bend the hips: this damps the sway
    knee = -.3              # knees slightly bent (target 0.55 rad)
    ankle = 15 * tilt       # press the toes down when the robot tips forward, lift them when it tips back

    leg = [0, 0, hip, knee, ankle]      # hip yaw and hip roll stay in the middle; both legs do the same
    torso_and_arms = [0] * 9            # arms held out to the side
    return leg + leg + torso_and_arms
