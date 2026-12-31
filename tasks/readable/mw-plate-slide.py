"""Meta-World plate-slide, commented version of mw-plate-slide.py (29 bytes): play=lambda o:(o[36],.2,-1,0)
The hand starts right above the plate. It is pressed on the plate and drags it along. The action is constant within an
episode; only the goal's x is read."""


def play(obs):
    goal_x = obs[36]                      # -0.1 to 0.1; the plate always starts at x = 0
    dx = goal_x                           # drift towards the side on which the goal is
    dy = .2                               # forward, 2 mm per step
    dz = -1                               # press down
    gripper = 0                           # no gripper effort
    return dx, dy, dz, gripper
