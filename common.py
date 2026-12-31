"""Shared rules for the study "how much code does a manipulation task need".
One program = one Python file that defines play(obs) -> action. This file fixes, for every task, the environment, the observation
handed to the program, the episode length and what counts as success, and runs episodes in parallel.

    python common.py TASK PROGRAM.py SEED_LO SEED_HI [WORKERS]
    python common.py size PROGRAM.py
    python common.py same mw-NAME PROGRAM.py SEED_LO SEED_HI    compare the shortcut for Meta-World with a fresh gym.make

Observation handed to play():
  pusht            the 5 numbers of obs_type="state": pusher x, y, block x, y, block angle
  pusht-pixels     dict with "pixels" (96x96x3 uint8 picture) and "agent_pos" (2 numbers); the block state is NOT given
  fetch-*          31 numbers, gymnasium's FlattenObservation order: achieved_goal(3), desired_goal(3), observation(25); fetch-reach has 16
  hand-*           the same flattening for the Shadow hand; hand-rotz has 75 numbers: achieved_goal(7), desired_goal(7), observation(61)
  mw-NAME          the 39 numbers of Meta-World v3 (hand xyz, gripper, objects, previous frame, goal xyz)
  mt10, mt50       one program for all tasks of the benchmark, called as play(obs) with the same 39 numbers; it is not told which task it is in
  mt10-id, mt50-id the same, called as play(obs, i) with the index i of the task in the order of the benchmark
  pix-NAME         Meta-World v3 from a camera: dict with "pixels" (128x128x3 uint8 picture) and "agent_pos" (hand xyz, gripper opening); the positions
                   of object and goal are NOT given. The camera is corner2 at (0.75, 0.075, 0.7), the usual view in the literature, turned upright.
                   Goals in free space are visible as the coloured ball that the simulator draws
  h1-NAME          the 51 numbers of HumanoidBench for the Unitree H1: position and joint angles (26), then velocities (25); see h1.py
  adroit-NAME      the 39 to 46 numbers of the Adroit hand environments of gymnasium-robotics
  rs-NAME          robomimic's low-dim observation: eef_pos(3), eef_quat(4), gripper_qpos(2), object-state
  classic control and the Gymnasium MuJoCo tasks: the environment's own observation
Success:
  pusht*: more than 95% of the goal covered at any step within 300 steps (the environment's own termination)
  fetch-*, hand-*: info["is_success"] on the LAST step of the 50 (100) step episode, as in the HER paper
  mw-*, pix-*, mt*: info["success"] at any step within 500 steps (the Meta-World convention)
  adroit-*: info["success"] in more than 25 of the 200 steps, for the pen in more than 20 (evaluate_success in the original mj_envs code)
  h1-*: the return of the episode (1000 steps, or less after a fall) reaches the success bar in the code of HumanoidBench: 800, 700, 700
  rs-*: env._check_success() at any step within 500 steps at 20 Hz (the robomimic convention)
  classic control and Gymnasium MuJoCo: the episode return reaches the environment's published reward threshold; Pendulum has none, so there
                   success means that the pendulum is upright and still at the last step (cos > 0.99, |speed| < 1)
Actions are clipped to the action space before they are applied."""
import ast, importlib.util, io, json, os, sys, time, tokenize, warnings
for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")              # before numpy is imported: one thread per process, and 700 MB less memory
import numpy as np
warnings.filterwarnings("ignore")
sys.dont_write_bytecode = True

FETCH = {"fetch-reach": "FetchReach-v4", "fetch-push": "FetchPush-v4", "fetch-pick": "FetchPickAndPlace-v4", "fetch-slide": "FetchSlide-v4"}
HAND = {"hand-rotz": "HandManipulateBlockRotateZ-v1", "hand-reach": "HandReach-v3", "hand-egg": "HandManipulateEggRotate-v1", "hand-pen": "HandManipulatePenRotate-v1",
        "hand-xyz": "HandManipulateBlockRotateXYZ-v1"}
ADROIT = {"adroit-door": "AdroitHandDoor-v2", "adroit-hammer": "AdroitHandHammer-v2", "adroit-pen": "AdroitHandPen-v2", "adroit-relocate": "AdroitHandRelocate-v2"}
CLASSIC = {"cartpole": ("CartPole-v1", 475.), "acrobot": ("Acrobot-v1", -100.), "mountaincar": ("MountainCar-v0", -110.), "mountaincar-cont": ("MountainCarContinuous-v0", 90.), "pendulum": ("Pendulum-v1", None),
           "inverted-pendulum": ("InvertedPendulum-v5", 950.), "inverted-double-pendulum": ("InvertedDoublePendulum-v5", 9100.), "reacher": ("Reacher-v5", -3.75), "swimmer": ("Swimmer-v5", 360.),
           "hopper": ("Hopper-v5", 3800.), "halfcheetah": ("HalfCheetah-v5", 4800.), "ant": ("Ant-v5", 6000.)}

MT10 = "reach push pick-place door-open drawer-open drawer-close button-press-topdown peg-insert-side window-open window-close".split()
MT50 = ("assembly basketball bin-picking box-close button-press-topdown button-press-topdown-wall button-press button-press-wall coffee-button coffee-pull "
        "coffee-push dial-turn disassemble door-close door-lock door-open door-unlock hand-insert drawer-close drawer-open faucet-open faucet-close hammer "
        "handle-press-side handle-press handle-pull-side handle-pull lever-pull pick-place-wall pick-out-of-hole pick-place plate-slide plate-slide-side "
        "plate-slide-back plate-slide-back-side peg-insert-side peg-unplug-side soccer stick-push stick-pull push push-wall push-back reach reach-wall "
        "shelf-place sweep-into sweep window-open window-close").split()   # both in the order of metaworld.env_dict
SUITES = {"mt10": MT10, "mt50": MT50}                                       # one program for several tasks


def size(path):
    b = open(path, "rb").read(); src = b.decode("utf8")
    skip = (tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT, tokenize.COMMENT, tokenize.ENDMARKER, tokenize.ENCODING)
    toks = [t for t in tokenize.generate_tokens(io.StringIO(src).readline) if t.type not in skip]
    return dict(bytes=len(b), tokens=len(toks), ast_nodes=sum(1 for _ in ast.walk(ast.parse(src))))


def load(path):
    spec = importlib.util.spec_from_file_location("prog_%d" % (abs(hash(os.path.abspath(path))) % 10 ** 8), path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.play


class ProgramError(Exception):
    """An error raised by the program itself, with the number of steps it had answered before."""


def guarded(play):
    n = [0]

    def f(*a):
        try:
            r = play(*a)
        except Exception as e:
            raise ProgramError(f"{type(e).__name__}: {e}", n[0]) from e
        n[0] += 1
        return r
    return f


_MW, _PIX = {}, {}                              # the simulator of the current Meta-World task, and its camera


def mw_reset(name, seed):
    """The first observation of gym.make("Meta-World/MT1", env_name=NAME, seed=SEED) followed by reset(seed=SEED), without building a new
    environment for every seed (that takes two seconds). One simulator per task and process is put back into its original state; the layout is
    drawn as in metaworld._make_tasks: 50 layouts from the global generator, one of them picked by the wrapper. `python common.py same` checks it."""
    import metaworld, mujoco
    from metaworld.env_dict import ALL_V3_ENVIRONMENTS
    from gymnasium.utils import seeding
    cls = ALL_V3_ENVIRONMENTS[name + "-v3"]
    if name not in _MW:                                  # one task at a time: 50 pairs of simulators would take 2 GB per process
        _MW.clear(); _PIX.clear(); env, gen = cls(), cls(); m = env.model
        gen._freeze_rand_vec, gen._set_task_called, gen._reset_hand, gen.init_tcp = False, True, lambda *a, **k: None, np.zeros(3)   # only draws layouts
        _MW[name] = env, gen, (m.body_pos.copy(), m.body_quat.copy(), m.site_pos.copy())
    env, gen, (bp, bq, sp) = _MW[name]; m = env.model
    keep = np.random.get_state(); np.random.seed(seed); vecs = []
    for _ in range(50):
        gen.reset(); vecs.append(np.array(gen._last_rand_vec))
    np.random.set_state(keep)
    m.body_pos[:], m.body_quat[:], m.site_pos[:] = bp, bq, sp; mujoco.mj_resetData(m, env.data)
    vec = vecs[seeding.np_random(seed)[0].choice(50)]
    env.set_task(metaworld._encode_task(name + "-v3", dict(rand_vec=vec, env_cls=cls, partially_observable=False)))
    return env, env.reset()[0]


def same(task, path, seeds):
    """Compares every observation of the shortcut with the one from a fresh gym.make."""
    import gymnasium as gym, metaworld
    bad = 0
    for s in seeds:
        A = gym.make("Meta-World/MT1", env_name=task[3:] + "-v3", seed=s); a, _ = A.reset(seed=s); B, b = mw_reset(task[3:], s); p, q = load(path), load(path); d = abs(a - b).max(); n = 0
        for n in range(500):
            a, _, _, end, i = A.step(np.clip(np.asarray(p(a), np.float32), -1, 1)); b, _, _, _, j = B.step(np.clip(np.asarray(q(b), np.float32), -1, 1))
            d = max(d, abs(a - b).max(), abs(i["success"] - j["success"]))
            if end or i["success"] >= 1:
                break
        A.close(); bad += d > 0; print(task, s, "steps", n + 1, "largest difference", d, flush=True)
    return bad


def look(name, env, o):
    """What a camera program is given: the picture and the robot's own hand position and gripper opening."""
    import mujoco
    if name not in _PIX:
        m = env.model; m.cam_pos[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_CAMERA, "corner2")] = .75, .075, .7
        mujoco.mj_camlight(m, env.data); _PIX[name] = mujoco.Renderer(m, 128, 128)      # the new camera position also holds for the picture of this step
    r = _PIX[name]; r.update_scene(env.data, camera="corner2")
    return {"pixels": r.render()[::-1].copy(), "agent_pos": o[:4].copy()}


def episode(args):
    """One episode under the rules of the task. If the program raises an error, the episode ends there and counts as failed."""
    try:
        return _episode(args)
    except ProgramError as e:
        return dict(seed=args[2], success=False, steps=e.args[1], error=e.args[0])


def _episode(args):
    task, path, seed = args[:3]
    i = args[3] if len(args) > 3 else None      # index of the task, given to the program in the -id versions of a suite
    play = guarded(load(path))
    import gymnasium as gym
    if task in ("pusht", "pusht-pixels"):
        import gym_pusht
        env = gym.make("gym_pusht/PushT-v0", obs_type="state" if task == "pusht" else "pixels_agent_pos")
        o, _ = env.reset(seed=seed)
        for t in range(300):
            o, r, term, trunc, info = env.step(np.clip(np.asarray(play(o), np.float32), 0, 512))
            if term or trunc:
                break
        env.close()
        return dict(seed=seed, success=bool(term), steps=t + 1)
    if task in FETCH or task in HAND:
        import gymnasium_robotics
        gym.register_envs(gymnasium_robotics)
        env = gym.wrappers.FlattenObservation(gym.make(FETCH.get(task) or HAND[task]))
        o, _ = env.reset(seed=seed); anyok = False; first = 0
        for t in range(env.spec.max_episode_steps):
            o, r, term, trunc, info = env.step(np.clip(np.asarray(play(o), np.float32), -1, 1))
            if info["is_success"] and not anyok:
                anyok, first = True, t + 1
            if term or trunc:
                break
        env.close()
        return dict(seed=seed, success=bool(info["is_success"]), any_step=anyok, steps=first or t + 1)
    if task in ADROIT:
        import gymnasium_robotics
        gym.register_envs(gymnasium_robotics)
        env = gym.make(ADROIT[task]); o, _ = env.reset(seed=seed); hits = 0; first = 0; need = 20 if task == "adroit-pen" else 25
        for t in range(env.spec.max_episode_steps):
            o, r, term, trunc, info = env.step(np.clip(np.asarray(play(o), np.float32), -1, 1)); hits += bool(info["success"]); first = first or (t + 1) * bool(info["success"])
            if term or trunc:
                break
        env.close()
        return dict(seed=seed, success=hits > need, steps=first or t + 1)
    if task.startswith("h1-"):
        from h1 import H1
        env = H1(task, seed); o = env.reset(); ret = 0.; done = False
        while not done:
            o, r, done, info = env.step(play(o)); ret += r
        return dict(seed=seed, success=bool(ret >= env.success_bar), steps=env.t, ret=ret)
    if task.startswith("pix-"):
        env, o = mw_reset(task[4:], seed); ok = False
        for t in range(500):
            o, r, term, trunc, info = env.step(np.clip(np.asarray(play(look(task[4:], env, o)), np.float32), -1, 1))
            if info["success"] >= 1:
                ok = True; break
            if term or trunc:
                break
        return dict(seed=seed, success=ok, steps=t + 1)
    if task.startswith("mw-"):
        env, o = mw_reset(task[3:], seed); ok = False
        for t in range(500):
            o, r, term, trunc, info = env.step(np.clip(np.asarray(play(o) if i is None else play(o, i), np.float32), -1, 1))
            if info["success"] >= 1:
                ok = True; break
            if term or trunc:
                break
        return dict(seed=seed, success=ok, steps=t + 1)
    if task.startswith("rs-"):
        import logging; logging.disable(logging.CRITICAL)
        import robosuite as suite
        from robosuite.utils.binding_utils import MjSim
        if not hasattr(MjSim, "lean"):           # robosuite reserves 1.3 GB per simulator for contacts and uses less than 1 MB of it; the episodes are the same with 100 MB
            MjSim.lean = MjSim.from_xml_string; MjSim.from_xml_string = staticmethod(lambda xml: MjSim.lean(xml.replace('nconmax="5000" njmax="5000"', 'memory="100M"')))
        env = suite.make(task[3:], robots="Panda", has_renderer=False, has_offscreen_renderer=False, use_camera_obs=False, use_object_obs=True, control_freq=20, horizon=500, ignore_done=True, seed=seed)
        o = env.reset(); ok = False
        lo, hi = env.action_spec
        flat = lambda o: np.concatenate([o["robot0_eef_pos"], o["robot0_eef_quat"], o["robot0_gripper_qpos"], o["object-state"]])
        for t in range(500):
            o, r, d, info = env.step(np.clip(np.asarray(play(flat(o)), np.float64), lo, hi))
            if env._check_success():
                ok = True; break
        env.close()
        return dict(seed=seed, success=ok, steps=t + 1)
    if task in CLASSIC:
        name, need = CLASSIC[task]
        env = gym.make(name); o, _ = env.reset(seed=seed); ret = 0.; disc = hasattr(env.action_space, "n")
        for t in range(env.spec.max_episode_steps):
            a = play(o)
            a = int(a) if disc else np.clip(np.asarray(a, np.float32).reshape(env.action_space.shape), env.action_space.low, env.action_space.high)
            o, r, term, trunc, info = env.step(a); ret += float(r)
            if term or trunc:
                break
        env.close()
        ok = ret >= need if need is not None else bool(o[0] > .99 and abs(o[2]) < 1)
        return dict(seed=seed, success=bool(ok), steps=t + 1, ret=ret)
    raise SystemExit("unknown task " + task)


def evaluate(task, path, seeds, workers=4):
    from multiprocessing import Pool
    path = os.path.abspath(path); base = task.removesuffix("-id")
    if base in SUITES:                          # one program, several tasks: every task runs on all seeds
        jobs = [("mw-" + t, path, s) + ((i,) if task.endswith("-id") else ()) for i, t in enumerate(SUITES[base]) for s in seeds]
    else:
        jobs = [(task, path, s) for s in seeds]
    with Pool(workers) as p:
        res = p.map(episode, jobs, chunksize=max(1, min(25, len(jobs) // (workers * 8))))
    ok = np.array([r["success"] for r in res]); steps = np.array([r["steps"] for r in res])
    out = dict(task=task, n=len(res), success=int(ok.sum()), rate=float(ok.mean()), mean_steps=float(steps.mean()), mean_steps_when_solved=float(steps[ok].mean()) if ok.any() else None,
               failed=[r["seed"] for r in res if not r["success"]][:40], **size(path))
    if base in SUITES:                          # rate is the benchmark's score, the mean over tasks; worst is the task with the lowest success
        k = ok.reshape(len(SUITES[base]), -1); out.update(tasks={t: int(x.sum()) for t, x in zip(SUITES[base], k)}, episodes_per_task=k.shape[1], worst=float(k.mean(1).min()))
        del out["failed"]
    if any("error" in r for r in res):          # episodes that ended with an error of the program; they are among the failed ones
        out["errors"] = sum("error" in r for r in res)
    if any("any_step" in r for r in res):
        out["rate_any_step"] = float(np.mean([r.get("any_step", False) for r in res]))
    if any("ret" in r for r in res):
        ret = [r.get("ret", 0.) for r in res]; out["mean_return"], out["median_return"] = float(np.mean(ret)), float(np.median(ret))
    return out


if __name__ == "__main__":
    if sys.argv[1] == "size":
        print(size(sys.argv[2]))
    elif sys.argv[1] == "same":
        print("different episodes:", same(sys.argv[2], sys.argv[3], range(int(sys.argv[4]), int(sys.argv[5]))))
    else:
        t0 = time.time(); task, path, lo, hi = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
        r = evaluate(task, path, range(lo, hi), int(sys.argv[5]) if len(sys.argv) > 5 else 4)
        print(json.dumps(r), f"[{time.time() - t0:.0f}s]")
