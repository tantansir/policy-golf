"""The leaderboard: collect every program, check it, score it, and write docs/board.json for the page.

    python board.py check FILE [FILE ...]   static check of a program (allowed syntax and names); no simulator needed
    python board.py pr BASE                 for a pull request: check and try out the entries changed since BASE
    python board.py score [WORKERS]         score entries/ that have no result yet -> results/board.json
    python board.py build                   write docs/board.json from all results
    python board.py places COMMIT           start positions of the 50 trials of an entry on a real robot (CONTRIBUTING.md)

Where programs come from
  tasks/TASK.py, tasks/frontier/TASK_BYTES.py   the founding entries; their results are in results/verified.json and frontier.json
  entries/TASK/NAME.py (+ NAME.json)            submissions; NAME.json holds {"author", "tool", "note"}

OnTimeBench (otb, otb-NAME) and RUABench (rua-NAME) need simulators of their own. Entries for them get the static check here and are run by hand
with ontime.py or ruabench/rua.py on the 500 seeds that fresh_seeds() derives from the commit, and the result is written to results/board.json.

Scoring of a submission: 500 episodes on seeds that did not exist when the program was written. They are derived from the
hash of the commit that added the file, so nobody can know them in advance and anybody can reproduce them afterwards.
In the tracks with one program for many tasks (mt10, mt50) every task runs on all 500 seeds, and a program reaches a bar only if
it reaches it on every single task.
The founding entries were scored on seeds 300000 to 300499 (later versions of the MT50 programs on 400000 to 400499 and 500000 to 500499), which their authors had
not used; the first set is now the public practice set. Those for OnTimeBench ran on seeds 700000 to 700499, those for RUABench on 200000 to 200499."""
import ast, builtins, glob, hashlib, json, math, os, random, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
TIERS = (0.9, 0.99, 1.0)
K = lambda t: str(round(t * 100))                           # key of a bar in the JSON: "90", "99", "100"
FOUNDER = dict(author="tantansir", tool="Claude Fable 5.2 (coding agents)", date="2026-12-30")      # first round; results/entries.json names the later ones
MAX_BYTES = 4096

# ------------------------------------------------------------------------------------------------------------ static check
BUILTINS = set("abs all any bool bytes chr complex dict divmod enumerate filter float int iter len list map max min next ord pow range reversed "
               "round set slice sorted str sum tuple zip".split())
ATTRS = set("T all any append argmax argmin argsort astype clip conj copy count cumsum dot flatten get imag index item items keys max mean min ndim "
            "nonzero pop prod ravel real repeat reshape round shape size sort squeeze std sum take tolist trace transpose update values var view".split())
NUMPY = set("abs absolute add all amax amin angle any arange arccos arcsin arctan arctan2 argmax argmin argsort argwhere around array asarray average "
            "c_ cbrt ceil clip concatenate conj conjugate convolve copysign cos cosh cross cumprod cumsum deg2rad diff divide dot e exp expm1 eye fabs "
            "fix flip floor float32 float64 heaviside hstack hypot imag inf int32 int64 interp isclose isfinite isnan linalg linspace log log10 log1p "
            "log2 logical_and logical_not logical_or matmul max maximum mean median meshgrid min minimum mod multiply nan negative newaxis nonzero ones "
            "outer pi power prod quantile r_ rad2deg ravel real reciprocal remainder reshape rint roll round searchsorted sign sin sinc sinh sort sqrt "
            "square stack std subtract sum tan tanh tile trace transpose trunc uint8 unique unwrap var vstack where zeros".split())
MATH = set("acos asin atan atan2 ceil copysign cos cosh degrees e exp fabs floor fmod hypot inf isfinite isnan log log10 log1p log2 nan phase pi polar "
           "pow radians rect sin sinh sqrt tan tanh tau trunc".split())
LINALG = set("det inv lstsq norm pinv solve".split())
MODULES = {"numpy": NUMPY, "math": MATH, "cmath": MATH}
BANNED = set(dir(builtins)) - BUILTINS                      # e.g. eval, exec, open, getattr, type, globals: not even as a variable name
NODES = (ast.Module, ast.Expr, ast.Assign, ast.AugAssign, ast.FunctionDef, ast.Lambda, ast.Return, ast.Global, ast.Nonlocal, ast.If, ast.IfExp, ast.For,
         ast.While, ast.Break, ast.Continue, ast.Pass, ast.BoolOp, ast.BinOp, ast.UnaryOp, ast.Compare, ast.Call, ast.Constant, ast.Name, ast.Attribute,
         ast.Subscript, ast.Slice, ast.Starred, ast.Tuple, ast.List, ast.Set, ast.Dict, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp,
         ast.comprehension, ast.NamedExpr, ast.arguments, ast.arg, ast.keyword, ast.Import, ast.ImportFrom, ast.alias, ast.operator, ast.unaryop,
         ast.cmpop, ast.boolop, ast.expr_context)


def check(path):
    """Problems that keep a program off the board; an empty list means it may be run."""
    b = open(path, "rb").read()
    bad = []
    if len(b) > MAX_BYTES:
        bad.append(f"{len(b)} bytes: larger than the limit of {MAX_BYTES}")
    if b.endswith((b"\n", b"\r")):
        bad.append("the file ends with a newline (remove it, it costs a byte)")
    try:
        src = b.decode("ascii"); tree = ast.parse(src)
    except (UnicodeDecodeError, SyntaxError) as e:
        return bad + [f"not ASCII Python: {e}"]
    defined, star, alias = set(), set(), {}                 # names the file defines, names star-imported, module aliases
    for n in ast.walk(tree):
        if not isinstance(n, NODES):
            bad.append(f"line {getattr(n, 'lineno', '?')}: {type(n).__name__} is not allowed")
        if isinstance(n, ast.FunctionDef):
            defined.add(n.name)
            if n.decorator_list:
                bad.append("decorators are not allowed")
        if isinstance(n, ast.arg):
            defined.add(n.arg)
        if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
            defined.add(n.id)
        if isinstance(n, (ast.Global, ast.Nonlocal)):
            defined.update(n.names)
        if isinstance(n, ast.Import):
            for a in n.names:
                if a.name not in MODULES:
                    bad.append(f"import {a.name}: only numpy, math and cmath may be imported")
                else:
                    alias[a.asname or a.name] = MODULES[a.name]
        if isinstance(n, ast.ImportFrom):
            if n.module not in MODULES or n.level:
                bad.append(f"from {n.module} import: only numpy, math and cmath may be imported")
                continue
            for a in n.names:
                if a.name == "*":
                    star |= MODULES[n.module]
                elif a.name in MODULES[n.module]:
                    defined.add(a.asname or a.name)
                    if a.name == "linalg":
                        alias[a.asname or a.name] = LINALG
                else:
                    bad.append(f"from {n.module} import {a.name}: this name is not on the allowed list")
    if "linalg" in star:
        alias["linalg"] = LINALG
    for name in sorted((defined | set(alias)) & BANNED):
        bad.append(f"the name {name} may not be used, not even as a variable")
    for n in ast.walk(tree):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
            if "__" in n.id or not (n.id in defined or n.id in alias or n.id in BUILTINS or n.id in star):
                bad.append(f"line {n.lineno}: the name {n.id} is not allowed")
        if isinstance(n, ast.Attribute):
            base = n.value.id if isinstance(n.value, ast.Name) else None
            if base in alias and base not in defined:
                if n.attr == "linalg" and alias[base] is NUMPY:
                    continue
                if n.attr not in alias[base]:
                    bad.append(f"line {n.lineno}: {base}.{n.attr} is not on the allowed list")
            elif isinstance(n.value, ast.Attribute) and n.value.attr == "linalg":
                if n.attr not in LINALG:
                    bad.append(f"line {n.lineno}: linalg.{n.attr} is not on the allowed list")
            elif n.attr.startswith("_") or n.attr not in ATTRS:
                bad.append(f"line {n.lineno}: the attribute .{n.attr} is not allowed")
    if "play" not in defined:
        bad.append("the file does not define play")
    return sorted(set(bad))


# ------------------------------------------------------------------------------------------------------------------ entries
def by_hand(task):
    """Tasks that this script cannot run, because their simulators do not fit into the environment of common.py."""
    return task == "otb" or task.startswith(("otb-", "rua-"))


def J(name):
    p = f"{HERE}/results/{name}.json"
    return json.load(open(p, encoding="utf8")) if os.path.exists(p) else {}


def sha(path):
    return hashlib.sha256(open(f"{HERE}/{path}", "rb").read()).hexdigest()


def entries():
    """Every program on the board with where it comes from; results are attached later."""
    meta = J("entries")                                   # per-file overrides of author, tool, date, note for founding entries
    out = []
    for task, path in J("final").items():
        out.append(dict(task=task, file=path, main=True, founding=True, **{**FOUNDER, **meta.get(path, {})}))
    for p in sorted(glob.glob(f"{HERE}/tasks/frontier/*.py")):
        path = "tasks/frontier/" + os.path.basename(p)
        out.append(dict(task=os.path.basename(p).rsplit("_", 1)[0], file=path, main=False, founding=True, **{**FOUNDER, **meta.get(path, {})}))
    for p in sorted(glob.glob(f"{HERE}/entries/*/*.py")):
        path = os.path.relpath(p, HERE).replace("\\", "/")
        side = p[:-3] + ".json"
        m = json.load(open(side, encoding="utf8")) if os.path.exists(side) else {}
        out.append(dict(task=path.split("/")[1], file=path, main=False, founding=False, author=str(m.get("author", "anonymous"))[:40],
                        tool=str(m.get("tool", ""))[:80], note=str(m.get("note", ""))[:200], date=added(path)[1]))
    return out


def added(path):
    """Hash and date of the commit that brought the file into the main branch: for a pull request this is the merge commit, which its author
    cannot know in advance (the newest commit when git knows nothing about the file)."""
    r = subprocess.run(["git", "-C", HERE, "log", "--first-parent", "-m", "--diff-filter=A", "--format=%H %cs", "-1", "--", path], capture_output=True, text=True).stdout.split()
    if len(r) < 2:
        r = subprocess.run(["git", "-C", HERE, "log", "--format=%H %cs", "-1"], capture_output=True, text=True).stdout.split()
    return (r[0], r[1]) if len(r) == 2 else ("0" * 40, time.strftime("%Y-%m-%d"))


def fresh_seeds(commit):
    start = 400_000_000 + int(commit[:8], 16) % 1_000_000_000
    return range(start, start + 500)


def places(commit, trials=50):
    """Start positions for an entry on a real robot: three numbers from 0 to 1 per trial (place along both sides of the area, turn), fixed by the commit."""
    return [[round(r.random(), 3) for _ in range(3)] for r in map(random.Random, fresh_seeds(commit)[:trials])]


def wilson(k, n, z=1.96):
    """95% interval for a success rate."""
    if not n:
        return 0.0, 1.0
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, (c - h) / d), min(1.0, (c + h) / d)


# ------------------------------------------------------------------------------------------------------------------ scoring
def score(workers=4):
    import common
    res = J("board")
    for e in entries():
        if e["founding"]:
            continue
        key = sha(e["file"])
        if key in res:
            continue
        problems = check(f"{HERE}/{e['file']}")
        if problems:
            res[key] = dict(task=e["task"], file=e["file"], invalid=problems)
        elif by_hand(e["task"]):
            s = fresh_seeds(added(e["file"])[0]); print(f"{e['file']}: run by hand on seeds {s[0]} to {s[-1]}"); continue
        else:
            commit = added(e["file"])[0]; seeds = fresh_seeds(commit)
            r = common.evaluate(e["task"], f"{HERE}/{e['file']}", seeds, min(workers, 4) if e["task"].startswith("rs-") else workers)
            res[key] = dict(task=e["task"], file=e["file"], bytes=r["bytes"], success=r["success"], n=r["n"], mean_steps=r["mean_steps"],
                            **{k: r[k] for k in ("tasks", "episodes_per_task", "worst") if k in r},
                            seeds=f"{seeds[0]}-{seeds[-1]}, from commit {commit[:12]}", platform=sys.platform, when=time.strftime("%Y-%m-%d"))
        json.dump(res, open(f"{HERE}/results/board.json", "w"), indent=1)
        print(e["file"], res[key], flush=True)


def pr(base):
    """Check the entries that a pull request adds or changes, and try each on 200 practice episodes."""
    import common
    files = subprocess.run(["git", "-C", HERE, "diff", "--name-only", "--diff-filter=AM", f"{base}...HEAD"], capture_output=True, text=True).stdout.split()
    outside = [f for f in files if not f.startswith("entries/")]
    rows, ok = [], not outside
    if outside:
        rows.append("A submission may only add files under `entries/`. Also changed: " + ", ".join(outside[:10]))
    tasks = set(json.load(open(f"{HERE}/docs/board.json", encoding="utf8"))["task_keys"])
    for f in files:
        if not (f.startswith("entries/") and f.endswith(".py")):
            continue
        task = f.split("/")[1] if f.count("/") == 2 else ""
        problems = check(f"{HERE}/{f}") + ([] if task in tasks else [f"unknown task folder: {task or f}"])
        if problems:
            ok = False; rows.append(f"| `{f}` | not accepted | " + "; ".join(problems) + " |")
            continue
        if by_hand(task):
            rows.append(f"| `{f}` | {os.path.getsize(f'{HERE}/{f}')} bytes | the static check is passed; the run is made by hand after the merge |"); continue
        n = 50 if task.startswith(("rs-", "mt10")) else 10 if task.startswith("mt50") else 200    # episodes, per task where one program has several
        r = common.evaluate(task, f"{HERE}/{f}", range(300000, 300000 + n), 4)
        low = f"; lowest task: {min(r['tasks'], key=r['tasks'].get)} {r['worst']:.0%}" if "tasks" in r else ""
        rows.append(f"| `{f}` | {r['bytes']} bytes | {r['success']}/{r['n']} on the practice seeds{low} |")
    text = "## Policy golf: check of this submission\n\n| file | size | result |\n|---|---|---|\n" + "\n".join(rows) + \
           "\n\nThe official score is measured after the merge, on 500 episodes whose seeds come from the hash of the merge commit.\n"
    print(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf8").write(text)
    sys.exit(0 if ok else 1)


# -------------------------------------------------------------------------------------------------------------------- build
def build():
    import meta
    ver, fro, res, base, extra = J("verified"), J("frontier"), J("board"), J("baselines"), J("extra")
    ref = extra.get("reference", {})                       # task -> [{"name", "bytes", "success"}], e.g. the benchmark's own scripted policy
    by = {}
    for e in entries():
        if e["founding"]:
            r = ver.get(e["task"]) if e["main"] else next((x for x in fro.get(e["task"], []) if x["file"] == e["file"]), None)
            seeds = (r or {}).get("seeds", "300000-300499")
        else:
            r = res.get(sha(e["file"])); seeds = (r or {}).get("seeds")
        if not r or "success" not in r:
            continue
        many = "tasks" in r                                # one program for several tasks: rate is that of its worst task
        lo, hi = wilson(min(r["tasks"].values()), r["episodes_per_task"]) if many else wilson(r["success"], r["n"])
        by.setdefault(e["task"], []).append(dict(bytes=r["bytes"], success=r["success"], n=r["n"], rate=r["worst"] if many else r["success"] / r["n"], lo=lo, hi=hi, seeds=seeds,
                                               **(dict(mean=r["success"] / r["n"], tasks=r["tasks"], per_task=r["episodes_per_task"]) if many else {}),
                                               **(dict(official=dict(n=o["n"], rate=o["success"] / o["n"]) if "n" in o else dict(n=o["per_task"] * len(o["tasks"]), rate=o["mean"])) if (o := r.get("official_test")) else {}),      # the test scenes that the benchmark itself provides
                                               author=e["author"], tool=e.get("tool", ""), date=e["date"], note=e.get("note", ""), file=e["file"], main=e["main"],
                                               code=open(f"{HERE}/{e['file']}", encoding="ascii").read()))
    tasks, history = [], []
    for g, gen, gzh in meta.GROUPS:
        for key, m in meta.TASKS.items():
            if m[0] != g:
                continue
            es = sorted(by.get(key, []), key=lambda x: (x["bytes"], -x["rate"], x["date"]))
            best = -1.0
            for x in es:                                   # on the frontier: more successful than every smaller entry
                y = x.get("mean", x["rate"]); x["frontier"] = y > best; best = max(best, y)
            rec = {}
            for t in TIERS:
                i = next((i for i, x in enumerate(es) if x["rate"] >= t), None)
                rec[K(t)] = i
                if i is not None:
                    history.append(dict(date=es[i]["date"], task=key, tier=round(t * 100), bytes=es[i]["bytes"], author=es[i]["author"]))
            b = base.get(key, [])
            tasks.append(dict(key=key, group=g, name=m[1], name_zh=m[2], env=m[3], rule=m[4], rule_zh=m[5], entries=es, records=rec,
                              baseline=[dict(method=x["method"], method_zh=meta.METHOD_ZH.get(x["method"], x["method"]), value=x["value"], source=x["source"]) for x in b], reference=ref.get(key, []),
                              clip=os.path.exists(f"{HERE}/docs/clips/{key}.mp4")))
    authors = {}
    for t in tasks:
        for tier in TIERS:
            i = t["records"][K(tier)]
            if i is not None:
                a = authors.setdefault(t["entries"][i]["author"], dict(author=t["entries"][i]["author"], records={K(x): 0 for x in TIERS}, solved=0, bytes=0, tools=set()))
                a["records"][K(tier)] += 1
        mine = {}
        for x in t["entries"]:
            if x["rate"] >= TIERS[0] and x["author"] not in mine:
                mine[x["author"]] = x                         # each author's smallest solving entry for this task
        for au, x in mine.items():
            a = authors.setdefault(au, dict(author=au, records={K(x): 0 for x in TIERS}, solved=0, bytes=0, tools=set()))
            a["solved"] += 1; a["bytes"] += x["bytes"]; a["tools"].add(x["tool"])
    people = sorted(({**a, "tools": sorted(x for x in a["tools"] if x)} for a in authors.values()), key=lambda a: (-a["records"][K(TIERS[0])], -a["solved"], a["bytes"]))
    solved = [t for t in tasks if t["records"][K(TIERS[0])] is not None]
    v1 = J("v1"); inside = set(v1["tasks"]) | set(v1["tracks"])                      # version 1.0 is a fixed list; everything else is a candidate for a later version
    for t in tasks:
        t["v1"] = t["key"] in inside
    one = [t for t in tasks if t["key"] in v1["tasks"]]
    out = dict(generated=time.strftime("%Y-%m-%d"), tiers=[round(t * 100) for t in TIERS], task_keys=[t["key"] for t in tasks],
               groups=[dict(key=g, name=gen, name_zh=gzh, url=meta.LINKS.get(g)) for g, gen, gzh in meta.GROUPS if any(t["group"] == g for t in tasks)],
               totals=dict(tasks=len(tasks), solved=len(solved), open=len(tasks) - len(solved), entries=sum(len(t["entries"]) for t in tasks), authors=len(people),
                           record_bytes=sum(t["entries"][t["records"][K(TIERS[0])]]["bytes"] for t in solved)),
               version=dict(name=v1["version"], released=v1["released"], tasks=len(one), tracks=len(v1["tracks"]), solved=sum(t in solved for t in one), bytes=sum(t["entries"][t["records"][K(TIERS[0])]]["bytes"] for t in one if t in solved)),
               tasks=tasks, authors=people, history=sorted(history, key=lambda h: (h["date"], h["task"], h["tier"]), reverse=True))
    os.makedirs(f"{HERE}/docs", exist_ok=True)
    json.dump(out, open(f"{HERE}/docs/board.json", "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
    print(f"docs/board.json: {out['totals']}")
    return out


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
    if cmd == "check":
        bad = 0
        for f in sys.argv[2:]:
            p = check(f); bad += bool(p)
            print(f, os.path.getsize(f), "bytes:", "ok" if not p else "; ".join(p))
        sys.exit(1 if bad else 0)
    elif cmd == "pr":
        pr(sys.argv[2])
    elif cmd == "score":
        score(int(sys.argv[2]) if len(sys.argv) > 2 else 4)
    elif cmd == "places":
        for k, (x, y, turn) in enumerate(places(sys.argv[2])):
            print(f"{k + 1:3d}  x {x:.3f}  y {y:.3f}  turn {turn:.3f}")
    else:
        build()
