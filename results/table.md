# All tasks and programs of Policy Golf 1.0

Success is counted on seeds 300000 to 300499, 500 episodes per task. The programs for MT50 were run on seeds 400000 to 400499 (with the task number) and 500000 to 500499 (without), the program for the Adroit pen on 600000 to 600499, those for OnTimeBench on 700000 to 700499 and those for RUABench on 200000 to 200499. Each program was run on them once. The rules are fixed in [`common.py`](../common.py), [`ontime.py`](../ontime.py) and [`ruabench/`](../ruabench). Published results of learning methods are given for orientation: those methods learn from reward or demonstrations, some from images, and some numbers are for earlier versions of the environments. Sources are in [`baselines.json`](baselines.json).

## Success and published results

![Size of the program for each task](../assets/bytes_per_task.png)

| Task | Bytes | Success on fresh episodes | Published result of a learning method |
|---|---:|---:|---|
| **[OnTimeBench](https://github.com/ArrebolBlack/OnTimeBench)** | | | |
| Ball capture | 50 | 100% (500/500) | FoveaWAM, target pose and images 38%; π0.5, images 46% |
| Moving receptacle | 51 | 100% (500/500) | FoveaWAM, target pose and images 93%; π0.5, target pose and images 63% |
| Conveyor grasp | 55 | 99.4% (497/500) | FoveaWAM, target pose and images 100%; π0.5, images 96% |
| Occluded grasp | 55 | 99% (495/500) | FoveaWAM, target pose and images 100%; PUMA, images 84% |
| Translating grasp | 59 | 97.8% (489/500) | FoveaWAM, target pose and images 77%; DynamicVLA, images 61% |
| Wire passage | 63 | 100% (500/500) | FoveaWAM, target pose and images 100%; π0.5, images 100% |
| Ball capture on the table | 65 | 100% (500/500) | FoveaWAM, target pose and images 100%; π0.5, images 100% |
| Rotating grasp | 65 | 96.6% (483/500) | FoveaWAM, target pose and images 71%; PUMA, images 67% |
| Slider capture | 66 | 100% (500/500) | FoveaWAM, target pose and images 79%; PUMA, images 76% |
| Harmonic grasp | 68 | 97.8% (489/500) | FoveaWAM, target pose and images 99%; PUMA, images 85% |
| Rotating receptacle | 70 | 98% (490/500) | FoveaWAM, target pose and images 66%; π0.5, target pose and images 11% |
| Can capture | 78 | 99.2% (496/500) | FoveaWAM, target pose and images 100%; PUMA, images 100% |
| Post-impact grasp | 80 | 98.4% (492/500) | FoveaWAM, target pose and images 87%; π0.5, target pose and images 68% |
| Full wire passage | 86 | 100% (500/500) | FoveaWAM, target pose and images 40%; DynamicVLA, images 12% |
| **[RUABench, state version](https://github.com/RLinf/RUABench)** | | | |
| Catch Balls | 101 | 98.4% (492/500) |  |
| Bank Ball | 253 | 95.8% (479/500) |  |
| **[Classic control (Gymnasium)](https://gymnasium.farama.org/environments/classic_control/)** | | | |
| MountainCarContinuous | 20 | 100% (500/500) | reaches the environment's published reward threshold |
| Acrobot | 22 | 91.6% (458/500) | the bar is a mean return of -100; this program averages -84 |
| CartPole | 25 | 100% (500/500) | reaches the environment's published reward threshold |
| Pendulum swing-up | 29 | 100% (500/500) | no reward threshold; success here means upright and still at the last step. Mean return -165 |
| MountainCar | 37 | 100% (500/500) | reaches the environment's published reward threshold |
| **[Fetch arm (Gymnasium-Robotics v4)](https://robotics.farama.org/envs/fetch/)** | | | |
| FetchReach | 26 | 100% (500/500) | DDPG+HER 100% |
| FetchPickAndPlace | 66 | 100% (500/500) | DDPG+HER 92.6% |
| FetchPush | 101 | 100% (500/500) | DDPG+HER 99.7% |
| FetchSlide | 319 | 95.8% (479/500) | DDPG+HER 70.8% |
| **[Meta-World from a camera](https://meta-world.github.io/)** | | | |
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
| **[PushT (gym-pusht)](https://github.com/huggingface/gym-pusht)** | | | |
| PushT, block pose given | 257 | 100% (500/500) | agent-written state machine, state 100% |
| PushT, image and pusher position | 360 | 99.4% (497/500) | Diffusion Policy, pixels (LeRobot checkpoint) 65.4%; VQ-BeT, pixels 63.8%; agent-written vision controller 97.2% |
| **[robosuite with the Panda arm](https://robosuite.ai/)** | | | |
| Lift | 49 | 100% (500/500) | BC-RNN, 200 human demos 100%; MAPLE 100%; SAC, atomic actions 98% |
| Door | 75 | 99.6% (498/500) | MAPLE 100%; SAC, atomic actions 0% |
| PickPlaceCan | 95 | 98.4% (492/500) | BC-RNN, 200 human demos 100%; MAPLE 95%; SAC, atomic actions 0% |
| Stack | 125 | 100% (500/500) | MAPLE 98%; SAC, atomic actions 38%; BC-RNN, 10 human demos 38.7% |
| NutAssemblyRound | 129 | 100% (500/500) | MAPLE 99%; SAC, atomic actions 0% |
| NutAssemblySquare | 186 | 98.2% (491/500) | BC-RNN, 200 human demos 84%; Diffusion Policy, state 93% |
| **[Dexterous hands: Shadow and Adroit (Gymnasium-Robotics)](https://robotics.farama.org/)** | | | |
| Adroit hammer | 71 | 100% (500/500) | H-InDex, 25 demonstrations 100%; DAPG, 25 demonstrations 98.5%; VRL3, 25 demonstrations 97% |
| Adroit door | 78 | 99.4% (497/500) | MVP features, DAPG, 25 demonstrations 100%; DAPG, 25 demonstrations 99.3%; VRL3, 25 demonstrations 98%; H-InDex, 25 demonstrations 96% |
| Adroit relocate | 142 | 99.4% (497/500) | VRL3, 25 demonstrations 97%; DAPG, 25 demonstrations 93.7% |
| Adroit pen | 209 | 96.6% (483/500) | DAPG, 25 demonstrations 97%; VRL3, 25 demonstrations 92%; H-InDex, 25 demonstrations 90% |
| In-hand rotation about z | 290 | 97.8% (489/500) | DDPG+HER 99.3% |
| **[Humanoid: Unitree H1 (HumanoidBench)](https://humanoid-bench.github.io/)** | | | |
| H1 stand | 46 | 99.6% (498/500) | reaches the environment's published reward threshold |
| H1 walk | 75 | 99.4% (497/500) | reaches the environment's published reward threshold |

**The 50 tasks of Meta-World v3**: 2,244 bytes together; the scripted policies shipped with the benchmark take 91,793. Gato is one network for all 50 tasks, distilled from single-task experts. The last column is the better of SAC and PPO trained on the task alone, read from Fig. 11 of the Meta-World paper.

| Task | Bytes | Success | Shipped script, bytes | Gato specialist | RL trained on this task alone |
|---|---:|---:|---:|---:|---:|
| door-close | 22 | 100% (500/500) | 1,970 | 99.4% | 100% |
| drawer-close | 22 | 100% (500/500) | 1,803 | 100% | 100% |
| button-press-wall | 24 | 100% (500/500) | 1,972 | 100% | 100% |
| coffee-button | 24 | 100% (500/500) | 1,358 | 100% | 100% |
| hammer | 24 | 100% (500/500) | 2,417 | 99.8% | 100% |
| handle-press | 26 | 100% (500/500) | 1,335 | 94.6% | 100% |
| button-press | 27 | 100% (500/500) | 1,792 | 99.6% | 100% |
| faucet-open | 27 | 100% (500/500) | 1,425 | 99.6% | 100% |
| faucet-close | 28 | 100% (500/500) | 1,427 | 98.2% | 100% |
| window-close | 28 | 100% (500/500) | 1,414 | 100% | 100% |
| plate-slide | 29 | 100% (500/500) | 1,529 | 98.4% | 100% |
| button-press-topdown | 30 | 100% (500/500) | 1,286 | 99.6% | 100% |
| button-press-topdown-wall | 30 | 100% (500/500) | 1,321 | 99.8% | 100% |
| handle-press-side | 30 | 100% (500/500) | 1,308 | 97.2% | 100% |
| plate-slide-back-side | 31 | 100% (500/500) | 1,420 | 100% | 100% |
| plate-slide-side | 31 | 100% (500/500) | 1,645 | 100% | 100% |
| reach | 31 | 100% (500/500) | 903 | 79.6% | 100% |
| window-open | 31 | 100% (500/500) | 1,416 | 100% | 100% |
| door-lock | 33 | 100% (500/500) | 1,499 | 98.6% | 100% |
| door-unlock | 33 | 100% (500/500) | 1,394 | 99.4% | 100% |
| lever-pull | 33 | 100% (500/500) | 1,411 | 98% | 100% |
| drawer-open | 35 | 100% (500/500) | 1,767 | 99.2% | 100% |
| plate-slide-back | 35 | 100% (500/500) | 1,594 | 99.4% | 100% |
| dial-turn | 38 | 100% (500/500) | 1,382 | 91.6% | 100% |
| handle-pull | 40 | 100% (500/500) | 1,465 | 99.2% | 100% |
| reach-wall | 40 | 100% (500/500) | 1,423 | 80.2% | 100% |
| door-open | 43 | 100% (500/500) | 1,574 | 100% | 100% |
| handle-pull-side | 44 | 100% (500/500) | 1,726 | 99.2% | 100% |
| sweep | 46 | 100% (500/500) | 1,927 | 94.8% | 100% |
| stick-push | 47 | 100% (500/500) | 2,384 | 96.6% | 73.3% |
| peg-unplug-side | 48 | 100% (500/500) | 1,833 | 99.4% | 73.3% |
| pick-out-of-hole | 51 | 100% (500/500) | 2,321 | 96.6% | 76.7% |
| pick-place | 51 | 100% (500/500) | 2,263 | 99% | 75% |
| push | 51 | 100% (500/500) | 2,124 | 94.4% | 56.7% |
| sweep-into | 52 | 100% (500/500) | 1,824 | 96.2% | 100% |
| disassemble | 53 | 98.2% (491/500) | 2,118 | 92.4% | 76.7% |
| push-back | 55 | 100% (500/500) | 2,081 | 98.4% | 100% |
| coffee-push | 56 | 100% (500/500) | 1,916 | 97.4% | 100% |
| coffee-pull | 60 | 100% (500/500) | 1,822 | 98% | 100% |
| shelf-place | 64 | 100% (500/500) | 2,344 | 95.8% | 66.7% |
| soccer | 65 | 100% (500/500) | 1,845 | 96.8% | 100% |
| peg-insert-side | 66 | 100% (500/500) | 2,319 | 99.2% | 100% |
| pick-place-wall | 67 | 99.6% (498/500) | 2,947 | 98.6% | 76.7% |
| push-wall | 67 | 100% (500/500) | 2,483 | 78.4% | 73.3% |
| assembly | 76 | 100% (500/500) | 2,663 | 98% | 70% |
| box-close | 76 | 99.2% (496/500) | 2,391 | 95.8% | 70% |
| bin-picking | 77 | 95.4% (477/500) | 2,507 | 95.4% | 53.3% |
| hand-insert | 77 | 100% (500/500) | 2,173 | 96% | 100% |
| stick-pull | 84 | 98.4% (492/500) | 2,418 | 88.2% | 66.7% |
| basketball | 86 | 99.8% (499/500) | 2,114 | 96.4% | 95% |

## OnTimeBench, task by task

| Task | Own program, bytes | Official test | 500 new scenes | The one program: official test | 500 new scenes | FoveaWAM | Best other network |
|---|---:|---:|---:|---:|---:|---:|---|
| Harmonic grasp | 68 | 98% | 97.8% | 91% | 91.4% | 99% | 85% (PUMA) |
| Conveyor grasp | 55 | 99% | 99.4% | 100% | 100% | 100% | 96% (π0.5) |
| Translating grasp | 59 | 98% | 97.8% | 97% | 99% | 77% | 61% (DynamicVLA) |
| Rotating grasp | 65 | 96% | 96.6% | 94% | 91.2% | 71% | 67% (PUMA) |
| Occluded grasp | 55 | 100% | 99% | 100% | 100% | 100% | 84% (PUMA) |
| Moving receptacle | 51 | 100% | 100% | 100% | 100% | 93% | 63% (π0.5 + target pose) |
| Rotating receptacle | 70 | 100% | 98% | 100% | 100% | 66% | 11% (π0.5 + target pose) |
| Wire passage | 63 | 100% | 100% | 100% | 100% | 100% | 100% (π0.5) |
| Full wire passage | 86 | 100% | 100% | 100% | 100% | 40% | 12% (DynamicVLA) |
| Ball capture | 50 | 100% | 100% | 100% | 100% | 38% | 46% (π0.5) |
| Ball capture on the table | 65 | 100% | 100% | 100% | 100% | 100% | 100% (π0.5) |
| Slider capture | 66 | 100% | 100% | 95% | 92.6% | 79% | 76% (PUMA) |
| Can capture | 78 | 100% | 99.2% | 98% | 98.2% | 100% | 100% (PUMA) |
| Post-impact grasp | 80 | 99% | 98.4% | 99% | 98.4% | 87% | 68% (π0.5 + target pose) |

## Sizes in other units and cruder programs

![Success of successively larger programs](../assets/size_vs_success.png)

| task | file | bytes | tokens | AST nodes | success | n | mean steps |
|---|---|---:|---:|---:|---:|---:|---:|
| otb-ball-capture | tasks/otb-ball-capture.py | 50 | 38 | 48 | 100% | 500 | 42 |
| otb-moving-receptacle | tasks/otb-moving-receptacle.py | 51 | 38 | 40 | 100% | 500 | 71 |
| otb-conveyor-grasp | tasks/otb-conveyor-grasp.py | 55 | 40 | 47 | 99.4% | 500 | 63 |
| otb-occluded-grasp | tasks/otb-occluded-grasp.py | 55 | 40 | 47 | 99% | 500 | 63 |
| otb-translating-grasp | tasks/otb-translating-grasp.py | 59 | 42 | 50 | 97.8% | 500 | 60 |
| otb-wire-passage | tasks/otb-wire-passage.py | 63 | 44 | 44 | 100% | 500 | 54 |
| otb-ball-capture-on-table | tasks/otb-ball-capture-on-table.py | 65 | 50 | 65 | 100% | 500 | 32 |
| otb-rotating-grasp | tasks/otb-rotating-grasp.py | 65 | 47 | 57 | 96.6% | 500 | 65 |
| otb-slider-capture | tasks/otb-slider-capture.py | 66 | 50 | 65 | 100% | 500 | 32 |
| otb-harmonic-grasp | tasks/otb-harmonic-grasp.py | 68 | 52 | 57 | 97.8% | 500 | 45 |
| otb-rotating-receptacle | tasks/otb-rotating-receptacle.py | 70 | 54 | 62 | 98% | 500 | 91 |
| otb-can-capture | tasks/otb-can-capture.py | 78 | 58 | 69 | 99.2% | 500 | 35 |
| otb-post-impact-grasp | tasks/otb-post-impact-grasp.py | 80 | 66 | 79 | 98.4% | 500 | 86 |
| otb-full-wire-passage | tasks/otb-full-wire-passage.py | 86 | 53 | 62 | 100% | 500 | 82 |
| rua-catch | tasks/rua-catch.py | 101 | 79 | 93 | 98.4% | 500 | 691 |
| rua-bank | tasks/rua-bank.py | 253 | 208 | 255 | 95.8% | 500 | 1176 |
| mountaincar-cont | tasks/mountaincar-cont.py | 20 | 11 | 15 | 100% | 500 | 150 |
| acrobot | tasks/acrobot.py | 22 | 13 | 18 | 91.6% | 500 | 85 |
| cartpole | tasks/cartpole.py | 25 | 14 | 19 | 100% | 500 | 500 |
| pendulum | tasks/pendulum.py | 29 | 20 | 25 | 100% | 500 | 200 |
| mountaincar | tasks/mountaincar.py | 37 | 25 | 30 | 100% | 500 | 105 |
| fetch-reach | tasks/fetch-reach.py | 26 | 17 | 22 | 100% | 500 | 30 |
| fetch-pick | tasks/fetch-pick.py | 66 | 52 | 58 | 100% | 500 | 25 |
| fetch-push | tasks/fetch-push.py | 101 | 81 | 104 | 100% | 500 | 18 |
| fetch-slide | tasks/fetch-slide.py | 319 | 238 | 304 | 95.8% | 500 | 28 |
| mw-door-close | tasks/mw-door-close.py | 22 | 12 | 14 | 100% | 500 | 81 |
| mw-drawer-close | tasks/mw-drawer-close.py | 22 | 13 | 16 | 100% | 500 | 20 |
| mw-button-press-wall | tasks/mw-button-press-wall.py | 24 | 13 | 16 | 100% | 500 | 37 |
| mw-coffee-button | tasks/mw-coffee-button.py | 24 | 13 | 16 | 100% | 500 | 68 |
| mw-hammer | tasks/mw-hammer.py | 24 | 14 | 17 | 100% | 500 | 34 |
| mw-handle-press | tasks/mw-handle-press.py | 26 | 17 | 22 | 100% | 500 | 239 |
| mw-button-press | tasks/mw-button-press.py | 27 | 17 | 22 | 100% | 500 | 76 |
| mw-faucet-open | tasks/mw-faucet-open.py | 27 | 16 | 20 | 100% | 500 | 81 |
| mw-faucet-close | tasks/mw-faucet-close.py | 28 | 16 | 20 | 100% | 500 | 72 |
| mw-window-close | tasks/mw-window-close.py | 28 | 19 | 25 | 100% | 500 | 279 |
| mw-plate-slide | tasks/mw-plate-slide.py | 29 | 18 | 19 | 100% | 500 | 136 |
| mw-button-press-topdown | tasks/mw-button-press-topdown.py | 30 | 21 | 25 | 100% | 500 | 254 |
| mw-button-press-topdown-wall | tasks/mw-button-press-topdown-wall.py | 30 | 21 | 25 | 100% | 500 | 254 |
| mw-handle-press-side | tasks/mw-handle-press-side.py | 30 | 21 | 25 | 100% | 500 | 317 |
| mw-plate-slide-back-side | tasks/mw-plate-slide-back-side.py | 31 | 22 | 25 | 100% | 500 | 31 |
| mw-plate-slide-side | tasks/mw-plate-slide-side.py | 31 | 22 | 25 | 100% | 500 | 45 |
| mw-reach | tasks/mw-reach.py | 31 | 21 | 26 | 100% | 500 | 236 |
| mw-window-open | tasks/mw-window-open.py | 31 | 21 | 25 | 100% | 500 | 61 |
| mw-door-lock | tasks/mw-door-lock.py | 33 | 23 | 28 | 100% | 500 | 205 |
| mw-door-unlock | tasks/mw-door-unlock.py | 33 | 23 | 28 | 100% | 500 | 113 |
| mw-lever-pull | tasks/mw-lever-pull.py | 33 | 24 | 30 | 100% | 500 | 328 |
| mw-drawer-open | tasks/mw-drawer-open.py | 35 | 25 | 29 | 100% | 500 | 135 |
| mw-plate-slide-back | tasks/mw-plate-slide-back.py | 35 | 25 | 29 | 100% | 500 | 34 |
| mw-dial-turn | tasks/mw-dial-turn.py | 38 | 28 | 33 | 100% | 500 | 86 |
| mw-handle-pull | tasks/mw-handle-pull.py | 40 | 25 | 28 | 100% | 500 | 175 |
| mw-reach-wall | tasks/mw-reach-wall.py | 40 | 30 | 35 | 100% | 500 | 116 |
| mw-door-open | tasks/mw-door-open.py | 43 | 34 | 32 | 100% | 500 | 168 |
| mw-handle-pull-side | tasks/mw-handle-pull-side.py | 44 | 34 | 32 | 100% | 500 | 322 |
| mw-sweep | tasks/mw-sweep.py | 46 | 34 | 41 | 100% | 500 | 82 |
| mw-stick-push | tasks/mw-stick-push.py | 47 | 35 | 43 | 100% | 500 | 53 |
| mw-peg-unplug-side | tasks/mw-peg-unplug-side.py | 48 | 38 | 40 | 100% | 500 | 219 |
| mw-pick-out-of-hole | tasks/mw-pick-out-of-hole.py | 51 | 40 | 46 | 100% | 500 | 269 |
| mw-pick-place | tasks/mw-pick-place.py | 51 | 40 | 46 | 100% | 500 | 76 |
| mw-push | tasks/mw-push.py | 51 | 40 | 46 | 100% | 500 | 79 |
| mw-sweep-into | tasks/mw-sweep-into.py | 52 | 40 | 46 | 100% | 500 | 184 |
| mw-disassemble | tasks/mw-disassemble.py | 53 | 43 | 52 | 98.2% | 500 | 203 |
| mw-push-back | tasks/mw-push-back.py | 55 | 43 | 49 | 100% | 500 | 115 |
| mw-coffee-push | tasks/mw-coffee-push.py | 56 | 43 | 49 | 100% | 500 | 93 |
| mw-coffee-pull | tasks/mw-coffee-pull.py | 60 | 48 | 56 | 100% | 500 | 135 |
| mw-shelf-place | tasks/mw-shelf-place.py | 64 | 52 | 59 | 100% | 500 | 209 |
| mw-soccer | tasks/mw-soccer.py | 65 | 52 | 59 | 100% | 500 | 107 |
| mw-peg-insert-side | tasks/mw-peg-insert-side.py | 66 | 53 | 61 | 100% | 500 | 146 |
| mw-pick-place-wall | tasks/mw-pick-place-wall.py | 67 | 53 | 61 | 99.6% | 500 | 99 |
| mw-push-wall | tasks/mw-push-wall.py | 67 | 56 | 60 | 100% | 500 | 71 |
| mw-assembly | tasks/mw-assembly.py | 76 | 60 | 67 | 100% | 500 | 72 |
| mw-box-close | tasks/mw-box-close.py | 76 | 62 | 70 | 99.2% | 500 | 182 |
| mw-bin-picking | tasks/mw-bin-picking.py | 77 | 62 | 70 | 95.4% | 500 | 292 |
| mw-hand-insert | tasks/mw-hand-insert.py | 77 | 62 | 70 | 100% | 500 | 253 |
| mw-stick-pull | tasks/mw-stick-pull.py | 84 | 55 | 60 | 98.4% | 500 | 92 |
| mw-basketball | tasks/mw-basketball.py | 86 | 71 | 79 | 99.8% | 500 | 154 |
| pix-drawer-close | tasks/pix-drawer-close.py | 22 | 13 | 16 | 100% | 500 | 20 |
| pix-door-open | tasks/pix-door-open.py | 42 | 21 | 24 | 100% | 500 | 150 |
| pix-window-close | tasks/pix-window-close.py | 43 | 24 | 26 | 100% | 500 | 62 |
| pix-window-open | tasks/pix-window-open.py | 45 | 24 | 26 | 100% | 500 | 100 |
| pix-button-press-topdown | tasks/pix-button-press-topdown.py | 57 | 35 | 41 | 94.2% | 500 | 253 |
| pix-reach | tasks/pix-reach.py | 57 | 35 | 41 | 99% | 500 | 283 |
| pix-drawer-open | tasks/pix-drawer-open.py | 66 | 43 | 48 | 100% | 500 | 144 |
| pix-push | tasks/pix-push.py | 106 | 72 | 84 | 97.2% | 500 | 76 |
| pix-peg-insert-side | tasks/pix-peg-insert-side.py | 142 | 102 | 121 | 98.6% | 500 | 164 |
| pix-pick-place | tasks/pix-pick-place.py | 148 | 106 | 125 | 96% | 500 | 97 |
| pusht | tasks/pusht.py | 257 | 185 | 228 | 100% | 500 | 117 |
| pusht-pixels | tasks/pusht-pixels.py | 360 | 251 | 305 | 99.4% | 500 | 113 |
| rs-Lift | tasks/rs-Lift.py | 49 | 36 | 40 | 100% | 500 | 87 |
| rs-Door | tasks/rs-Door.py | 75 | 57 | 67 | 99.6% | 500 | 60 |
| rs-PickPlaceCan | tasks/rs-PickPlaceCan.py | 95 | 75 | 78 | 98.4% | 500 | 175 |
| rs-Stack | tasks/rs-Stack.py | 125 | 89 | 107 | 100% | 500 | 126 |
| rs-NutAssemblyRound | tasks/rs-NutAssemblyRound.py | 129 | 99 | 107 | 100% | 500 | 116 |
| rs-NutAssemblySquare | tasks/rs-NutAssemblySquare.py | 186 | 143 | 164 | 98.2% | 500 | 144 |
| adroit-hammer | tasks/adroit-hammer.py | 71 | 56 | 64 | 100% | 500 | 39 |
| adroit-door | tasks/adroit-door.py | 78 | 64 | 84 | 99.4% | 500 | 41 |
| adroit-relocate | tasks/adroit-relocate.py | 142 | 105 | 131 | 99.4% | 500 | 37 |
| adroit-pen | tasks/adroit-pen.py | 209 | 99 | 114 | 96.6% | 500 | 74 |
| hand-rotz | tasks/hand-rotz.py | 290 | 114 | 130 | 97.8% | 500 | 39 |
| h1-stand | tasks/h1-stand.py | 46 | 34 | 40 | 99.6% | 500 | 997 |
| h1-walk | tasks/h1-walk.py | 75 | 58 | 71 | 99.4% | 500 | 996 |

Cruder and alternative programs (tasks/frontier), same seeds:

| task | file | bytes | success | n |
|---|---|---:|---:|---:|
| mt50-id | tasks/frontier/mt50-id_263.py | 263 | 98.8% | 25000 |
| mt50-id | tasks/frontier/mt50-id_292.py | 292 | 98.4% | 25000 |
| mt50 | tasks/frontier/mt50_51.py | 51 | 53.5% | 25000 |
| otb-harmonic-grasp | tasks/frontier/otb-harmonic-grasp_55.py | 55 | 74.6% | 500 |
| otb-harmonic-grasp | tasks/frontier/otb-harmonic-grasp_60.py | 60 | 94.6% | 500 |
| otb-rotating-grasp | tasks/frontier/otb-rotating-grasp_59.py | 59 | 82.2% | 500 |
| otb-moving-receptacle | tasks/frontier/otb-moving-receptacle_47.py | 47 | 75.2% | 500 |
| otb-rotating-receptacle | tasks/frontier/otb-rotating-receptacle_64.py | 64 | 56.6% | 500 |
| otb-ball-capture | tasks/frontier/otb-ball-capture_42.py | 42 | 72% | 500 |
| otb-ball-capture | tasks/frontier/otb-ball-capture_44.py | 44 | 84.4% | 500 |
| otb-ball-capture | tasks/frontier/otb-ball-capture_47.py | 47 | 87.8% | 500 |
| otb-can-capture | tasks/frontier/otb-can-capture_66.py | 66 | 77.6% | 500 |
| otb-post-impact-grasp | tasks/frontier/otb-post-impact-grasp_78.py | 78 | 90% | 500 |
| acrobot | tasks/frontier/acrobot_34.py | 34 | 94.4% | 500 |
| cartpole | tasks/frontier/cartpole_24.py | 24 | 91.4% | 500 |
| pendulum | tasks/frontier/pendulum_25.py | 25 | 98.4% | 500 |
| pendulum | tasks/frontier/pendulum_40.py | 40 | 100% | 500 |
| mountaincar | tasks/frontier/mountaincar_30.py | 30 | 22.2% | 500 |
| fetch-reach | tasks/frontier/fetch-reach_21.py | 21 | 2.4% | 500 |
| fetch-reach | tasks/frontier/fetch-reach_25.py | 25 | 3.2% | 500 |
| fetch-reach | tasks/frontier/fetch-reach_30.py | 30 | 100% | 500 |
| fetch-pick | tasks/frontier/fetch-pick_60.py | 60 | 81.8% | 500 |
| fetch-pick | tasks/frontier/fetch-pick_61.py | 61 | 87.4% | 500 |
| fetch-pick | tasks/frontier/fetch-pick_64.py | 64 | 92% | 500 |
| fetch-pick | tasks/frontier/fetch-pick_65.py | 65 | 95.4% | 500 |
| fetch-push | tasks/frontier/fetch-push_21.py | 21 | 5% | 500 |
| fetch-push | tasks/frontier/fetch-push_82.py | 82 | 35.2% | 500 |
| fetch-push | tasks/frontier/fetch-push_97.py | 97 | 99% | 500 |
| fetch-push | tasks/frontier/fetch-push_98.py | 98 | 99.6% | 500 |
| fetch-push | tasks/frontier/fetch-push_99.py | 99 | 99.6% | 500 |
| fetch-slide | tasks/frontier/fetch-slide_216.py | 216 | 70.2% | 500 |
| fetch-slide | tasks/frontier/fetch-slide_232.py | 232 | 77.8% | 500 |
| fetch-slide | tasks/frontier/fetch-slide_296.py | 296 | 91.8% | 500 |
| fetch-slide | tasks/frontier/fetch-slide_312.py | 312 | 95.6% | 500 |
| mw-drawer-close | tasks/frontier/mw-drawer-close_20.py | 20 | 50% | 500 |
| mw-drawer-close | tasks/frontier/mw-drawer-close_23.py | 23 | 99.8% | 500 |
| mw-drawer-close | tasks/frontier/mw-drawer-close_24.py | 24 | 100% | 500 |
| mw-drawer-open | tasks/frontier/mw-drawer-open_32.py | 32 | 47.8% | 500 |
| mw-peg-insert-side | tasks/frontier/mw-peg-insert-side_59.py | 59 | 76.6% | 500 |
| mw-peg-insert-side | tasks/frontier/mw-peg-insert-side_65.py | 65 | 98.2% | 500 |
| pusht | tasks/frontier/pusht_244.py | 244 | 54.6% | 500 |
| pusht | tasks/frontier/pusht_256.py | 256 | 92.6% | 500 |
| pusht | tasks/frontier/pusht_353.py | 353 | 99.8% | 500 |
| pusht-pixels | tasks/frontier/pusht-pixels_353.py | 353 | 96.4% | 500 |
| rs-Lift | tasks/frontier/rs-Lift_41.py | 41 | 98.2% | 500 |
| rs-PickPlaceCan | tasks/frontier/rs-PickPlaceCan_118.py | 118 | 100% | 500 |
| hand-rotz | tasks/frontier/hand-rotz_24.py | 24 | 1% | 500 |
| hand-rotz | tasks/frontier/hand-rotz_33.py | 33 | 2.6% | 500 |
| hand-rotz | tasks/frontier/hand-rotz_58.py | 58 | 8.8% | 500 |
| hand-rotz | tasks/frontier/hand-rotz_174.py | 174 | 40.4% | 500 |
| hand-rotz | tasks/frontier/hand-rotz_219.py | 219 | 95.6% | 500 |
| hand-rotz | tasks/frontier/hand-rotz_252.py | 252 | 96.2% | 500 |
| hand-rotz | tasks/frontier/hand-rotz_265.py | 265 | 45.8% | 500 |
| mw-assembly | tasks/frontier/mw-assembly_74.py | 74 | 100% | 500 |
| mw-basketball | tasks/frontier/mw-basketball_76.py | 76 | 95% | 500 |
| mw-bin-picking | tasks/frontier/mw-bin-picking_70.py | 70 | 59% | 500 |
| mw-bin-picking | tasks/frontier/mw-bin-picking_75.py | 75 | 76.8% | 500 |
| mw-box-close | tasks/frontier/mw-box-close_67.py | 67 | 97% | 500 |
| mw-button-press | tasks/frontier/mw-button-press_24.py | 24 | 57.2% | 500 |
| mw-button-press-topdown-wall | tasks/frontier/mw-button-press-topdown-wall_28.py | 28 | 41.8% | 500 |
| mw-button-press-wall | tasks/frontier/mw-button-press-wall_23.py | 23 | 23.4% | 500 |
| mw-coffee-button | tasks/frontier/mw-coffee-button_20.py | 20 | 88.2% | 500 |
| mw-coffee-pull | tasks/frontier/mw-coffee-pull_56.py | 56 | 68.4% | 500 |
| mw-coffee-pull | tasks/frontier/mw-coffee-pull_57.py | 57 | 93.6% | 500 |
| mw-coffee-push | tasks/frontier/mw-coffee-push_38.py | 38 | 79.4% | 500 |
| mw-dial-turn | tasks/frontier/mw-dial-turn_26.py | 26 | 40.4% | 500 |
| mw-dial-turn | tasks/frontier/mw-dial-turn_29.py | 29 | 94.2% | 500 |
| mw-dial-turn | tasks/frontier/mw-dial-turn_30.py | 30 | 69.4% | 500 |
| mw-dial-turn | tasks/frontier/mw-dial-turn_33.py | 33 | 98.4% | 500 |
| mw-disassemble | tasks/frontier/mw-disassemble_45.py | 45 | 89.2% | 500 |
| mw-door-lock | tasks/frontier/mw-door-lock_30.py | 30 | 74.4% | 500 |
| mw-door-lock | tasks/frontier/mw-door-lock_31.py | 31 | 61.8% | 500 |
| mw-door-unlock | tasks/frontier/mw-door-unlock_30.py | 30 | 70% | 500 |
| mw-door-unlock | tasks/frontier/mw-door-unlock_31.py | 31 | 94.2% | 500 |
| mw-faucet-close | tasks/frontier/mw-faucet-close_26.py | 26 | 80% | 500 |
| mw-faucet-close | tasks/frontier/mw-faucet-close_27.py | 27 | 97.6% | 500 |
| mw-faucet-open | tasks/frontier/mw-faucet-open_26.py | 26 | 98.6% | 500 |
| mw-hand-insert | tasks/frontier/mw-hand-insert_51.py | 51 | 80.4% | 500 |
| mw-hand-insert | tasks/frontier/mw-hand-insert_58.py | 58 | 95% | 500 |
| mw-handle-press-side | tasks/frontier/mw-handle-press-side_26.py | 26 | 90.4% | 500 |
| mw-handle-press-side | tasks/frontier/mw-handle-press-side_29.py | 29 | 96.8% | 500 |
| mw-handle-pull-side | tasks/frontier/mw-handle-pull-side_39.py | 39 | 48.8% | 500 |
| mw-handle-pull-side | tasks/frontier/mw-handle-pull-side_40.py | 40 | 65.2% | 500 |
| mw-handle-pull-side | tasks/frontier/mw-handle-pull-side_43.py | 43 | 90% | 500 |
| mw-lever-pull | tasks/frontier/mw-lever-pull_28.py | 28 | 94.4% | 500 |
| mw-peg-unplug-side | tasks/frontier/mw-peg-unplug-side_30.py | 30 | 48.2% | 500 |
| mw-pick-place-wall | tasks/frontier/mw-pick-place-wall_51.py | 51 | 75.2% | 500 |
| mw-plate-slide | tasks/frontier/mw-plate-slide_25.py | 25 | 50.2% | 500 |
| mw-plate-slide-side | tasks/frontier/mw-plate-slide-side_24.py | 24 | 98.8% | 500 |
| mw-push-wall | tasks/frontier/mw-push-wall_60.py | 60 | 71.4% | 500 |
| mw-push-wall | tasks/frontier/mw-push-wall_64.py | 64 | 97.8% | 500 |
| mw-reach-wall | tasks/frontier/mw-reach-wall_31.py | 31 | 79% | 500 |
| mw-reach-wall | tasks/frontier/mw-reach-wall_31b.py | 31 | 96.8% | 500 |
| mw-reach-wall | tasks/frontier/mw-reach-wall_34.py | 34 | 99.8% | 500 |
| mw-reach-wall | tasks/frontier/mw-reach-wall_35.py | 35 | 100% | 500 |
| mw-shelf-place | tasks/frontier/mw-shelf-place_51.py | 51 | 92.4% | 500 |
| mw-soccer | tasks/frontier/mw-soccer_47.py | 47 | 48.8% | 500 |
| mw-soccer | tasks/frontier/mw-soccer_51.py | 51 | 99.4% | 500 |
| mw-stick-pull | tasks/frontier/mw-stick-pull_83.py | 83 | 96.8% | 500 |
| mw-stick-push | tasks/frontier/mw-stick-push_38.py | 38 | 98.6% | 500 |
| mw-sweep | tasks/frontier/mw-sweep_40.py | 40 | 42.6% | 500 |
| mw-sweep | tasks/frontier/mw-sweep_45.py | 45 | 99.6% | 500 |
| mw-sweep-into | tasks/frontier/mw-sweep-into_45.py | 45 | 57.2% | 500 |
| rs-NutAssemblyRound | tasks/frontier/rs-NutAssemblyRound_120.py | 120 | 99.8% | 500 |
| rs-Door | tasks/frontier/rs-Door_67.py | 67 | 95.6% | 500 |
| hand-reach | tasks/frontier/hand-reach_258.py | 258 | 82.6% | 500 |
| hand-egg | tasks/frontier/hand-egg_602.py | 602 | 39.6% | 500 |
| hand-pen | tasks/frontier/hand-pen_401.py | 401 | 39.4% | 500 |
| hand-xyz | tasks/frontier/hand-xyz_522.py | 522 | 3% | 500 |
| pix-reach | tasks/frontier/pix-reach_55.py | 55 | 93.8% | 500 |
| pix-push | tasks/frontier/pix-push_104.py | 104 | 95% | 500 |
| pix-pick-place | tasks/frontier/pix-pick-place_142.py | 142 | 92% | 500 |
| pix-window-close | tasks/frontier/pix-window-close_42.py | 42 | 99.8% | 500 |
| pix-door-open | tasks/frontier/pix-door-open_62.py | 62 | 100% | 500 |
| pix-peg-insert-side | tasks/frontier/pix-peg-insert-side_124.py | 124 | 93.8% | 500 |
| adroit-door | tasks/frontier/adroit-door_73.py | 73 | 89% | 500 |
| adroit-door | tasks/frontier/adroit-door_107.py | 107 | 92.8% | 500 |
| adroit-hammer | tasks/frontier/adroit-hammer_70.py | 70 | 90% | 500 |
| adroit-pen | tasks/frontier/adroit-pen_205.py | 205 | 44.8% | 500 |
| adroit-pen | tasks/frontier/adroit-pen_260.py | 260 | 62.6% | 500 |
| adroit-pen | tasks/frontier/adroit-pen_439.py | 439 | 92.2% | 500 |
| h1-stand | tasks/frontier/h1-stand_43.py | 43 | 93.8% | 500 |
| h1-walk | tasks/frontier/h1-walk_134.py | 134 | 91.6% | 500 |

## The programs

The files are in [`tasks/`](../tasks). The programs other than the five of classic control have a commented version in [`tasks/readable/`](../tasks/readable); [`check_readable.py`](../check_readable.py) calls both versions on real episodes, and over about 75,000 steps the actions are identical except for rounding differences of at most 4.4e-16 in two programs. One byte can decide the outcome. For FetchReach the program one byte smaller than the entry succeeds in 3.2% of episodes instead of 100%; in 12 more tasks it fails in up to 77% of the episodes.

### [OnTimeBench](https://github.com/ArrebolBlack/OnTimeBench)

**Ball capture**, 50 bytes, 100%

```python
play=lambda o:[o[9]-o[0],0,o[11]**4*7]*2+[o[32]<3]
```

Line up with the ball and go up with the fourth power of its height: from a steep ramp the ball starts higher and arrives earlier, and the two effects cancel. The fingers close for three steps to a gap narrower than the ball, which then lands on them as on rails.

**Moving receptacle**, 51 bytes, 100%

```python
play=lambda o:[*(o[9:11]-o[:2])*2,-.004,0,0,0,o[2]]
```

Follow the tray with twice the distance as the command and sink slowly. The fingers open when the hand passes the height of the robot base.

**Conveyor grasp**, 55 bytes, 99.4%

```python
play=lambda o:[*o[9:11]-o[:2],z:=o[-1]/500-.07,0,0,0,z]
```

The hand follows the block. One number does the rest: it is the speed in height and the command for the fingers. It starts negative and grows with the clock, so the hand sinks with open fingers and, from step 35 on, rises with closed ones.

**Occluded grasp**, 55 bytes, 99%

```python
play=lambda o:[*o[9:11]-o[:2],z:=o[-1]/500-.07,0,0,0,z]
```

The program for the conveyor, unchanged. The gate hides the block from the camera, and a program that reads the position of the block does not notice it.

**Translating grasp**, 59 bytes, 97.8%

```python
play=lambda o:[*o[9:11]-o[:2]+.03,z:=o[-1]/450-.07,0,0,0,z]
```

The same clock. The hand aims 3 cm further in x and y than the object is, which makes up for its lag.

**Wire passage**, 63 bytes, 100%

```python
play=lambda o:[.02,0,.2-o[2]+(1j**(29*o[0]+1)).imag/40,0,0,0,0]
```

The ring moves along the wire at constant speed, and its height is a sine of the place. The program ignores that the wire turns, because the ring is wide enough for the angles that occur.

**Ball capture on the table**, 65 bytes, 100%

```python
play=lambda o:[o[9]-o[0],0,o[10]//1/13-o[2]]*2+[o[10]+2*o[11]+.3]
```

The hand waits at the table. The fingers start to close when the ball is near enough, judged by its place and its height, and the hand goes up once the ball has reached it.

**Rotating grasp**, 65 bytes, 96.6%

```python
play=lambda o:[*o[9:11]-o[:2]+.02,z:=o[-1]/450-.08,0,0,o[14]/4,z]
```

The same clock, and the hand turns at a speed in proportion to the angle of the object.

**Slider capture**, 66 bytes, 100%

```python
play=lambda o:[o[9]-o[0],0,o[10]//1/11-o[2]]*2+[o[10]*99+30>o[32]]
```

The same, but the fingers start when the block has come further than the clock has counted. A fast block triggers them earlier, so the lead is right for every slope.

**Harmonic grasp**, 68 bytes, 97.8%

```python
play=lambda o:[*(d:=o[9:12]-o[:3])*3+[0,0,o[7]<.033],0,0,0,d[2]+.02]
```

The hand goes straight at the block with three times the distance as its command, so it lags little behind the swinging block. The fingers close once the hand is within 2 cm of the height of the block, and the hand rises as soon as they have closed.

**Rotating receptacle**, 70 bytes, 98%

```python
play=lambda o:[*(o[9:11]-o[:2])*2,-.005,.08-o[5],o[6],o[3]+o[14],o[2]]
```

As for the moving tray. The hand also turns until the sum of two numbers is zero, which is the case when block and slot are in line, and two more numbers keep it upright while it turns.

**Can capture**, 78 bytes, 99.2%

```python
play=lambda o:[*[o[9],t:=(o[10]*110+28>o[32])/16]-o[:2],.03//o[7]-t,0,0,-.2,t]
```

One number sets the place, the descent and the grip. It is zero until the can has come further than the clock has counted. A division by the opening of the fingers jumps to one when they hold the can, and that lifts it.

**Post-impact grasp**, 80 bytes, 98.4%

```python
play=lambda o:[*o[9:12]*[1+o[14]/9,1,o[32]/70%1]-o[:3],0,3*o[6],o[14]+o[3],o[1]]
```

The hand follows the puck, and the lag of the arm puts it on the part that can be gripped. The height is a sawtooth of the clock: down within 70 steps, then a jump up, which is the lift. The fingers close when the hand passes the middle of the table.

**Full wire passage**, 86 bytes, 100%

```python
play=lambda o:[.022,-.02-o[1],b"EEIXBBTWDATj"[int(o[-1]/7)]/380-o[2],0,0,0,o[-1]%80-7]
```

Take the wand out of its holder, lead the ring along the turning wire and let go. The hand moves forward at constant speed, and its height comes from a table of twelve characters, one for every seven steps. The fingers close after seven steps and open after eighty.

### [RUABench, state version](https://github.com/RLinf/RUABench)

**Catch Balls**, 101 bytes, 98.4%

```python
play=lambda o:[*(b:=o[9+13*[5,int(T:=o[8]/10)][s:=.3<T%1<.6]:])[:2]+b[7:9]*.4,.4-s/3,0,5,3,0,T%1<.55]
```

A clock with a period of ten seconds for each ball: wait above the basket until the launch, travel with the ball while aiming 0.4 s ahead, close at 5.5 s, carry the ball back and let go.

**Bank Ball**, 253 bytes, 95.8%

```python
def play(o):t=o[8]/13;f=t>2;b=o[61-13*f*(3-(o[-1]>o[-2])):];c=2+1j;B=(b[3]+1j*b[6])/c;x,y,H=[(*b[:2]*.4,((.5-f)*B**4)**.25*c),(.1+f/16,-.11+f/32,f*(o[4]+1j*o[5])/B or c)][t%2>1];return*o[:3]*.6+[x,y,[.2,.02+f/19][.3<t%1<.8]],0,H.real,H.imag,0,(t+.3)%2<1
```

A clock with four stages of 13 seconds: lift the obstacle, put it aside, grip the wider of two boards, stand it where the ball will arrive. Directions are complex numbers. The program measures how the board sits in the fingers, so its springy front faces the ball.

### [Classic control (Gymnasium)](https://gymnasium.farama.org/environments/classic_control/)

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

### [Fetch arm (Gymnasium-Robotics v4)](https://robotics.farama.org/envs/fetch/)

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

### [Meta-World v3](https://meta-world.github.io/)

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

### [Meta-World from a camera](https://meta-world.github.io/)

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

### [PushT (gym-pusht)](https://github.com/huggingface/gym-pusht)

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

### [robosuite with the Panda arm](https://robosuite.ai/)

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

### [Dexterous hands: Shadow and Adroit (Gymnasium-Robotics)](https://robotics.farama.org/)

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

**Adroit pen**, 209 bytes, 96.6%

```python
n=s=0
def play(o):
 global n,s;n+=1;t=n>34;s+=o[42:44]*t/37;A,B,C=(o[:1]*0+[*b'#"I9*zNTR2c6MQEw*?4]Z)D>PRbVbhwVa!;JpceRg`UtPKwk}P{cQ)&!_&ky}f4y}1b!ATjz']).reshape(3,24)/40-2;B+=s[0]*C;B[1]+=s[1];return[A,B][t]
```

The first stored posture of the hand stands the pen up, the second holds it. From then on the error that remains steers the hand: it leans the pen to one side and turns the wrist until the pen points in the right direction, and there the pen stays.

**In-hand rotation about z**, 290 bytes, 97.8%

```python
z=1
def play(o):
 global z;e=20*(o[6]*o[10]-o[3]*o[13]);z*=1j**(.46,.35)[e>0]
 return[e,.4]+[-1]*18 if-1<e<1else[1,z.real,z.imag]@(e*0-79+[*b'SSicS^#3#@rL$-;#RV40-;MZDW#>V0aXPO^9DP?L+~TZWBE^NAO;U9J3ETQO_UHIMTY@TPnKV[BMQ8OApHs7@KOEN/O+D@YI;TLLZTV]OFBBWH9AC3BK`YZS'[e>0::2]]).reshape(3,20)/25
```

A clock turns by a fixed angle every step and drives one of two gaits of fingers and wrist, chosen by the sign of the angle error. Every joint follows a centre plus a cosine plus a sine, read from a table found by search in the simulator. Near the target the hand opens flat and the wrist carries the block the rest of the way. It keeps the phase of the clock between steps.

### [Humanoid: Unitree H1 (HumanoidBench)](https://humanoid-bench.github.io/)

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
