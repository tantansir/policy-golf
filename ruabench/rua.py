"""State version of two tasks of RUABench (arXiv:2612.25287, https://github.com/RLinf/RUABench) for small programs without a neural network.

This is NOT the official interface. A policy of the benchmark sees camera images, the state of the robot and an instruction, and the rules of its
leaderboard forbid privileged simulator state. Here the program is given the exact poses and velocities of the objects. Everything else is the code
of the benchmark itself, called unchanged: scene, random start, physics (PhysX, 200 Hz), control rate (20 Hz), robot drives, success test and score.

One program = one Python file that defines play(obs) -> action, called once per control step (every 50 ms of simulated time).
  obs     flat numpy array, all lengths in m, all poses in the base frame of the robot (the base stands at x -0.56, y 0, z 0.852 of the room):
          o[0:7]  pose of the hand (panda_hand): x, y, z, quaternion w, x, y, z       } the benchmark's own robot state
          o[7]    opening of the gripper, 0 to 0.08                                   }
          o[8]    simulated time in s since the start of the episode
          o[9:]   13 numbers for each object: position (3), quaternion w, x, y, z (4), velocity (3), angular velocity (3)
            rua-catch  ball0 .. ball4 (in the order of release), basket, launcher                                      100 numbers
            rua-bank   ball, board, other board, basket, obstacle, up to 6 further things on the table (or zeros);
                       at the very end half the width of the board and of the other board                               154 numbers
  action  8 numbers, the benchmark's action "ee_abs" plus gripper: hand position (3), hand quaternion w, x, y, z (4), opening of the gripper in m
The benchmark solves the inverse kinematics of ee_abs with cuRobo on a GPU. Here a small numerical solver does it and the joint angles go into the
benchmark's own joint interface (joint_abs). The quaternion is normalised, the opening is clipped to 0 .. 0.08.

Success is the benchmark's own terminal success:
  rua-catch  BASKET-RECOVER-01, "Catch Balls": at least 3 of the 5 rolling balls were gripped and then lie at rest in the basket for 0.5 s
  rua-bank   BALL-REFLECT-01, "Bank Ball": the ball lies at rest in the basket for 0.6 s and the robot never touched it
The score (0 to 100) is the benchmark's sum of partial goals.

    python.sh rua.py TASK PROGRAM.py SEED_LO SEED_HI [WORKERS] [OUT.json] [--mode realtime|offline] [--paced] [--delay STEPS]
"""
import importlib.util, json, math, os, subprocess, sys, time, traceback
from pathlib import Path
import numpy as np
from kin import ik, rotation

T0 = time.time(); HERE = Path(__file__).resolve().parent
BASE = np.array([-.56, 0, .852])                                    # robot base in the room
TASKS = {"rua-catch": ("BASKET-RECOVER-01", ["ball0", "ball1", "ball2", "ball3", "ball4", "basket", "launcher"]),
         "rua-bank": ("BALL-REFLECT-01", ["ball0", "reflector", "reflector_other", "collector"] + ["clutter_%d" % i for i in range(7)])}

# ---------------------------------------------------------------- the simulator
class Rua:
    """One Isaac Sim application with one copy of the task. reset(seed) -> obs, step(action) -> obs, then .done, .success, .score, .reason."""

    def __init__(self, task, seed, out, mode="realtime", paced=False, camera=None, threads=2):
        import ruabench.env.session as S, ruabench.runner
        from ruabench.runner.config import resolve_episode
        self.task, self.names = task, TASKS[task][1]; self.paced = paced or (camera is not None and mode == "realtime")
        if camera is None:                                          # physics runs on the CPU anyway; without images no GPU is needed
            tex = S.texture_cache_kit_args; S.texture_cache_kit_args = lambda: tex() + " --/physics/cooking/ujitsoCollisionCooking=false"    # the other cooking path of PhysX insists on a GPU
            S.CudaDevices.resolve_roles = staticmethod(lambda requested: ([], {r: dict(cuda_ordinal=0, cuda_uuid="", pci_bus_id="", name="", rtx_gpu_index=0, nvml_uuid="") for r in requested}))
            launch = S.SimulationSession.launch; S.SimulationSession.launch = lambda me, config, **k: launch(me, config, **{**k, "app_device": "cpu"})
        args = {"task": TASKS[task][0], "seed": int(seed), "mode": mode, "output": Path(out), "camera": camera is not None, "rendering_config": HERE / "native.yaml", "parallel_physics_threads": threads}
        if camera:
            args["camera_config"] = Path(camera)
        self.cfg = resolve_episode(args); self.session = S.SimulationSession()
        self.env = self.session.create_environment(self.cfg, action_mode="joint_abs"); self.env._manual = True; self.first = int(seed); self.fresh = True

    def reset(self, seed):
        env = self.env
        if self.fresh:
            assert seed == self.first; env.reset(); self.fresh = False
            env.build_action_controllers()
        else:
            env.reset(seeds=[int(seed)])
        self.slot = env.slots[0]; self.robot = self.slot.world.robot; self.lim = np.array(self.robot.joint_limits)
        if not self.paced:                                          # same physics, but the clock on the wall is not waited for
            env._realtime_guard = None
        if env._iterator is None:
            env._iterator = env.rollout_runner.iterations(resume=env.epoch is not None)
        self.started = False; self.done, self.success, self.score, self.reason, self.n, self.parts = False, False, 0, "", 0, {}
        return self.obs()

    def obs(self):
        st = self.slot.state; r = st["robot"]; o = [np.array(r["hand_position"]) - BASE, r["hand_quaternion"], [r["finger_gap"], st["sim_time_s"]]]; E = st["entities"]
        for k in self.names:
            e = E.get(k); o += [np.zeros(13)] if e is None else [np.array(e["position"]) - BASE, e["orientation_wxyz"], e.get("velocity", (0, 0, 0)), e.get("angular_velocity", (0, 0, 0))]
        if self.task == "rua-bank":
            o += [[E[k]["half_size"][1] for k in ("reflector", "reflector_other")]]
        return np.concatenate(o).astype(float)

    def step(self, a):
        a = np.asarray(a, float).ravel(); assert a.shape == (8,) and np.isfinite(a).all(), "the action must be 8 finite numbers"
        q, _ = ik(a[:3], rotation(a[3:7]), np.array(self.robot.arm_positions()), self.lim[:, 0] + .01, self.lim[:, 1] - .01); env, slot = self.env, self.slot
        key = env._submit_chunk({"values": q[None, None], "gripper_width_m": np.array([[[min(.08, max(0., a[7]))]]])})[0][0]; ticks = 0
        while slot.active and key in slot.actions.chunks:
            if not self.paced and env.epoch is not None and self.started:
                env.clock.epoch = time.monotonic() - 1e6
            try:
                next(env._iterator)
            except StopIteration:                                   # the benchmark ends the episode when it refuses an action (a joint beyond its range, for example)
                break
            self.started = True; ticks += 1
        self.n += 1; self.ticks = ticks
        if env.infrastructure_error or slot.infrastructure_error:
            raise RuntimeError("simulator: " + str(env.infrastructure_error or slot.infrastructure_error))
        if not slot.active and slot.outcome == "agent_invalid_action":
            env._iterator = None; self.done, self.reason = True, "action refused: " + str(slot.actions.error); return self.obs()
        if not slot.active:
            try:
                next(env._iterator)
            except StopIteration:
                pass
            env._iterator = None; r = slot.result; self.done, self.success, self.score, self.reason = True, slot.outcome == "success", r.score, r.reason or slot.outcome
            self.parts = {k[8:]: bool(v) for k, v in (r.metrics or {}).items() if k.startswith("subtask_")}
        return self.obs()

    def export(self, folder):
        """The scene as a USD file and the names of all moving bodies, to draw pictures of the episode afterwards (replay.py)."""
        os.makedirs(folder, exist_ok=True); self.env.sim.forward(); self.paths = self.env._render_paths(); self.env.sim.stage.GetRootLayer().Export(os.path.join(folder, "stage.usda"))


def load(path):
    spec = importlib.util.spec_from_file_location("prog_%d" % (abs(hash(str(path))) % 10 ** 8), path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.play


def episode(sim, path, seed, delay=0, trace=None, record=None):
    """One episode. If the program raises an error, the episode ends there and counts as failed. delay: the action is applied that many steps late."""
    play = load(path); o = sim.reset(seed); t = time.time(); queue, rows, err, poses = [], [], None, []
    if record:
        sim.export(record)
    while not sim.done:
        try:
            a = np.asarray(play(o.copy()), float).ravel(); assert a.shape == (8,) and np.isfinite(a).all(), "bad action %s" % (a.shape,)
        except Exception as e:
            err = f"{type(e).__name__}: {e}"; break
        queue.append(a); a = queue.pop(0) if len(queue) > delay else np.r_[o[:7], .08]
        if trace is not None:
            rows.append(np.r_[o, a])
        if record:
            poses.append(sim.env.render_poses())
        o = sim.step(a)
    r = dict(seed=seed, success=bool(sim.success), score=float(sim.score), parts=sim.parts, reason=sim.reason, steps=sim.n, sim_s=round(float(o[8]), 2), wall_s=round(time.time() - t, 1), **({"error": err} if err else {}))
    if trace is not None:
        rows.append(np.r_[o, np.zeros(8)]); np.savez_compressed(trace, rows=np.array(rows), result=json.dumps(r))
    if record:
        np.savez_compressed(os.path.join(record, "poses.npz"), poses=np.array(poses, np.float32), paths=np.array(sim.paths), result=json.dumps(r))
    return r


def record(argv):
    """rua.py record TASK PROGRAM SEED FOLDER: one episode, with the scene and the poses of all bodies saved for replay.py"""
    import tempfile
    task, prog, seed, folder = argv; code = 0
    try:
        sim = Rua(task, int(seed), tempfile.mkdtemp(prefix="rua-") + "/run"); print("RESULT " + json.dumps(episode(sim, prog, int(seed), record=folder, trace=None)), flush=True)
    except BaseException:
        traceback.print_exc(); code = 1
    sys.stdout.flush(); sys.stderr.flush(); os._exit(code)


def worker(argv):
    """rua.py worker TASK MODE PACED DELAY OUTDIR TRACEDIR PROGRAM[,PROGRAM..] SEED SEED ..."""
    task, mode, paced, delay, out, trace, progs = argv[:7]; seeds = [int(s) for s in argv[7:]]; sim = None; code = 0
    try:
        sim = Rua(task, seeds[0], out, mode, paced == "1"); print(f"READY {time.time() - T0:.0f}s", flush=True)
        for s in seeds:
            for k, p in enumerate(progs.split(",")):
                r = episode(sim, p, s, int(delay), None if trace == "-" else os.path.join(trace, f"{Path(p).stem}-{s}.npz")); r["program"] = p
                print("RESULT " + json.dumps(r), flush=True)
    except BaseException:
        traceback.print_exc(); code = 1
    sys.stdout.flush(); sys.stderr.flush(); os._exit(code)          # the results are out; a clean shutdown of the application takes long and can hang


def evaluate(task, progs, seeds, workers=4, mode="realtime", paced=False, delay=0, trace=None, per=60, log=print):
    """Run every program on every seed; each worker is an application of its own and is replaced after `per` seeds."""
    import tempfile, threading
    seeds = list(seeds); todo = [seeds[i:i + min(per, max(1, -(-len(seeds) // workers)))] for i in range(0, len(seeds), min(per, max(1, -(-len(seeds) // workers))))]; res, lock = [], threading.Lock(); root = tempfile.mkdtemp(prefix="rua-")
    progs = [os.path.abspath(p) for p in progs]

    def run(w):
        while True:
            with lock:
                if not todo:
                    return
                part = todo.pop(0)
            for attempt in range(3):
                left = [s for s in part if sum(r["seed"] == s for r in res) < len(progs)]
                if not left:
                    break
                out = tempfile.mkdtemp(prefix=f"w{w}-", dir=root); shutil_out = Path(out) / "run"; envv = {**os.environ, "RUABENCH_KIT_CACHE": os.environ.get("RUABENCH_KIT_CACHE", root) + f"-{w}"}
                with open(Path(out) / "log.txt", "w") as err:
                    p = subprocess.Popen([sys.executable, os.path.abspath(__file__), "worker", task, mode, "1" if paced else "0", str(delay), str(shutil_out), trace or "-", ",".join(progs)] + [str(s) for s in left], stdout=subprocess.PIPE, stderr=err, text=True, env=envv)
                    for line in p.stdout:
                        if line.startswith("RESULT "):
                            r = json.loads(line[7:])
                            with lock:
                                res[:] = [x for x in res if (x["seed"], x["program"]) != (r["seed"], r["program"])] + [r]
                                log(f"[{time.time() - T0:5.0f}s] {len(res)}/{len(seeds) * len(progs)}", Path(r["program"]).stem, r["seed"], "ok  " if r["success"] else "FAIL", r["score"], r["reason"], "".join(k[0] for k, v in r["parts"].items() if v), r.get("error", ""), f"{r['sim_s']}s sim {r['wall_s']}s wall", flush=True)
                        elif line.startswith("READY"):
                            log(f"[{time.time() - T0:5.0f}s] worker {w} ready", flush=True)
                        else:
                            err.write(line)
                    p.wait()
                if p.returncode:
                    log(f"worker {w} stopped with code {p.returncode}; last lines of its log:\n" + "".join(open(Path(out) / "log.txt").readlines()[-25:]), flush=True)
                subprocess.run(["rm", "-rf", out])
    T = [threading.Thread(target=run, args=(w,)) for w in range(min(workers, len(todo)))]
    for t in T:
        t.start(); time.sleep(2)
    for t in T:
        t.join()
    subprocess.run(["rm", "-rf", root]); outp = []
    for p in progs:
        R = sorted([r for r in res if r["program"] == p], key=lambda r: r["seed"]); ok = [r["success"] for r in R]
        outp.append(dict(task=task, file=os.path.basename(p), bytes=os.path.getsize(p), n=len(R), success=int(sum(ok)), rate=float(np.mean(ok)) if R else None, mean_score=float(np.mean([r["score"] for r in R])) if R else None,
                         mean_sim_s=float(np.mean([r["sim_s"] for r in R])) if R else None, seeds=[min(seeds), max(seeds)], mode=mode, paced=paced, delay=delay, failed=[(r["seed"], r["score"], r.get("error", r["reason"])) for r in R if not r["success"]]))
    return outp, res


if __name__ == "__main__":
    if sys.argv[1] in ("worker", "record"):
        globals()[sys.argv[1]](sys.argv[2:])
    opt = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
    pos = [a for i, a in enumerate(sys.argv[1:]) if not a.startswith("--") and not (sys.argv[i] in ("--mode", "--delay", "--trace", "--per"))]
    task, progs, lo, hi = pos[0], pos[1].split(","), int(pos[2]), int(pos[3]); trace = opt("--trace", None)
    if trace:
        os.makedirs(trace, exist_ok=True)
    out, res = evaluate(task, progs, range(lo, hi), int(pos[4]) if len(pos) > 4 else 4, opt("--mode", "realtime"), "--paced" in sys.argv, int(opt("--delay", 0)), trace, int(opt("--per", 60)))
    for r in out:
        print(json.dumps(r), f"[{time.time() - T0:.0f}s]")
    if len(pos) > 5:
        json.dump(dict(summary=out, episodes=[{**r, "program": os.path.basename(r["program"])} for r in sorted(res, key=lambda r: (r["program"], r["seed"]))]), open(pos[5], "w"), indent=1)
