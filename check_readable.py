"""Check that the commented version of each program (tasks/readable) returns the same action as the short one.

    python check_readable.py [TASK ...]

Both versions are called on every observation of a few real episodes (seeds 300000 onwards, driven by the short program; for a
program that covers several tasks, one episode of each), and the largest difference between their actions is printed. One
process, no parallelism. The programs for OnTimeBench and RUABench were compared in the same way in their own simulators; they are
left out here."""
import builtins, glob, os, sys
import board, common

R = os.path.dirname(os.path.abspath(__file__))
WRAP = '''
import builtins, numpy as np, common
A = common.load(r"{a}"); B = common.load(r"{b}")
def play(o, *i):
    a = A(o, *i); b = B(o, *i)
    x = np.asarray(a, float).ravel(); y = np.asarray(b, float).ravel()
    d = float(np.max(np.abs(x - y))) if x.shape == y.shape else float("inf")
    s = builtins._cmp
    s["n"] += 1; s["max"] = max(s["max"], d); s["same"] += int(d == 0)
    return a
'''

if __name__ == "__main__":
    worst = 0.0
    for b in sorted(glob.glob(f"{R}/tasks/readable/*.py")):
        task = os.path.basename(b)[:-3]
        if len(sys.argv) > 1 and task not in sys.argv[1:] or board.by_hand(task):
            continue
        w = f"{R}/_cmp_{task}.py"                       # a temporary program that calls both versions
        open(w, "w").write(WRAP.format(a=f"{R}/tasks/{task}.py", b=b))
        builtins._cmp = dict(n=0, max=0.0, same=0)
        try:
            suite = common.SUITES.get(task.removesuffix("-id")); episodes = len(suite) if suite else 2 if task.startswith("rs-") else 5
            jobs = [("mw-" + t, w, 300000) + ((i,) if task.endswith("-id") else ()) for i, t in enumerate(suite)] if suite else [(task, w, 300000 + i) for i in range(episodes)]
            solved = sum(common.episode(j)["success"] for j in jobs)
        finally:
            os.remove(w)
        s = builtins._cmp; worst = max(worst, s["max"])
        print(f"{task:26s} steps {s['n']:5d}  identical {s['same']:5d}  largest difference {s['max']:.3g}  solved {solved}/{episodes}", flush=True)
    print("largest difference over all tasks:", worst)
