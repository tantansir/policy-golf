"""Harness for the 14 tasks of OnTimeBench (https://github.com/ArrebolBlack/OnTimeBench), in the style of common.py.
One program = one Python file that defines play(obs) -> action.

    python ontime.py TASK PROGRAM.py SEED_LO SEED_HI [WORKERS] [options]      TASK: harmonic_grasp conveyor_grasp translating_grasp rotating_grasp
    python ontime.py TASK PROGRAM.py --scenes FILE.jsonl [WORKERS] [options]        occluded_grasp moving_receptacle rotating_receptacle wire_passage
    python ontime.py TASK expert SEED_LO SEED_HI [WORKERS]                          full_wire_passage ball_capture ball_capture_on_table slider_capture
    python ontime.py all PROGRAM.py SEED_LO SEED_HI [WORKERS] [options]             can_capture post_impact_grasp
    python ontime.py size PROGRAM.py                                          TASK = all: one program for every task, called as play(obs, i)
  options: --test-like          draw the scenes as the official test set was drawn (ontime_recipes/; it differs from the packaged recipe in six tasks)
           --test-set           the 100 official test scenes of the task instead of seeds: python ontime.py TASK PROGRAM.py --test-set [WORKERS]
           --recipe FILE.yaml   other recipe than the packaged one        --protocol native|paused      --per-scene   print every episode
           --official           with the benchmark's camera pictures, nothing patched except the memory reserved for contacts

Installation, in an environment of its own because the benchmark needs another version of MuJoCo than common.py: pip install -r requirements-ontime.txt
The results on the board were made with "--test-like" on seeds 700000 to 700499 and with "--test-set", each run once per program.

Scenes. Seed s is what the benchmark's generator draws from its recipe for seed s (configs/scenarios/TASK.yaml). The generator afterwards keeps a scene only if
the benchmark's scripted expert solves it; SEED_LO SEED_HI runs the unfiltered draw, and --scenes runs a file written by ontimebench-generate-scenarios (filtered)
or manifests/v1/test_id.jsonl. "expert" runs the scripted expert as the filter does (it reads the whole simulator state and acts without delay).

Rules. Every episode goes through the benchmark's own rollout, ontimebench.evaluation.rollout._rollout_episode, with its latency executor, its success test, its
episode length and the target pose from the simulator (target_pose_source="simulator"). play(obs) is called once per control step (20 per second). Protocol
"native": the world keeps moving while the program computes, and an answer that takes less than 50 ms is applied one control step after its observation
(post_impact_grasp delays every command by one more step). The only change is that the camera pictures are black, because the program does not see them.
The program file is loaded afresh for every episode, so it may keep state between steps. An error of the program ends the episode, which counts as failed.

Observation handed to play(), 33 numbers, the same places in every task. Positions and rotations are in the robot base frame (axes parallel to the world):
  o[0:3]   gripper position (grip site between the finger tips), m      o[3:7]   gripper quaternion x y z w (no sign jumps; w >= 0 at the first step)
  o[7:9]   finger positions: o[7] 0.04 open .. 0 closed, o[8] = -o[7]   o[9:12]  target position        o[12:16] target quaternion x y z w (scipy's sign)
  o[16:23] joint angles     o[23:30] joint velocities                   o[30:32] finger velocities      o[32]    number of the control step: 0, 1, 2, ...
The first 16 numbers have the order of the robosuite tasks in common.py (gripper position, gripper quaternion, fingers, object pose). The target is the object to be
grasped or caught; for the two receptacle tasks it is the receptacle, for the two wire tasks the entry of the wire. All values are the fields of the benchmark's own
observation (robot state in float32, target pose in float64).
Action, 7 numbers: move x, y, z in m (clipped to +-0.1, the limit used in the paper), rotation vector in rad (clipped to +-0.5), gripper (only the sign counts:
positive closes, 0 holds, negative opens). Both motions are relative to the measured pose at the moment the command is applied."""
import os, sys
for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")
import importlib.util, json, logging, time, warnings
logging.disable(logging.CRITICAL); warnings.filterwarnings("ignore"); sys.dont_write_bytecode = True
import numpy as np

TASKS = ("harmonic_grasp conveyor_grasp translating_grasp rotating_grasp occluded_grasp moving_receptacle rotating_receptacle wire_passage full_wire_passage "
         "ball_capture ball_capture_on_table slider_capture can_capture post_impact_grasp").split()                      # the order of the benchmark (Table S4)
LIMITS = np.array([.1, .1, .1, .5, .5, .5, 1.])
TEST_RECIPES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ontime_recipes")      # TASK.yaml for the six tasks whose official test scenes were drawn from other ranges
LATENCY = {"latency_samples_s": [2e-5]}                        # time of one call of play(); every value up to 50 ms gives the same episodes


def load(path):
    spec = importlib.util.spec_from_file_location("prog", path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.play


def flat(ob):
    return np.concatenate([ob.eef_position, ob.eef_quaternion_xyzw, ob.gripper_position, ob.target_position, ob.target_quaternion_xyzw, ob.joint_position, ob.joint_velocity,
                           ob.gripper_velocity, [ob.tick]]).astype(np.float64)


def command(a):
    """What the program returned, as seven numbers the benchmark accepts: motion clipped to the limits, sign of the gripper number."""
    a = np.array(a, dtype=np.float64).ravel()
    if a.shape != (7,) or np.isnan(a).any():
        raise ValueError("the action must be 7 numbers")
    a = np.clip(a, -LIMITS, LIMITS); a[6] = np.sign(a[6]) + 0.
    return a


class ProgramError(Exception):
    """An error raised by the program itself."""


class Program:
    """Adapter to the benchmark's ChunkPolicy: one call of play() per control step. The answer is offered for the step of its observation and for the next one, so
    "paused" uses it at once and "native" one step later."""

    def __init__(self, play_or_path, index=None):
        from ontimebench.api import ActionSpec
        self.src, self.index, self.log = play_or_path, index, None; self.action_spec = ActionSpec("E7", "delta", (.1, .1, .1, .5, .5, .5))

    def reset(self, task_id):
        try:
            self.play = load(self.src) if isinstance(self.src, str) else self.src
        except Exception as e:
            raise ProgramError(f"{type(e).__name__}: {e}") from e

    def observe(self, ob):
        pass

    def query_actions(self, ob):
        from ontimebench.api import BenchmarkAction
        o = flat(ob)
        try:
            a = command(self.play(o) if self.index is None else self.play(o, self.index))
        except Exception as e:
            raise ProgramError(f"{type(e).__name__}: {e}") from e
        if self.log is not None:
            self.log.append((flat(ob), a.copy()))
        a.setflags(write=False)
        return (BenchmarkAction("E7", "delta", a),) * 2


_CAMERA = True


def setup(camera=False):
    """Two changes to the simulator that do not touch the physics: MuJoCo reserves 100 MB instead of 1.3 GB per scene, and without camera no picture is
    rendered (the observation then carries black pictures). Call it once per process, before the first scene."""
    global _CAMERA
    from robosuite.utils.binding_utils import MjSim
    if not hasattr(MjSim, "lean"):
        MjSim.lean = MjSim.from_xml_string
        MjSim.from_xml_string = staticmethod(lambda xml: MjSim.lean(xml.replace('<size nconmax="5000" njmax="5000"/>', '<size memory="100M"/>').replace('<size nconmax="5000" njmax="5000" />', '<size memory="100M"/>')))
    if camera or not _CAMERA:
        return
    _CAMERA = False
    from robosuite.environments.manipulation.manipulation_env import ManipulationEnv
    from ontimebench.envs import base
    from ontimebench.sensing.observation import _build_benchmark_observation
    init = ManipulationEnv.__init__

    def no_camera(self, *a, **k):
        k.update(use_camera_obs=False, has_offscreen_renderer=False); init(self, *a, **k)
    ManipulationEnv.__init__ = no_camera
    black = np.zeros((224, 224, 3), np.uint8), np.zeros((224, 224, 1), np.float32)

    def observation(self, raw):
        """DynamicManipulationEnv._benchmark_observation without the pictures."""
        raw = dict(raw, agentview_image=black[0], agentview_depth=black[1]); s = self._scenario_spec
        c = base._compiled_camera_calibration(self.sim.model._model, self.sim.data._data, camera_names=self._camera_sensor_names, robot_base_body_name=self._robot_base_body_name,
                                              image_height_px=s.cameras.image_height_px, image_width_px=s.cameras.image_width_px)
        ob = _build_benchmark_observation(raw, observation_spec=self._observation_spec, camera_sensor_names=self._camera_sensor_names, depth_extent=c.depth_extent, depth_znear=c.depth_znear,
                                          depth_zfar=c.depth_zfar, camera_intrinsics=c.camera_intrinsics, world_from_camera_cv=c.world_from_camera_cv, T_robot_base_from_world=c.T_robot_base_from_world,
                                          tick=self._episode_tick, timestamp_s=self._episode_tick / s.sensor_frequency_hz, previous_eef_quaternion_xyzw=self._previous_eef_quaternion_xyzw)
        self._previous_eef_quaternion_xyzw = ob.eef_quaternion_xyzw
        return ob
    base.DynamicManipulationEnv._benchmark_observation = observation


_SPEC, _RECIPE = {}, {}


def task_spec(task):
    if task not in _SPEC:
        from ontimebench.tasks.registry import load_task
        _SPEC[task] = load_task(task)
    return _SPEC[task]


def scene(task, seed, recipe=None):
    """The scene that ontimebench-generate-scenarios proposes for this seed, before its check with the scripted expert. recipe: a file, None, or "test" (test-like)."""
    from pathlib import Path
    from ontimebench._resources import resource_path
    from ontimebench.scenarios._recipes import _materialize_recipe
    from ontimebench.tasks.registry import load_yaml_strict
    if recipe == "test":
        recipe = os.path.join(TEST_RECIPES, task + ".yaml"); recipe = recipe if os.path.exists(recipe) else None
    k = task, recipe
    if k not in _RECIPE:
        _RECIPE[k] = load_yaml_strict(Path(recipe) if recipe else resource_path("configs", "scenarios", task + ".yaml"))
    return _materialize_recipe(task_spec(task), _RECIPE[k], np.random.Generator(np.random.PCG64(seed)))


def expert(task, scenario, seed=0):
    """The benchmark's scripted expert, run as in the filter of its scene generator."""
    from ontimebench.envs.base import _ScenarioResetRejected
    from ontimebench.envs.factory import make_env
    from ontimebench.scenarios._native_oracle import _run_native_oracle
    from ontimebench.scenarios._rejection import ScenarioRejected
    env = None
    try:
        env = make_env(task, scenario); env.reset(); r = _run_native_oracle(env)
        return dict(task=task, seed=seed, success=bool(r["success"]), failure=r["failure_code"], time=r["terminal_time_s"])
    except (_ScenarioResetRejected, ScenarioRejected) as e:
        return dict(task=task, seed=seed, success=False, failure="rejected: " + str(e), time=0.)
    finally:
        if env is not None:
            env.close()


def rollout(task, play, scenario, sid=None, seed=0, protocol="native", latency=None, states=None, log=None, index=None):
    """One episode in the benchmark's own rollout. play: a function or the path of a program; log: a list that receives (observation, action) of every step."""
    from ontimebench.envs.base import _ScenarioResetRejected
    from ontimebench.evaluation.rollout import _Replay, _rollout_episode
    if play == "expert":
        return expert(task, scenario, seed)
    p = Program(play, index); p.log = log
    try:
        r = _rollout_episode(task_spec(task), scenario, p, scenario_id=sid or f"v1:train:{task}:000000", partition="train", factor=None, repeat_index=0, source_seed=seed, execution_translation_limit_m=.1,
                             replay=_Replay.from_profile(protocol, latency or LATENCY), initial_latency_state=states, target_pose_source="simulator")
    except ProgramError as e:
        return dict(task=task, seed=seed, success=False, failure="error", time=0., error=str(e))
    except _ScenarioResetRejected as e:                        # an unfiltered draw that the benchmark itself refuses at reset
        return dict(task=task, seed=seed, success=False, failure="rejected: " + str(e), time=0.)
    return dict(task=task, seed=seed, success=r.success, failure=r.failure_code, time=r.elapsed_s, steps=r.episode_steps, stage=r.task_completion, ages=list(r.action_age_counts))


def _job(a):
    task, play, seed, row, recipe, protocol, camera, index = a
    setup(camera)
    if row is None:
        return rollout(task, play, scene(task, seed, recipe), seed=seed, protocol=protocol, index=index)
    from ontimebench.scenarios.spec import scenario_from_dict
    return rollout(task, play, scenario_from_dict(row["scenario"], family=task_spec(task).family), sid=row["scenario_id"], seed=row["source_seed"], protocol=protocol, index=index)


def rows(path, task):
    return [r for r in map(json.loads, open(path, encoding="utf8")) if r["task_id"] == task]


def evaluate(task, play, seeds=None, file=None, workers=3, recipe=None, protocol="native", camera=False):
    """List of results, one per scene. task "all": every task, the program is called with the index of the task as second argument."""
    from multiprocessing import Pool
    names = TASKS if task == "all" else [task]; jobs = []
    for t in names:
        i = TASKS.index(t) if task == "all" else None; cam = camera or play == "expert" and t == "occluded_grasp"     # this expert looks whether the camera sees the target
        jobs += [(t, play, s, None, recipe, protocol, cam, i) for s in seeds] if file is None else [(t, play, None, r, None, protocol, cam, i) for r in rows(file, t)]
    with Pool(min(workers, len(jobs)), maxtasksperchild=40) as p:
        return p.map(_job, jobs, chunksize=1)


def summary(res):
    from collections import Counter
    ok = [r["success"] for r in res]
    out = dict(n=len(res), success=sum(ok), rate=round(sum(ok) / len(ok), 4), failures=dict(Counter(r["failure"] for r in res if not r["success"])), failed=[r["seed"] for r in res if not r["success"]][:60])
    if any("error" in r for r in res):
        out["errors"] = sorted({r["error"] for r in res if "error" in r})[:3]
    return out


if __name__ == "__main__":
    a = sys.argv[1:]; opt = lambda n, d=None: (a.pop(a.index(n) + 1), a.remove(n))[0] if n in a else d
    if a[0] == "size":
        print(os.path.getsize(a[1])); sys.exit()
    file, recipe, protocol = opt("--scenes"), opt("--recipe"), opt("--protocol", "native"); flags = {f: f in a for f in ("--official", "--per-scene", "--test-like", "--test-set")}; a = [x for x in a if x not in flags]
    if flags["--test-set"]:
        from ontimebench._resources import resource_path
        file = str(resource_path("manifests", "v1", "test_id.jsonl"))
    if flags["--test-like"]:
        recipe = "test"
    t0 = time.time(); task = a[0]; prog = a[1] if a[1] == "expert" else os.path.abspath(a[1]); rest = [int(x) for x in a[2:]]
    seeds = None if file else range(rest[0], rest[1]); workers = (rest[0] if rest else 3) if file else rest[2] if len(rest) > 2 else 3
    res = evaluate(task, prog, seeds, file, workers, recipe, protocol, flags["--official"])
    if flags["--per-scene"]:
        for r in res:
            print(json.dumps(r))
    for t in sorted({r["task"] for r in res}, key=TASKS.index):
        print(json.dumps(dict(task=t, **summary([r for r in res if r["task"] == t]))))
    if task == "all":
        print(json.dumps(dict(task="all", rate=float(np.mean([np.mean([r["success"] for r in res if r["task"] == t]) for t in TASKS])))))
    print("" if prog == "expert" else f"{os.path.getsize(prog)} bytes", f"[{time.time() - t0:.0f}s]")
