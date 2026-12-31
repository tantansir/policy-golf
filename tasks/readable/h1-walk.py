"""h1-walk: the robot hops forward on both legs, about six hops a second, at 0.75 m/s. No clock and no memory: the rhythm comes from the robot's own motion.
Every action is a joint target, -1 and 1 being the ends of the joint's range and 0 its middle."""


def play(o):
    tilt = o[5]             # y part of the pelvis quaternion: half of the forward tilt in rad
    forward = o[26]         # forward speed of the pelvis, m/s
    upward = o[28]          # upward speed of the pelvis, m/s
    tilt_rate = o[30]       # rad/s, positive when the robot tips forward
    hip_rate = o[34]        # speed of the left hip, rad/s, positive when the leg swings back

    hip = .15 - forward / 4                         # the faster the robot, the further forward the legs: this holds the speed
    if hip_rate > 5 * upward:                       # the switch that keeps the bounce alive, several times a second
        knee = -.7                                  # stretch the knees (target 0.09 rad)
    else:
        knee = 0                                    # let them bend (target 0.9 rad)
    ankle = tilt_rate + 6 * tilt - .8               # push with the toes when the robot tips forward, lift them when it tips back

    leg = [0, 0, hip, knee, ankle]                  # hip yaw and hip roll stay in the middle; both legs do the same
    torso_and_arms = [0] * 9                        # arms held out to the side
    return leg + leg + torso_and_arms
