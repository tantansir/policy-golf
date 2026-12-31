"""h1-stand, h1-walk and h1-run of HumanoidBench (Sferrazza et al. 2024, github.com/carlosferrazza/humanoid-bench, commit cb11890)
on plain mujoco and numpy: no gymnasium, no dm_control. The robot is the Unitree H1 without hands.

Used by common.py for the tasks h1-stand, h1-walk and h1-run. The files of the robot model (15 MB, Unitree, BSD-3-Clause) are not part of this
repository: they are downloaded once from the pinned commit of the benchmark into h1_model/ and checked against their hashes.

Every line below follows the benchmark: envs/basic_locomotion_envs.py (reward, termination, success bar), tasks.py (action scaling, observation),
env.py (reset), robots.py (measured quantities) and gymnasium's MujocoEnv (simulation calls). test_h1.py compares the two step by step.

Simulation: robots/h1_pos.xml on a flat floor, time step 0.002 s, 10 simulator steps per action, so 50 actions per second; 1000 actions = 20 s.
Action: 19 numbers in [-1, 1], mapped linearly onto the range of each joint; the result is the target angle of a position servo (values outside
  [-1, 1] act like the nearer end, because the simulator limits every target to the range of its joint). Order:
   0- 4  left hip yaw, left hip roll, left hip pitch, left knee, left ankle        5- 9  the same for the right leg
  10     torso (yaw)     11-14  left shoulder pitch, roll, yaw, left elbow        15-18  the same for the right arm
  A single number is accepted too: the benchmark's own scaling formula spreads it over the 19 joints.
Observation: 51 numbers, qpos(26) followed by qvel(25), nothing removed or scaled:
   0- 2  position x, y, z of the pelvis in the world (m)           3- 6  orientation of the pelvis, quaternion w, x, y, z
   7-25  the 19 joint angles in the order of the action (rad), so action i moves the joint o[7+i]
  26-28  velocity x, y, z of the pelvis in the world (m/s)        29-31  angular velocity of the pelvis in its own frame (rad/s)
  32-50  the 19 joint velocities in the order of the action (rad/s), so joint i has the velocity o[32+i]
Start: the key frame of the XML (pelvis at 0.98 m, hip pitch -0.4, knee 0.8, ankle -0.4, everything else 0, at rest) plus uniform noise of
  +-0.01 on each of the 26 numbers of qpos; the quaternion is not normalised afterwards.
Reward per step, between 0 and 1: small_control * standing * upright * (dont_move or move), see reward(). z of the head, tilt, velocity of
  the centre of mass and actuator forces are those of the last forward pass inside mj_step, 2 ms before the returned observation, as in the benchmark.
End: pelvis below 0.2 m, or 1000 steps. Success: the sum of the rewards reaches the attribute success_bar of the task (800, 700, 700)."""
import hashlib, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TASKS = {"h1-stand": (0, 800), "h1-walk": (1, 700), "h1-run": (5, 700)}      # speed to reach along x in m/s, success bar
STAND_HEIGHT, STEPS, FRAME_SKIP, NOISE = 1.65, 1000, 10, .01
SOURCE = "https://raw.githubusercontent.com/carlosferrazza/humanoid-bench/cb1189039151c8aadaaa987b442da54383c87fab/humanoid_bench/assets/"
FILES = {                                                               # path: start of the SHA-256 hash
    "common/floor.xml": "d9c1428c06f00695",
    "common/visual.xml": "5538beb1c8c77293",
    "envs/h1_pos_run.xml": "d0dd239eac2463fc",
    "envs/h1_pos_stand.xml": "923da5a145698d86",
    "envs/h1_pos_walk.xml": "5f5a32cb6e3805c3",
    "h1/LICENSE": "98335465f43a20b5",
    "h1/README.md": "a29a86a91426f43a",
    "h1/assets/left_ankle_link.stl": "4af30aca229a4465",
    "h1/assets/left_elbow_link.stl": "5ccf9bc83a751c19",
    "h1/assets/left_hip_pitch_link.stl": "aa790c31ffc100cd",
    "h1/assets/left_hip_roll_link.stl": "8ed880cf1171e048",
    "h1/assets/left_hip_yaw_link.stl": "103a854e684b84e1",
    "h1/assets/left_knee_link.stl": "efda8a6c54406c78",
    "h1/assets/left_shoulder_pitch_link.stl": "42e1db49464ca0f4",
    "h1/assets/left_shoulder_roll_link.stl": "8d3bcf767d72a9a5",
    "h1/assets/left_shoulder_yaw_link.stl": "e22a5b53f8f307e6",
    "h1/assets/logo_link.stl": "ef9635c847ca7cd6",
    "h1/assets/pelvis.stl": "dc2cbbeb07d3b63b",
    "h1/assets/right_ankle_link.stl": "4af30aca229a4465",
    "h1/assets/right_elbow_link.stl": "bc1b2aa33cffda27",
    "h1/assets/right_hip_pitch_link.stl": "3c0300dd96432f21",
    "h1/assets/right_hip_roll_link.stl": "3e95b01b0a215e1d",
    "h1/assets/right_hip_yaw_link.stl": "10badbb0ac78e22f",
    "h1/assets/right_knee_link.stl": "6183abbaef2afc77",
    "h1/assets/right_shoulder_pitch_link.stl": "850ffa7321993bfa",
    "h1/assets/right_shoulder_roll_link.stl": "b9e793e351e09027",
    "h1/assets/right_shoulder_yaw_link.stl": "0c9e4bec895f24c0",
    "h1/assets/torso_link.stl": "3ab785cbfbd851b0",
    "robots/h1_pos.xml": "db629e0b309d5879",
}


def fetch():
    """Downloads the missing files of the robot model and returns their folder."""
    root = f"{HERE}/h1_model"
    for f, h in FILES.items():
        p = f"{root}/{f}"
        if not os.path.exists(p):
            import urllib.request
            b = urllib.request.urlopen(SOURCE + f, timeout=60).read()
            if hashlib.sha256(b).hexdigest()[:16] != h:
                raise RuntimeError(f"{f}: the downloaded file is not the expected one")
            os.makedirs(os.path.dirname(p), exist_ok=True); tmp = f"{p}.{os.getpid()}"; open(tmp, "wb").write(b); os.replace(tmp, p)
    return root


def tolerance(x, lower=0., upper=0., margin=0., sigmoid="gaussian", value_at_margin=.1):
    """dm_control.utils.rewards.tolerance (version 1.0.20) for the three sigmoids that are used here."""
    d = np.where(x < lower, lower - x, x - upper) / margin
    if sigmoid == "gaussian":
        v = np.exp(-.5 * (d * np.sqrt(-2 * np.log(value_at_margin))) ** 2)
    elif sigmoid == "linear":
        s = d * (1 - value_at_margin); v = np.where(abs(s) < 1, 1 - s, 0.)
    elif sigmoid == "quadratic":
        s = d * np.sqrt(1 - value_at_margin); v = np.where(abs(s) < 1, 1 - s ** 2, 0.)
    v = np.where(np.logical_and(lower <= x, x <= upper), 1., v)
    return float(v) if np.isscalar(x) else v


_MODEL = {}


class H1:
    def __init__(self, task, seed=None):
        import mujoco
        self.mj = mujoco; self.speed, self.success_bar = TASKS[task]; self.seed = seed
        if task not in _MODEL:                      # one model per task and process
            _MODEL[task] = mujoco.MjModel.from_xml_path(f"{fetch()}/envs/h1_pos_{task[3:]}.xml")
        m = self.model = _MODEL[task]; self.data = mujoco.MjData(m)
        self.low, self.high = m.actuator_ctrlrange.copy().astype(np.float32).T
        self.torso, self.head = m.body("torso_link").id, m.site("head").id; self.com_vel = m.sensor("pelvis_subtreelinvel").adr[0]

    def obs(self):
        return np.concatenate((self.data.qpos, self.data.qvel))

    def reset(self):
        """Seeded as gymnasium's env.reset(seed=seed)."""
        mj, m, d = self.mj, self.model, self.data; self.t = 0
        mj.mj_resetData(m, d); mj.mj_resetDataKeyframe(m, d, 0); mj.mj_forward(m, d)
        d.qpos[:] = d.qpos + np.random.Generator(np.random.PCG64(np.random.SeedSequence(self.seed))).uniform(-NOISE, NOISE, size=m.nq)
        mj.mj_forward(m, d)
        return self.obs()

    def reward(self):
        d = self.data; inf = float("inf")
        standing = tolerance(d.site_xpos[self.head, 2], STAND_HEIGHT, inf, STAND_HEIGHT / 4)       # height of the head, 1.65 m or more
        upright = tolerance(d.xmat[self.torso, 8], .9, inf, 1.9, "linear", 0)                       # cosine of the tilt of the torso, 0.9 or more
        small_control = (4 + tolerance(d.actuator_force, margin=10, value_at_margin=0, sigmoid="quadratic").mean()) / 5
        v = d.sensordata[self.com_vel:self.com_vel + 3]                                             # velocity of the centre of mass in the world
        if self.speed == 0:
            move = tolerance(v[[0, 1]], margin=2).mean()
        else:
            move = (5 * tolerance(v[0], self.speed, inf, self.speed, "linear", 0) + 1) / 6
        return small_control * (standing * upright) * move, dict(small_control=small_control, standing=standing, upright=upright, move=move)

    def step(self, action):
        """action: 19 numbers in [-1, 1]. As in the benchmark, larger values are not clipped here: the simulator limits every target to its joint's range."""
        a = (np.asarray(action, np.float32) + 1) / 2 * (self.high - self.low) + self.low
        if a.shape != (19,):
            raise ValueError("the action has the shape %s, not (19,)" % (a.shape,))
        self.data.ctrl[:] = a; self.mj.mj_step(self.model, self.data, nstep=FRAME_SKIP); self.t += 1
        r, info = self.reward(); fallen = bool(self.data.qpos[2] < .2)
        return self.obs(), r, fallen or self.t >= STEPS, dict(info, fallen=fallen)
