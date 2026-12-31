"""Shared rules for the study "how much code does a manipulation task need".
One program = one Python file that defines play(obs) -> action. This file fixes, for every task, the environment, the observation
handed to the program, the episode length and what counts as success, and runs episodes in parallel.

    python common.py TASK PROGRAM.py SEED_LO SEED_HI [WORKERS]
    python common.py size PROGRAM.py

Observation handed to play():
  pusht            the 5 numbers of obs_type="state": pusher x, y, block x, y, block angle
  pusht-pixels     dict with "pixels" (96x96x3 uint8 picture) and "agent_pos" (2 numbers); the block state is NOT given
  fetch-*          31 numbers, gymnasium's FlattenObservation order: achieved_goal(3), desired_goal(3), observation(25); fetch-reach has 16
  hand-*           the same flattening for the Shadow hand; hand-rotz has 75 numbers: achieved_goal(7), desired_goal(7), observation(61)
  mw-NAME          the 39 numbers of Meta-World v3 (hand xyz, gripper, objects, previous frame, goal xyz)
  rs-NAME          robomimic's low-dim observation: eef_pos(3), eef_quat(4), gripper_qpos(2), object-state
  classic control and the Gymnasium MuJoCo tasks: the environment's own observation
Success:
  pusht*: more than 95% of the goal covered at any step within 300 steps (the environment's own termination)
  fetch-*, hand-*: info["is_success"] on the LAST step of the 50 (100) step episode, as in the HER paper
  mw-*: info["success"] at any step within 500 steps (the Meta-World convention)
  rs-*: env._check_success() at any step within 500 steps at 20 Hz (the robomimic convention)
  classic control and Gymnasium MuJoCo: the episode return reaches the environment's published reward threshold; Pendulum has none, so there
                   success means that the pendulum is upright and still at the last step (cos > 0.99, |speed| < 1)
Actions are clipped to the action space before they are applied."""
import ast, importlib.util, io, json, os, sys, time, tokenize, warnings
import numpy as np
warnings.filterwarnings("ignore")
sys.dont_write_bytecode = True

FETCH = {"fetch-reach": "FetchReach-v4", "fetch-push": "FetchPush-v4", "fetch-pick": "FetchPickAndPlace-v4", "fetch-slide": "FetchSlide-v4"}
HAND = {"hand-rotz": "HandManipulateBlockRotateZ-v1", "hand-reach": "HandReach-v3", "hand-egg": "HandManipulateEggRotate-v1", "hand-pen": "HandManipulatePenRotate-v1",
        "hand-xyz": "HandManipulateBlockRotateXYZ-v1"}
CLASSIC = {"cartpole": ("CartPole-v1", 475.), "acrobot": ("Acrobot-v1", -100.), "mountaincar": ("MountainCar-v0", -110.), "mountaincar-cont": ("MountainCarContinuous-v0", 90.), "pendulum": ("Pendulum-v1", None),
           "inverted-pendulum": ("InvertedPendulum-v5", 950.), "inverted-double-pendulum": ("InvertedDoublePendulum-v5", 9100.), "reacher": ("Reacher-v5", -3.75), "swimmer": ("Swimmer-v5", 360.),
           "hopper": ("Hopper-v5", 3800.), "halfcheetah": ("HalfCheetah-v5", 4800.), "ant": ("Ant-v5", 6000.)}


def size(path):
    b = open(path, "rb").read(); src = b.decode("utf8")
    skip = (tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT, tokenize.COMMENT, tokenize.ENDMARKER, tokenize.ENCODING)
    toks = [t for t in tokenize.generate_tokens(io.StringIO(src).readline) if t.type not in skip]
    return dict(bytes=len(b), tokens=len(toks), ast_nodes=sum(1 for _ in ast.walk(ast.parse(src))))


def load(path):
    spec = importlib.util.spec_from_file_location("prog_%d" % (abs(hash(os.path.abspath(path))) % 10 ** 8), path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.play


def episode(args):
    task, path, seed = args[:3]
    opt = args[3] if len(args) > 3 else {}
    play = load(path)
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
    if task.startswith("mw-"):
        import metaworld
        env = gym.make("Meta-World/MT1", env_name=task[3:] + "-v3", seed=seed)
        o, _ = env.reset(seed=seed); ok = False
        for t in range(500):
            o, r, term, trunc, info = env.step(np.clip(np.asarray(play(o), np.float32), -1, 1))
            if info["success"] >= 1:
                ok = True; break
            if term or trunc:
                break
        env.close()
        return dict(seed=seed, success=ok, steps=t + 1)
    if task.startswith("rs-"):
        import logging; logging.disable(logging.CRITICAL)
        import robosuite as suite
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


def evaluate(task, path, seeds, workers=4, opt=None):
    from multiprocessing import Pool
    with Pool(workers) as p:
        res = p.map(episode, [(task, os.path.abspath(path), s, opt or {}) for s in seeds], chunksize=max(1, len(seeds) // (workers * 8)))
    ok = np.array([r["success"] for r in res]); steps = np.array([r["steps"] for r in res])
    out = dict(task=task, n=len(res), success=int(ok.sum()), rate=float(ok.mean()), mean_steps=float(steps.mean()), mean_steps_when_solved=float(steps[ok].mean()) if ok.any() else None,
               failed=[r["seed"] for r in res if not r["success"]][:40], **size(path))
    if "any_step" in res[0]:
        out["rate_any_step"] = float(np.mean([r["any_step"] for r in res]))
    if "ret" in res[0]:
        out["mean_return"] = float(np.mean([r["ret"] for r in res]))
    return out


if __name__ == "__main__":
    if sys.argv[1] == "size":
        print(size(sys.argv[2]))
    else:
        t0 = time.time(); task, path, lo, hi = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
        r = evaluate(task, path, range(lo, hi), int(sys.argv[5]) if len(sys.argv) > 5 else 4)
        print(json.dumps(r), f"[{time.time() - t0:.0f}s]")
