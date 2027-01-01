# Policy Golf 1.0: how many bytes does robotic intelligence need?

![One Python program of 340 bytes on the 14 tasks of OnTimeBench](assets/fourteen.gif)

Policy Golf is a benchmark in which the score of a robot task is the size in bytes of the smallest Python program that solves it without a neural network. Version 1.0 has 100 simulated tasks from ten families and five tracks in which one program has to solve a whole set of tasks.

- **One program of 340 bytes solves all 14 tasks of [OnTimeBench](https://github.com/ArrebolBlack/OnTimeBench)**, in which the target keeps moving while the policy computes, with 98.1% on the official test scenes. The best published network reaches 82.1%.
- **One program of 302 bytes solves all 50 tasks of [Meta-World](https://meta-world.github.io/) MT50**, with a mean success of 99.1%.
- **100 tasks are solved with 20 to 360 bytes each.** The smallest known solutions add up to 6,764 bytes.
- **Tasks with different names share most of their control logic.** One program of 51 bytes solves 22 of the 50 tasks of Meta-World without being told the task. The two joint programs are 86% and 62% smaller than separate programs.
- **Short programs show what a test checks.** Six of ten camera tasks are solved without reading the image, and the task hammer without the hammer.

So far all results are my own measurements, made with coding agents. There are very likely smaller or more accurate programs. Please use the benchmark and [submit yours](#submit-a-program).

[Leaderboard](https://tantansir.github.io/policy-golf/board.html) · [Page with replays](https://tantansir.github.io/policy-golf/) · [Paper](https://tantansir.github.io/policy-golf/paper/) ([PDF](paper/policy-golf.pdf)) · [All tasks and programs](results/table.md) · [中文版](README.zh.md)

## One program for a whole benchmark

### [OnTimeBench](https://github.com/ArrebolBlack/OnTimeBench)

A Panda arm has to act on something that moves: take an object from a belt, put a block into a turning tray, lead a ring along a wire, catch what falls off a ramp. The world keeps moving while the policy computes.

| Policy | Input | Size | Mean success, 1,400 official test scenes |
|---|---|---:|---:|
| **One Python program** | target pose, robot state | **340 bytes** | **98.1%** |
| FoveaWAM | camera images, robot state, target pose | 271.8 million parameters | 82.1% |
| PUMA | camera images, robot state | 4.5 billion parameters | 61.4% |
| π0.5 + target pose | camera images, robot state, target pose | 3.4 billion parameters | 58.7% |
| π0.5 | camera images, robot state | 3.4 billion parameters | 54.4% |
| DynamicVLA | camera images, robot state | 99.1 million parameters | 51.1% |
| OpenWAM-α | camera images, robot state | 6.0 billion parameters | 46.1% |
| DynamicWAM + target pose | camera images, robot state, target pose | 989.4 million parameters | 41.7% |
| ACT | camera images, robot state | 83.9 million parameters | 41.6% |
| DynamicWAM | camera images, robot state | 988.8 million parameters | 41.1% |
| Diffusion Policy | camera images, robot state | 288.7 million parameters | 31.9% |

The networks learned from 11,200 demonstrations. The program was written by coding agents with access to the simulator. The other rows are from the [paper of the benchmark](https://arxiv.org/abs/2611.31705).

```python
def play(o,i):x,y,z,a,b,c,d,f,_,X,Y,Z,_,_,S,*_,n=o;return([[(X-x)*1.2,(Y-y)*1.4+.005,w:=(n-41)/850/3**(q:=i>4),.06-c,d,(S+q*a)*i*i/20,w*(.5-q)]]*7+[[.0204,Y-y,b"PScZGO_dXH]OJ9PP"[int(n/6-i*9/4)%16]/440-z,0,0,0,n%89-6]]*2+[[X-x,0,.03//f-(t:=Y*125+34-3*(r:=i>11)>n)/20+Z**4*9,0,0,-r/4,t]]*4+[[*o[9:12]*[1+S/9,1,n/70%1]-o[:3],0,3*d,S+a,y]])[i]
```

### [Meta-World](https://meta-world.github.io/) MT50

![One Python program of 302 bytes on the 50 tasks of Meta-World](assets/fifty.gif)

The program reads the state of the simulator and is told the number of the task, as multi-task networks for this benchmark are. In brackets is the number of tasks that reach 90%.

| Policy | MT10 | MT50 | Ten weakest tasks of MT50 |
|---|---:|---:|---:|
| **105 bytes** | 99.4% (10/10) |  |  |
| **302 bytes** |  | 99.1% (50/50) | 95.8% |
| Multi-task SAC | 62.9% | 49.3% | 0% |
| CARE | 76% | 50.8% |  |
| PaCo | 85.4% | 57.3% | 0% |
| Soft Modularization | 84.9% | 65.8% | 0% |
| MOORE | 88.7% | 72.9% | 0% |
| ARS with LoRA | 99.5% | 83.2% | 29.3% |
| ARS, wide network |  | 88.9% |  |
| TOPPO | 97.2% | 90.9% | 56.5% |
| Evo-1 |  | 80.6% |  |
| Gato specialist |  | 96.6% | 89% |

Multi-task SAC, CARE, PaCo and MOORE were evaluated with episodes of 150 steps, the programs with 500. With 150 steps the wide network of ARS reaches 91.0% on MT50 and the program 71.6%. Sources are in [`results/extra.json`](results/extra.json).

```python
def play(o,i):s=b'~;g?G.G///3p;#*^Cg/3g//7"77"G773o3o#soC{7G/OG";77#C}}y/M/G3zC1|7Ccg?"CcGGI~OOy=O&CfCf%KfcGO=gRs=:[OS'[i::50];c=o[3]<sum(s)%17/42+.4;n=s[c];x,y,z=o[4-c*(7-14*(o[0]<.14<o[11])):][:3]-o[:3];A=n%4;return x*A*A+(i<c)-(i==39)/3,y*(A*A+n%5),z*(9-n%7)+(x*x+y*y)*(n&28)*2+(n%11-4)/7,n//32/20+c
```

A program of 362 bytes that is not told the task solves 49 of the 50 tasks, because the heights of the objects in the scene show which task it is. The ten tasks of MT10 take 105 bytes with the number and 108 without it.

## Single tasks

![100 tasks, each solved by a program of 20 to 360 bytes](assets/wall.gif)

| Family | Tasks | Bytes per task | Bytes together | Mean success | Lowest |
|---|---:|---:|---:|---:|---:|
| [Classic control](https://gymnasium.farama.org/environments/classic_control/) | 5 | 20 to 37 | 133 | 98.3% | 91.6% |
| [Fetch arm](https://robotics.farama.org/envs/fetch/) | 4 | 26 to 319 | 512 | 99% | 95.8% |
| [Meta-World](https://meta-world.github.io/) | 50 | 22 to 86 | 2,244 | 99.8% | 95.4% |
| [PushT](https://github.com/huggingface/gym-pusht) | 2 | 257 to 360 | 617 | 99.7% | 99.4% |
| [robosuite](https://robosuite.ai/) | 6 | 49 to 186 | 659 | 99.4% | 98.2% |
| [Meta-World from a camera](https://meta-world.github.io/) | 10 | 22 to 148 | 728 | 98.5% | 94.2% |
| [Shadow hand](https://robotics.farama.org/envs/shadow_dexterous_hand/) | 1 | 290 | 290 | 97.8% | 97.8% |
| [Adroit hand](https://robotics.farama.org/envs/adroit_hand/) | 4 | 71 to 209 | 500 | 98.8% | 96.6% |
| [Humanoid H1](https://humanoid-bench.github.io/) | 2 | 46 to 75 | 121 | 99.5% | 99.4% |
| [OnTimeBench](https://github.com/ArrebolBlack/OnTimeBench) | 14 | 50 to 86 | 911 | 99% | 96.6% |
| [RUABench, state version](https://github.com/RLinf/RUABench) | 2 | 101 to 253 | 354 | 97.1% | 95.8% |
| **All tasks** | 100 | 20 to 360 | 7,069 | 99.3% | 91.6% |

Success is counted on 500 episodes per task with seeds that were not used in development. [`results/table.md`](results/table.md) lists every task with published results of learning methods, the cruder programs found on the way, and every program with an explanation.

One file of 51 bytes solves both push and pick-place of Meta-World:

```python
play=lambda o:[*(o[4-7*(o[3]<.6):][:3]-o[:3])*9,.1]
```

The hand moves to the object at `o[4:7]`. Once the opening of the fingers `o[3]` shows that they hold it, the slice starts at index -3 and the hand moves to the goal. The constant `.1` closes the fingers slowly from the first step.

## Run a program

```
pip install -r requirements.txt
python common.py mw-push tasks/mw-push.py 300000 300500 8      # task, program, first seed, last seed, processes
python common.py mt50-id tasks/mt50-id.py 400000 400500 8      # one program on all 50 tasks of Meta-World
python verify.py 8                                             # every program on its official seeds

pip install -r requirements-ontime.txt                         # OnTimeBench, in an environment of its own
python ontime.py all tasks/otb.py 8 --test-set                 # one program on the 1,400 official test scenes
python ontime.py all tasks/otb.py 700000 700500 8 --test-like  # and on 500 new scenes of every task
```

## Submit a program

1. Write one file that defines `play(obs)` and save it as `entries/TASK/YOURNAME.py`. Seeds from 0 upwards are free for development.
2. Open a pull request. A workflow checks the file and runs practice episodes.
3. After the merge the program is scored on 500 episodes whose seeds are derived from the hash of the merge commit, so nobody can know them in advance.

The rules in short; [`CONTRIBUTING.md`](CONTRIBUTING.md) has all of them, including those for real robots.

- The size is the size of the file in bytes, imports included.
- No neural network, by which we mean two or more layers of weights, and no demonstrations. One table of numbers found by search is allowed, and all constants count.
- A task is solved at 90% success. The record is the smallest program that solves it. The board also keeps records at 99% and at 100%.
- The list of tasks is fixed ([`results/v1.json`](results/v1.json)), so results stay comparable. 15 further tasks are on the board as candidates for a later version.

## How the programs were found

Coding agents (Claude, Anthropic) wrote the programs with the method that Jiayi Weng calls [Heuristic Learning](https://github.com/Trinkle23897/learning-beyond-gradients): an agent edits a program against a fixed evaluator, and the program is the policy. An agent measures the dynamics of a task, writes a controller that works, looks at the failures and shortens the program. A separate agent fixed the protocol and ran every program once on the evaluation seeds. A person chose the question and the tasks and directed the work.

## Prior work

- Weng's [pen-spinning policy](https://github.com/Trinkle23897/beating-neural-nets/tree/main/unitree) of 365 bytes and his remark that "this method can indeed apply to any robotic task right now" started this project. A controller of 103 bytes for in-hand rotation by Lixin Xu is in the [community list](https://github.com/lyra-one/awesome-heuristic-learning).
- PushT was first solved by an agent-written program by Xie, Chen and Goldberg ([arXiv:2608.18227](https://arxiv.org/abs/2608.18227)), and [Pixel Code Policy](https://github.com/Jianghanxiao/PixelCodePolicy) reached 99.0% from the image.
- [AGenCode](https://arxiv.org/abs/2612.20951) has programs for in-hand rotation and for a humanoid, and Weng has one for the MuJoCo humanoid.
- Scripted policies for Fetch, Meta-World and robosuite have existed for years. The scripts of Meta-World take 91,793 bytes, the entries here 2,244.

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

```bibtex
@misc{tan2027policygolf,
  title  = {Policy Golf: How Many Bytes Does Robotic Intelligence Need?},
  author = {Tan, Kaizhen},
  year   = {2027},
  url    = {https://tantansir.github.io/policy-golf/paper/}
}
```

## Changes

- 2027-01-01. Version 1.0: a fixed list of 100 tasks and five tracks. New: one program for the 14 tasks of OnTimeBench, a program for each of them, and two tasks of RUABench.
- 2026-12-31. Meta-World from a camera, the Adroit hand, the humanoid H1, all 50 tasks of Meta-World, and the tracks for joint programs.
- 2026-12-30. First version with 26 tasks, and the leaderboard.
