"""Build README.md, README.zh.md and results/table.md from the result files, so that every number in the report comes from a run.

    python report.py"""
import json, os
import meta
R = os.path.dirname(os.path.abspath(__file__))
D = os.environ.get("RESULTS", f"{R}/results")
J = lambda n: json.load(open(f"{D}/{n}.json", encoding="utf8")) if os.path.exists(f"{D}/{n}.json") else {}
final, ver, base, extra, fro = J("final"), J("verified"), J("baselines"), J("extra"), J("frontier")
src = lambda t: open(f"{R}/{final[t]}", encoding="utf8").read().rstrip("\n")
pct = lambda x: f"{100 * x:.1f}%".replace(".0%", "%")
SUITES = [t for t in meta.TASKS if meta.TASKS[t][0] == "suite" and t in ver and t in final]     # one program for a whole benchmark
T = [t for t in meta.TASKS if t in ver and t in final and meta.TASKS[t][0] != "suite"]
NEW = [t for t in T if meta.TASKS[t][0] in ("vision", "hand", "humanoid", "ontime", "ruabench")]                      # camera input, five-fingered hands, the humanoid, the two benchmarks of late 2026
CORE = [t for t in T if t not in NEW]
order = lambda g: sorted((t for t in T if meta.TASKS[t][0] == g), key=lambda t: (ver[t]["bytes"], t))
N, TOTAL = len(T), sum(ver[t]["bytes"] for t in T)
LO, HI = min(ver[t]["bytes"] for t in T), max(ver[t]["bytes"] for t in T)
TWEET = sum(ver[t]["bytes"] <= 280 for t in T)
FULL = sum(ver[t]["success"] == ver[t]["n"] for t in T)
SOLVED = sum(ver[t]["success"] >= .9 * ver[t]["n"] for t in T)
MW = [t for t in T if t.startswith("mw-")]
RS = [t for t in T if t.startswith("rs-")]
PAGE = "https://tantansir.github.io/policy-golf/"
BOARD = (json.load(open(f"{R}/docs/board.json", encoding="utf8")) if os.path.exists(f"{R}/docs/board.json") else {"totals": {"tasks": 0, "solved": 0, "open": 0}})["totals"]
V1B = (json.load(open(f"{R}/docs/board.json", encoding="utf8")).get("version") or {"bytes": 0})["bytes"] if os.path.exists(f"{R}/docs/board.json") else 0      # version 1.0: the record programs of the 100 tasks added up
HERO = "assets/wall.gif" if os.path.exists(f"{R}/assets/wall.gif") else "assets/bytes_per_task.png"
CLASSIC_NOTE = {"acrobot": "the bar is a mean return of -100; this program averages %.0f", "pendulum": "no reward threshold; success here means upright and still at the last step. Mean return %.0f"}
ZH_METHOD = meta.METHOD_ZH
EN_METHOD = {"pi0.5, images": "π0.5, images", "pi0.5, target pose and images": "π0.5, target pose and images", "OpenWAM-alpha, images": "OpenWAM-α, images", "Diffusion Policy (CNN), state, average of last checkpoints": "Diffusion Policy, state", "MAPLE, RL with behaviour primitives": "MAPLE", "SAC with atomic actions": "SAC, atomic actions",
             "BC-RNN, low-dim, 200 human demos": "BC-RNN, 200 human demos", "BC-RNN, low-dim, 10 human demos": "BC-RNN, 10 human demos"}


def baseline(t):
    b = base.get(t, [])
    if b:
        return "; ".join(f"{EN_METHOD.get(x['method'], x['method'])} {x['value']:g}%" for x in b)
    v = ver[t]
    if t in CLASSIC_NOTE:
        return CLASSIC_NOTE[t] % v["mean_return"]
    return "reaches the environment's published reward threshold" if "mean_return" in v else ""


def table():
    s = "| Task | Bytes | Success on fresh episodes | Published result of a learning method |\n|---|---:|---:|---|\n"
    for g, gen, _ in meta.GROUPS:
        ts = order(g) if g != "metaworld" else []
        s += f"| **[{gen}]({meta.LINKS[g]})** | | | |\n" if ts else ""
        for t in ts:
            v = ver[t]; s += f"| {meta.TASKS[t][1]} | {v['bytes']} | {pct(v['rate'])} ({v['success']}/{v['n']}) | {baseline(t)} |\n"
    off = extra["official_metaworld_bytes"]
    s += f"\n**The {len(MW)} tasks of Meta-World v3**: {sum(ver[t]['bytes'] for t in MW):,} bytes together; the scripted policies shipped with the benchmark take {sum(off.values()):,}. Gato is one network for all 50 tasks, distilled from single-task experts. The last column is the better of SAC and PPO trained on the task alone, read from Fig. 11 of the Meta-World paper.\n\n| Task | Bytes | Success | Shipped script, bytes | Gato specialist | RL trained on this task alone |\n|---|---:|---:|---:|---:|---:|\n"
    for t in order("metaworld"):
        v = ver[t]; s += f"| {meta.TASKS[t][1]} | {v['bytes']} | {pct(v['rate'])} ({v['success']}/{v['n']}) | {off[t[3:]]:,} | {max(x['value'] for x in base[t] if x['method'].startswith('Gato')):g}% | {max(x['value'] for x in base[t] if not x['method'].startswith('Gato')):g}% |\n"
    return s


FAMILY = [("Classic control", "经典控制", "classic", ""), ("Fetch arm", "Fetch 机械臂", "fetch", ""), ("Meta-World", "Meta-World", "metaworld", ""), ("PushT", "PushT", "pusht", ""), ("robosuite", "robosuite", "robosuite", ""), ("Meta-World from a camera", "Meta-World，看相机图像", "vision", ""),
          ("Shadow hand", "Shadow 五指手", "hand", "hand-"), ("Adroit hand", "Adroit 五指手", "hand", "adroit-"), ("Humanoid H1", "人形机器人 H1", "humanoid", ""), ("OnTimeBench", "OnTimeBench", "ontime", ""), ("RUABench, state version", "RUABench，状态版", "ruabench", "")]      # the ten benchmarks, Meta-World with both inputs
members = lambda g, key: [t for t in T if meta.TASKS[t][0] == g and t.startswith(key)]


def families(lang):
    """The entries by family: number of tasks, sizes, success."""
    en = lang == "en"; span = lambda b: (" to " if en else " 到 ").join(map(str, sorted({min(b), max(b)})))
    row = lambda nm, ts: f"| {nm} | {len(ts)} | {span([ver[t]['bytes'] for t in ts])} | {sum(ver[t]['bytes'] for t in ts):,} | {pct(sum(ver[t]['rate'] for t in ts) / len(ts))} | {pct(min(ver[t]['rate'] for t in ts))} |\n"
    s = "| Family | Tasks | Bytes per task | Bytes together | Mean success | Lowest |\n|---|---:|---:|---:|---:|---:|\n" if en else "| 类别 | 任务数 | 每个任务的字节 | 合计字节 | 平均成功率 | 最低 |\n|---|---:|---:|---:|---:|---:|\n"
    return s + "".join(row(f"[{a if en else b}]({meta.link(members(g, key)[0])})", members(g, key)) for a, b, g, key in FAMILY) + row("**All tasks**" if en else "**全部任务**", T)


OTB = [t for t in meta.TASKS if t.startswith("otb-") and t in ver and t in final]; PUB = extra.get("ontime_published", {"methods": {}}); PM = PUB["methods"]      # the 14 tasks of OnTimeBench, in the order of the benchmark
WHO = {"pi0.5": "π0.5", "pi0.5 + target pose": "π0.5 + target pose", "OpenWAM-alpha": "OpenWAM-α"}; WHOZH = {"pi0.5": "π0.5", "pi0.5 + target pose": "π0.5，加物体位姿", "OpenWAM-alpha": "OpenWAM-α", "DynamicWAM + target pose": "DynamicWAM，加物体位姿"}
TEST = lambda t: ver["otb"]["official_test"]["tasks"][t[4:]]                                     # successes of the joint program on the 100 official test scenes of a task
OTM = (lambda: pct(ver["otb"]["official_test"]["mean"]))() if "otb" in ver else ""
par = lambda m: f"{m / 1000:.1f} billion" if m >= 1000 else f"{m:g} million"; parzh = lambda m: f"{m / 100:.1f} 亿".replace(".0 亿", " 亿") if m >= 100 else f"{m * 100:,.0f} 万"      # m in millions; 1 亿 is 100 million, 1 万 is 10,000


def ontime(lang):
    """OnTimeBench: the joint program next to the published networks, and every task with its own program."""
    en = lang == "en"; v = ver["otb"]
    s = "| Policy | Input | Size | Mean success, 1,400 official test scenes |\n|---|---|---:|---:|\n" if en else "| 策略 | 输入 | 大小 | 1,400 道官方测试题的平均成功率 |\n|---|---|---:|---:|\n"
    s += f"| **One Python program** | target pose, robot state | **{v['bytes']} bytes** | **{OTM}** |\n" if en else f"| **一个 Python 程序** | 物体位姿、机器人状态 | **{v['bytes']} 字节** | **{OTM}** |\n"
    for m, d in sorted(PM.items(), key=lambda x: -x[1]["mean"]):
        pose = "pose" in d["input"]
        s += f"| {(WHO if en else WHOZH).get(m, m)} | {('camera images, robot state' + (', target pose' if pose else '')) if en else ('相机图像、机器人状态' + ('、物体位姿' if pose else ''))} | {par(d['params_million']) + ' parameters' if en else parzh(d['params_million']) + '个参数'} | {d['mean']:g}% |\n"
    return s


def ontime_tasks():
    """Every task of OnTimeBench: its own program, the joint program and the published networks."""
    v = ver["otb"]; s = "| Task | Own program, bytes | Official test | 500 new scenes | The one program: official test | 500 new scenes | FoveaWAM | Best other network |\n|---|---:|---:|---:|---:|---:|---:|---|\n"
    for i, t in enumerate(OTB):
        o = max((m for m in PM if m != "FoveaWAM"), key=lambda m: PM[m]["tasks"][i]); u = ver[t]
        s += f"| {meta.TASKS[t][1]} | {u['bytes']} | {u['official_test']['success']}% | {pct(u['rate'])} | {TEST(t)}% | {pct(v['tasks'][t[4:]] / v['episodes_per_task'])} | {PM['FoveaWAM']['tasks'][i]}% | {PM[o]['tasks'][i]}% ({WHO.get(o, o)}) |\n"
    return s


worst10 = lambda v: sum(sorted(v["tasks"].values())[:10]) / 10 / v["episodes_per_task"]      # mean success on the ten tasks where a joint program is weakest


def suites(lang, told):
    """One program for many tasks. Told the number of the task: ours next to published multi-task policies, which are told the same. Not told: ours alone."""
    en = lang == "en"; files = {}
    s = {(True, True): "| Policy | MT10 | MT50 | Ten weakest tasks of MT50 |\n|---|---:|---:|---:|\n", (True, False): "| Program | MT10 | MT50 | Ten weakest tasks of MT50 |\n|---|---:|---:|---:|\n",
         (False, True): "| 策略 | MT10 | MT50 | MT50 里最弱的十个任务 |\n|---|---:|---:|---:|\n", (False, False): "| 程序 | MT10 | MT50 | MT50 里最弱的十个任务 |\n|---|---:|---:|---:|\n"}[en, told]
    for t in [t for t in SUITES if t.startswith("mt") and t.endswith("-id") == told]:
        for x in [ver[t]] + ([] if told else fro.get(t, [])):
            files.setdefault(x["bytes"], {})[t.removesuffix("-id")] = x
    for b, d in sorted(files.items()):
        c = lambda q: f"{pct(d[q]['rate'])} ({sum(k >= .9 * d[q]['episodes_per_task'] for k in d[q]['tasks'].values())}/{len(d[q]['tasks'])})" if q in d else ""
        s += f"| **{b} {'bytes' if en else '字节'}** | {c('mt10')} | {c('mt50')} | {pct(worst10(d['mt50'])) if 'mt50' in d else ''} |\n"
    for x in extra["multitask_published"] if told else []:
        v = lambda q: "" if x[q] is None else f"{x[q]:g}%"
        s += f"| {x['method']} | {v('mt10')} | {v('mt50')} | {v('worst10')} |\n"
    return s


def programs():
    s = ""
    for g, gen, _ in meta.GROUPS:
        ts = order(g); s += f"\n### [{gen}]({meta.LINKS[g]})\n" if ts else ""
        for t in ts:
            s += f"\n**{meta.TASKS[t][1]}**, {ver[t]['bytes']} bytes, {pct(ver[t]['rate'])}\n\n```python\n{src(t)}\n```\n\n{meta.TASKS[t][4]}\n"
    return s


def detail():
    s = "| task | file | bytes | tokens | AST nodes | success | n | mean steps |\n|---|---|---:|---:|---:|---:|---:|---:|\n"
    for g, gen, _ in meta.GROUPS:
        for t in order(g):
            v = ver[t]
            s += f"| {t} | {final[t]} | {v['bytes']} | {v['tokens']} | {v['ast_nodes']} | {pct(v['rate'])} | {v['n']} | {v['mean_steps']:.0f} |\n"
    s += "\nCruder and alternative programs (tasks/frontier), same seeds:\n\n| task | file | bytes | success | n |\n|---|---|---:|---:|---:|\n"
    for t in meta.TASKS:
        for x in fro.get(t, []):
            s += f"| {t} | {x['file']} | {x['bytes']} | {pct(x['rate'])} | {x['n']} |\n"
    return s


off = extra["official_metaworld_bytes"]
B = lambda t: ver[t]["bytes"]
P = lambda t: pct(ver[t]["rate"])
fr = lambda t, b: pct(next(x["rate"] for x in fro[t] if x["bytes"] == b))
def one_byte():
    """Tasks whose entry is perfect while the kept program one byte smaller is not: [(success of the smaller one, task)], worst first."""
    out = [(x["rate"], t) for t in fro if t in ver for x in fro[t] if x["bytes"] == ver[t]["bytes"] - 1 and ver[t]["success"] == ver[t]["n"] and x["rate"] < 1]
    return sorted(out)


below = lambda t: max(x["bytes"] for x in fro[t] if x["bytes"] < B(t))        # size of the largest kept program that is smaller than the entry
M = lambda t: pct(ver[t]["rate"]); LOW = lambda t: pct(ver[t]["worst"]); NS = lambda v: sum(k >= .9 * v["episodes_per_task"] for k in v["tasks"].values())
TAB = lambda t: len(src(t).split("b'")[1].split("'")[0])      # size of the table inside a joint program
SMALL = min(fro["mt50"], key=lambda x: x["bytes"]) if "mt50" in fro else None; code = lambda path: open(f"{R}/{path}", encoding="ascii").read()
SEEDS = "Success is counted on seeds 300000 to 300499, 500 episodes per task. The programs for MT50 were run on seeds 400000 to 400499 (with the task number) and 500000 to 500499 (without), the program for the Adroit pen on 600000 to 600499, those for OnTimeBench on 700000 to 700499 and those for RUABench on 200000 to 200499."
listed = lambda x: "".join(x) if len(x) < 2 else ", ".join(x[:-1]) + " and " + x[-1]


def missed(v, lang):
    """The tasks that a joint program does not solve, with their number of successes."""
    n = v["episodes_per_task"]; ts = [(meta.TASKS["mw-" + t][1 if lang == "en" else 2], k) for t, k in v["tasks"].items() if k < .9 * n]
    return listed([f"{a} ({k} of {n} episodes)" for a, k in ts]) if lang == "en" else "、".join(f"{a}（{n} 局成功 {k} 局）" for a, k in ts)


def got(v, lang):
    k, n = NS(v), len(v["tasks"])
    return (f"all {n} tasks" if k == n else f"{k} of the {n} tasks") if lang == "en" else (f"{n} 个任务全部解决" if k == n else f"{n} 个任务解决了 {k} 个")


OB = one_byte(); _d = sorted(100 * (1 - r) for r, _ in OB[1:])
WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"] + [str(k) for k in range(11, 100)]; ZHN = [*"零一两三四五六七八九十"] + [f" {k} " for k in range(11, 100)]
ONE_EN = f"One byte can decide the outcome. For {meta.TASKS[OB[0][1]][1]} the program one byte smaller than the entry succeeds in {pct(OB[0][0])} of episodes instead of 100%; in {WORDS[len(OB) - 1]} more tasks it fails in up to {_d[-1]:.0f}% of the episodes"
ONE_ZH = f"一个字节有时能决定成败。{'Fetch ' if OB[0][1].startswith('fetch') else ''}{meta.TASKS[OB[0][1]][2]}的程序少一个字节，成功率就从 100% 掉到 {pct(OB[0][0])}；另外{ZHN[len(OB) - 1]}个任务少一个字节，失败的局最多达到 {_d[-1]:.0f}%"
H150 = extra["within_150_steps"]["mt50"]["mean"]      # share of the official episodes of the told program for MT50 that are solved within 150 steps
REC = lambda t: min([ver[t]["bytes"]] + [x["bytes"] for x in fro.get(t, []) if x["rate"] >= .9])      # the smallest program that solves the task
SHARED = lambda joint, ts: f"{100 * (1 - ver[joint]['bytes'] / sum(map(REC, ts))):.0f}%"               # how much smaller one program is than separate ones
N51, SH50, SHOT = NS(next(x for x in fro["mt50"] if x["bytes"] == 51)), SHARED("mt50-id", MW), SHARED("otb", OTB)
DATE = "2027-01-01"; BIB = """```bibtex
@misc{tan2027policygolf,
  title  = {Policy Golf: How Many Bytes Does Robotic Intelligence Need?},
  author = {Tan, Kaizhen},
  year   = {2027},
  url    = {https://tantansir.github.io/policy-golf/paper/}
}
```"""
RUN = """```
pip install -r requirements.txt
python common.py mw-push tasks/mw-push.py 300000 300500 8      # task, program, first seed, last seed, processes
python common.py mt50-id tasks/mt50-id.py 400000 400500 8      # one program on all 50 tasks of Meta-World
python verify.py 8                                             # every program on its official seeds

pip install -r requirements-ontime.txt                         # OnTimeBench, in an environment of its own
python ontime.py all tasks/otb.py 8 --test-set                 # one program on the 1,400 official test scenes
python ontime.py all tasks/otb.py 700000 700500 8 --test-like  # and on 500 new scenes of every task
```"""

EN = f"""# Policy Golf 1.0: how many bytes does robotic intelligence need?

![One Python program of {B("otb")} bytes on the 14 tasks of OnTimeBench](assets/fourteen.gif)

Policy Golf is a benchmark in which the score of a robot task is the size in bytes of the smallest Python program that solves it without a neural network. Version 1.0 has {N} simulated tasks from ten families and five tracks in which one program has to solve a whole set of tasks.

- **One program of {B("otb")} bytes solves all 14 tasks of [OnTimeBench]({meta.LINKS["ontime"]})**, in which the target keeps moving while the policy computes, with {OTM} on the official test scenes. The best published network reaches {PM["FoveaWAM"]["mean"]}%.
- **One program of {B("mt50-id")} bytes solves all 50 tasks of [Meta-World]({meta.LINKS["metaworld"]}) MT50**, with a mean success of {M("mt50-id")}.
- **{N} tasks are solved with {LO} to {HI} bytes each.** The smallest known solutions add up to {V1B:,} bytes.
- **Tasks with different names share most of their control logic.** One program of 51 bytes solves {N51} of the 50 tasks of Meta-World without being told the task. The two joint programs are {SH50} and {SHOT} smaller than separate programs.
- **Short programs show what a test checks.** Six of ten camera tasks are solved without reading the image, and the task hammer without the hammer.

So far all results are my own measurements, made with coding agents. There are very likely smaller or more accurate programs. Please use the benchmark and [submit yours](#submit-a-program).

[Leaderboard]({PAGE}board.html) · [Page with replays]({PAGE}) · [Paper]({PAGE}paper/) ([PDF](paper/policy-golf.pdf)) · [All tasks and programs](results/table.md) · [中文版](README.zh.md)

## One program for a whole benchmark

### [OnTimeBench]({meta.LINKS["ontime"]})

A Panda arm has to act on something that moves: take an object from a belt, put a block into a turning tray, lead a ring along a wire, catch what falls off a ramp. The world keeps moving while the policy computes.

{ontime("en")}
The networks learned from 11,200 demonstrations. The program was written by coding agents with access to the simulator. The other rows are from the [paper of the benchmark](https://arxiv.org/abs/2611.31705).

```python
{src("otb")}
```

### [Meta-World]({meta.LINKS["metaworld"]}) MT50

![One Python program of {B("mt50-id")} bytes on the 50 tasks of Meta-World](assets/fifty.gif)

The program reads the state of the simulator and is told the number of the task, as multi-task networks for this benchmark are. In brackets is the number of tasks that reach 90%.

{suites("en", True)}
Multi-task SAC, CARE, PaCo and MOORE were evaluated with episodes of 150 steps, the programs with 500. With 150 steps the wide network of ARS reaches 91.0% on MT50 and the program {pct(H150)}. Sources are in [`results/extra.json`](results/extra.json).

```python
{src("mt50-id")}
```

A program of {B("mt50")} bytes that is not told the task solves {NS(ver["mt50"])} of the 50 tasks, because the heights of the objects in the scene show which task it is. The ten tasks of MT10 take {B("mt10-id")} bytes with the number and {B("mt10")} without it.

## Single tasks

![{N} tasks, each solved by a program of {LO} to {HI} bytes]({HERO})

{families("en")}
Success is counted on {ver[T[0]]["n"]} episodes per task with seeds that were not used in development. [`results/table.md`](results/table.md) lists every task with published results of learning methods, the cruder programs found on the way, and every program with an explanation.

One file of {B("mw-push")} bytes solves both push and pick-place of Meta-World:

```python
{src("mw-push")}
```

The hand moves to the object at `o[4:7]`. Once the opening of the fingers `o[3]` shows that they hold it, the slice starts at index -3 and the hand moves to the goal. The constant `.1` closes the fingers slowly from the first step.

## Run a program

{RUN}

## Submit a program

1. Write one file that defines `play(obs)` and save it as `entries/TASK/YOURNAME.py`. Seeds from 0 upwards are free for development.
2. Open a pull request. A workflow checks the file and runs practice episodes.
3. After the merge the program is scored on 500 episodes whose seeds are derived from the hash of the merge commit, so nobody can know them in advance.

The rules in short; [`CONTRIBUTING.md`](CONTRIBUTING.md) has all of them, including those for real robots.

- The size is the size of the file in bytes, imports included.
- No neural network, by which we mean two or more layers of weights, and no demonstrations. One table of numbers found by search is allowed, and all constants count.
- A task is solved at 90% success. The record is the smallest program that solves it. The board also keeps records at 99% and at 100%.
- The list of tasks is fixed ([`results/v1.json`](results/v1.json)), so results stay comparable. {BOARD["tasks"] - N - 5} further tasks are on the board as candidates for a later version.

## How the programs were found

Coding agents (Claude, Anthropic) wrote the programs with the method that Jiayi Weng calls [Heuristic Learning](https://github.com/Trinkle23897/learning-beyond-gradients): an agent edits a program against a fixed evaluator, and the program is the policy. An agent measures the dynamics of a task, writes a controller that works, looks at the failures and shortens the program. A separate agent fixed the protocol and ran every program once on the evaluation seeds. A person chose the question and the tasks and directed the work.

## Prior work

- Weng's [pen-spinning policy](https://github.com/Trinkle23897/beating-neural-nets/tree/main/unitree) of 365 bytes and his remark that "this method can indeed apply to any robotic task right now" started this project. A controller of 103 bytes for in-hand rotation by Lixin Xu is in the [community list](https://github.com/lyra-one/awesome-heuristic-learning).
- PushT was first solved by an agent-written program by Xie, Chen and Goldberg ([arXiv:2608.18227](https://arxiv.org/abs/2608.18227)), and [Pixel Code Policy](https://github.com/Jianghanxiao/PixelCodePolicy) reached 99.0% from the image.
- [AGenCode](https://arxiv.org/abs/2612.20951) has programs for in-hand rotation and for a humanoid, and Weng has one for the MuJoCo humanoid.
- Scripted policies for Fetch, Meta-World and robosuite have existed for years. The scripts of Meta-World take {sum(off.values()):,} bytes, the entries here {sum(map(B, MW)):,}.

To our knowledge the smallest programs for these tasks have not been measured side by side before, under one protocol with held-out evaluation.

## Limits

The programs were developed and tested in simulation. Except for eleven that receive a camera image they read the state of the simulator, and their constants are fitted to these environments. All sizes are upper bounds. The two tasks of RUABench are a state version of our own: the rules of that benchmark forbid the exact poses of the objects, so the results are not entries for its leaderboard.

## Repository

| Path | Content |
|---|---|
| [`tasks/`](tasks) | the programs, with commented versions in `readable/` and cruder ones in `frontier/` |
| [`common.py`](common.py), [`ontime.py`](ontime.py), [`ruabench/`](ruabench) | environments, observations and success tests |
| [`verify.py`](verify.py), [`board.py`](board.py), [`entries/`](entries) | evaluation, leaderboard, submissions |
| [`results/`](results) | all results, the published numbers and their sources |
| [`paper/`](paper) | the paper and the script that builds it from the results |

Versions: Python 3.12, gymnasium 1.4.0, gymnasium-robotics 1.4.3, mujoco 3.3.0, gym-pusht 0.1.8, metaworld 3.1.2, robosuite 1.5.2, numpy 1.26. OnTimeBench uses mujoco 3.11.0 and was run under Linux, RUABench uses Isaac Sim 5.1.0.

## Citation

{BIB}

## Changes

- {DATE}. Version 1.0: a fixed list of {N} tasks and five tracks. New: one program for the 14 tasks of OnTimeBench, a program for each of them, and two tasks of RUABench.
- 2026-12-31. Meta-World from a camera, the Adroit hand, the humanoid H1, all 50 tasks of Meta-World, and the tracks for joint programs.
- 2026-12-30. First version with 26 tasks, and the leaderboard.
"""

ZH = f"""# Policy Golf 1.0：机器人智能需要多少字节？

![一个 {B("otb")} 字节的 Python 程序做 OnTimeBench 的 14 个任务](assets/fourteen.gif)

Policy Golf 是一个基准：一个机器人任务的分数，就是不用神经网络、能完成它的最小 Python 程序有多少字节。1.0 版有 {N} 个仿真任务，来自十类基准；另有五条赛道，要求一个程序做完整套任务。

- **一个 {B("otb")} 字节的程序，做完 [OnTimeBench]({meta.LINKS["ontime"]}) 的全部 14 个任务**，这些任务里目标一直在动；官方测试题平均成功率 {OTM}，论文里最好的网络是 {PM["FoveaWAM"]["mean"]}%。
- **一个 {B("mt50-id")} 字节的程序，做完 [Meta-World]({meta.LINKS["metaworld"]}) MT50 的全部 50 个任务**，平均成功率 {M("mt50-id")}。
- **{N} 个任务全部解决，每个 {LO} 到 {HI} 字节。**目前已知的最小程序加起来 {V1B:,} 字节。
- **名字不同的任务，控制逻辑大部分是同一套。**一个 51 字节的程序，不告诉它是哪个任务，就能做完 Meta-World 50 个任务里的 {N51} 个。两个“一个程序做完整套”的程序，比分开写分别小 {SH50} 和 {SHOT}。
- **短程序能看出考题实际在考什么。**十个看相机图像的任务里，有六个不看图像就能解决；“锤子”任务不用锤子也能过。

到现在为止，所有成绩都是我自己用编程 agent 测出来的，很可能有更小、更准的解法。欢迎直接用这个基准，把[你的程序传上来](#提交一个程序)。

[排行榜]({PAGE}board.html) · [网页，可以看回放]({PAGE}zh.html) · [论文]({PAGE}paper/)（[PDF](paper/policy-golf.pdf)）· [全部任务和程序](results/table.md) · [English](README.md)

## 一个程序做完整套基准

### [OnTimeBench]({meta.LINKS["ontime"]})

机械臂要对付会动的东西：从传送带上拿物体、把方块放进转动的盒子、让圆环沿着铁丝走、接住从斜坡掉下来的东西。策略在计算的时候，世界不会停下来等它。

{ontime("zh")}
这些网络从 11,200 条示范里学习。我们的程序是编程 agent 在仿真器里写出来的。其他各行引自[基准的论文](https://arxiv.org/abs/2611.31705)。

```python
{src("otb")}
```

### [Meta-World]({meta.LINKS["metaworld"]}) MT50

![一个 {B("mt50-id")} 字节的 Python 程序做 Meta-World 的 50 个任务](assets/fifty.gif)

程序读仿真器里的状态，并且知道任务编号，这和多任务网络在这个基准上的条件一样。括号里是达到 90% 的任务数。

{suites("zh", True)}
Multi-task SAC、CARE、PaCo 和 MOORE 每局只给 150 步，我们的程序给 500 步。同样只给 150 步时，ARS 的宽网络在 MT50 上是 91.0%，我们的程序是 {pct(H150)}。出处见 [`results/extra.json`](results/extra.json)。

```python
{src("mt50-id")}
```

如果不告诉程序是哪个任务，{B("mt50")} 字节能做成 50 个里的 {NS(ver["mt50"])} 个，因为场景里物体的高度就暴露了任务。MT10 的十个任务，告诉编号要 {B("mt10-id")} 字节，不告诉要 {B("mt10")} 字节。

## 单个任务

![{N} 个任务，每个程序 {LO} 到 {HI} 字节]({HERO})

{families("zh")}
成功率在每个任务 {ver[T[0]]["n"]} 局上统计，用的是开发时没碰过的随机种子。[`results/table.md`](results/table.md) 列出了每个任务、学习方法已发表的成绩、途中留下的更短但更差的程序，以及全部程序和解释。中文解释在[网页]({PAGE}zh.html#programs)上。

同一个 {B("mw-push")} 字节的文件，能做 Meta-World 的"推"和"抓放"两个任务：

```python
{src("mw-push")}
```

手先去 `o[4:7]`，也就是物体的位置。等手指的张开程度 `o[3]` 表明已经夹住物体，切片就改从 -3 开始，手转而去目标位置。常数 `.1` 让手指从第一步起就慢慢合拢。

## 运行一个程序

{RUN}

## 提交一个程序

1. 写一个文件，里面定义 `play(obs)`，存成 `entries/任务名/你的名字.py`。0 号往上的种子可以随便用来开发。
2. 提一个 pull request。系统会自动检查文件，并跑一些练习局。
3. 合并之后在 500 局上正式打分。种子由合并提交的哈希值算出，事先没人能知道。

规则简单说是下面几条，完整版（包括真机的规则）见 [`CONTRIBUTING.md`](CONTRIBUTING.md)。

- 大小就是文件的字节数，import 也算。
- 不能用神经网络（指两层或更多层权重），也不能用示范。可以有一张靠搜索得到的数表，所有常数都计入字节。
- 成功率到 90% 算解决，解决任务的最小程序就是纪录。排行榜另外保留 99% 和 100% 两档纪录。
- 任务清单固定不变（[`results/v1.json`](results/v1.json)），所以成绩可以一直比下去。榜上另外 {BOARD["tasks"] - N - 5} 个任务是以后版本的候选。

## 这些程序是怎么来的

程序由编程 agent（Anthropic 的 Claude）写成，方法是翁家翌说的 [Heuristic Learning](https://github.com/Trinkle23897/learning-beyond-gradients)：agent 对着固定的评测反复改程序，程序本身就是策略。agent 先测量任务的动力学，写出能用的控制器，看它在哪里失败，再把程序改短。另一个 agent 事先定好规则，最后把每个程序在评测种子上跑一次。问题和任务由人选定，方向由人把握。

## 前人的工作

- 翁家翌 365 字节的[转笔程序](https://github.com/Trinkle23897/beating-neural-nets/tree/main/unitree)，以及他说的"this method can indeed apply to any robotic task right now"，是这个项目的起点。[社区列表](https://github.com/lyra-one/awesome-heuristic-learning)里还有 Lixin Xu 的 103 字节手内旋转程序。
- PushT 最早由 Xie、Chen 和 Goldberg 用 agent 写的程序完全解决（[arXiv:2608.18227](https://arxiv.org/abs/2608.18227)），[Pixel Code Policy](https://github.com/Jianghanxiao/PixelCodePolicy) 只看图像做到 99.0%。
- [AGenCode](https://arxiv.org/abs/2612.20951) 有手内旋转和人形机器人的程序，翁家翌也有一个 MuJoCo 人形机器人的程序。
- Fetch、Meta-World 和 robosuite 的手写脚本早就有了。Meta-World 自带的脚本一共 {sum(off.values()):,} 字节，这里的程序一共 {sum(map(B, MW)):,} 字节。

据我们所知，以前没有人用同一套规则和没见过的题目，把这些任务的最小程序放在一起量过。

## 局限

程序都在仿真里开发和测试。除了十一个看相机图像的，其余都直接读仿真器的状态，里面的常数也是按这些环境调的。所有大小都是上界。RUABench 的两个任务是我们自己的状态版：它的规则不允许用物体的准确位置，所以这两个成绩不能算它排行榜上的成绩。

## 仓库里有什么

| 路径 | 内容 |
|---|---|
| [`tasks/`](tasks) | 全部程序；`readable/` 里是带注释的版本，`frontier/` 里是更差一些的程序 |
| [`common.py`](common.py)、[`ontime.py`](ontime.py)、[`ruabench/`](ruabench) | 环境、观测和成功标准 |
| [`verify.py`](verify.py)、[`board.py`](board.py)、[`entries/`](entries) | 评测、排行榜、提交的程序 |
| [`results/`](results) | 全部结果，引用的成绩和出处 |
| [`paper/`](paper) | 论文，以及从结果生成论文的脚本 |

版本：Python 3.12、gymnasium 1.4.0、gymnasium-robotics 1.4.3、mujoco 3.3.0、gym-pusht 0.1.8、metaworld 3.1.2、robosuite 1.5.2、numpy 1.26。OnTimeBench 用 mujoco 3.11.0，在 Linux 上运行；RUABench 用 Isaac Sim 5.1.0。

## 引用

{BIB}

## 更新记录

- {DATE}。1.0 版：任务清单固定为 {N} 个任务和五条赛道。新增：一个程序做 OnTimeBench 的 14 个任务，每个任务单独的程序，以及 RUABench 的两个任务。
- 2026-12-31。看相机图像的 Meta-World、Adroit 五指手、人形机器人 H1、Meta-World 全部 50 个任务，以及联合程序的赛道。
- 2026-12-30。第一版，26 个任务，排行榜上线。
"""

TABLE = f"""# All tasks and programs of Policy Golf 1.0

{SEEDS} Each program was run on them once. The rules are fixed in [`common.py`](../common.py), [`ontime.py`](../ontime.py) and [`ruabench/`](../ruabench). Published results of learning methods are given for orientation: those methods learn from reward or demonstrations, some from images, and some numbers are for earlier versions of the environments. Sources are in [`baselines.json`](baselines.json).

## Success and published results

![Size of the program for each task](../assets/bytes_per_task.png)

{table()}
## OnTimeBench, task by task

{ontime_tasks()}
## Sizes in other units and cruder programs

![Success of successively larger programs](../assets/size_vs_success.png)

{detail()}
## The programs

The files are in [`tasks/`](../tasks). The programs other than the five of classic control have a commented version in [`tasks/readable/`](../tasks/readable); [`check_readable.py`](../check_readable.py) calls both versions on real episodes, and over about 75,000 steps the actions are identical except for rounding differences of at most 4.4e-16 in two programs. {ONE_EN}.
{programs()}"""

if __name__ == "__main__":
    for path, text in ((f"{R}/README.md", EN), (f"{R}/README.zh.md", ZH), (f"{R}/results/table.md", TABLE)):
        open(path, "w", encoding="utf8", newline="\n").write(text)
    print(f"{N} tasks, {TOTAL} bytes in total, {LO} to {HI}, {TWEET} fit in a tweet; README.md {len(EN.split())} words, results/table.md {len(TABLE)} chars")
