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
NEW = [t for t in T if meta.TASKS[t][0] in ("vision", "hand", "humanoid")]                      # camera input, five-fingered hands, the humanoid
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
HERO = "assets/wall.gif" if os.path.exists(f"{R}/assets/wall.gif") else "assets/bytes_per_task.png"
CLASSIC_NOTE = {"en": {"acrobot": "the bar is a mean return of -100; this program averages %.0f", "pendulum": "no reward threshold; success here means upright and still at the last step. Mean return %.0f"},
                "zh": {"acrobot": "标准是平均回报 -100，这个程序平均 %.0f", "pendulum": "没有官方回报标准；这里的成功指最后一步时摆杆竖直且基本静止。平均回报 %.0f"}}
ZH_METHOD = meta.METHOD_ZH
EN_METHOD = {"Diffusion Policy (CNN), state, average of last checkpoints": "Diffusion Policy, state", "MAPLE, RL with behaviour primitives": "MAPLE", "SAC with atomic actions": "SAC, atomic actions",
             "BC-RNN, low-dim, 200 human demos": "BC-RNN, 200 human demos", "BC-RNN, low-dim, 10 human demos": "BC-RNN, 10 human demos"}


def baseline(t, lang):
    b = base.get(t, [])
    if b:
        return ("；" if lang == "zh" else "; ").join(f"{EN_METHOD.get(x['method'], x['method']) if lang == 'en' else ZH_METHOD.get(x['method'], x['method'])} {x['value']:g}%" for x in b)
    v = ver[t]
    if t in CLASSIC_NOTE[lang]:
        return CLASSIC_NOTE[lang][t] % v["mean_return"]
    return {"en": "reaches the environment's published reward threshold", "zh": "达到环境公布的回报标准"}[lang] if "mean_return" in v else ""


def table(lang):
    s = {"en": "| Task | Bytes | Success on fresh episodes | Published result of a learning method |\n|---|---:|---:|---|\n",
         "zh": "| 任务 | 字节 | 全新题目上的成功率 | 已发表的学习方法成绩 |\n|---|---:|---:|---|\n"}[lang]
    for g, gen, gzh in meta.GROUPS:
        ts = order(g)
        if not ts:
            continue
        if g == "metaworld":
            continue
        s += f"| **{gen if lang == 'en' else gzh}** | | | |\n"
        for t in ts:
            m, v = meta.TASKS[t], ver[t]
            s += f"| {m[1] if lang == 'en' else m[2]} | {v['bytes']} | {pct(v['rate'])} ({v['success']}/{v['n']}) | {baseline(t, lang)} |\n"
    off = extra["official_metaworld_bytes"]
    s += {"en": f"\n<details open><summary><b>The {len(MW)} tasks of Meta-World v3</b>: {sum(ver[t]['bytes'] for t in MW):,} bytes together; the scripted policies shipped with the benchmark take {sum(off.values()):,}</summary>\n\n| Task | Bytes | Success | Shipped script, bytes | RL trained on this task alone |\n|---|---:|---:|---:|---:|\n",
          "zh": f"\n<details open><summary><b>Meta-World v3 的 {len(MW)} 个任务</b>：一共 {sum(ver[t]['bytes'] for t in MW):,} 字节；基准自带的手写策略一共 {sum(off.values()):,} 字节</summary>\n\n| 任务 | 字节 | 成功率 | 官方脚本字节 | 只练这一个任务的强化学习 |\n|---|---:|---:|---:|---:|\n"}[lang]
    for t in order("metaworld"):
        m, v = meta.TASKS[t], ver[t]
        s += f"| {m[1] if lang == 'en' else m[2]} | {v['bytes']} | {pct(v['rate'])} ({v['success']}/{v['n']}) | {off[t[3:]]:,} | {max(x['value'] for x in base[t]):g}% |\n"
    return s + "\n</details>\n"


worst10 = lambda v: sum(sorted(v["tasks"].values())[:10]) / 10 / v["episodes_per_task"]      # mean success on the ten tasks where a joint program is weakest


def suites(lang, told):
    """One program for many tasks. Told the number of the task: ours next to published multi-task policies, which are told the same. Not told: ours alone."""
    en = lang == "en"; files = {}
    s = {(True, True): "| Policy | MT10 | MT50 | Ten weakest tasks of MT50 |\n|---|---:|---:|---:|\n", (True, False): "| Program | MT10 | MT50 | Ten weakest tasks of MT50 |\n|---|---:|---:|---:|\n",
         (False, True): "| 策略 | MT10 | MT50 | MT50 里最弱的十个任务 |\n|---|---:|---:|---:|\n", (False, False): "| 程序 | MT10 | MT50 | MT50 里最弱的十个任务 |\n|---|---:|---:|---:|\n"}[en, told]
    for t in [t for t in SUITES if t.endswith("-id") == told]:
        for x in [ver[t]] + fro.get(t, []):
            files.setdefault(x["bytes"], {})[t.removesuffix("-id")] = x
    for b, d in sorted(files.items()):
        c = lambda q: f"{pct(d[q]['rate'])} ({sum(k >= .9 * d[q]['episodes_per_task'] for k in d[q]['tasks'].values())}/{len(d[q]['tasks'])})" if q in d else ""
        s += f"| **{b} {'bytes' if en else '字节'}** | {c('mt10')} | {c('mt50')} | {pct(worst10(d['mt50'])) if 'mt50' in d else ''} |\n"
    for x in extra["multitask_published"] if told else []:
        v = lambda q: "" if x[q] is None else f"{x[q]:g}%"
        s += f"| {x['method']} | {v('mt10')} | {v('mt50')} | {v('worst10')} |\n"
    return s


def programs(lang):
    s = ""
    for g, gen, gzh in meta.GROUPS:
        ts = order(g)
        if not ts:
            continue
        s += f"\n### {gen if lang == 'en' else gzh}\n"
        if len(ts) > 12:
            s += "\n<details><summary>" + (f"All {len(ts)} programs" if lang == "en" else f"全部 {len(ts)} 个程序") + "</summary>\n"
        for t in ts:
            m, v = meta.TASKS[t], ver[t]
            s += f"\n**{m[1] if lang == 'en' else m[2]}**" + (f", {v['bytes']} bytes, " if lang == "en" else f"，{v['bytes']} 字节，") + f"{pct(v['rate'])}\n\n```python\n{src(t)}\n```\n\n{m[4] if lang == 'en' else m[5]}\n"
        if len(ts) > 12:
            s += "\n</details>\n"
    return s


def frontier(lang):
    s = {"en": "| Task | Size and success of each program, smallest first (the table entry in bold) |\n|---|---|\n", "zh": "| 任务 | 各个程序的字节数和成功率，从小到大（加粗的是主表里的那个） |\n|---|---|\n"}[lang]
    for g, gen, gzh in meta.GROUPS:
        for t in order(g):
            if t not in fro:
                continue
            pts = sorted([(x["bytes"], x["rate"], False) for x in fro[t]] + [(ver[t]["bytes"], ver[t]["rate"], True)])
            m = meta.TASKS[t]
            nm = (gen.split(" (")[0].replace(" v3", "") + " " if g == "metaworld" else "") + m[1] if lang == "en" else ("Meta-World " if g == "metaworld" else "") + m[2]
            s += f"| {nm} | " + (", " if lang == "en" else "，").join(("**%d B%s%s**" if main else "%d B%s%s") % (b, ": " if lang == "en" else "：", pct(r)) for b, r, main in pts) + " |\n"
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
has_rs = "rs-NutAssemblySquare" in ver
M = lambda t: pct(ver[t]["rate"]); LOW = lambda t: pct(ver[t]["worst"]); NS = lambda v: sum(k >= .9 * v["episodes_per_task"] for k in v["tasks"].values())
TAB = lambda t: len(src(t).split("b'")[1].split("'")[0])      # size of the table inside a joint program
SMALL = min(fro["mt50"], key=lambda x: x["bytes"]) if "mt50" in fro else None; code = lambda path: open(f"{R}/{path}", encoding="ascii").read()
ALL500 = all(ver[t]["n"] == 500 for t in T)
SEEDS_EN = "Success is counted on seeds 300000 to 300499, 500 episodes per task; the programs for MT50 were run on seeds 400000 to 400499 (with the task number) and 500000 to 500499 (without)." if ALL500 else "Success is counted on seeds 300000 to 300499 (300000 to 300099 for robosuite tasks still being extended)."
SEEDS_ZH = "成功率是在 300000 到 300499 号种子上统计的，每个任务 500 局；MT50 的程序用的是 400000 到 400499 号（告诉编号）和 500000 到 500499 号（不告诉编号）。" if ALL500 else "成功率是在 300000 到 300499 号种子上统计的（robosuite 的任务目前是 300000 到 300099 号，还在补测）。"
RS_EN = (f"- The {len(RS)} robosuite tasks take {min(map(B, RS))} to {max(map(B, RS))} bytes. Square nut assembly, where the nut has to be turned square and lowered over a peg, is at {P('rs-NutAssemblySquare')} with {B('rs-NutAssemblySquare')} bytes; behaviour cloning from 200 human demonstrations is reported at 84% and Diffusion Policy at 93%. Block stacking is at {P('rs-Stack')} with {B('rs-Stack')} bytes.\n" if has_rs else "")
RS_ZH = (f"- robosuite 的 {len(RS)} 个任务只要 {min(map(B, RS))} 到 {max(map(B, RS))} 字节。其中方螺母套方柱要把螺母转正再套到柱子上，{B('rs-NutAssemblySquare')} 字节做到 {P('rs-NutAssemblySquare')}；文献里用 200 条人类示范做行为克隆是 84%，Diffusion Policy 是 93%。堆积木 {B('rs-Stack')} 字节，{P('rs-Stack')}。\n" if has_rs else "")

PIX = [t for t in T if t.startswith("pix-")]; MEM = [t for t in T if t in meta.MEMORY]; shift = extra.get("pen_shift", {}); share = lambda q: pct(int(q.split("/")[0]) / int(q.split("/")[1]))
kept = {}
for t in MEM:
    kept.setdefault(meta.MEMORY[t], []).append(t)
listed = lambda x: "".join(x) if len(x) < 2 else ", ".join(x[:-1]) + " and " + x[-1]
MEM_EN = "; ".join(f"{listed([meta.TASKS[t][1].replace('In-hand', 'in-hand') for t in ts])} {'keeps' if len(ts) == 1 else 'keep'} {what[0]}" for what, ts in kept.items()); MEM_ZH = "；".join(f"{'、'.join(meta.TASKS[t][2] for t in ts)}记住{what[1]}" for what, ts in kept.items())


def missed(v, lang):
    """The tasks that a joint program does not solve, with their number of successes."""
    n = v["episodes_per_task"]; ts = [(meta.TASKS["mw-" + t][1 if lang == "en" else 2], k) for t, k in v["tasks"].items() if k < .9 * n]
    return listed([f"{a} ({k} of {n} episodes)" for a, k in ts]) if lang == "en" else "、".join(f"{a}（{n} 局成功 {k} 局）" for a, k in ts)


def got(v, lang):
    k, n = NS(v), len(v["tasks"])
    return (f"all {n} tasks" if k == n else f"{k} of the {n} tasks") if lang == "en" else (f"{n} 个任务全部解决" if k == n else f"{n} 个任务解决了 {k} 个")


NUT = next(x for x in json.load(open(f"{R}/results/agents/round2_rs.json", encoding="utf8")) if x["task"] == "rs-NutAssemblySquare" and x.get("main"))      # the agent's own test of the entry
NEW_EN = NEW_ZH = ""
if len(PIX) == 10 and "adroit-pen" in ver and "h1-walk" in ver:
    NEW_EN = (f"- The ten tasks of MT10 are also solved from a camera. The program receives one 128x128 image, the position of its own hand and the opening of its fingers, and it takes {min(map(B, PIX))} to {max(map(B, PIX))} bytes. Six of the ten programs never find out where the object is: a constant motion, a sweep through all possible places, or the contact with the window frame is enough. Success on these six tasks therefore says little about vision.\n"
              f"- A simulated hand with five fingers (Adroit) opens a door with {B('adroit-door')} bytes, drives in a nail with {B('adroit-hammer')} and carries a ball to a target with {B('adroit-relocate')}. In these programs all fingers move together. Turning a pen within the hand takes {B('adroit-pen')} bytes. That program relies on the pen starting in the same position in every episode: with the start shifted by 0.1 mm its success falls from {share(shift['start_unchanged'])} to {share(shift['start_shifted'])} (300 development episodes).\n"
              f"- The humanoid Unitree H1 stands with {B('h1-stand')} bytes and reaches the target of the walking task with {B('h1-walk')}, by hopping on both legs. The mean return is {ver['h1-walk']['mean_return']:.0f} for a target of 700. The benchmark's own runs of DreamerV3 and TD-MPC2 end at 837 and 812.\n"
              "- On five further tasks the search failed: reaching with the fingertips and turning an egg, a pen or a block about any axis with the Shadow hand, and running with the H1.\n")
    NEW_ZH = (f"- MT10 的十个任务，不给物体的位置、改给相机图像，也能做。程序拿到一张 128×128 的图像，加上自己手的位置和手指张开程度，大小是 {min(map(B, PIX))} 到 {max(map(B, PIX))} 字节。十个程序里有六个从头到尾都不知道物体在哪：一个固定动作、把可能的地方扫一遍、或者顺着窗框滑过去，就够了。所以在这六个任务上成功率高，说明不了视觉能力。\n"
              f"- 五根手指的仿真手（Adroit）用 {B('adroit-door')} 字节开门，用 {B('adroit-hammer')} 字节锤进一颗钉子，用 {B('adroit-relocate')} 字节把球搬到目标。这几个程序里所有手指一起动。在手里转笔要 {B('adroit-pen')} 字节，而且这个程序依赖笔每局都从同一个位置开始：起点偏 0.1 毫米，成功率就从 {share(shift['start_unchanged'])} 掉到 {share(shift['start_shifted'])}（300 局开发题）。\n"
              f"- 人形机器人宇树 H1 站稳只要 {B('h1-stand')} 字节；行走任务用 {B('h1-walk')} 字节达标，但它是双脚一起往前跳。回报平均 {ver['h1-walk']['mean_return']:.0f}，达标线是 700；基准自带的 DreamerV3 和 TD-MPC2 训练结果是 837 和 812。\n"
              "- 另外有五个任务没做出来：Shadow 手的指尖够点、转鸡蛋、转笔、绕任意轴转方块，以及 H1 跑步。\n")

OB = one_byte(); _d = sorted(100 * (1 - r) for r, _ in OB[1:])
WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"] + [str(k) for k in range(11, 100)]; ZHN = [*"零一两三四五六七八九十"] + [f" {k} " for k in range(11, 100)]
ONE_EN = f"One byte can decide the outcome. For {meta.TASKS[OB[0][1]][1]} the program one byte smaller than the entry succeeds in {pct(OB[0][0])} of episodes instead of 100%; in {WORDS[len(OB) - 1]} more tasks it fails in up to {_d[-1]:.0f}% of the episodes"
ONE_ZH = f"一个字节有时能决定成败。{'Fetch ' if OB[0][1].startswith('fetch') else ''}{meta.TASKS[OB[0][1]][2]}的程序少一个字节，成功率就从 100% 掉到 {pct(OB[0][0])}；另外{ZHN[len(OB) - 1]}个任务少一个字节，失败的局最多达到 {_d[-1]:.0f}%"
EN = f"""# Policy golf: how many bytes does robotic intelligence need?

![One Python program of {B("mt50-id")} bytes at work on all 50 tasks of MT50 at the same time](assets/fifty.gif)

**One Python program of {B("mt50-id")} bytes solves all 50 tasks of Meta-World's MT50, with an average success of {M("mt50-id")}. It reads the simulator state and the number of the task, as the multi-task networks for this benchmark do, and it uses no neural network and no demonstrations.** Measured one by one, {N} control, manipulation and humanoid tasks take programs of {LO} to {HI} bytes, {TOTAL:,} bytes together. On 500 fresh episodes per task {FULL} of these programs never failed.

[中文版](README.zh.md) · [Leaderboard]({PAGE}board.html) · [Paper (PDF)](paper/policy-golf.pdf) · [Page with replays]({PAGE}) · [All sizes](results/table.md)

Jiayi Weng solved Unitree's pen-spinning task with [365 bytes of Python](https://github.com/Trinkle23897/beating-neural-nets/tree/main/unitree) and wrote that "this method can indeed apply to any robotic task right now". He calls the method Heuristic Learning: a coding agent edits a program against a fixed evaluator, and the program, not a network, is the policy. In his essay [Learning Beyond Gradients](https://github.com/Trinkle23897/learning-beyond-gradients) he calls it "a candidate for the next paradigm".

This repository takes that claim at its word and applies it across the standard list of manipulation tasks: reaching, pushing, sliding, pick-and-place, peg insertion, drawers, doors, block stacking, nut assembly, in-hand rotation, PushT, and the classic control problems as the small end of the scale. Ten of the tasks are also solved from a camera image, and the list goes on to a hand with five fingers and a humanoid. For each task it asks one question: how small can the program be? For the 50 tasks of Meta-World it also asks how small one program for all of them can be.

## Results

![{N} tasks, each solved by a program of {LO} to {HI} bytes]({HERO})

{table("en")}
{SEEDS_EN} No agent used these seeds, and the rules are fixed in [`common.py`](common.py). The last column is given for orientation. It is not a controlled comparison: those methods learn from reward or demonstrations, some from pixels, and some numbers are for earlier versions of the environments. Sources are in [`results/baselines.json`](results/baselines.json). The agents' own results on other seeds are in [`results/agents/`](results/agents); for square nut assembly they are {NUT['test_success']}/{NUT['test_n']} against {ver['rs-NutAssemblySquare']['success']}/{ver['rs-NutAssemblySquare']['n']} here.

![Size of the program for each task](assets/bytes_per_task.png)

A few things stand out.

- The {len(MW)} Meta-World tasks take between {min(map(B, MW))} and {max(map(B, MW))} bytes each and {sum(map(B, MW)):,} bytes together. The hand-written policies that ship with the benchmark take {sum(off.values()):,} bytes. Counted in syntax-tree nodes, which do not depend on names and comments, the factor is 10 instead of {sum(off.values()) / sum(map(B, MW)):.0f}. The last column of their table quotes the better of SAC and PPO trained on the single task, read from Fig. 11 of the Meta-World paper, so these values are approximate. The entry for hammer never touches the hammer: the success test only checks how far the nail has moved, and the program drives the gripper into it.
- FetchSlide, where the puck has to be struck so that it stops on a goal outside the arm's reach, is the hardest Fetch task for learning methods (DDPG+HER 70.8%). The program reaches {P("fetch-slide")}.
- PushT is solved from the 96x96 image and the pusher position alone, with classical image moments and no network, in {B("pusht-pixels")} bytes at {P("pusht-pixels")}. The Diffusion Policy checkpoint from LeRobot, which sees the same image, reaches 65.4%.
{RS_EN}- In-hand rotation with the Shadow hand takes {B("hand-rotz")} bytes at {P("hand-rotz")}, and {fr("hand-rotz", 219)} with 219 bytes. The published learning result is 99.3%.
{NEW_EN}- {ONE_EN} (see "Size against success").

## One program, many tasks

Here one file has to solve a whole set of Meta-World tasks: the ten tasks of MT10, or all 50 of MT50. The problem has two versions.

### Told the number of the task

This is the standard form of the benchmark. A multi-task network receives the number of the task as a one-hot vector, and our program receives it as an integer. The score is the mean success over the tasks; in brackets is the number of tasks that reach 90%.

{suites("en", True)}
Our programs were run on 500 fresh episodes of every task. The other rows are quoted for orientation; sources and settings are in [`results/extra.json`](results/extra.json). The networks trained from reward read the same state but start without any knowledge of the scene.

**{B("mt50-id")} bytes, {got(ver["mt50-id"], "en")} of MT50.** Every task is solved by the same rule: go to the object, close the fingers slowly, go to the goal once the opening shows that the object is held. The string is a table with two characters for each task, one for the way to the object and one for the way to the goal. The 50 separate files take {sum(map(B, MW)):,} bytes.

```python
{src("mt50-id")}
```

### Not told the number of the task

This version is not compared with learned policies. It asks how far a policy can be compressed and what the observation gives away about the task.

{suites("en", False)}
**{SMALL["bytes"]} bytes.** The program for push, without any change, solves {NS(SMALL)} of the 50 tasks.

```python
{code(SMALL["file"])}
```

**{B("mt10")} bytes, all ten tasks of MT10.** The hand comes from above, and an object counts as held when the fingers have stopped moving.

```python
{src("mt10")}
```

**{B("mt50")} bytes, {got(ver["mt50"], "en")} of MT50.** The program keeps the first observation and computes the row of the table from it, mostly from two numbers, the height of the object and the height of the goal. A door handle, a drawer handle and a puck on the table lie at different heights, and in most tasks these heights are the same in every episode, so they act as an implicit label of the task. This is a property of the simulated scenes and says nothing about understanding a task. The program misses the bar on {missed(ver['mt50'], 'en')}. All 50 tasks have to reach it, so this track is still open on the leaderboard.

```python
{src("mt50")}
```

## Rules

1. A program is one Python file that defines `play(obs)` and returns the action. Its size is the size of the file in bytes, imports included. The files are stored byte for byte: `.gitattributes` turns line-ending conversion off, and no program ends with a newline.
2. Standard library only. The observation is a numpy array, so its own operators and methods are available without an import. One entry, PushT from an image, imports numpy, and the import is counted.
3. No neural network, by which we mean two or more layers of weights, and no demonstrations. One table of numbers that is found by search and multiplied with simple features is allowed; in-hand rotation uses one. Constants may be found by any search in the simulator, and they count as bytes.
4. Most programs are functions of the current observation. {WORDS[len(MEM)].capitalize()} keep something from earlier steps: {MEM_EN}. The program for MT50 that is not told the task keeps its first observation.
5. The environment, the observation handed to the program, the episode length and the success test of every task are fixed in `common.py`, following the convention of the benchmark's own paper (success on the last step for Fetch and the Shadow hand, at any step for Meta-World and robosuite, the environment's own termination for PushT, more than 25 successful steps for Adroit and 20 for its pen, the published threshold on the return for classic control and the humanoid; Pendulum has no threshold, so there success means that the pendulum is upright and still at the last step). Actions are clipped to the action space. An episode in which the program raises an error counts as failed.
6. Agents developed on seeds from 0 upwards. The tables above come from a separate run on seeds 300000 to 300499, which no agent used. The program for MT50 with the task number has three versions. The first (292 bytes) solved 47 tasks and the second (302 bytes) all 50; it is the entry. In the third (263 bytes) tasks share the rows of the table, and it solved 49. Each was changed on development seeds only and then run once on seeds that had not been used before (300000 to 300499, 400000 to 400499, 500000 to 500499). The first and the third are kept in `tasks/frontier/` with their results. The program for MT50 without the number was run once, on the last set.

The observation is the simulator's state (positions of gripper, object and goal), the same low-dimensional input that state-based learning baselines use. The exceptions are the entries that receive an image: PushT from an image and the ten Meta-World tasks from a camera.

## The programs

Each file is in [`tasks/`](tasks). The programs other than the five classic control ones have a commented version in [`tasks/readable/`](tasks/readable). [`check_readable.py`](check_readable.py) calls both versions on every step of real episodes: over about 75,000 steps the actions are identical, except for rounding differences of at most 4.4e-16 in two programs.
{programs("en")}

## Size against success

The agents kept the cruder programs they passed on the way, and some larger alternatives. They are in [`tasks/frontier/`](tasks/frontier) and were run on the same fresh seeds as the main table. Each entry is the smallest of the programs that did best in development; smaller ones that pass 90% are the records on the leaderboard.

![Success of successively larger programs](assets/size_vs_success.png)

{frontier("en")}
In FetchReach, {below("fetch-reach")} bytes give {fr("fetch-reach", below("fetch-reach"))} and {B("fetch-reach")} bytes give {P("fetch-reach")}. In PushT, {below("pusht")} bytes give {fr("pusht", below("pusht"))} and {B("pusht")} bytes give {P("pusht")}. The Meta-World drawer is closed by a constant action that never reads the observation: `{src("mw-drawer-close")}`, {B("mw-drawer-close")} bytes, {P("mw-drawer-close")}.

How close the entries are to the true minimum is known in a few cases only. For MountainCarContinuous and Acrobot, an exhaustive enumeration of every shorter expression in a stated grammar found none that meets the threshold. For FetchReach, a search over 2.9 million shorter expressions on a kinematic model of the gripper found none above 5%. The other entries are upper bounds.

## PushT

PushT is the signature task of the Diffusion Policy paper: a circular pusher has to push a T-shaped block onto a goal pose, and success means that more than 95% of the goal is covered within 300 steps.

![PushT solved from the block pose and from a 96x96 image](assets/pusht.gif)

| Program | Input | Bytes | Success |
|---|---|---:|---:|
| this repository | true block pose | {B("pusht")} | {P("pusht")} |
| this repository | 96x96 image and pusher position | {B("pusht-pixels")} | {P("pusht-pixels")} |
| agent-written state machine (Xie, Chen, Goldberg, arXiv:2608.18227) | true block pose | not reported | 100% |
| agent-written vision controller (same paper) | image | not reported | 97.2% |
| Pixel Code Policy, agent-written program from demonstrations (arXiv:2611.40331, repository) | image and pusher position | 1,122 lines | 99.0% |
| Diffusion Policy, LeRobot checkpoint | image and pusher position | neural network | 65.4% |
| VQ-BeT, LeRobot checkpoint | image and pusher position | neural network | 63.8% |

Xie, Chen and Goldberg were the first to show that a program written by a coding agent, with no learned policy, solves PushT completely. What this repository adds is the size, and the pixel version in the same size class. The pixel program finds the block by a colour threshold, takes the centroid of its pixels as the position and the cube root of their third complex moment as the angle (median error {extra["pixel_estimation"]["position_median"]} arena units and {extra["pixel_estimation"]["angle_median_deg"]:.2f} degrees), and then runs the same five-point rule.

A third program, [`pusht_hold.py`](tasks/extra/pusht_hold.py) at {extra["pusht_hold"]["bytes"]} bytes, also holds the block in place after success: with the episode not ended at the first success, the goal is still covered at step 300 in {extra["pusht_hold"]["covered_at_step_300"]} held-out episodes.

## What is new and what is not

- The method is Jiayi Weng's Heuristic Learning. His pen-spinning policy (365 bytes) and a 103-byte in-hand rotation controller reported by Lixin Xu were the only manipulation entries in the [community list](https://github.com/lyra-one/awesome-heuristic-learning) when this work started.
- PushT without a learned policy was done first by Xie, Chen and Goldberg, from the block pose (100%) and from the image (97.2%). The authors of [Pixel Code Policy](https://github.com/Jianghanxiao/PixelCodePolicy) then reached 99.0% from the image and the pusher position.
- Weng's repository has a program without a network for the MuJoCo humanoid, and [AGenCode](https://arxiv.org/abs/2612.20951) has programs for in-hand rotation and for a humanoid. We found no earlier program without a network for Meta-World from a camera, for the Adroit tasks, or, apart from planning with the simulator, for HumanoidBench.
- Scripted policies for Fetch, Meta-World and robosuite have existed for years; Meta-World ships one per task. That such tasks can be solved by hand-written rules is not new.
- The format of a whole solution that fits in one screenshot follows Miles Cranmer's 154-byte MNIST classifier and Weng's 365-byte policy.
- New here: the measurement. To our knowledge nobody has reported the smallest program for each of these tasks side by side, under one set of rules, with held-out evaluation.

## Limits

Weng's essay states the limit of the method in one sentence: code heuristics "can still overfit to seeds, environment details, or test loopholes", and simplification, regression checks and multi-seed evaluation act as "an engineering form of regularization". The same holds here. The programs were developed and tested in simulation only, each reads the simulator's state (the camera entries read a rendered image), and their constants are fitted to these environments. Every success rate in the tables is from seeds the programs were not developed on.

## How this was made

The programs were written by Claude coding agents (Anthropic): {len(extra["agent_cost"]["agents"])} agents in three rounds, one per group of tasks, each working alone in the simulator for two to five hours on one desktop computer. Each agent measured the dynamics, wrote a controller that works, looked at the failures, shrank the program and tested again. A separate orchestrating agent fixed the rules, found the joint programs, re-ran everything on fresh seeds and wrote this report from the result files. A person chose the question and the tasks and directed the work. The agents' own result files are in [`results/agents/`](results/agents).

## Reproduce

```
pip install -r requirements.txt
python common.py pusht tasks/pusht.py 300000 300500 8      # one task: name, program, first seed, last seed, worker processes
python common.py mt50-id tasks/mt50-id.py 400000 400500 8  # one program on all 50 tasks of Meta-World
python verify.py 8                                         # every program in results/final.json, on its official seeds
python verify.py 8 --frontier                              # the cruder programs in tasks/frontier
python check_readable.py                                   # the commented versions return the same actions
python report.py && python figures.py                      # rebuild this file and the figures from the result files
```

Versions used: Python 3.12, gymnasium 1.4.0, gymnasium-robotics 1.4.3, mujoco 3.3.0, gym-pusht 0.1.8, metaworld 3.1.2, robosuite 1.5.2, numpy 1.26. Each robosuite worker process uses about 0.6 GB of RAM, so `verify.py` runs these tasks with at most 8 processes.

## Leaderboard

Every entry above is an upper bound. The [leaderboard]({PAGE}board.html) keeps, for each task, the smallest program that solves it, and every other program that was submitted, with its success and its 95% interval.

- A task is solved at 90% success on 500 fresh episodes. The record is the solved program with the fewest bytes; the board also keeps records at 99% and at 100%.
- The board lists {BOARD["tasks"]} tasks. {BOARD["solved"]} are solved and {BOARD["open"]} are open, with no entry above the bar: MT50 without the number of the task, more Shadow hand tasks, more robosuite tasks, running with the humanoid, and the Gymnasium MuJoCo control and locomotion tasks.
- Four of the entries are tracks for one program that solves many tasks: MT10 and MT50, with and without the number of the task. There a program has to reach the bar on every single task.
- To submit, put one file at `entries/TASK/YOURNAME.py` and open a pull request. A workflow checks the file and tries it on practice episodes; after the merge it is scored on 500 episodes whose seeds are derived from the hash of the merge commit, so nobody can know them in advance. Details are in [`CONTRIBUTING.md`](CONTRIBUTING.md).
- We have no real robot. [`CONTRIBUTING.md`](CONTRIBUTING.md) has rules for entries on real hardware, and the first one is still missing.

## Changes

- 2026-12-31. Third round: the ten tasks of MT10 from a camera, the four tasks of the Adroit hand, and standing and walking with the humanoid H1 of HumanoidBench (the robot model is downloaded on first use and checked against its hash).
- 2026-12-31. Second round: programs for the other 40 tasks of Meta-World and for the round nut and the door of robosuite; shorter programs for push, pick-place, PickPlaceCan, Stack and square nut assembly; in-hand rotation went from 89.8% to {P("hand-rotz")}. New tracks for one program that solves many tasks. The Meta-World harness reuses one simulator per task; `python common.py same` shows that the episodes are identical to those of a fresh environment.
- 2026-12-30. Three programs ended with a newline; without it PushT is 257 bytes, FetchSlide 319 and in-hand rotation 340. Pendulum has no published reward threshold; its success test was a return of -200 per episode, which a value-iteration controller reaches in only about 70% of episodes, and is now being upright and still at the last step. The leaderboard, the static check of submissions (`board.py`) and the open tasks were added.
"""

ZH = f"""# Policy golf：机器人智能需要多少字节？

![同一个 {B("mt50-id")} 字节的程序，同时做 MT50 的 50 个任务](assets/fifty.gif)

**一个 {B("mt50-id")} 字节的 Python 程序，做完 Meta-World MT50 的全部 50 个任务，平均成功率 {M("mt50-id")}。它和这个测试上的多任务网络一样，读仿真器状态和任务编号；没有神经网络，也不用示范**。分开来量，{N} 个控制、操作和人形机器人任务，每个要 {LO} 到 {HI} 字节，加在一起 {TOTAL:,} 字节。每个任务跑 500 局全新的题目，其中 {FULL} 个程序一局都没失败。

[English](README.md) · [排行榜]({PAGE}board.html) · [论文（英文 PDF）](paper/policy-golf.pdf) · [中文报告 PDF（第一版，只有最早的 26 个任务）](report/policy-golf-report.zh.pdf) · [带回放的网页]({PAGE}zh.html) · [完整大小数据](results/table.md)

翁家翌（Jiayi Weng）用 [365 字节的 Python](https://github.com/Trinkle23897/beating-neural-nets/tree/main/unitree) 完成了宇树的转笔任务，并且写道："这个方法现在就可以用到任何机器人任务上。"他把这种方法叫作 Heuristic Learning（启发式学习）：由编程智能体对着固定的评测反复修改一段程序，最后充当策略的是程序本身，不是网络。在文章 [Learning Beyond Gradients](https://github.com/Trinkle23897/learning-beyond-gradients) 里，他称它是"下一个范式的候选"。

这个仓库把这句话当真，拿它去试机器人操作里最常见的一串任务：够点、推、滑、抓放、插销入孔、开关抽屉、开门、堆积木、套螺母、手内旋转、PushT，再加上几个经典控制问题作为尺度的小端。其中十个任务还做了看相机图像的版本，另外还有五指手和人形机器人。对每个任务只问一件事：程序最小能有多小？对 Meta-World 的 50 个任务还多问一句：一个程序包下全部，最小能有多小？

## 结果

![{N} 个任务，每个由 {LO} 到 {HI} 字节的程序完成]({HERO})

{table("zh")}
{SEEDS_ZH}这批题目没有任何智能体用过，评测规则写死在 [`common.py`](common.py) 里。最后一列只供参照，不是严格的对照实验：那些方法靠奖励或示范来学，有些是看图像的，有些数字出自环境的早期版本。出处见 [`results/baselines.json`](results/baselines.json)。各智能体自己在另一批题目上的结果在 [`results/agents/`](results/agents) 里；比如方螺母套方柱，那边是 {NUT['test_success']}/{NUT['test_n']}，这里是 {ver['rs-NutAssemblySquare']['success']}/{ver['rs-NutAssemblySquare']['n']}。

![每个任务的程序大小](assets/bytes_per_task.zh.png)

几个值得注意的地方：

- Meta-World 的 {len(MW)} 个任务，每个只要 {min(map(B, MW))} 到 {max(map(B, MW))} 字节，加起来 {sum(map(B, MW)):,} 字节。基准自带的手写策略一共 {sum(off.values()):,} 字节，是我们的 {sum(off.values()) / sum(map(B, MW)):.0f} 倍；如果按语法结构来数，不算变量名长短和注释，是 10 倍。它们那张表的最后一列是只练这一个任务时 SAC 和 PPO 里较好的成绩，是从 Meta-World 论文图 11 上量出来的近似值。锤钉子那个程序根本没碰锤子：判定只看钉子被推进去多少，程序就让夹爪直接撞上去。
- Fetch 滑冰球要求把冰球击出去，让它正好停在机械臂够不着的目标上，是 Fetch 四个任务里学习方法最吃力的一个（DDPG+HER 为 70.8%）。这里的程序是 {P("fetch-slide")}。
- PushT 只给 96×96 的图像和推杆坐标也能做：用传统的图像矩算出方块的位置和角度，不用网络，{B("pusht-pixels")} 字节，成功率 {P("pusht-pixels")}。看同样图像的 Diffusion Policy（LeRobot 官方模型）是 65.4%。
{RS_ZH}- Shadow 灵巧手的手内旋转，{B("hand-rotz")} 字节做到 {P("hand-rotz")}，219 字节的版本也有 {fr("hand-rotz", 219)}。学习方法公布的成绩是 99.3%。
{NEW_ZH}- {ONE_ZH}（见"大小与成功率"）。

## 一个程序，多个任务

这里要用一个文件解决一整组 Meta-World 任务：MT10 的十个，或者 MT50 的全部 50 个。题目有两个版本。

### 告诉它任务编号

这是基准的标准形式。多任务网络拿到的任务编号是一个独热向量，我们的程序拿到的是一个整数。分数是各任务成功率的平均，括号里是达到 90% 的任务数。

{suites("zh", True)}
我们的程序在每个任务上都跑了 500 局全新的题目。其余各行是论文里的数字，只供参照，出处和设定见 [`results/extra.json`](results/extra.json)。靠奖励训练的网络读的是同样的状态，但训练开始时对场景一无所知。

**{B("mt50-id")} 字节，MT50 的 {got(ver["mt50-id"], "zh")}**。所有任务用的是同一条规则：走到物体旁边，慢慢合爪，从手指张开的程度看出已经抓住，就去目标。那串字符是一张表，每个任务两个字符，一个管去物体的路，一个管去目标的路。同样的任务分开写成 50 个文件要 {sum(map(B, MW)):,} 字节。

```python
{src("mt50-id")}
```

### 不告诉它任务编号

这个版本不和训练出来的策略比较。它要回答的是：一个策略能压到多小，以及观测本身透露了多少关于任务的信息。

{suites("zh", False)}
**{SMALL["bytes"]} 字节**。推（push）的那个程序，一个字不改，能解决 50 个任务里的 {NS(SMALL)} 个。

```python
{code(SMALL["file"])}
```

**{B("mt10")} 字节，MT10 的十个任务全部解决**。手从上方靠近；手指停下不动了，就算抓住。

```python
{src("mt10")}
```

**{B("mt50")} 字节，MT50 的 {got(ver["mt50"], "zh")}**。程序记住第一眼看到的观测，用它算出该查表里的哪一行，主要看两个数：物体的高度和目标的高度。门把手、抽屉把手、桌上的圆饼高度各不相同，而且在大多数任务里每一局都一样，所以这两个高度相当于一张隐形的任务标签。这是仿真场景的特点，不代表程序理解了任务。没过线的是{missed(ver['mt50'], 'zh')}。要 50 个任务全部过线才算解决，所以排行榜上这条赛道还空着。

```python
{src("mt50")}
```

## 规则

1. 一个程序就是一个 Python 文件，里面定义 `play(obs)`，返回动作。大小按文件的字节数算，import 也算在内。文件按原样逐字节保存：`.gitattributes` 关掉了换行符转换，程序末尾也不带换行。
2. 只能用标准库。观测本身是 numpy 数组，所以它自带的运算符和方法不用 import 就能用。只有"PushT 看图像"这一项 import 了 numpy，这一行也计入字节。
3. 不用神经网络（指两层或更多层权重），不用示范。可以有一张搜索得到、和简单特征相乘的数字表，手内旋转就用了一张。常数可以在仿真里用任何办法搜出来，但要写在文件里，按字节计。
4. 大多数程序只依赖当前这一步的观测。有{ZHN[len(MEM)]}个会记住之前的东西：{MEM_ZH}。另外，不告诉任务编号的 MT50 程序记住了第一眼的观测。
5. 每个任务用哪个环境、给程序什么观测、一局多长、怎样算成功，都写死在 `common.py` 里，沿用各个基准自己论文的规定（Fetch 和 Shadow 手看最后一步，Meta-World 和 robosuite 看任意一步，PushT 用环境自己的结束条件，Adroit 要求达标超过 25 步（转笔 20 步），经典控制和人形机器人用公布的回报标准；单摆没有公布的标准，所以看最后一步时摆杆是否竖直且基本静止）。动作会被截到动作空间以内。程序报错的那一局算失败。
6. 智能体在 0 号开始的种子上开发。上面的表来自另外单独跑的 300000 到 300499 号种子，没有任何智能体用过它们。告诉任务编号的 MT50 程序有三版：第一版（292 字节）解决 47 个任务；第二版（302 字节）50 个全部解决，是正式条目；第三版（263 字节）让多个任务共用表里的一行，解决 49 个。每一版都只用开发种子修改，然后在从没用过的种子上只测一次（依次是 300000 到 300499、400000 到 400499、500000 到 500499）。第一版和第三版连同成绩保留在 `tasks/frontier/`。不告诉编号的 MT50 程序用的是最后那一批，也只测了一次。

程序读到的是仿真器的状态（夹爪、物体、目标的位置），和基于状态的学习基线拿到的低维输入一样。例外是看图像的那些：PushT 的图像版，和十个看相机图像的 Meta-World 任务。

## 全部程序

每个文件都在 [`tasks/`](tasks) 里。除了五个经典控制程序以外，每个程序在 [`tasks/readable/`](tasks/readable) 里都有一份带注释的易读版。[`check_readable.py`](check_readable.py) 会沿着真实的局逐步对比两个版本：一共对比了约 7.5 万步，动作完全一样，只有两个程序有不超过 4.4e-16 的舍入差别。
{programs("zh")}

## 大小与成功率

智能体把一路上经过的更粗糙的程序、以及一些更大的备选写法也留了下来，放在 [`tasks/frontier/`](tasks/frontier)，并且和主表用同一批全新题目重测过。每个任务的正式程序，是开发时成功率最高的程序里最短的一个；更短但仍过 90% 的，在排行榜上是纪录。

![同一个任务里，程序逐步变大时的成功率](assets/size_vs_success.zh.png)

{frontier("zh")}
Fetch 够点：{below("fetch-reach")} 字节是 {fr("fetch-reach", below("fetch-reach"))}，{B("fetch-reach")} 字节是 {P("fetch-reach")}。PushT：{below("pusht")} 字节是 {fr("pusht", below("pusht"))}，{B("pusht")} 字节是 {P("pusht")}。Meta-World 的关抽屉可以用一个根本不看观测的常数动作完成：`{src("mw-drawer-close")}`，{B("mw-drawer-close")} 字节，{P("mw-drawer-close")}。

这些程序离真正的最小值有多近，只在少数几项上知道。连续过山车和双节摆在一套明确的语法内穷举了所有更短的表达式，没有一个达标。Fetch 够点在一个简化的夹爪运动模型上搜索了 290 万个更短的表达式，没有一个超过 5%。其余各项都只是上界。

## PushT

PushT 是 Diffusion Policy 论文的招牌任务：用一个圆头推杆把 T 形块推到目标位姿，300 步之内盖住目标 95% 以上算成功。

![PushT：给方块位姿，以及给 96×96 图像和推杆坐标](assets/pusht.gif)

| 程序 | 输入 | 字节 | 成功率 |
|---|---|---:|---:|
| 本仓库 | 方块真实位姿 | {B("pusht")} | {P("pusht")} |
| 本仓库 | 96×96 图像和推杆坐标 | {B("pusht-pixels")} | {P("pusht-pixels")} |
| 智能体写的状态机（Xie、Chen、Goldberg，arXiv:2608.18227） | 方块真实位姿 | 未报告 | 100% |
| 智能体写的视觉控制器（同一篇） | 图像 | 未报告 | 97.2% |
| Pixel Code Policy，智能体根据示范写的程序（arXiv:2611.40331 的代码仓库） | 图像和推杆坐标 | 1,122 行 | 99.0% |
| Diffusion Policy，LeRobot 官方模型 | 图像和推杆坐标 | 神经网络 | 65.4% |
| VQ-BeT，LeRobot 官方模型 | 图像和推杆坐标 | 神经网络 | 63.8% |

最早证明"编程智能体写的程序、不带学习出来的策略，就能把 PushT 完全做成"的是 Xie、Chen 和 Goldberg。本仓库新增的是程序的大小，以及同样大小的图像版。图像版用颜色阈值找出方块的像素，以像素重心作位置，以三阶复数矩开立方作角度（误差中位数 {extra["pixel_estimation"]["position_median"]} 个场地单位、{extra["pixel_estimation"]["angle_median_deg"]:.2f} 度），然后用同一条五点规则。

还有第三个程序 [`pusht_hold.py`](tasks/extra/pusht_hold.py)，{extra["pusht_hold"]["bytes"]} 字节，推到位以后能把方块留在原地：不在第一次成功时结束，到第 300 步目标仍被盖住的，留出的 500 局里有 {extra["pusht_hold"]["covered_at_step_300"].split("/")[0]} 局。

## 哪些是新的，哪些不是

- 方法是翁家翌的 Heuristic Learning。本工作开始时，[社区汇总清单](https://github.com/lyra-one/awesome-heuristic-learning)里操作类的条目只有他的转笔策略（365 字节）和 Lixin Xu 报告的一个 103 字节手内旋转控制器。
- 不用训练出来的策略做成 PushT，是 Xie、Chen、Goldberg 先做的：给方块位姿是 100%，看图像是 97.2%。之后 [Pixel Code Policy](https://github.com/Jianghanxiao/PixelCodePolicy) 的作者用图像和推杆坐标做到了 99.0%。
- 翁家翌的仓库里有一个不带网络、控制 MuJoCo 人形机器人的程序，[AGenCode](https://arxiv.org/abs/2612.20951) 有手内旋转和人形机器人的程序。在"Meta-World 看相机图像"和 Adroit 这两项上，我们没有找到更早的无网络程序；HumanoidBench 上只找到用仿真器做规划的方法。
- Fetch、Meta-World、robosuite 上的手写脚本策略早就有，Meta-World 每个任务都自带一个。"这些任务能用手写规则解决"不是新发现。
- "整个解法一张截图就能看完"这种形式，来自 Miles Cranmer 的 154 字节 MNIST 分类器和翁家翌的 365 字节策略。
- 新的是这次测量。据我们所知，还没有人在同一套规则下，把这些任务各自最小的程序并排报告出来，并用留出的题目评测。

## 局限

翁家翌的文章里用一句话说了这种方法的局限：代码启发式"仍然可能过拟合到种子、环境细节或测试漏洞"，而精简代码、回归测试和多种子评测相当于"一种工程形式的正则化"。这里同样如此。这些程序只在仿真里开发和测试，读的是仿真器的状态（图像版读的是渲染出来的图），里面的常数是照着这些环境调的。表里的每个成功率都来自程序开发时没有用过的种子。

## 这些程序是怎么来的

程序由 Claude 编程智能体（Anthropic）写成：分三轮，一共 {len(extra["agent_cost"]["agents"])} 个智能体，每一类任务一个，各自在一台台式机的仿真器里独立工作两到五个小时。每个智能体先测动力学，写出能用的控制器，看失败的局，压缩程序，再测。另有一个负责统筹的智能体定规则、找出多任务程序、把所有程序在全新种子上重跑一遍，并根据结果文件生成这份报告。提出问题、选定任务、指挥方向的是人。各智能体自己的结果文件在 [`results/agents/`](results/agents)。

## 复现

```
pip install -r requirements.txt
python common.py pusht tasks/pusht.py 300000 300500 8      # 单个任务：任务名、程序、起始种子、结束种子、进程数
python common.py mt50-id tasks/mt50-id.py 400000 400500 8  # 一个程序跑 Meta-World 全部 50 个任务
python verify.py 8                                         # results/final.json 里的全部程序，用各自正式测试的种子
python verify.py 8 --frontier                              # tasks/frontier 里更粗糙的程序
python check_readable.py                                   # 易读版和短程序给出的动作是否相同
python report.py && python figures.py                      # 根据结果文件重新生成本文件和图
```

所用版本：Python 3.12，gymnasium 1.4.0，gymnasium-robotics 1.4.3，mujoco 3.3.0，gym-pusht 0.1.8，metaworld 3.1.2，robosuite 1.5.2，numpy 1.26。robosuite 的任务每个进程大约占 0.6 GB 内存，所以 `verify.py` 跑这几项时最多用 8 个进程。

## 排行榜

上面每个条目都只是上界。[排行榜]({PAGE}board.html)为每个任务保留能解决它的最小程序，以及所有提交过的其他程序，连同成功率和 95% 区间。

- 在 500 局全新题目上成功 90% 以上算解决。纪录属于解决了任务且字节数最少的程序；榜上另外保留 99% 和 100% 两档纪录。
- 榜上列了 {BOARD["tasks"]} 个任务，其中 {BOARD["solved"]} 个已解决，{BOARD["open"]} 个是空位，还没有达标的程序：不告诉任务编号的 MT50、更多的灵巧手任务、更多的 robosuite 任务、人形机器人跑步，以及 Gymnasium MuJoCo 的控制和行走任务。
- 其中四项是"一个程序解多个任务"的赛道：MT10 和 MT50，各分告诉和不告诉任务编号两种。在这里，每一个任务都要达标才算数。
- 提交方法：把一个文件放到 `entries/任务名/你的名字.py`，提一个 pull request。系统会自动检查文件并在练习题上试跑；合并之后，程序在 500 局题目上正式打分，这些题目的种子由合并提交的哈希值算出，事先没人能知道。细则见 [`CONTRIBUTING.md`](CONTRIBUTING.md)。
- 我们没有真机。[`CONTRIBUTING.md`](CONTRIBUTING.md) 里写好了真机条目的规则，第一个还空着。

## 变更

- 2026-12-31。第三轮：MT10 的十个任务看相机图像的版本，Adroit 五指手的四个任务，以及 HumanoidBench 里 H1 的站立和行走（机器人模型在第一次使用时下载，并核对哈希值）。
- 2026-12-31。第二轮：补齐 Meta-World 其余 40 个任务，以及 robosuite 的圆螺母和开门；推、抓放、抓罐子、堆积木、套方螺母都换成了更短的程序；手内旋转从 89.8% 提高到 {P("hand-rotz")}。新增"一个程序解多个任务"的赛道。Meta-World 的评测改为每个任务重复使用一个仿真器，`python common.py same` 可以验证每一局和全新环境完全一致。
- 2026-12-30。有三个程序的文件末尾带着一个换行符，去掉以后 PushT 是 257 字节，滑冰球 319，手内旋转 340。单摆没有公布的回报标准，原先用"每局回报不低于 -200"作成功标准，而用值迭代算出的控制器也只有约七成的局能达到，现在改为看最后一步时摆杆是否竖直且基本静止。新增了排行榜、提交程序的静态检查（`board.py`）和一批空位任务。
"""

if __name__ == "__main__":
    open(f"{R}/README.md", "w", encoding="utf8", newline="\n").write(EN)
    open(f"{R}/README.zh.md", "w", encoding="utf8", newline="\n").write(ZH)
    open(f"{R}/results/table.md", "w", encoding="utf8", newline="\n").write(detail())
    print(f"{N} tasks, {TOTAL} bytes in total, {LO} to {HI}, {TWEET} fit in a tweet; README.md {len(EN)} chars, README.zh.md {len(ZH)} chars")
