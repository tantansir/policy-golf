"""Independent re-run of the programs on seeds that no agent used (300000 to 300499), with the shared rules in common.py.

    python verify.py [WORKERS] [TASK ...]              final programs listed in results/final.json     -> results/verified.json
    python verify.py [WORKERS] --frontier [TASK ...]   cruder programs in tasks/frontier/TASK_BYTES.py -> results/frontier.json

500 episodes per program; a program for several tasks (mt10, mt50) runs 500 episodes on each of them. The program for MT50 with
the task number has three versions (mt50-id_292, the entry with 302 bytes, and mt50-id_263). Each was changed on development seeds only and
then run once on seeds that nobody had used before: 300000 to 300499, 400000 to 400499 and 500000 to 500499. The program for MT50 without the
number was run on the last set. The programs for OnTimeBench and RUABench are run with ontime.py and ruabench/rua.py and are left out here. The robosuite tasks are
slow and need about 0.6 GB per process, so they run with at most 8 processes, in five separate runs of 100 episodes."""
import glob, json, os, sys, time
import board, common

HERE = os.path.dirname(os.path.abspath(__file__))
SECOND = {"tasks/mt50-id.py": 400000, "tasks/frontier/mt50-id_263.py": 500000, "tasks/mt50.py": 500000, "tasks/adroit-pen.py": 600000}       # programs written after an earlier version had been run on the first set


def merge(parts):
    n = sum(p["n"] for p in parts); ok = sum(p["success"] for p in parts)
    out = dict(parts[0])
    out.update(n=n, success=ok, rate=ok / n, mean_steps=sum(p["mean_steps"] * p["n"] for p in parts) / n,
               mean_steps_when_solved=sum(p["mean_steps_when_solved"] * p["success"] for p in parts if p["success"]) / ok if ok else None,
               failed=sum((p["failed"] for p in parts), [])[:40])
    return out


def run(task, path, workers):
    s = SECOND.get(path, 300000)
    if task.startswith("rs-"):
        r = merge([common.evaluate(task, f"{HERE}/{path}", range(a, a + 100), min(workers, 8)) for a in range(s, s + 500, 100)])
    else:
        r = common.evaluate(task, f"{HERE}/{path}", range(s, s + 500), workers)
    r.update(file=path, seeds=f"{s}-{s + 499}")
    return r


def load(name):
    p = f"{HERE}/results/{name}.json"
    return json.load(open(p)) if os.path.exists(p) else {}


if __name__ == "__main__":
    args = sys.argv[1:]
    frontier = "--frontier" in args
    args = [a for a in args if a != "--frontier"]
    workers = int(args[0]) if args else 6
    only = args[1:] or None
    if frontier:
        jobs = []
        for p in sorted(glob.glob(f"{HERE}/tasks/frontier/*.py")):
            task = os.path.basename(p).rsplit("_", 1)[0]
            jobs.append((task, "tasks/frontier/" + os.path.basename(p)))
    else:
        jobs = list(load("final").items())
    name = "frontier" if frontier else "verified"
    for task, path in jobs:
        if only and task not in only or board.by_hand(task):
            continue
        t0 = time.time()
        r = run(task, path, workers)
        out = load(name)   # read again: another run may have written meanwhile
        if frontier:
            out[task] = sorted([x for x in out.get(task, []) if x["file"] != path] + [r], key=lambda x: x["bytes"])
        else:
            out[task] = r
        json.dump(out, open(f"{HERE}/results/{name}.json", "w"), indent=1)
        low = "  lowest " + ", ".join(f"{t} {k}" for t, k in sorted(r["tasks"].items(), key=lambda x: x[1])[:6]) if "tasks" in r else ""
        print(f"{task:26s} {r['bytes']:5d} bytes  {r['success']}/{r['n']} = {r['rate']:.1%}  steps {r['mean_steps']:.0f}  [{time.time() - t0:.0f}s]{low}", flush=True)
