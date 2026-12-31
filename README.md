# Policy golf: how much code does a manipulation task need?

![26 tasks solved by programs of 20 to 360 bytes](assets/wall.gif)

**26 classic control and robot manipulation tasks, each solved by a Python program of 20 to 360 bytes with no neural network. The 26 programs together are 2,579 bytes, and 23 of them fit in a tweet.**

[中文版](README.zh.md) · [Leaderboard](https://tantansir.github.io/policy-golf/board.html) · [Paper (PDF)](paper/policy-golf.pdf) · [Page with replays](https://tantansir.github.io/policy-golf/) · [All sizes](results/table.md)

Jiayi Weng solved Unitree's pen-spinning task with [365 bytes of Python](https://github.com/Trinkle23897/beating-neural-nets/tree/main/unitree) and wrote that "this method can indeed apply to any robotic task right now". He calls the method Heuristic Learning: a coding agent edits a program against a fixed evaluator, and the program, not a network, is the policy. In his essay [Learning Beyond Gradients](https://github.com/Trinkle23897/learning-beyond-gradients) he calls it "a candidate for the next paradigm".

This repository takes that claim at its word and applies it across the standard list of manipulation tasks: reaching, pushing, sliding, pick-and-place, peg insertion, drawers, doors, block stacking, nut assembly, in-hand rotation, PushT, and the classic control problems as the small end of the scale. For each task it asks one question: how small can the program be?

## Results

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
| **Meta-World v3** | | | |
| drawer-close | 23 | 99.8% (499/500) | SAC, single task (v2) 100% |
| window-close | 28 | 100% (500/500) | SAC, single task (v2) 100% |
| button-press-topdown | 30 | 100% (500/500) | SAC, single task (v2) 100% |
| reach | 31 | 100% (500/500) | SAC, single task (v2) 100% |
| window-open | 31 | 100% (500/500) | SAC, single task (v2) 100% |
| drawer-open | 35 | 100% (500/500) | SAC, single task (v2) 100% |
| door-open | 43 | 100% (500/500) | SAC, single task (v2) 100% |
| push | 62 | 100% (500/500) | SAC, single task (v2) 56.7% |
| peg-insert-side | 66 | 100% (500/500) | SAC, single task (v2) 100% |
| pick-place | 68 | 100% (500/500) | SAC, single task (v2) 75% |
| **PushT (gym-pusht)** | | | |
| PushT, true block pose given | 257 | 100% (500/500) | Diffusion Policy, pixels (LeRobot checkpoint) 65.4%; agent-written state machine, state 100% |
| PushT, 96x96 picture and pusher position only | 360 | 99.4% (497/500) | Diffusion Policy, pixels (LeRobot checkpoint) 65.4%; VQ-BeT, pixels 63.8%; agent-written vision controller 97.2% |
| **robosuite with the Panda arm** | | | |
| Lift | 49 | 100% (500/500) | BC-RNN, 200 human demos 100%; MAPLE 100%; SAC, atomic actions 98% |
| PickPlaceCan | 118 | 100% (500/500) | BC-RNN, 200 human demos 100%; MAPLE 95%; SAC, atomic actions 0% |
| Stack | 128 | 100% (500/500) | MAPLE 98%; SAC, atomic actions 38%; BC-RNN, 10 human demos 38.7% |
| NutAssemblySquare | 265 | 96.4% (482/500) | BC-RNN, 200 human demos 84%; Diffusion Policy, state 93% |
| **Shadow dexterous hand (Gymnasium-Robotics)** | | | |
| In-hand rotation about z | 340 | 89.8% (449/500) | DDPG+HER 99.3% |

Success is counted on seeds 300000 to 300499, 500 episodes per task. No agent used these seeds, and the rules are fixed in [`common.py`](common.py). The last column is given for orientation. It is not a controlled comparison: those methods learn from reward or demonstrations, some from pixels, and some numbers are for earlier versions of the environments. Sources are in [`results/baselines.json`](results/baselines.json). The agents' own held-out results, on other seeds, are in [`results/extra.json`](results/extra.json) and agree within sampling error; for square nut assembly they are 191/200 against 482/500 here.

![Size of the program for each task](assets/bytes_per_task.png)

A few things stand out.

- Ten Meta-World tasks (the MT10 set) take between 23 and 68 bytes each and 417 bytes together. The hand-written policies that ship with Meta-World for the same ten tasks are 903 to 2,319 bytes each.
- FetchSlide, where the puck has to be struck so that it stops on a goal outside the arm's reach, is the hardest Fetch task for learning methods (DDPG+HER 70.8%). The program reaches 95.8%.
- PushT is solved from the 96x96 picture and the pusher position alone, with classical image moments and no network, in 360 bytes at 99.4%. The Diffusion Policy checkpoint from LeRobot, which sees the same picture, reaches 65.4%.
- The four robosuite tasks take 49 to 265 bytes. Square nut assembly, where the nut has to be turned square and lowered over a peg, is at 96.4% with 265 bytes; behaviour cloning from 200 human demonstrations is reported at 84% and Diffusion Policy at 93%. Block stacking is at 100% with 128 bytes.
- In-hand rotation with the Shadow hand is the one task where the program stays clearly below the learning result (89.8% against 99.3%).
- One byte can decide the outcome. For FetchReach the program one byte smaller than the entry succeeds in 3.2% of episodes instead of 100%; in four more tasks it loses 2 to 9 points (see "Size against success").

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

**drawer-close**, 23 bytes, 99.8%

```python
play=lambda o:o[2:6]-.3
```

Four entries of the observation minus 0.3: a forward and downward push that drags the drawer shut.

**window-close**, 28 bytes, 100%

```python
play=lambda o:o[4:8]/o[:4]-1
```

Handle position divided by hand position, minus one: a proportional controller with no written gain.

**button-press-topdown**, 30 bytes, 100%

```python
play=lambda o:(o[4:8]-o[:4])*9
```

Proportional control of the hand, and of the gripper, towards the button.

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

**drawer-open**, 35 bytes, 100%

```python
play=lambda o:(o[4],o[2]*7-1,-.1,0)
```

The hand sinks slowly and its forward speed depends on its height: the fingertip lands on the handle, creeps over it, drops behind it and pulls.

**door-open**, 43 bytes, 100%

```python
play=lambda o:(o[[2,5,4,3]]-o[[6,1,0,6]])*9
```

One circling rule around the handle: rise, pass over the handle, come down behind it and sweep back, which swings the door open.

**push**, 62 bytes, 100%

```python
play=lambda o:[*(o[4+32*(o[3]<.5):][:2]-o[:2])*9,-.2,o[2]<.08]
```

Move over the puck while sinking and close the gripper low; once the gripper has closed, the target switches from the puck to the goal and the puck is dragged there.

**peg-insert-side**, 66 bytes, 100%

```python
play=lambda o:(*(o[4:7]-o[:3],o[36:]-o[4:7])[o[3]<.44]*(1,9,9),.1)
```

The gripper closes slowly all the time. The hand goes to the peg while the fingers are open and to the hole once they hold it, moving nine times slower along the peg's axis so that the peg is lined up before its tip reaches the wall.

**pick-place**, 68 bytes, 100%

```python
play=lambda o:[*(t:=o[4+32*(o[3]<.5):][:3]-o[:3])*[9,9,2],t[2]>-.04]
```

The target is the puck while the gripper is open and the goal once it has closed; the sideways gains are larger than the vertical one, so the hand arrives above the puck before it comes down.

### PushT (gym-pusht)

**PushT, true block pose given**, 257 bytes, 100%

```python
def play(e):x,y,X,Y,t=e;r=1j**(t*.64);b=X+1j*Y+45j*r;return min((N:=(((p*1j**.5+224+288j-b)/r-p)/n).real-24,(z:=b+r*(p+n*N*((c:=abs((u:=(x+1j*y-b)/r/p)/abs(u)-1)/3)<.07))*u**c).real,z.imag)for s in(1,-1)for p,n in((60*s-84j,-1j),(99*s-30j,s),(114j,1j)))[1:]
```

For five contact points on the T, compute how far each must move inward to reach its goal position; go round the block to the point that needs it most and push it to where it belongs. One formula covers circling, stepping in and pushing.

**PushT, 96x96 picture and pusher position only**, 360 bytes, 99.4%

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

**PickPlaceCan**, 118 bytes, 100%

```python
play=lambda o:[*((o[16:18],(.15,.35))[o[18]>.96]-o[:2])*9,min(2.5-70*o[7],9-9*o[18]),0,0,0,.06-o[11]-o[7]-(o[17]>.32)]
```

The same finger-opening rule picks the can up. Once the can is higher than the bin walls the target becomes a fixed point in the can's compartment, and the fingers open when the can has crossed into it.

**Stack**, 128 bytes, 100%

```python
play=lambda o:[*(o[26:28],e:=o[23:25])[o[11]>.88]*9,6.5-5.5*o[11]-57*o[7],0,0,(e[1]**2>e[0]**2)*3.5-o[4]*5,o[28]+.01-(e@e<1e-4)]
```

Pick up the small cube with the finger-opening rule, carry it over the larger cube once it is high enough, and let go when the two are within 1 cm of each other horizontally. The gripper turns by 90 degrees when a finger would otherwise land on the lower cube.

**NutAssemblySquare**, 265 bytes, 96.4%

```python
play=lambda o:[*((N:=o[16:18])+(c:=.06-.12*(z:=o[21])*z,s:=.12*z*o[22])-o[:2],P:=(.23,.1)-N)[h:=(Z:=o[18])>.97]*20,min((o[7]-o[8]<.033)+4*(d:=Z-o[2])-.03,9-9*Z),9*o[3:5]@(o[6],-o[5]),9*o[3:5]@o[5:7],(3*((o[12]-1j*o[13])**4).imag,1667*s*c)[h],d+.044-o[7]-(P@P<9e-6)]
```

Turn the fingers across the nut's handle, grasp it and lift. Then carry the hole over the square peg while turning the nut square to it and keeping the gripper pointing straight down, and let go when the hole is within 3 mm of the peg's axis.

### Shadow dexterous hand (Gymnasium-Robotics)

**In-hand rotation about z**, 340 bytes, 89.8%

```python
t=0
def play(o):
 global t;t+=1;e=o[6]*o[10]-o[3]*o[13];z=1j**(t*.4);S=(b']jP66h68K4(GJ6NZJ`E>1TUOOOOJCR`KMORdSHURqsBOOOONARXPROQ9GG^T',b'Yd_7JD-#V67]Y92fN?SX~RL]C?D,ZOOGNOKR^S?LO9MK51MAQOOVMODL>FUQ')[e>0]
 return[3*o[14]+.5+4*e,.35]+[-1]*18 if -.1<e<.02 or t>94 else[(S[i]-79+(S[i+20]-79)*z.real+(S[i+40]-79)*z.imag)/25 for i in range(20)]
```

A step counter drives one of two ten-step gaits of fingers and wrist, chosen by the sign of the angle error; each gait is a 60-byte table found by search in the simulator. Near the target the hand opens flat and the wrist turns in proportion to the error. This is the only entry that keeps state.


## Size against success

The agents kept the cruder programs they passed on the way, and some larger alternatives. They are in [`tasks/frontier/`](tasks/frontier) and were run on the same fresh seeds as the main table.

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
| Meta-World drawer-close | 20 B: 50%, **23 B: 99.8%**, 24 B: 100% |
| Meta-World drawer-open | 32 B: 47.8%, **35 B: 100%** |
| Meta-World peg-insert-side | 59 B: 76.6%, 65 B: 98.2%, **66 B: 100%** |
| PushT, true block pose given | 244 B: 54.6%, 256 B: 92.6%, **257 B: 100%**, 353 B: 99.8% |
| PushT, 96x96 picture and pusher position only | 353 B: 96.4%, **360 B: 99.4%** |
| In-hand rotation about z | 24 B: 1%, 33 B: 2.6%, 58 B: 8.8%, 174 B: 40.4%, 265 B: 45.8%, **340 B: 89.8%** |

In FetchReach, 25 bytes give 3.2% and 26 bytes give 100%. In PushT, 256 bytes give 92.6% and 257 bytes give 100%. The Meta-World drawer can be closed by a constant action that never reads the observation: `play=lambda o:(0,1,-1,0)`, 24 bytes, 100%.

Three Meta-World results show the same thing from another side. One 68-byte file solves reach, push and pick-place unchanged, one 40-byte file solves button-press-topdown, window-open and window-close, and one 92-byte file gets 489 to 500 of 500 on all six (the agents' held-out runs; files in [`tasks/extra/`](tasks/extra)).

How close the entries are to the true minimum is known in a few cases only. For MountainCarContinuous and Acrobot, an exhaustive enumeration of every shorter expression in a stated grammar found none that meets the threshold. For FetchReach, a search over 2.9 million shorter expressions found none above 5%. The other entries are upper bounds.

## PushT

PushT is the signature task of the Diffusion Policy paper: a circular pusher has to push a T-shaped block onto a goal pose, and success means that more than 95% of the goal is covered within 300 steps.

![PushT solved from the block pose and from a 96x96 picture](assets/pusht.gif)

| Program | Input | Bytes | Success |
|---|---|---:|---:|
| this repository | true block pose | 257 | 100% |
| this repository | 96x96 picture and pusher position | 360 | 99.4% |
| agent-written state machine (Xie, Chen, Goldberg, arXiv:2608.18227) | true block pose | not reported | 100% |
| agent-written vision controller (same paper) | picture | not reported | 97.2% |
| Diffusion Policy, LeRobot checkpoint | picture and pusher position | neural network | 65.4% |
| VQ-BeT, LeRobot checkpoint | picture and pusher position | neural network | 63.8% |

Xie, Chen and Goldberg were the first to show that a program written by a coding agent, with no learned policy, solves PushT completely. What this repository adds is the size, and the pixel version in the same size class. The pixel program finds the block by a colour threshold, takes the centroid of its pixels as the position and the cube root of their third complex moment as the angle (median error 0.76 arena units and 0.20 degrees), and then runs the same five-point rule.

A third program, [`pusht_hold.py`](tasks/extra/pusht_hold.py) at 283 bytes, also holds the block in place after success: with the episode not ended at the first success, the goal is still covered at step 300 in 496/500 held-out episodes.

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

Every entry above is an upper bound. The [leaderboard](https://tantansir.github.io/policy-golf/board.html) keeps, for each task, the smallest program that solves it, and every other program that was submitted, with its success and its 95% interval.

- A task is solved at 90% success on 500 fresh episodes. The record is the solved program with the fewest bytes; the board also keeps records at 99% and at 100%.
- The board lists 82 tasks. 26 are solved and 56 are open, with no entry above the bar: more Shadow hand tasks, more robosuite tasks, the Gymnasium MuJoCo control and locomotion tasks, and the rest of Meta-World.
- To submit, put one file at `entries/TASK/YOURNAME.py` and open a pull request. A workflow checks the file and tries it on practice episodes; after the merge it is scored on 500 episodes whose seeds are derived from the hash of the merge commit, so nobody can know them in advance. Details are in [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Changes

- 2026-12-31. Three programs ended with a newline; without it PushT is 257 bytes, FetchSlide 319 and in-hand rotation 340. Pendulum has no published reward threshold; its success test was a return of -200 per episode, which a value-iteration controller reaches in only about 70% of episodes, and is now being upright and still at the last step. The leaderboard, the static check of submissions (`board.py`) and the open tasks were added.
