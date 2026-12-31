# Policy golf: how many bytes does robotic intelligence need?

![One Python program of 302 bytes at work on all 50 tasks of MT50 at the same time](assets/fifty.gif)

**One Python program of 302 bytes solves all 50 tasks of Meta-World's MT50, with an average success of 99.1%. It reads the simulator state and the number of the task, as the multi-task networks for this benchmark do, and it uses no neural network and no demonstrations.** Measured one by one, 84 control, manipulation and humanoid tasks take programs of 20 to 439 bytes, 6,034 bytes together. On 500 fresh episodes per task 61 of these programs never failed.

[中文版](README.zh.md) · [Leaderboard](https://tantansir.github.io/policy-golf/board.html) · [Paper (PDF)](paper/policy-golf.pdf) · [Page with replays](https://tantansir.github.io/policy-golf/) · [All sizes](results/table.md)

Jiayi Weng solved Unitree's pen-spinning task with [365 bytes of Python](https://github.com/Trinkle23897/beating-neural-nets/tree/main/unitree) and wrote that "this method can indeed apply to any robotic task right now". He calls the method Heuristic Learning: a coding agent edits a program against a fixed evaluator, and the program, not a network, is the policy. In his essay [Learning Beyond Gradients](https://github.com/Trinkle23897/learning-beyond-gradients) he calls it "a candidate for the next paradigm".

This repository takes that claim at its word and applies it across the standard list of manipulation tasks: reaching, pushing, sliding, pick-and-place, peg insertion, drawers, doors, block stacking, nut assembly, in-hand rotation, PushT, and the classic control problems as the small end of the scale. Ten of the tasks are also solved from a camera image, and the list goes on to a hand with five fingers and a humanoid. For each task it asks one question: how small can the program be? For the 50 tasks of Meta-World it also asks how small one program for all of them can be.

## Results

![84 tasks, each solved by a program of 20 to 439 bytes](assets/wall.gif)

| Task | Bytes | Success on fresh episodes | Published result of a learning method |
|---|---:|---:|---|
| **Classic control (Gymnasium)** | | | |
| MountainCarContinuous | 20 | 100% (500/500) | reaches the environment's published reward threshold |
| Acrobot | 22 | 91.6% (458/500) | the bar is a mean return of -100; this program averages -84 |
| CartPole | 25 | 100% (500/500) | reaches the environment's published reward threshold |
| Pendulum swing-up | 29 | 100% (500/500) | no reward threshold; success here means upright and still at the last step. Mean return -165 |
| MountainCar | 37 | 100% (500/500) | reaches the environment's published reward threshold |
| **Fetch arm (Gymnasium-Robotics v4)** | | | |
| FetchReach | 26 | 100% (500/500) | DDPG+HER 100% |
| FetchPickAndPlace | 66 | 100% (500/500) | DDPG+HER 92.6% |
| FetchPush | 101 | 100% (500/500) | DDPG+HER 99.7% |
| FetchSlide | 319 | 95.8% (479/500) | DDPG+HER 70.8% |
| **Meta-World from a camera** | | | |
| drawer-close (camera) | 22 | 100% (500/500) | Masked World Models 100%; DreamerV3 93%; DrQ-v2 100% |
| door-open (camera) | 42 | 100% (500/500) | Masked World Models 100%; DreamerV3 100%; DrQ-v2 97% |
| window-close (camera) | 43 | 100% (500/500) | Masked World Models 100%; DreamerV3 100%; DrQ-v2 100% |
| window-open (camera) | 45 | 100% (500/500) | Masked World Models 100%; DreamerV3 100%; DrQ-v2 97% |
| button-press-topdown (camera) | 57 | 94.2% (471/500) | Masked World Models 100%; DreamerV3 100%; DrQ-v2 100% |
| reach (camera) | 57 | 99% (495/500) | Masked World Models 96%; DreamerV3 87%; DrQ-v2 73% |
| drawer-open (camera) | 66 | 100% (500/500) | Masked World Models 100%; DreamerV3 67%; DrQ-v2 33% |
| push (camera) | 106 | 97.2% (486/500) | Masked World Models 98%; DreamerV3 26%; DrQ-v2 93% |
| peg-insert-side (camera) | 142 | 98.6% (493/500) | Masked World Models 98%; DreamerV3 100%; DrQ-v2 100% |
| pick-place (camera) | 148 | 96% (480/500) | MENTOR 98.8%; Masked World Models 94%; DreamerV3 67%; DrQ-v2 67% |
| **PushT (gym-pusht)** | | | |
| PushT, block pose given | 257 | 100% (500/500) | Diffusion Policy, pixels (LeRobot checkpoint) 65.4%; agent-written state machine, state 100% |
| PushT, image and pusher position | 360 | 99.4% (497/500) | Diffusion Policy, pixels (LeRobot checkpoint) 65.4%; VQ-BeT, pixels 63.8%; agent-written vision controller 97.2% |
| **robosuite with the Panda arm** | | | |
| Lift | 49 | 100% (500/500) | BC-RNN, 200 human demos 100%; MAPLE 100%; SAC, atomic actions 98% |
| Door | 75 | 99.6% (498/500) | MAPLE 100%; SAC, atomic actions 0% |
| PickPlaceCan | 95 | 98.4% (492/500) | BC-RNN, 200 human demos 100%; MAPLE 95%; SAC, atomic actions 0% |
| Stack | 125 | 100% (500/500) | MAPLE 98%; SAC, atomic actions 38%; BC-RNN, 10 human demos 38.7% |
| NutAssemblyRound | 129 | 100% (500/500) | MAPLE 99%; SAC, atomic actions 0% |
| NutAssemblySquare | 186 | 98.2% (491/500) | BC-RNN, 200 human demos 84%; Diffusion Policy, state 93% |
| **Dexterous hands: Shadow and Adroit (Gymnasium-Robotics)** | | | |
| Adroit hammer | 71 | 100% (500/500) | H-InDex, 25 demonstrations 100%; DAPG, 25 demonstrations 98.5%; VRL3, 25 demonstrations 97% |
| Adroit door | 78 | 99.4% (497/500) | MVP features, DAPG, 25 demonstrations 100%; DAPG, 25 demonstrations 99.3%; VRL3, 25 demonstrations 98%; H-InDex, 25 demonstrations 96% |
| Adroit relocate | 142 | 99.4% (497/500) | VRL3, 25 demonstrations 97%; DAPG, 25 demonstrations 93.7% |
| In-hand rotation about z | 290 | 97.8% (489/500) | DDPG+HER 99.3% |
| Adroit pen | 439 | 92.2% (461/500) | DAPG, 25 demonstrations 97%; VRL3, 25 demonstrations 92%; H-InDex, 25 demonstrations 90% |
| **Humanoid: Unitree H1 (HumanoidBench)** | | | |
| H1 stand | 46 | 99.6% (498/500) | reaches the environment's published reward threshold |
| H1 walk | 75 | 99.4% (497/500) | reaches the environment's published reward threshold |

<details open><summary><b>The 50 tasks of Meta-World v3</b>: 2,244 bytes together; the scripted policies shipped with the benchmark take 91,793</summary>

| Task | Bytes | Success | Shipped script, bytes | RL trained on this task alone |
|---|---:|---:|---:|---:|
| door-close | 22 | 100% (500/500) | 1,970 | 100% |
| drawer-close | 22 | 100% (500/500) | 1,803 | 100% |
| button-press-wall | 24 | 100% (500/500) | 1,972 | 100% |
| coffee-button | 24 | 100% (500/500) | 1,358 | 100% |
| hammer | 24 | 100% (500/500) | 2,417 | 100% |
| handle-press | 26 | 100% (500/500) | 1,335 | 100% |
| button-press | 27 | 100% (500/500) | 1,792 | 100% |
| faucet-open | 27 | 100% (500/500) | 1,425 | 100% |
| faucet-close | 28 | 100% (500/500) | 1,427 | 100% |
| window-close | 28 | 100% (500/500) | 1,414 | 100% |
| plate-slide | 29 | 100% (500/500) | 1,529 | 100% |
| button-press-topdown | 30 | 100% (500/500) | 1,286 | 100% |
| button-press-topdown-wall | 30 | 100% (500/500) | 1,321 | 100% |
| handle-press-side | 30 | 100% (500/500) | 1,308 | 100% |
| plate-slide-back-side | 31 | 100% (500/500) | 1,420 | 100% |
| plate-slide-side | 31 | 100% (500/500) | 1,645 | 100% |
| reach | 31 | 100% (500/500) | 903 | 100% |
| window-open | 31 | 100% (500/500) | 1,416 | 100% |
| door-lock | 33 | 100% (500/500) | 1,499 | 100% |
| door-unlock | 33 | 100% (500/500) | 1,394 | 100% |
| lever-pull | 33 | 100% (500/500) | 1,411 | 100% |
| drawer-open | 35 | 100% (500/500) | 1,767 | 100% |
| plate-slide-back | 35 | 100% (500/500) | 1,594 | 100% |
| dial-turn | 38 | 100% (500/500) | 1,382 | 100% |
| handle-pull | 40 | 100% (500/500) | 1,465 | 100% |
| reach-wall | 40 | 100% (500/500) | 1,423 | 100% |
| door-open | 43 | 100% (500/500) | 1,574 | 100% |
| handle-pull-side | 44 | 100% (500/500) | 1,726 | 100% |
| sweep | 46 | 100% (500/500) | 1,927 | 100% |
| stick-push | 47 | 100% (500/500) | 2,384 | 73.3% |
| peg-unplug-side | 48 | 100% (500/500) | 1,833 | 73.3% |
| pick-out-of-hole | 51 | 100% (500/500) | 2,321 | 76.7% |
| pick-place | 51 | 100% (500/500) | 2,263 | 75% |
| push | 51 | 100% (500/500) | 2,124 | 56.7% |
| sweep-into | 52 | 100% (500/500) | 1,824 | 100% |
| disassemble | 53 | 98.2% (491/500) | 2,118 | 76.7% |
| push-back | 55 | 100% (500/500) | 2,081 | 100% |
| coffee-push | 56 | 100% (500/500) | 1,916 | 100% |
| coffee-pull | 60 | 100% (500/500) | 1,822 | 100% |
| shelf-place | 64 | 100% (500/500) | 2,344 | 66.7% |
| soccer | 65 | 100% (500/500) | 1,845 | 100% |
| peg-insert-side | 66 | 100% (500/500) | 2,319 | 100% |
| pick-place-wall | 67 | 99.6% (498/500) | 2,947 | 76.7% |
| push-wall | 67 | 100% (500/500) | 2,483 | 73.3% |
| assembly | 76 | 100% (500/500) | 2,663 | 70% |
| box-close | 76 | 99.2% (496/500) | 2,391 | 70% |
| bin-picking | 77 | 95.4% (477/500) | 2,507 | 53.3% |
| hand-insert | 77 | 100% (500/500) | 2,173 | 100% |
| stick-pull | 84 | 98.4% (492/500) | 2,418 | 66.7% |
| basketball | 86 | 99.8% (499/500) | 2,114 | 95% |

</details>

Success is counted on seeds 300000 to 300499, 500 episodes per task; the programs for MT50 were run on seeds 400000 to 400499 (with the task number) and 500000 to 500499 (without). No agent used these seeds, and the rules are fixed in [`common.py`](common.py). The last column is given for orientation. It is not a controlled comparison: those methods learn from reward or demonstrations, some from pixels, and some numbers are for earlier versions of the environments. Sources are in [`results/baselines.json`](results/baselines.json). The agents' own results on other seeds are in [`results/agents/`](results/agents); for square nut assembly they are 99/100 against 491/500 here.

![Size of the program for each task](assets/bytes_per_task.png)

A few things stand out.

- The 50 Meta-World tasks take between 22 and 86 bytes each and 2,244 bytes together. The hand-written policies that ship with the benchmark take 91,793 bytes. Counted in syntax-tree nodes, which do not depend on names and comments, the factor is 10 instead of 41. The last column of their table quotes the better of SAC and PPO trained on the single task, read from Fig. 11 of the Meta-World paper, so these values are approximate. The entry for hammer never touches the hammer: the success test only checks how far the nail has moved, and the program drives the gripper into it.
- FetchSlide, where the puck has to be struck so that it stops on a goal outside the arm's reach, is the hardest Fetch task for learning methods (DDPG+HER 70.8%). The program reaches 95.8%.
- PushT is solved from the 96x96 image and the pusher position alone, with classical image moments and no network, in 360 bytes at 99.4%. The Diffusion Policy checkpoint from LeRobot, which sees the same image, reaches 65.4%.
- The 6 robosuite tasks take 49 to 186 bytes. Square nut assembly, where the nut has to be turned square and lowered over a peg, is at 98.2% with 186 bytes; behaviour cloning from 200 human demonstrations is reported at 84% and Diffusion Policy at 93%. Block stacking is at 100% with 125 bytes.
- In-hand rotation with the Shadow hand takes 290 bytes at 97.8%, and 95.6% with 219 bytes. The published learning result is 99.3%.
- The ten tasks of MT10 are also solved from a camera. The program receives one 128x128 image, the position of its own hand and the opening of its fingers, and it takes 22 to 148 bytes. Six of the ten programs never find out where the object is: a constant motion, a sweep through all possible places, or the contact with the window frame is enough. Success on these six tasks therefore says little about vision.
- A simulated hand with five fingers (Adroit) opens a door with 78 bytes, drives in a nail with 71 and carries a ball to a target with 142. In these programs all fingers move together. Turning a pen within the hand takes 439 bytes. That program relies on the pen starting in the same position in every episode: with the start shifted by 0.1 mm its success falls from 93% to 77.7% (300 development episodes).
- The humanoid Unitree H1 stands with 46 bytes and reaches the target of the walking task with 75, by hopping on both legs. The mean return is 712 for a target of 700. The benchmark's own runs of DreamerV3 and TD-MPC2 end at 837 and 812.
- On five further tasks the search failed: reaching with the fingertips and turning an egg, a pen or a block about any axis with the Shadow hand, and running with the H1.
- One byte can decide the outcome. For FetchReach the program one byte smaller than the entry succeeds in 3.2% of episodes instead of 100%; in 12 more tasks it fails in up to 77% of the episodes (see "Size against success").

## One program, many tasks

Here one file has to solve a whole set of Meta-World tasks: the ten tasks of MT10, or all 50 of MT50. The problem has two versions.

### Told the number of the task

This is the standard form of the benchmark. A multi-task network receives the number of the task as a one-hot vector, and our program receives it as an integer. The score is the mean success over the tasks; in brackets is the number of tasks that reach 90%.

| Policy | MT10 | MT50 | Ten weakest tasks of MT50 |
|---|---:|---:|---:|
| **105 bytes** | 99.4% (10/10) |  |  |
| **263 bytes** |  | 98.8% (49/50) | 94.5% |
| **292 bytes** |  | 98.4% (47/50) | 92.2% |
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

Our programs were run on 500 fresh episodes of every task. The other rows are quoted for orientation; sources and settings are in [`results/extra.json`](results/extra.json). The networks trained from reward read the same state but start without any knowledge of the scene.

**302 bytes, all 50 tasks of MT50.** Every task is solved by the same rule: go to the object, close the fingers slowly, go to the goal once the opening shows that the object is held. The string is a table with two characters for each task, one for the way to the object and one for the way to the goal. The 50 separate files take 2,244 bytes.

```python
def play(o,i):s=b'~;g?G.G///3p;#*^Cg/3g//7"77"G773o3o#soC{7G/OG";77#C}}y/M/G3zC1|7Ccg?"CcGGI~OOy=O&CfCf%KfcGO=gRs=:[OS'[i::50];c=o[3]<sum(s)%17/42+.4;n=s[c];x,y,z=o[4-c*(7-14*(o[0]<.14<o[11])):][:3]-o[:3];A=n%4;return x*A*A+(i<c)-(i==39)/3,y*(A*A+n%5),z*(9-n%7)+(x*x+y*y)*(n&28)*2+(n%11-4)/7,n//32/20+c
```

### Not told the number of the task

This version is not compared with learned policies. It asks how far a policy can be compressed and what the observation gives away about the task.

| Program | MT10 | MT50 | Ten weakest tasks of MT50 |
|---|---:|---:|---:|
| **51 bytes** |  | 53.5% (22/50) | 0% |
| **108 bytes** | 99.4% (10/10) |  |  |
| **362 bytes** |  | 98.8% (49/50) | 94.1% |

**51 bytes.** The program for push, without any change, solves 22 of the 50 tasks.

```python
play=lambda o:[*(o[4-7*(o[3]<.6):][:3]-o[:3])*9,.1]
```

**108 bytes, all ten tasks of MT10.** The hand comes from above, and an object counts as held when the fingers have stopped moving.

```python
play=lambda o:[*(d:=(o[4:7]-o[:3]).cumsum())*[9,9,3]+(o[36:]-o[4:7])*[2,9,9]*(d@d<.002>o[21]-o[3]),d@d<.002]
```

**362 bytes, 49 of the 50 tasks of MT50.** The program keeps the first observation and computes the row of the table from it, mostly from two numbers, the height of the object and the height of the goal. A door handle, a drawer handle and a puck on the table lie at different heights, and in most tasks these heights are the same in every episode, so they act as an implicit label of the task. This is a property of the simulated scenes and says nothing about understanding a task. The program misses the bar on peg-unplug-side (449 of 500 episodes). All 50 tasks have to reach it, so this track is still open on the leaderboard.

```python
def play(o,p=[]):p+=*o,;s=b'~&//**;***?7{AgA^;:#p7A7GO&;"AAA#A73:jCsAAC}ggCCiCccc}GA}Ac}}%1OAOGR}}yAAA%AOC}##IAA'[(q:=int(p[6]*121+min(p[38],.04)*313+round(p[7]*2)*25+p[11]*3+3)%42)::42];c=o[3]<sum(s)%17/42+.4;n=s[c];x,y,z=o[4-c*(7-14*(o[0]<.14<o[11])):][:3]-o[:3];A=n%4;return x*A*A+(q<c)-(q==12)/3,y*(A*A+n%5),z*(9-n%7)+(x*x+y*y)*(n&28)*2+(n%11-4)/7,n//32/20+c
```

## Rules

1. A program is one Python file that defines `play(obs)` and returns the action. Its size is the size of the file in bytes, imports included. The files are stored byte for byte: `.gitattributes` turns line-ending conversion off, and no program ends with a newline.
2. Standard library only. The observation is a numpy array, so its own operators and methods are available without an import. One entry, PushT from an image, imports numpy, and the import is counted.
3. No neural network, by which we mean two or more layers of weights, and no demonstrations. One table of numbers that is found by search and multiplied with simple features is allowed; in-hand rotation uses one. Constants may be found by any search in the simulator, and they count as bytes.
4. Most programs are functions of the current observation. Five keep something from earlier steps: in-hand rotation about z keeps the phase of a clock; reach (camera), button-press-topdown (camera) and Adroit pen keep the number of steps; Adroit relocate keeps the error of the previous step. The program for MT50 that is not told the task keeps its first observation.
5. The environment, the observation handed to the program, the episode length and the success test of every task are fixed in `common.py`, following the convention of the benchmark's own paper (success on the last step for Fetch and the Shadow hand, at any step for Meta-World and robosuite, the environment's own termination for PushT, more than 25 successful steps for Adroit and 20 for its pen, the published threshold on the return for classic control and the humanoid; Pendulum has no threshold, so there success means that the pendulum is upright and still at the last step). Actions are clipped to the action space. An episode in which the program raises an error counts as failed.
6. Agents developed on seeds from 0 upwards. The tables above come from a separate run on seeds 300000 to 300499, which no agent used. The program for MT50 with the task number has three versions. The first (292 bytes) solved 47 tasks and the second (302 bytes) all 50; it is the entry. In the third (263 bytes) tasks share the rows of the table, and it solved 49. Each was changed on development seeds only and then run once on seeds that had not been used before (300000 to 300499, 400000 to 400499, 500000 to 500499). The first and the third are kept in `tasks/frontier/` with their results. The program for MT50 without the number was run once, on the last set.

The observation is the simulator's state (positions of gripper, object and goal), the same low-dimensional input that state-based learning baselines use. The exceptions are the entries that receive an image: PushT from an image and the ten Meta-World tasks from a camera.

## The programs

Each file is in [`tasks/`](tasks). The programs other than the five classic control ones have a commented version in [`tasks/readable/`](tasks/readable). [`check_readable.py`](check_readable.py) calls both versions on every step of real episodes: over about 75,000 steps the actions are identical, except for rounding differences of at most 4.4e-16 in two programs.

### Classic control (Gymnasium)

**MountainCarContinuous**, 20 bytes, 100%

```python
play=lambda o:o[1]>0
```

Full throttle while the car moves to the right, nothing otherwise.

**Acrobot**, 22 bytes, 91.6%

```python
play=lambda o:o[4]/7%3
```

The torque depends only on the sign of the first link's angular velocity, which pumps energy into the swing.

**CartPole**, 25 bytes, 100%

```python
play=lambda o:sum(o)>o[0]
```

Push towards the side the pole is falling to: the sign of cart velocity plus pole angle plus pole angular velocity.

**Pendulum swing-up**, 29 bytes, 100%

```python
play=lambda o:o@[0,8,2]/-o[0]
```

A proportional-derivative controller near the top; its sign flips in the lower half, where the velocity term then pumps energy.

**MountainCar**, 37 bytes, 100%

```python
play=lambda o:2*(o[1]*45>=(o[0]>-.4))
```

Push the way the car is already moving, plus one condition that cuts the first swing short.

### Fetch arm (Gymnasium-Robotics v4)

**FetchReach**, 26 bytes, 100%

```python
play=lambda o:o[3:7]-o[:4]
```

The action is the goal position minus the gripper position.

**FetchPickAndPlace**, 66 bytes, 100%

```python
play=lambda o:[*(o[(o[15]<.03)*3:][:3]-o[6:9])*(9,9,4),1/o[14]+60]
```

Head for the block while the fingers are open and for the goal once they have closed on it; the fingers close when the hand is within 1.7 cm above the block's centre. The finger opening is the only memory needed.

**FetchPush**, 101 bytes, 100%

```python
def play(o):e=o[3:6]-o[:3];r=o[12:15];w=e/(e@e)**.5+r/(r@r)**.5;return*(r+e*(w@w>3.9))*17-w*2/(w@w),0
```

The gripper heads for a point behind the block, on the side away from the goal. When gripper, block and goal are not in line the point moves outward and sideways, so the gripper circles the block without touching it. Once they are in line within about 18 degrees it pushes, slowing down as the block nears the goal.

**FetchSlide**, 319 bytes, 95.8%

```python
M=[1,1],[1,-1]
def play(o):
 w=(o[3:5]-o[:2])@M;v=(abs(w)-.03).clip(1e-9)**.5*w/abs(w)@M;u=(v@v)**.5;n=v/u;a=.67*u-.1;e=o[12:14]-.03*(n>0)+[.0165,.015]-n*(.025+.015*a);p=e@n;l=e-p*n;k=.446>o[8]and(-.04<p<-.006*a<1>l@l/4e-5 or o[17]<0<4e-6-e@e)
 return*(22*e+k*(a-22*p)*n)*(a>0),22*(.443+.8*(e@e)**.5*(1-k)-o[8])+(a<0),0
```

The goal lies outside the arm's reach, so the puck has to be struck. The strike speed is the signed square root of the remaining distance along each diagonal, because friction in this simulator acts separately on the two diagonals. The gripper lines a finger corner up behind the puck, drives through it for two steps, and strikes again gently if the puck stops short within reach.

### Meta-World v3

<details><summary>All 50 programs</summary>

**door-close**, 22 bytes, 100%

```python
play=lambda o:o[19::5]
```

Every fifth number from index 19 on: the hand's y, the height of the handle and two zeros. The action is almost constant, fast to the right and slowly forward, and swings the door shut.

**drawer-close**, 22 bytes, 100%

```python
play=lambda o:[-1,1]*2
```

A constant action: the hand moves forward and down at full speed and pushes the drawer shut. The program does not look at the observation.

**button-press-wall**, 24 bytes, 100%

```python
play=lambda o:o[36::-11]
```

Every eleventh number of the observation, read backwards: the goal's x, a constant 1, a constant 0 and the finger opening. The hand flies straight ahead just above the wall and drifts towards the button.

**coffee-button**, 24 bytes, 100%

```python
play=lambda o:o[36::-12]
```

Every twelfth number, read backwards: the goal's x, the button's height, a constant 0 and the hand's x. The height, 0.3, serves as the forward speed.

**hammer**, 24 bytes, 100%

```python
play=lambda o:o[11::8]*9
```

The hammer is never touched. The benchmark only checks how far the nail has moved, and four numbers of the observation, times 9, send the gripper straight into the nail.

**handle-press**, 26 bytes, 100%

```python
play=lambda o:o[4:8]-o[:4]
```

Proportional control towards the handle with a gain of one. The tracked point moves down with the handle, so the hand keeps pressing.

**button-press**, 27 bytes, 100%

```python
play=lambda o:o[4:8]-o[35:]
```

The difference between two stretches of the observation that do not belong together. It works out as a steady push forward and down with a sideways drift towards the button.

**faucet-open**, 27 bytes, 100%

```python
play=lambda o:o[19::6]*17-9
```

The hand always moves forward and down. It goes sideways one way until it has passed a certain depth and then the other way, so it swings around the handle. The position of the handle is never read.

**faucet-close**, 28 bytes, 100%

```python
play=lambda o:12-o[1::12]*23
```

The same swing around the handle as in faucet-open, mirrored.

**window-close**, 28 bytes, 100%

```python
play=lambda o:o[4:8]/o[:4]-1
```

Handle position divided by hand position, minus one: a proportional controller with no written gain.

**plate-slide**, 29 bytes, 100%

```python
play=lambda o:(o[36],.2,-1,0)
```

Press on the plate from above and drag it forward, drifting sideways at a speed equal to the goal's x.

**button-press-topdown**, 30 bytes, 100%

```python
play=lambda o:(o[4:8]-o[:4])*9
```

Proportional control of the hand, and of the gripper, towards the button.

**button-press-topdown-wall**, 30 bytes, 100%

```python
play=lambda o:(o[4:8]-o[:4])*9
```

The rule of button-press-topdown, unchanged: proportional control of the hand, and of the gripper, towards the button.

**handle-press-side**, 30 bytes, 100%

```python
play=lambda o:(o[4:8]-o[:4])*9
```

The program of button-press-topdown without any change; here the tracked point is the handle.

**plate-slide-back-side**, 31 bytes, 100%

```python
play=lambda o:(1/o[2]-9,0,-1,0)
```

The hand sinks at full speed, and its sideways direction flips at a height of 11 cm, in the opposite sense to plate-slide-side.

**plate-slide-side**, 31 bytes, 100%

```python
play=lambda o:(9-1/o[2],0,-1,1)
```

The hand sinks at full speed and its sideways direction flips at a height of 11 cm: it passes over the plate while it is high and shoves it once it is low.

**reach**, 31 bytes, 100%

```python
play=lambda o:[*o[36:]-o[:3],0]
```

The action is the goal position minus the hand position.

**window-open**, 31 bytes, 100%

```python
play=lambda o:(o[4:8]-o[:4])*99
```

The same proportional rule towards the window handle, with a gain high enough to be nearly bang-bang.

**door-lock**, 33 bytes, 100%

```python
play=lambda o:(o[4:8]-o[:4])*4-.2
```

Proportional control towards the lock, aimed a few centimetres low, so the hand presses the lock down.

**door-unlock**, 33 bytes, 100%

```python
play=lambda o:(o[4:8]-o[:4])*6-.1
```

Proportional control towards the tracked point of the lock, shifted by less than two centimetres. The point moves with the lock, so following it turns the lock.

**lever-pull**, 33 bytes, 100%

```python
play=lambda o:[*o[4:7]/o[:3]-1,1]
```

The lever tip divided by the hand position, minus one, with the gripper closed: the hand follows the tip and carries the lever up.

**drawer-open**, 35 bytes, 100%

```python
play=lambda o:(o[4],o[2]*7-1,-.1,0)
```

The hand sinks slowly and its forward speed depends on its height: the fingertip lands on the handle, creeps over it, drops behind it and pulls.

**plate-slide-back**, 35 bytes, 100%

```python
play=lambda o:(o[36],9-1/o[2],-1,0)
```

The hand sinks at full speed and its direction flips at a height of 11 cm: forward over the plate while it is high, backward with the plate once it is low.

**dial-turn**, 38 bytes, 100%

```python
play=lambda o:[*(o[4:7]-o[:3])*6+.1,1]
```

The closed hand steers to a point just beside the knob of the dial. The point moves with the knob, so following it turns the dial.

**handle-pull**, 40 bytes, 100%

```python
play=lambda o:(o[4:8]-o[:4]).cumsum()*50
```

Proportional control towards the handle with a running sum over the errors. The gain is so high that the hand shakes around the handle, and every swing that comes up from below lifts it a little further.

**reach-wall**, 40 bytes, 100%

```python
play=lambda o:[*(o[36:]-o[:3])/o[1:4],0]
```

The error is divided, number by number, by the hand's y, its height and the finger opening. That makes forward fast and vertical slow, so the hand crosses the wall before it comes down.

**door-open**, 43 bytes, 100%

```python
play=lambda o:(o[[2,5,4,3]]-o[[6,1,0,6]])*9
```

One circling rule around the handle: rise, pass over the handle, come down behind it and sweep back, which swings the door open.

**handle-pull-side**, 44 bytes, 100%

```python
play=lambda o:(o[[2,5,4,3]]-o[[38,1,0,0]])*5
```

The action circles a point at the handle: the hand passes it, comes up underneath and lifts. One formula covers the approach, the hook and the lift.

**sweep**, 46 bytes, 100%

```python
play=lambda o:(o[4:8]-o[:4])*15+o[5::11]//o[3]
```

Go to the cube while the fingers close by themselves. A floor division of the cube's y by the finger opening goes from 0 to 1 once the cube is held, and that 1 starts the push to the right.

**stick-push**, 47 bytes, 100%

```python
play=lambda o:(5.2-6*o[3]+o[4]*3,0,3-5*o[3],.2)
```

The slowly closing fingers are the clock for a fixed motion: down, grip, up and to the right. The stick then pushes the thermos to the goal.

**peg-unplug-side**, 48 bytes, 100%

```python
play=lambda o:(d:=(o[4:8]-o[:4])*9)+d[[1,1,1,0]]
```

Line up in depth and height first and come in sideways last, so that the hand does not bump into the plug; the fingers close on arrival. The plug then creeps out although no pull is written down.

**pick-out-of-hole**, 51 bytes, 100%

```python
play=lambda o:[*(o[4-7*(o[3]<.5):][:3]-o[:3])*9,.2]
```

The fingers close slowly all the time, which serves as a clock: go to the puck while they are open and to the goal once they have closed.

**pick-place**, 51 bytes, 100%

```python
play=lambda o:[*(o[4-7*(o[3]<.6):][:3]-o[:3])*9,.1]
```

The same 51 bytes as push. Only the goal, which is now in the air, is different.

**push**, 51 bytes, 100%

```python
play=lambda o:[*(o[4-7*(o[3]<.6):][:3]-o[:3])*9,.1]
```

The fingers close all the time with a small constant effort, so their opening works as a clock. The hand goes to the puck while they are open and to the goal once they hold it.

**sweep-into**, 52 bytes, 100%

```python
play=lambda o:[*(o[4-7*(o[3]<.6):][:3]-o[:3])*20,.3]
```

The clock of the closing fingers again, with a higher gain: to the cube while they are open, to the hole once they hold it.

**disassemble**, 53 bytes, 98.2%

```python
play=lambda o:[*(o[4:6]-o[:2])*9,.9-o[3],o[2]<o[6]*3]
```

Stay over the wrench. The vertical speed is 0.9 minus the finger opening, so the hand sinks while the fingers are open and rises once they have closed, which lifts the ring off the peg.

**push-back**, 55 bytes, 100%

```python
play=lambda o:[*(o[4-7*(o[3]<.6):][:2]-o[:2])*9,-.3,.1]
```

Sink onto the puck while the fingers close slowly; once they hold it, drag it back to the goal.

**coffee-push**, 56 bytes, 100%

```python
play=lambda o:[*(o[4-7*(o[3]<.7):][:2]-o[:2])*9,-.3,.05]
```

The hand sinks and the fingers close slowly all the time. While they are open the hand goes over the mug; once they hold it, it drags the mug to the goal.

**coffee-pull**, 60 bytes, 100%

```python
play=lambda o:[*(o[4-7*(o[3]<.6):][:2]-o[:2])*9,-.1,o[2]<.1]
```

Go over the mug while sinking slowly, close once the hand is low, and drag the mug to the goal when the fingers have closed on it.

**shelf-place**, 64 bytes, 100%

```python
play=lambda o:[*(o[(v:=8**(o[3]>.5))-4:][:3]-o[:3])*[v,v,5],1/v]
```

One number, 8 while the fingers are open and 1 once they hold the block, sets target, sideways speed and grip. After the grasp the hand is slow sideways and rises first, so the block clears the edge of the shelf.

**soccer**, 65 bytes, 100%

```python
play=lambda o:[*(o[4-7*(o[3]<.6):][:2]-o[:2])*[9,4],-.2,o[2]<.08]
```

Move over the ball while sinking, close the fingers low, and drag the ball into the goal once they have closed.

**peg-insert-side**, 66 bytes, 100%

```python
play=lambda o:(*(o[4:7]-o[:3],o[36:]-o[4:7])[o[3]<.44]*(1,9,9),.1)
```

The gripper closes slowly all the time. The hand goes to the peg while the fingers are open and to the hole once they hold it, moving nine times slower along the peg's axis so that the peg is lined up before its tip reaches the wall.

**pick-place-wall**, 67 bytes, 99.6%

```python
play=lambda o:[*(t:=o[4-7*(o[3]<.6):][:3]-o[:3])[:2]*4,sum(t)*9,.1]
```

The same clock. The vertical command uses the sum of the three errors, which produces an arch over the wall.

**push-wall**, 67 bytes, 100%

```python
play=lambda o:[*(o[4-7*(o[3]<.6):][:2]-o[:2])@[[9,0],[-9,9]],-1,.2]
```

The hand drags the puck as in push-back. The sideways command also contains the remaining forward distance, which takes the puck around the end of the wall.

**assembly**, 76 bytes, 100%

```python
def play(o):x,y,z=(((0,.6,0),o[36:])[o[3]<.6]-o[:3])*8;return x+1,y,z+y*2,.3
```

The wrench always starts in the same place, so the way to its handle is a fixed point. Once the slowly closing fingers hold it, the hand heads for the peg; the height command adds twice the remaining forward distance, so the ring arrives above the peg and comes down over it.

**box-close**, 76 bytes, 99.2%

```python
play=lambda o:[*(o[(v:=8**(o[3]>.4))-4:][:3]-o[:3]*[1,1,.7])*[v,v,27/v],1/v]
```

Fetch the lid by its knob with slowly closing fingers, then carry it over the box. The height is aimed at the target divided by 0.7, so the lid travels above the box and settles from above.

**bin-picking**, 77 bytes, 95.4%

```python
play=lambda o:[*(t:=o[(v:=8**(o[3]>.58))-4:][:3]-o[:3])[:2]*v,t@[3,2,2],.6/v]
```

One number, 8 while the fingers are open and 1 once they hold the cube, switches between cube and goal. The height command also contains the sideways distance, which carries the cube in an arch over the wall between the bins.

**hand-insert**, 77 bytes, 100%

```python
play=lambda o:[*(t:=o[(v:=8**(o[3]>.75))-4:][:3]-o[:3])[:2]*v,t@[0,3,3],.6/v]
```

Grip the block with slowly closing fingers, then carry it to the hole in an arch: the height command contains the remaining forward distance as well.

**stick-pull**, 84 bytes, 98.4%

```python
play=lambda o:(*(o[4if o[3]>.5else 11if o[0]<.14else 36:][:3]-o[:3])*9-(.3,.1,0),.2)
```

Three targets in a row: the stick while the fingers are open, then the handle of the thermos, then the goal. The stick goes through the handle and takes the thermos along.

**basketball**, 86 bytes, 99.8%

```python
play=lambda o:[(t:=o[(v:=8**(o[3]>.72))-4:][:3]-o[:3])[0]*v,t@[0,v,-1],t@[0,8,5],.5/v]
```

One number, 8 while the fingers are open and 1 once they hold the ball, sets the target, the speed and the grip. On the way to the hoop the hand rises with the remaining distance and holds back until the ball is high enough, so the ball clears the rim and drops in.

</details>

### Meta-World from a camera

**drawer-close (camera)**, 22 bytes, 100%

```python
play=lambda o:[-1,1]*2
```

The same constant action as for the version with the state: forward, down and to the left at full speed. The image is not used.

**door-open (camera)**, 42 bytes, 100%

```python
play=lambda o:o["pixels"][56,64::16,1]-70.
```

The action is four pixels of one row of the image, green channel, minus 70. The arm covers them one after another, and every covered pixel reverses one motion. The door itself is never measured.

**window-close (camera)**, 43 bytes, 100%

```python
play=lambda o:(3-5*o["agent_pos"][1],1,0,0)
```

The hand drives forward until the window frame stops it. Its own depth sets the sideways speed: first to the right, past the handle, then to the left, which shuts the window. The image is not used.

**window-open (camera)**, 45 bytes, 100%

```python
play=lambda o:(4*o["agent_pos"][1]-2.5,1,0,0)
```

The hand drives forward and to the left until its own y reaches 0.625, then to the right, and takes the handle along. The image is not used.

**button-press-topdown (camera)**, 57 bytes, 94.2%

```python
n=1
def play(o):global n;n+=.15;return n%6-3,2/n,-n%8-4,0
```

The image is not used. The hand goes up and down like a woodpecker while it moves left and right with another period, so the blows land at different places, and one of them hits the button.

**reach (camera)**, 57 bytes, 99%

```python
n=2
def play(o):global n;n+=.12;return n%8-4,1/n,-n%9-5,0
```

The image is not used. The hand sweeps left and right and up and down with two different periods while it moves forward more and more slowly, and so it passes every place where the goal can be. The test counts the first time the goal is met.

**drawer-open (camera)**, 66 bytes, 100%

```python
def play(o):P,a=o.values();return 2-P[58].mean()/59,a[2]*7-1,-.1,0
```

The mean brightness of one row of the image falls with the sideways position of the drawer and sets the sideways speed. The height of the hand is the clock: forward while it is high, back once it is low.

**push (camera)**, 106 bytes, 97.2%

```python
def play(o):P,a=o.values();i=(P%235@[1,a[3]<.6,-9]).argmax();return[2-i%65/16.4,8.5-i%63.3/12,0,9+5/i]-a*9
```

One pixel is enough. While the fingers are open it is the brightest pure red one, on the puck; afterwards it is the brightest pure green one, on the goal. Two remainders turn the number of the pixel into a position on the table.

**peg-insert-side (camera)**, 142 bytes, 98.6%

```python
def play(o):P,a=o.values();s=a[3]<.44;q=sum((P@[s-.5,1-s*9,-1]>9).nonzero());return len(q)/180*(1-s)-.3,*([16+s-q[-1]/12.7,s*1.5]-a[1:3]*9),.1
```

A comparison of the colour channels marks the green peg while the gripper is open, and the red face of the box once it holds the peg. The last marked pixel gives the position across the table, the number of marked pixels a rough position along it.

**pick-place (camera)**, 148 bytes, 96%

```python
def play(o):P,a=o.values();h=a[3]<.6;i=(P%235@[1,-9,h]).argmax();return[[2-i%65/16.4,8.5-i%63.3/12,0,9+5/i],[4.3-i%64/9,9.5*a[1],7-i/1450,9]][h]-a*9
```

The same as push up to the grasp. Then the brightest blue pixel, on the goal ball, gives the sideways position and the height. One camera does not show the depth, so the hand moves slowly forward until it passes the ball.

### PushT (gym-pusht)

**PushT, block pose given**, 257 bytes, 100%

```python
def play(e):x,y,X,Y,t=e;r=1j**(t*.64);b=X+1j*Y+45j*r;return min((N:=(((p*1j**.5+224+288j-b)/r-p)/n).real-24,(z:=b+r*(p+n*N*((c:=abs((u:=(x+1j*y-b)/r/p)/abs(u)-1)/3)<.07))*u**c).real,z.imag)for s in(1,-1)for p,n in((60*s-84j,-1j),(99*s-30j,s),(114j,1j)))[1:]
```

For five contact points on the T, compute how far each must move inward to reach its goal position; go round the block to the point that needs it most and push it to where it belongs. One formula covers circling, stepping in and pushing.

**PushT, image and pusher position**, 360 bytes, 99.4%

```python
from numpy import*
def play(o):P,a=o.values();q=(60j-76,95j-26,114),(-1,1j,1);p,n=c_[q,conj(q)];z=(argwhere(P.max(2)<185)+.5)@[16j/3,16/3];c=z.mean();d=z-c;v=abs(d)@d;u=v*(d*d@d/v**3)**.33;u/=abs(u);V=(a@[1,1j]-c)/u;N=((p-(227+285j+p*1j**1.5-c)/u)/n).real;D=angle(p/V);return(c+u*(p*1j**(-D**3/18)-n*(N+22)*(abs(V-p+12*n)<14)))[[argmax(N/(D*D+2))]].view(float)
```

Block pixels are picked by a colour threshold. Their centroid gives the position and the cube root of their third complex moment gives the angle. Then the same five-point rule, pushing two units past the target. This entry imports numpy.

### robosuite with the Panda arm

**Lift**, 49 bytes, 100%

```python
play=lambda o:[*o[16:18]*9,2-57*o[7],0,0,0,o[18]]
```

Move over the cube and sink slowly with open fingers; close when the gripper is level with the cube. The vertical speed depends only on the finger opening, so the hand starts to rise as soon as the fingers are stopped by the cube.

**Door**, 75 bytes, 99.6%

```python
play=lambda o:[o[19]*9+.4,o[20]*9+(p:=o[22]**9),p/9-4-99*o[20],0,0,0,o[21]]
```

The open fingers straddle the lever handle from above and push it down. The pull is the handle's angle to the ninth power, so it starts only once the latch is free.

**PickPlaceCan**, 95 bytes, 98.4%

```python
play=lambda o:[*((o[16:19],(.2,.4,2))[o[7]<.03]-o[:3])*(9,9,2),0,0,0,.06-o[11]-o[7]-(o[17]>.3)]
```

Go down over the can with open fingers and close. Once the can stops the fingers, the target becomes a point two metres up over its compartment, so the can rises while it travels. The fingers open when it has crossed the border.

**Stack**, 125 bytes, 100%

```python
play=lambda o:[*(o[26:28],e:=o[23:25])[o[11]>.88]*9,6.5-5.5*o[11]-57*o[7],0,0,(e*e).argmax()*3.5-o[4]*5,o[28]+.01-(e@e<1e-4)]
```

Pick up the small cube with the finger-opening rule, carry it over the larger cube once it is high enough, and let go when the two are within 1 cm of each other horizontally. The gripper turns by 90 degrees when a finger would otherwise land on the lower cube.

**NutAssemblyRound**, 129 bytes, 100%

```python
play=lambda o:[*((n:=o[16:19])-o[:3]+(0,.04-(o[22]>0)/12,0),(.23,-.1,1.1)-n)[o[7]<.015]*(9,9,3),0,0,0,.05-o[11]-o[7]-(o[16]>.22)]
```

One finger goes into the hole and one stays outside, on the side away from the handle, so closing pinches the ring. The nut is then lifted, carried over the peg and dropped. A round nut needs no turning.

**NutAssemblySquare**, 186 bytes, 98.2%

```python
play=lambda o:[*((.23,.1,1.1)-(n:=o[16:19]),.08*o[21]*o[22:19:-1]-(0,.04,.01)+n-o[:3])[g:=o[7]-o[8]>.03]*(9,9,3),0,0,((o[3+9*g]-1j*o[4+9*g])**(8>>g)).imag*3,.045-o[11]-o[7]-(o[16]>.228)]
```

One finger goes into the hole and one stays outside, so closing pinches the wall next to the handle and squares the nut to the gripper. Once it is held, the nut is lifted, carried over the peg, turned to the nearest right angle and dropped.

### Dexterous hands: Shadow and Adroit (Gymnasium-Robotics)

**Adroit hammer**, 71 bytes, 100%

```python
play=lambda o:[[1,-.2,1,.8],[-3*o[44],-1,-1,0]][o[9]>.7]+[9*o[9]-.9]*22
```

The arm presses the open hand onto the handle. The contact bends the middle finger a little, and since the command for all finger joints grows with that angle, the hand closes by itself. Once it has closed, the arm swings the hammer onto the nail.

**Adroit door**, 78 bytes, 99.4%

```python
def play(o):l,d,*_,x,y,z,e=o[27:];return[8*y*e-l,.5+8*y+7*z,2*x-d,4*y]+[-1]*24
```

One linear rule for the arm; the fingers stay open and never grasp. The hand comes down on the handle, which turns the latch, and pulls back in proportion to the angle of the latch. Once the door is open, a flag in the observation turns the forward motion into a further pull.

**Adroit relocate**, 142 bytes, 99.4%

```python
p=0
def play(o):global p;e=o[30:33];g=.7-99*e@e;e=o[33:36]if o[13]>.7else e;x,y,z=85*e-75*p;p=e;z=e[2]-e@e;return[x,-9*z,-y,z+.1,0,-.3]+[g]*24
```

The palm is steered to the ball and, once the middle finger has closed, to the target. The height follows the squared distance, so the hand comes down on the ball from above and lifts it before moving sideways. All fingers close together as the hand gets near the ball.

**In-hand rotation about z**, 290 bytes, 97.8%

```python
z=1
def play(o):
 global z;e=20*(o[6]*o[10]-o[3]*o[13]);z*=1j**(.46,.35)[e>0]
 return[e,.4]+[-1]*18 if-1<e<1else[1,z.real,z.imag]@(e*0-79+[*b'SSicS^#3#@rL$-;#RV40-;MZDW#>V0aXPO^9DP?L+~TZWBE^NAO;U9J3ETQO_UHIMTY@TPnKV[BMQ8OApHs7@KOEN/O+D@YI;TLLZTV]OFBBWH9AC3BK`YZS'[e>0::2]]).reshape(3,20)/25
```

A clock turns by a fixed angle every step and drives one of two gaits of fingers and wrist, chosen by the sign of the angle error. Every joint follows a centre plus a cosine plus a sine, read from a table found by search in the simulator. Near the target the hand opens flat and the wrist carries the block the rest of the way. It keeps the phase of the clock between steps.

**Adroit pen**, 439 bytes, 92.2%

```python
n=0
def play(o):
 global n;n+=1;b=b')(8-,xgWP3r6OLDx;31`_8(3CZr_bTxII)6LmujTdEHrNJs^QK)((1-(xwKx<xR^-8x0)2cb;,A6[mQwNm?Q*BQm`[UiM_rJLxOPQB))6,1owFmAxXP8>x<03eI=+4K<96Jt4a2XGS6_`A-eJq]Qh?RQN((H(-voFX`xOX98[3*6ccL+>>bvxsOs4?H(]uk_WxGrkSSxXRL,((I/,toOYauNZ65[3)7daK+=AaxstOr<4W/`rj`fwIrlTUvXTQ,'[51*min(2*round(o[36]*1.3)+(o[37]<-.2),2):];t=n-b[50];a=[c/40-2for c in b[24*(t>=0):][:24]]
 for i in 0,1:a[i]+=max(t,0)*(b[48+i]-80)/400
 return a
```

Five stored motions of two hand postures each; the direction in which the pen has to point picks one of them. The first posture stands the pen up and the second leans it to one side, while the wrist turns slowly, so the pen passes through the wanted tilt.

### Humanoid: Unitree H1 (HumanoidBench)

**H1 stand**, 46 bytes, 99.6%

```python
play=lambda o:[0,0,-o[26],-.3,15*o[5]]*2+[0]*9
```

Both legs get the same targets. The ankles press the toes down in proportion to the forward tilt, the hips bend in proportion to the forward speed, and the knees stay slightly bent.

**H1 walk**, 75 bytes, 99.4%

```python
play=lambda o:[0,0,.15-o[26]/4,-.7*(o[34]>5*o[28]),o[30]+6*o[5]-.8]*2+[0]*9
```

The robot hops forward on both legs, which get the same targets. The knees stretch while the hips swing back faster than five times the upward speed of the body, and bend otherwise. The reward asks for speed and an upright body and says nothing about the gait.


## Size against success

The agents kept the cruder programs they passed on the way, and some larger alternatives. They are in [`tasks/frontier/`](tasks/frontier) and were run on the same fresh seeds as the main table. Each entry is the smallest of the programs that did best in development; smaller ones that pass 90% are the records on the leaderboard.

![Success of successively larger programs](assets/size_vs_success.png)

| Task | Size and success of each program, smallest first (the table entry in bold) |
|---|---|
| Acrobot | **22 B: 91.6%**, 34 B: 94.4% |
| CartPole | 24 B: 91.4%, **25 B: 100%** |
| Pendulum swing-up | **29 B: 100%**, 40 B: 100% |
| MountainCar | 30 B: 22.2%, **37 B: 100%** |
| FetchReach | 21 B: 2.4%, 25 B: 3.2%, **26 B: 100%**, 30 B: 100% |
| FetchPickAndPlace | 60 B: 81.8%, 61 B: 87.4%, 64 B: 92%, 65 B: 95.4%, **66 B: 100%** |
| FetchPush | 21 B: 5%, 82 B: 35.2%, 97 B: 99%, 98 B: 99.6%, 99 B: 99.6%, **101 B: 100%** |
| FetchSlide | 216 B: 70.2%, 232 B: 77.8%, 296 B: 91.8%, 312 B: 95.6%, **319 B: 95.8%** |
| Meta-World drawer-close | 20 B: 50%, **22 B: 100%**, 23 B: 99.8%, 24 B: 100% |
| Meta-World button-press-wall | 23 B: 23.4%, **24 B: 100%** |
| Meta-World coffee-button | 20 B: 88.2%, **24 B: 100%** |
| Meta-World button-press | 24 B: 57.2%, **27 B: 100%** |
| Meta-World faucet-open | 26 B: 98.6%, **27 B: 100%** |
| Meta-World faucet-close | 26 B: 80%, 27 B: 97.6%, **28 B: 100%** |
| Meta-World plate-slide | 25 B: 50.2%, **29 B: 100%** |
| Meta-World button-press-topdown-wall | 28 B: 41.8%, **30 B: 100%** |
| Meta-World handle-press-side | 26 B: 90.4%, 29 B: 96.8%, **30 B: 100%** |
| Meta-World plate-slide-side | 24 B: 98.8%, **31 B: 100%** |
| Meta-World door-lock | 30 B: 74.4%, 31 B: 61.8%, **33 B: 100%** |
| Meta-World door-unlock | 30 B: 70%, 31 B: 94.2%, **33 B: 100%** |
| Meta-World lever-pull | 28 B: 94.4%, **33 B: 100%** |
| Meta-World drawer-open | 32 B: 47.8%, **35 B: 100%** |
| Meta-World dial-turn | 26 B: 40.4%, 29 B: 94.2%, 30 B: 69.4%, 33 B: 98.4%, **38 B: 100%** |
| Meta-World reach-wall | 31 B: 79%, 34 B: 99.8%, 35 B: 100%, **40 B: 100%** |
| Meta-World handle-pull-side | 39 B: 48.8%, 40 B: 65.2%, 43 B: 90%, **44 B: 100%** |
| Meta-World sweep | 40 B: 42.6%, 45 B: 99.6%, **46 B: 100%** |
| Meta-World stick-push | 38 B: 98.6%, **47 B: 100%** |
| Meta-World peg-unplug-side | 30 B: 48.2%, **48 B: 100%** |
| Meta-World sweep-into | 45 B: 57.2%, **52 B: 100%** |
| Meta-World disassemble | 45 B: 89.2%, **53 B: 98.2%** |
| Meta-World coffee-push | 38 B: 79.4%, **56 B: 100%** |
| Meta-World coffee-pull | 56 B: 68.4%, 57 B: 93.6%, **60 B: 100%** |
| Meta-World shelf-place | 51 B: 92.4%, **64 B: 100%** |
| Meta-World soccer | 47 B: 48.8%, 51 B: 99.4%, **65 B: 100%** |
| Meta-World peg-insert-side | 59 B: 76.6%, 65 B: 98.2%, **66 B: 100%** |
| Meta-World pick-place-wall | 51 B: 75.2%, **67 B: 99.6%** |
| Meta-World push-wall | 60 B: 71.4%, 64 B: 97.8%, **67 B: 100%** |
| Meta-World assembly | 74 B: 100%, **76 B: 100%** |
| Meta-World box-close | 67 B: 97%, **76 B: 99.2%** |
| Meta-World bin-picking | 70 B: 59%, 75 B: 76.8%, **77 B: 95.4%** |
| Meta-World hand-insert | 51 B: 80.4%, 58 B: 95%, **77 B: 100%** |
| Meta-World stick-pull | 83 B: 96.8%, **84 B: 98.4%** |
| Meta-World basketball | 76 B: 95%, **86 B: 99.8%** |
| door-open (camera) | **42 B: 100%**, 62 B: 100% |
| window-close (camera) | 42 B: 99.8%, **43 B: 100%** |
| reach (camera) | 55 B: 93.8%, **57 B: 99%** |
| push (camera) | 104 B: 95%, **106 B: 97.2%** |
| peg-insert-side (camera) | 124 B: 93.8%, **142 B: 98.6%** |
| pick-place (camera) | 142 B: 92%, **148 B: 96%** |
| PushT, block pose given | 244 B: 54.6%, 256 B: 92.6%, **257 B: 100%**, 353 B: 99.8% |
| PushT, image and pusher position | 353 B: 96.4%, **360 B: 99.4%** |
| Door | 67 B: 95.6%, **75 B: 99.6%** |
| PickPlaceCan | **95 B: 98.4%**, 118 B: 100% |
| NutAssemblyRound | 120 B: 99.8%, **129 B: 100%** |
| Adroit hammer | 70 B: 90%, **71 B: 100%** |
| Adroit door | 73 B: 89%, **78 B: 99.4%**, 107 B: 92.8% |
| In-hand rotation about z | 24 B: 1%, 33 B: 2.6%, 58 B: 8.8%, 174 B: 40.4%, 219 B: 95.6%, 252 B: 96.2%, 265 B: 45.8%, **290 B: 97.8%** |
| Adroit pen | 205 B: 44.8%, 260 B: 62.6%, **439 B: 92.2%** |
| H1 walk | **75 B: 99.4%**, 134 B: 91.6% |

In FetchReach, 25 bytes give 3.2% and 26 bytes give 100%. In PushT, 256 bytes give 92.6% and 257 bytes give 100%. The Meta-World drawer is closed by a constant action that never reads the observation: `play=lambda o:[-1,1]*2`, 22 bytes, 100%.

How close the entries are to the true minimum is known in a few cases only. For MountainCarContinuous and Acrobot, an exhaustive enumeration of every shorter expression in a stated grammar found none that meets the threshold. For FetchReach, a search over 2.9 million shorter expressions on a kinematic model of the gripper found none above 5%. The other entries are upper bounds.

## PushT

PushT is the signature task of the Diffusion Policy paper: a circular pusher has to push a T-shaped block onto a goal pose, and success means that more than 95% of the goal is covered within 300 steps.

![PushT solved from the block pose and from a 96x96 image](assets/pusht.gif)

| Program | Input | Bytes | Success |
|---|---|---:|---:|
| this repository | true block pose | 257 | 100% |
| this repository | 96x96 image and pusher position | 360 | 99.4% |
| agent-written state machine (Xie, Chen, Goldberg, arXiv:2608.18227) | true block pose | not reported | 100% |
| agent-written vision controller (same paper) | image | not reported | 97.2% |
| Pixel Code Policy, agent-written program from demonstrations (arXiv:2611.40331, repository) | image and pusher position | 1,122 lines | 99.0% |
| Diffusion Policy, LeRobot checkpoint | image and pusher position | neural network | 65.4% |
| VQ-BeT, LeRobot checkpoint | image and pusher position | neural network | 63.8% |

Xie, Chen and Goldberg were the first to show that a program written by a coding agent, with no learned policy, solves PushT completely. What this repository adds is the size, and the pixel version in the same size class. The pixel program finds the block by a colour threshold, takes the centroid of its pixels as the position and the cube root of their third complex moment as the angle (median error 0.76 arena units and 0.20 degrees), and then runs the same five-point rule.

A third program, [`pusht_hold.py`](tasks/extra/pusht_hold.py) at 283 bytes, also holds the block in place after success: with the episode not ended at the first success, the goal is still covered at step 300 in 496/500 held-out episodes.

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

The programs were written by Claude coding agents (Anthropic): 22 agents in three rounds, one per group of tasks, each working alone in the simulator for two to five hours on one desktop computer. Each agent measured the dynamics, wrote a controller that works, looked at the failures, shrank the program and tested again. A separate orchestrating agent fixed the rules, found the joint programs, re-ran everything on fresh seeds and wrote this report from the result files. A person chose the question and the tasks and directed the work. The agents' own result files are in [`results/agents/`](results/agents).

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

Every entry above is an upper bound. The [leaderboard](https://tantansir.github.io/policy-golf/board.html) keeps, for each task, the smallest program that solves it, and every other program that was submitted, with its success and its 95% interval.

- A task is solved at 90% success on 500 fresh episodes. The record is the solved program with the fewest bytes; the board also keeps records at 99% and at 100%.
- The board lists 103 tasks. 88 are solved and 15 are open, with no entry above the bar: MT50 without the number of the task, more Shadow hand tasks, more robosuite tasks, running with the humanoid, and the Gymnasium MuJoCo control and locomotion tasks.
- Four of the entries are tracks for one program that solves many tasks: MT10 and MT50, with and without the number of the task. There a program has to reach the bar on every single task.
- To submit, put one file at `entries/TASK/YOURNAME.py` and open a pull request. A workflow checks the file and tries it on practice episodes; after the merge it is scored on 500 episodes whose seeds are derived from the hash of the merge commit, so nobody can know them in advance. Details are in [`CONTRIBUTING.md`](CONTRIBUTING.md).
- We have no real robot. [`CONTRIBUTING.md`](CONTRIBUTING.md) has rules for entries on real hardware, and the first one is still missing.

## Changes

- 2026-12-31. Third round: the ten tasks of MT10 from a camera, the four tasks of the Adroit hand, and standing and walking with the humanoid H1 of HumanoidBench (the robot model is downloaded on first use and checked against its hash).
- 2026-12-31. Second round: programs for the other 40 tasks of Meta-World and for the round nut and the door of robosuite; shorter programs for push, pick-place, PickPlaceCan, Stack and square nut assembly; in-hand rotation went from 89.8% to 97.8%. New tracks for one program that solves many tasks. The Meta-World harness reuses one simulator per task; `python common.py same` shows that the episodes are identical to those of a fresh environment.
- 2026-12-30. Three programs ended with a newline; without it PushT is 257 bytes, FetchSlide 319 and in-hand rotation 340. Pendulum has no published reward threshold; its success test was a return of -200 per episode, which a value-iteration controller reaches in only about 70% of episodes, and is now being upright and still at the last step. The leaderboard, the static check of submissions (`board.py`) and the open tasks were added.
