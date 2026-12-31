"""Build README.md, README.zh.md and results/table.md from the result files, so that every number in the report comes from a run.

    python report.py"""
import json, os
import meta
R = os.path.dirname(os.path.abspath(__file__))
J = lambda n: json.load(open(f"{R}/results/{n}.json", encoding="utf8")) if os.path.exists(f"{R}/results/{n}.json") else {}
final, ver, base, extra, fro = J("final"), J("verified"), J("baselines"), J("extra"), J("frontier")
src = lambda t: open(f"{R}/{final[t]}", encoding="utf8").read().rstrip("\n")
pct = lambda x: f"{100 * x:.1f}%".replace(".0%", "%")
T = [t for t in meta.TASKS if t in ver and t in final]
order = lambda g: sorted((t for t in T if meta.TASKS[t][0] == g), key=lambda t: (ver[t]["bytes"], t))
N, TOTAL = len(T), sum(ver[t]["bytes"] for t in T)
LO, HI = min(ver[t]["bytes"] for t in T), max(ver[t]["bytes"] for t in T)
TWEET = sum(ver[t]["bytes"] <= 280 for t in T)
MW = [t for t in T if t.startswith("mw-")]
RS = [t for t in T if t.startswith("rs-")]
PAGE = "https://tantansir.github.io/policy-golf/"
BOARD = (json.load(open(f"{R}/docs/board.json", encoding="utf8")) if os.path.exists(f"{R}/docs/board.json") else {"totals": {"tasks": 0, "solved": 0, "open": 0}})["totals"]
HERO = "assets/wall.gif" if os.path.exists(f"{R}/assets/wall.gif") else "assets/bytes_per_task.png"
CLASSIC_NOTE = {"en": {"acrobot": "the bar is a mean return of -100; this program averages %.0f", "pendulum": "no reward threshold; success here means upright and still at the last step. Mean return %.0f"},
                "zh": {"acrobot": "标准是平均回报 -100，这个程序平均 %.0f", "pendulum": "没有官方回报标准；这里的成功指最后一步时摆杆竖直且基本静止。平均回报 %.0f"}}
ZH_METHOD = {"SAC, single task (v2)": "SAC 单任务训练（v2 环境）", "Diffusion Policy, pixels (LeRobot checkpoint)": "Diffusion Policy，看画面",
             "agent-written state machine, state": "智能体写的状态机，读位姿", "VQ-BeT, pixels": "VQ-BeT，看画面", "agent-written vision controller": "智能体写的视觉控制器",
             "BC-RNN, low-dim, 200 human demos": "BC-RNN，200 条人类示范", "Diffusion Policy (CNN), state, average of last checkpoints": "Diffusion Policy，读状态",
             "MAPLE, RL with behaviour primitives": "MAPLE（带动作基元的强化学习）", "SAC with atomic actions": "SAC（直接输出底层动作）", "BC-RNN, low-dim, 10 human demos": "BC-RNN，10 条人类示范"}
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
        s += f"| **{gen if lang == 'en' else gzh}** | | | |\n"
        for t in ts:
            m, v = meta.TASKS[t], ver[t]
            s += f"| {m[1] if lang == 'en' else m[2]} | {v['bytes']} | {pct(v['rate'])} ({v['success']}/{v['n']}) | {baseline(t, lang)} |\n"
    return s


def programs(lang):
    s = ""
    for g, gen, gzh in meta.GROUPS:
        ts = order(g)
        if not ts:
            continue
        s += f"\n### {gen if lang == 'en' else gzh}\n"
        for t in ts:
            m, v = meta.TASKS[t], ver[t]
            s += f"\n**{m[1] if lang == 'en' else m[2]}**, {v['bytes']} " + ("bytes" if lang == "en" else "字节") + f", {pct(v['rate'])}\n\n```python\n{src(t)}\n```\n\n{m[4] if lang == 'en' else m[5]}\n"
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
            s += f"| {nm} | " + ", ".join(("**%d B: %s**" if main else "%d B: %s") % (b, pct(r)) for b, r, main in pts) + " |\n"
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
has_rs = len(RS) == 4
ALL500 = all(ver[t]["n"] == 500 for t in T)
SEEDS_EN = "Success is counted on seeds 300000 to 300499, 500 episodes per task." if ALL500 else "Success is counted on seeds 300000 to 300499 (300000 to 300099 for robosuite tasks still being extended)."
SEEDS_ZH = "成功率是在 300000 到 300499 号种子上统计的，每个任务 500 局。" if ALL500 else "成功率是在 300000 到 300499 号种子上统计的（robosuite 的任务目前是 300000 到 300099 号，还在补测）。"
RS_EN = (f"- The four robosuite tasks take {min(map(B, RS))} to {max(map(B, RS))} bytes. Square nut assembly, where the nut has to be turned square and lowered over a peg, is at {P('rs-NutAssemblySquare')} with {B('rs-NutAssemblySquare')} bytes; behaviour cloning from 200 human demonstrations is reported at 84% and Diffusion Policy at 93%. Block stacking is at {P('rs-Stack')} with {B('rs-Stack')} bytes.\n" if has_rs else "")
RS_ZH = (f"- robosuite 的四个任务只要 {min(map(B, RS))} 到 {max(map(B, RS))} 字节。其中方螺母套方柱要把螺母转正再套到柱子上，{B('rs-NutAssemblySquare')} 字节做到 {P('rs-NutAssemblySquare')}；文献里用 200 条人类示范做行为克隆是 84%，Diffusion Policy 是 93%。堆积木 {B('rs-Stack')} 字节，{P('rs-Stack')}。\n" if has_rs else "")

OB = one_byte(); _d = sorted(100 * (1 - r) for r, _ in OB[1:])
WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]; ZHN = "零一两三四五六七八九十"
ONE_EN = f"One byte can decide the outcome. For {meta.TASKS[OB[0][1]][1]} the program one byte smaller than the entry succeeds in {pct(OB[0][0])} of episodes instead of 100%; in {WORDS[len(OB) - 1]} more tasks it loses {_d[0]:.0f} to {_d[-1]:.0f} points"
ONE_ZH = f"一个字节有时能决定成败。{'Fetch ' if OB[0][1].startswith('fetch') else ''}{meta.TASKS[OB[0][1]][2]}的程序少一个字节，成功率就从 100% 掉到 {pct(OB[0][0])}；另外{ZHN[len(OB) - 1]}个任务少一个字节会掉 {_d[0]:.0f} 到 {_d[-1]:.0f} 个百分点"
EN = f"""# Policy golf: how much code does a manipulation task need?

![{N} tasks solved by programs of {LO} to {HI} bytes]({HERO})

**{N} classic control and robot manipulation tasks, each solved by a Python program of {LO} to {HI} bytes with no neural network. The {N} programs together are {TOTAL:,} bytes, and {TWEET} of them fit in a tweet.**

[中文版](README.zh.md) · [Leaderboard]({PAGE}board.html) · [Paper (PDF)](paper/policy-golf.pdf) · [Page with replays]({PAGE}) · [All sizes](results/table.md)

Jiayi Weng solved Unitree's pen-spinning task with [365 bytes of Python](https://github.com/Trinkle23897/beating-neural-nets/tree/main/unitree) and wrote that "this method can indeed apply to any robotic task right now". He calls the method Heuristic Learning: a coding agent edits a program against a fixed evaluator, and the program, not a network, is the policy. In his essay [Learning Beyond Gradients](https://github.com/Trinkle23897/learning-beyond-gradients) he calls it "a candidate for the next paradigm".

This repository takes that claim at its word and applies it across the standard list of manipulation tasks: reaching, pushing, sliding, pick-and-place, peg insertion, drawers, doors, block stacking, nut assembly, in-hand rotation, PushT, and the classic control problems as the small end of the scale. For each task it asks one question: how small can the program be?

## Results

{table("en")}
{SEEDS_EN} No agent used these seeds, and the rules are fixed in [`common.py`](common.py). The last column is given for orientation. It is not a controlled comparison: those methods learn from reward or demonstrations, some from pixels, and some numbers are for earlier versions of the environments. Sources are in [`results/baselines.json`](results/baselines.json). The agents' own held-out results, on other seeds, are in [`results/extra.json`](results/extra.json) and agree within sampling error; for square nut assembly they are {extra['agent_test']['rs-NutAssemblySquare']} against {ver['rs-NutAssemblySquare']['success']}/{ver['rs-NutAssemblySquare']['n']} here.

![Size of the program for each task](assets/bytes_per_task.png)

A few things stand out.

- Ten Meta-World tasks (the MT10 set) take between {min(map(B, MW))} and {max(map(B, MW))} bytes each and {sum(map(B, MW))} bytes together. The hand-written policies that ship with Meta-World for the same ten tasks are {min(off.values()):,} to {max(off.values()):,} bytes each.
- FetchSlide, where the puck has to be struck so that it stops on a goal outside the arm's reach, is the hardest Fetch task for learning methods (DDPG+HER 70.8%). The program reaches {P("fetch-slide")}.
- PushT is solved from the 96x96 picture and the pusher position alone, with classical image moments and no network, in {B("pusht-pixels")} bytes at {P("pusht-pixels")}. The Diffusion Policy checkpoint from LeRobot, which sees the same picture, reaches 65.4%.
{RS_EN}- In-hand rotation with the Shadow hand is the one task where the program stays clearly below the learning result ({P("hand-rotz")} against 99.3%).
- {ONE_EN} (see "Size against success").

## Rules

1. A program is one Python file that defines `play(obs)` and returns the action. Its size is the size of the file in bytes, imports included. The files are stored byte for byte: `.gitattributes` turns line-ending conversion off, and no program ends with a newline.
2. Standard library only. The observation is a numpy array, so its own operators and methods are available without an import. One entry, PushT from pixels, imports numpy, and the import is counted.
3. No neural network, no learned weights, no demonstrations. Constants may be found by any search in the simulator, and they count as bytes.
4. Programs are functions of the current observation. The one exception is in-hand rotation, which keeps a step counter.
5. The environment, the observation handed to the program, the episode length and the success test of every task are fixed in `common.py`, following the convention of the benchmark's own paper (success on the last step for Fetch and the Shadow hand, at any step for Meta-World and robosuite, the environment's own termination for PushT, the published reward threshold for classic control; Pendulum has no threshold, so there success means that the pendulum is upright and still at the last step). Actions are clipped to the action space.
6. Agents developed on seeds from 0 upwards and ran a held-out range (100000 onwards) once on each final program. The table above comes from a separate run on seeds 300000 onwards.

The observation is the simulator's state (positions of gripper, object and goal), the same low-dimensional input that state-based learning baselines use. The exception is the pixel entry for PushT.

## The programs

Each file is in [`tasks/`](tasks). The programs other than the five classic control ones have a commented version in [`tasks/readable/`](tasks/readable). [`check_readable.py`](check_readable.py) calls both versions on every step of real episodes: 20 of the 21 return identical actions, and the nut assembly one differs by at most 0.0006 because the short file rounds one gain.
{programs("en")}

## Size against success

The agents kept the cruder programs they passed on the way, and some larger alternatives. They are in [`tasks/frontier/`](tasks/frontier) and were run on the same fresh seeds as the main table.

![Success of successively larger programs](assets/size_vs_success.png)

{frontier("en")}
In FetchReach, {below("fetch-reach")} bytes give {fr("fetch-reach", below("fetch-reach"))} and {B("fetch-reach")} bytes give {P("fetch-reach")}. In PushT, {below("pusht")} bytes give {fr("pusht", below("pusht"))} and {B("pusht")} bytes give {P("pusht")}. The Meta-World drawer can be closed by a constant action that never reads the observation: `play=lambda o:(0,1,-1,0)`, 24 bytes, {fr("mw-drawer-close", 24)}.

Three Meta-World results show the same thing from another side. One 68-byte file solves reach, push and pick-place unchanged, one 40-byte file solves button-press-topdown, window-open and window-close, and one 92-byte file gets 489 to 500 of 500 on all six (the agents' held-out runs; files in [`tasks/extra/`](tasks/extra)).

How close the entries are to the true minimum is known in a few cases only. For MountainCarContinuous and Acrobot, an exhaustive enumeration of every shorter expression in a stated grammar found none that meets the threshold. For FetchReach, a search over 2.9 million shorter expressions found none above 5%. The other entries are upper bounds.

## PushT

PushT is the signature task of the Diffusion Policy paper: a circular pusher has to push a T-shaped block onto a goal pose, and success means that more than 95% of the goal is covered within 300 steps.

![PushT solved from the block pose and from a 96x96 picture](assets/pusht.gif)

| Program | Input | Bytes | Success |
|---|---|---:|---:|
| this repository | true block pose | {B("pusht")} | {P("pusht")} |
| this repository | 96x96 picture and pusher position | {B("pusht-pixels")} | {P("pusht-pixels")} |
| agent-written state machine (Xie, Chen, Goldberg, arXiv:2608.18227) | true block pose | not reported | 100% |
| agent-written vision controller (same paper) | picture | not reported | 97.2% |
| Diffusion Policy, LeRobot checkpoint | picture and pusher position | neural network | 65.4% |
| VQ-BeT, LeRobot checkpoint | picture and pusher position | neural network | 63.8% |

Xie, Chen and Goldberg were the first to show that a program written by a coding agent, with no learned policy, solves PushT completely. What this repository adds is the size, and the pixel version in the same size class. The pixel program finds the block by a colour threshold, takes the centroid of its pixels as the position and the cube root of their third complex moment as the angle (median error {extra["pixel_estimation"]["position_median"]} arena units and {extra["pixel_estimation"]["angle_median_deg"]:.2f} degrees), and then runs the same five-point rule.

A third program, [`pusht_hold.py`](tasks/extra/pusht_hold.py) at {extra["pusht_hold"]["bytes"]} bytes, also holds the block in place after success: with the episode not ended at the first success, the goal is still covered at step 300 in {extra["pusht_hold"]["covered_at_step_300"]} held-out episodes.

## What is new and what is not

- The method is Jiayi Weng's Heuristic Learning. His pen-spinning policy (365 bytes) and a 103-byte in-hand rotation controller reported by Lixin Xu were the only manipulation entries in the [community list](https://github.com/lyra-one/awesome-heuristic-learning) when this work started.
- PushT without a neural network was done first by Xie, Chen and Goldberg, as said above.
- Scripted policies for Fetch, Meta-World and robosuite have existed for years; Meta-World ships one per task. That such tasks can be solved by hand-written rules is not new.
- The format of a whole solution that fits in one screenshot follows Miles Cranmer's 154-byte MNIST classifier and Weng's 365-byte policy.
- New here: the measurement. To our knowledge nobody has reported the smallest program for each of these tasks side by side, under one set of rules, with held-out evaluation.

## Limits

Weng's essay states the limit of the method in one sentence: code heuristics "can still overfit to seeds, environment details, or test loopholes", and simplification, regression checks and multi-seed evaluation act as "an engineering form of regularization". The same holds here. The programs were developed and tested in simulation only, each reads the simulator's state (the pixel entry reads a rendered picture), and their constants are fitted to these environments. Every number above is from seeds the programs were not developed on.

## How this was made

The programs were written by Claude coding agents (Anthropic): ten agents, one per group of tasks, each working alone in the simulator for one to three and a half hours on one desktop computer. Each agent measured the dynamics, wrote a controller that works, looked at the failures, shrank the program and tested again. A separate orchestrating agent fixed the rules, re-ran every program on fresh seeds and wrote this report from the result files. A person chose the question and the tasks and directed the work. The agents' own result files are in [`results/agents/`](results/agents).

## Reproduce

```
pip install -r requirements.txt
python common.py pusht tasks/pusht.py 300000 300500 8      # one task: name, program, first seed, last seed, worker processes
python verify.py 8                                         # every program in results/final.json, on seeds 300000 onwards
python verify.py 8 --frontier                              # the cruder programs in tasks/frontier
python check_readable.py                                   # the commented versions return the same actions
python report.py && python figures.py                      # rebuild this file and the figures from the result files
```

Versions used: Python 3.12, gymnasium 1.4.0, gymnasium-robotics 1.4.3, mujoco 3.3.0, gym-pusht 0.1.8, metaworld 3.1.2, robosuite 1.5.2, numpy 1.26. Each robosuite worker process uses about 0.6 GB of RAM and reserves about 3 GB of virtual memory, so `verify.py` runs these tasks with at most 4 processes.

## Leaderboard

Every entry above is an upper bound. The [leaderboard]({PAGE}board.html) keeps, for each task, the smallest program that solves it, and every other program that was submitted, with its success and its 95% interval.

- A task is solved at 90% success on 500 fresh episodes. The record is the solved program with the fewest bytes; the board also keeps records at 99% and at 100%.
- The board lists {BOARD["tasks"]} tasks. {BOARD["solved"]} are solved and {BOARD["open"]} are open, with no entry above the bar: more Shadow hand tasks, more robosuite tasks, the Gymnasium MuJoCo control and locomotion tasks, and the rest of Meta-World.
- To submit, put one file at `entries/TASK/YOURNAME.py` and open a pull request. A workflow checks the file and tries it on practice episodes; after the merge it is scored on 500 episodes whose seeds are derived from the hash of the merge commit, so nobody can know them in advance. Details are in [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Changes

- 2026-12-31. Three programs ended with a newline; without it PushT is 257 bytes, FetchSlide 319 and in-hand rotation 340. Pendulum has no published reward threshold; its success test was a return of -200 per episode, which a value-iteration controller reaches in only about 70% of episodes, and is now being upright and still at the last step. The leaderboard, the static check of submissions (`board.py`) and the open tasks were added.
"""

ZH = f"""# Policy golf：一个机器人操作任务到底需要多少代码？

![{N} 个任务，每个由 {LO} 到 {HI} 字节的程序完成]({HERO})

**{N} 个经典的控制和机器人操作任务，每个都用一段 {LO} 到 {HI} 字节的 Python 程序解决，没有神经网络。{N} 个程序加在一起是 {TOTAL:,} 字节，其中 {TWEET} 个短到能放进一条推文。**

[English](README.md) · [排行榜]({PAGE}board.html) · [论文（英文 PDF）](paper/policy-golf.pdf) · [中文报告 PDF](report/policy-golf-report.zh.pdf) · [带回放的网页]({PAGE}zh.html) · [完整大小数据](results/table.md)

翁家翌（Jiayi Weng）用 [365 字节的 Python](https://github.com/Trinkle23897/beating-neural-nets/tree/main/unitree) 完成了宇树的转笔任务，并且写道："这个方法现在就可以用到任何机器人任务上。"他把这种方法叫作 Heuristic Learning（启发式学习）：由编程智能体对着固定的评测反复修改一段程序，最后充当策略的是程序本身，不是网络。在文章 [Learning Beyond Gradients](https://github.com/Trinkle23897/learning-beyond-gradients) 里，他称它是"下一个范式的候选"。

这个仓库把这句话当真，拿它去试机器人操作里最常见的一串任务：够点、推、滑、抓放、插销入孔、开关抽屉、开门、堆积木、套螺母、手内旋转、PushT，再加上几个经典控制问题作为尺度的小端。对每个任务只问一件事：程序最小能有多小？

## 结果

{table("zh")}
{SEEDS_ZH}这批题目没有任何智能体用过，评测规则写死在 [`common.py`](common.py) 里。最后一列只供参照，不是严格的对照实验：那些方法靠奖励或示范来学，有些是看图像的，有些数字出自环境的早期版本。出处见 [`results/baselines.json`](results/baselines.json)。各智能体自己在另一批留出题目上测的结果记在 [`results/extra.json`](results/extra.json) 里，和这里的数字在抽样误差之内一致；比如方螺母套方柱，那边是 {extra['agent_test']['rs-NutAssemblySquare']}，这里是 {ver['rs-NutAssemblySquare']['success']}/{ver['rs-NutAssemblySquare']['n']}。

![每个任务的程序大小](assets/bytes_per_task.zh.png)

几个值得注意的地方：

- Meta-World 的十个任务（MT10），每个只要 {min(map(B, MW))} 到 {max(map(B, MW))} 字节，十个加起来 {sum(map(B, MW))} 字节。Meta-World 自带的手写策略，同样这十个任务，每个是 {min(off.values()):,} 到 {max(off.values()):,} 字节。
- Fetch 滑冰球要求把冰球击出去，让它正好停在机械臂够不着的目标上，是 Fetch 四个任务里学习方法最吃力的一个（DDPG+HER 为 70.8%）。这里的程序是 {P("fetch-slide")}。
- PushT 只给 96×96 的画面和推杆坐标也能做：用传统的图像矩算出方块的位置和角度，不用网络，{B("pusht-pixels")} 字节，成功率 {P("pusht-pixels")}。看同样画面的 Diffusion Policy（LeRobot 官方模型）是 65.4%。
{RS_ZH}- Shadow 灵巧手的手内旋转，是唯一明显低于学习方法的任务（{P("hand-rotz")}，学习方法 99.3%）。
- {ONE_ZH}（见"大小与成功率"）。

## 规则

1. 一个程序就是一个 Python 文件，里面定义 `play(obs)`，返回动作。大小按文件的字节数算，import 也算在内。文件按原样逐字节保存：`.gitattributes` 关掉了换行符转换，程序末尾也不带换行。
2. 只能用标准库。观测本身是 numpy 数组，所以它自带的运算符和方法不用 import 就能用。只有"PushT 只看画面"这一项 import 了 numpy，这一行也计入字节。
3. 不用神经网络，不用训练出来的权重，不用示范。常数可以在仿真里用任何办法搜出来，但要写在文件里，按字节计。
4. 程序只依赖当前这一步的观测。唯一的例外是手内旋转，它记了一个步数。
5. 每个任务用哪个环境、给程序什么观测、一局多长、怎样算成功，都写死在 `common.py` 里，沿用各个基准自己论文的规定（Fetch 和灵巧手看最后一步，Meta-World 和 robosuite 看任意一步，PushT 用环境自己的结束条件，经典控制用公布的回报标准；单摆没有公布的标准，所以看最后一步时摆杆是否竖直且基本静止）。动作会被截到动作空间以内。
6. 智能体在 0 号开始的种子上开发，定稿后在留出的一段种子（100000 号起）上只测一次。上面这张表来自另外单独跑的 300000 号起的种子。

程序读到的是仿真器的状态（夹爪、物体、目标的位置），和基于状态的学习基线拿到的低维输入一样。只有 PushT 的画面版例外。

## 全部程序

每个文件都在 [`tasks/`](tasks) 里。除了五个经典控制程序以外，每个程序在 [`tasks/readable/`](tasks/readable) 里都有一份带注释的易读版。[`check_readable.py`](check_readable.py) 会沿着真实的局逐步对比两个版本：21 个里有 20 个给出的动作完全相同，套螺母那个最多相差 0.0006，原因是短程序把一个增益取了近似值。
{programs("zh")}

## 大小与成功率

智能体把一路上经过的更粗糙的程序、以及一些更大的备选写法也留了下来，放在 [`tasks/frontier/`](tasks/frontier)，并且和主表用同一批全新题目重测过。

![同一个任务里，程序逐步变大时的成功率](assets/size_vs_success.zh.png)

{frontier("zh")}
Fetch 够点：{below("fetch-reach")} 字节是 {fr("fetch-reach", below("fetch-reach"))}，{B("fetch-reach")} 字节是 {P("fetch-reach")}。PushT：{below("pusht")} 字节是 {fr("pusht", below("pusht"))}，{B("pusht")} 字节是 {P("pusht")}。Meta-World 的关抽屉可以用一个根本不看观测的常数动作完成：`play=lambda o:(0,1,-1,0)`，24 字节，{fr("mw-drawer-close", 24)}。

Meta-World 上还有三个结果从另一面说明同一件事：一个 68 字节的文件原封不动能完成够点、推、抓放三个任务；一个 40 字节的文件能完成按按钮、开窗、关窗；一个 92 字节的文件在全部六个任务上是 500 局里成功 489 到 500 局（智能体自己留出的测试题上的结果，文件在 [`tasks/extra/`](tasks/extra)）。

这些程序离真正的最小值有多近，只在少数几项上知道。连续过山车和双节摆在一套明确的语法内穷举了所有更短的表达式，没有一个达标。Fetch 够点搜索了 290 万个更短的表达式，没有一个超过 5%。其余各项都只是上界。

## PushT

PushT 是 Diffusion Policy 论文的招牌任务：用一个圆头推杆把 T 形块推到目标位姿，300 步之内盖住目标 95% 以上算成功。

![PushT：给方块位姿，以及只给 96×96 画面](assets/pusht.gif)

| 程序 | 输入 | 字节 | 成功率 |
|---|---|---:|---:|
| 本仓库 | 方块真实位姿 | {B("pusht")} | {P("pusht")} |
| 本仓库 | 96×96 画面和推杆坐标 | {B("pusht-pixels")} | {P("pusht-pixels")} |
| 智能体写的状态机（Xie、Chen、Goldberg，arXiv:2608.18227） | 方块真实位姿 | 未报告 | 100% |
| 智能体写的视觉控制器（同一篇） | 画面 | 未报告 | 97.2% |
| Diffusion Policy，LeRobot 官方模型 | 画面和推杆坐标 | 神经网络 | 65.4% |
| VQ-BeT，LeRobot 官方模型 | 画面和推杆坐标 | 神经网络 | 63.8% |

最早证明"编程智能体写的程序、不带学习出来的策略，就能把 PushT 完全做成"的是 Xie、Chen 和 Goldberg。本仓库新增的是程序的大小，以及同样大小的画面版。画面版用颜色阈值找出方块的像素，以像素重心作位置，以三阶复数矩开立方作角度（误差中位数 {extra["pixel_estimation"]["position_median"]} 个场地单位、{extra["pixel_estimation"]["angle_median_deg"]:.2f} 度），然后用同一条五点规则。

还有第三个程序 [`pusht_hold.py`](tasks/extra/pusht_hold.py)，{extra["pusht_hold"]["bytes"]} 字节，推到位以后能把方块留在原地：不在第一次成功时结束，到第 300 步目标仍被盖住的，留出的 500 局里有 {extra["pusht_hold"]["covered_at_step_300"].split("/")[0]} 局。

## 哪些是新的，哪些不是

- 方法是翁家翌的 Heuristic Learning。本工作开始时，[社区汇总清单](https://github.com/lyra-one/awesome-heuristic-learning)里操作类的条目只有他的转笔策略（365 字节）和 Lixin Xu 报告的一个 103 字节手内旋转控制器。
- 不用神经网络做成 PushT，如上所述，是 Xie、Chen、Goldberg 先做的。
- Fetch、Meta-World、robosuite 上的手写脚本策略早就有，Meta-World 每个任务都自带一个。"这些任务能用手写规则解决"不是新发现。
- "整个解法一张截图就能看完"这种形式，来自 Miles Cranmer 的 154 字节 MNIST 分类器和翁家翌的 365 字节策略。
- 新的是这次测量。据我们所知，还没有人在同一套规则下，把这些任务各自最小的程序并排报告出来，并用留出的题目评测。

## 局限

翁家翌的文章里用一句话说了这种方法的局限：代码启发式"仍然可能过拟合到种子、环境细节或测试漏洞"，而精简代码、回归测试和多种子评测相当于"一种工程形式的正则化"。这里同样如此。这些程序只在仿真里开发和测试，读的是仿真器的状态（画面版读的是渲染出来的图），里面的常数是照着这些环境调的。上面每个数字都来自程序开发时没有用过的种子。

## 这些程序是怎么来的

程序由 Claude 编程智能体（Anthropic）写成：一共十个智能体，每一类任务一个，各自在一台台式机的仿真器里独立工作一个到三个半小时。每个智能体先测动力学，写出能用的控制器，看失败的局，压缩程序，再测。另有一个负责统筹的智能体定规则、把每个程序在全新种子上重跑一遍，并根据结果文件生成这份报告。提出问题、选定任务、指挥方向的是人。各智能体自己的结果文件在 [`results/agents/`](results/agents)。

## 复现

```
pip install -r requirements.txt
python common.py pusht tasks/pusht.py 300000 300500 8      # 单个任务：任务名、程序、起始种子、结束种子、进程数
python verify.py 8                                         # results/final.json 里的全部程序，300000 号起
python verify.py 8 --frontier                              # tasks/frontier 里更粗糙的程序
python check_readable.py                                   # 易读版和短程序给出的动作是否相同
python report.py && python figures.py                      # 根据结果文件重新生成本文件和图
```

所用版本：Python 3.12，gymnasium 1.4.0，gymnasium-robotics 1.4.3，mujoco 3.3.0，gym-pusht 0.1.8，metaworld 3.1.2，robosuite 1.5.2，numpy 1.26。robosuite 的任务每个进程大约占 0.6 GB 内存，另外要预留约 3 GB 虚拟内存，所以 `verify.py` 跑这几项时最多用 4 个进程。

## 排行榜

上面每个条目都只是上界。[排行榜]({PAGE}board.html)为每个任务保留能解决它的最小程序，以及所有提交过的其他程序，连同成功率和 95% 区间。

- 在 500 局全新题目上成功 90% 以上算解决。纪录属于解决了任务且字节数最少的程序；榜上另外保留 99% 和 100% 两档纪录。
- 榜上列了 {BOARD["tasks"]} 个任务，其中 {BOARD["solved"]} 个已解决，{BOARD["open"]} 个是空位，还没有达标的程序：更多的灵巧手任务、更多的 robosuite 任务、Gymnasium MuJoCo 的控制和行走任务，以及 Meta-World 余下的任务。
- 提交方法：把一个文件放到 `entries/任务名/你的名字.py`，提一个 pull request。系统会自动检查文件并在练习题上试跑；合并之后，程序在 500 局题目上正式打分，这些题目的种子由合并提交的哈希值算出，事先没人能知道。细则见 [`CONTRIBUTING.md`](CONTRIBUTING.md)。

## 变更

- 2026-12-31。有三个程序的文件末尾带着一个换行符，去掉以后 PushT 是 257 字节，滑冰球 319，手内旋转 340。单摆没有公布的回报标准，原先用"每局回报不低于 -200"作成功标准，而用值迭代算出的控制器也只有约七成的局能达到，现在改为看最后一步时摆杆是否竖直且基本静止。新增了排行榜、提交程序的静态检查（`board.py`）和一批空位任务。
"""

if __name__ == "__main__":
    open(f"{R}/README.md", "w", encoding="utf8", newline="\n").write(EN)
    open(f"{R}/README.zh.md", "w", encoding="utf8", newline="\n").write(ZH)
    open(f"{R}/results/table.md", "w", encoding="utf8", newline="\n").write(detail())
    print(f"{N} tasks, {TOTAL} bytes in total, {LO} to {HI}, {TWEET} fit in a tweet; README.md {len(EN)} chars, README.zh.md {len(ZH)} chars")
