# Notes on rua.py: two tasks of RUABench as a state version

Source: github.com/RLinf/RUABench, commit 85529fcfaf03562051ae27eac1872fd8d8c1d5ca (31 December 2026), paper arXiv:2612.25287. Tasks: BASKET-RECOVER-01 ("Catch Balls", one arm)
and BALL-REFLECT-01 ("Bank Ball", one arm). The programs here are **not entries for the leaderboard**: the rules of the benchmark forbid privileged simulator state, and our programs
read the exact poses of the objects.

## What is the same and what is different

| Item | RUABench | here |
|---|---|---|
| Scene, objects, random start for a seed | classes `CatchBalls`, `BankBall`, `sample_episode(seed)` | the same code, called unchanged |
| Physics | PhysX on the CPU, 200 Hz, Isaac Sim 5.1.0, drives of the Panda arm | the same |
| Control rate | 20 Hz, one action lasts 50 ms | the same |
| Success and score | the task's own test at every physics step | the same code |
| **What the policy sees** | camera pictures, state of the robot, instruction | **time, pose of the hand, opening of the gripper, and pose and velocity of every object of the task** |
| Starts that count | 15 frozen layouts per configuration | random starts of the benchmark's own generator: development seeds below 1000, held-out seeds 200000 to 200499 |
| Time | four modes from Offline to Online-Real-Time | mode `realtime`, but the simulator waits for the program (one action per step, no delay). One call takes about 0.03 ms (Catch Balls) and 0.1 ms (Bank Ball), a step lasts 50 ms |
| Inverse kinematics of the action "hand pose" | cuRobo on a GPU | a damped least squares solver (`kin.py`), and its joint angles go into the benchmark's own joint interface |
| Cameras, renderer, GPU | needed | switched off; a stand-in for libcuda says that there is no GPU, and PhysX prepares the collision shapes on its other (CPU) path |

The benchmark's own five-step smoke test passes with these changes (`valid: True`).

## What the paper reports

The paper gives no result for a program that reads the state. For learned policies it reports, over the 32 single-arm tasks of the training set in the Offline mode, a success rate of
7.50% for pi0.5, 2.92% for FastWAM and 1.67% for GR00T N1.7, and a partial score of 56.00 for pi0.5 on Bank Ball. These numbers come from camera pictures and from the 15 frozen layouts and
cannot be compared with ours.

## Facts about Catch Balls

- A launcher on the table rolls a ball at 3, 13, 23, 33 and 43 s, in a direction within 16 degrees of the y axis. Balls are 3.6 cm thick and roll at 0.14 to 0.33 m/s.
- Three balls that were gripped and then lie at rest in the basket for 0.5 s are a success and end the episode, at the earliest after about 30.5 s. The episode also ends when fewer than
  three balls can still be saved, or at 53 s.
- The arm follows a moving target 0.4 s late. A step of the target is done to 50% after 0.3 s and to 99% after 1 s.
- Finger tips touch the table when the hand is 6.1 cm above the height of the robot base.
- A closing gripper needs 0.2 s for the last 4.6 cm. It loses the ball when the hand sinks at the same time or when it closes slowly (success per ball about 70% instead of 95%).
- Going to the place of the next ball before it is launched makes the hand meet the ball head-on and knocks slow balls away. Waiting above the basket until the launch removes most misses.

## Facts about Bank Ball

- The ball is let go on a ramp at 55 s, rolls in the direction -y along x = 0.41 m, reaches 1.0 m/s and meets the board at 55.6 s. An obstacle stands exactly where the board has to go
  (0.41, -0.19). Two boards of different width (12, 17 or 22 cm) stand somewhere else, in any direction. The basket is at (0.76, -0.19).
- A success needs the ball at rest in the basket for 0.6 s. Removing the obstacle and the bounce itself give points but are not needed for the success.
- The robot must never touch the ball, **also not through another object**: a board that is held, or that has not yet come to rest after the gripper let it go, counts as the robot. Holding the
  board during the bounce therefore fails.
- The board has a front and a back. Its foot sticks out 5.7 cm at the back and 1.4 cm at the front. The front is slippery (friction 0.03) and springy (restitution 0.8). With the front towards the ball
  the 17 cm board succeeded in 96% of the well-placed cases, with the back in 39%; the 22 cm board with the back in front lands on the end of the ramp. Front direction: 46 to 60 degrees works.
- The narrowest board (12 cm) succeeded in 2 of 6 well-placed cases, so the wider of the two boards is used.
- The gripper holds the board at a thin handle 15 cm above the table. Fast motions tilt the board, and the 22 cm board slips down slowly and falls after about 10 s in the air.
- Places closer than about 0.3 m to the robot base fold the arm so tightly that it swings wildly when it rises.
- An obstacle whose narrow side is not its y side (a tape measure, for example) cannot be gripped by the program.

## Without a program

A hand that does nothing succeeds in 0 of 8 episodes of Catch Balls and in 1 of 32 episodes of Bank Ball, where the obstacle happened to send the ball into the basket.

## Results

Catch Balls: 101 bytes, 492 of 500 episodes. Bank Ball: 253 bytes, 479 of 500 episodes. Each program was run once on the held-out seeds 200000 to 200499. The run of Bank Ball was
stopped by a time limit after 497 episodes, and the three missing seeds (200236, 200237, 200275) were run afterwards.

## Repeatability

Each process runs many episodes one after the other and resets the environment in between, as the benchmark allows. On seeds 100 to 119 we compared that with
a fresh process for every seed: the outcome is the same for 20 of 20 seeds of Catch Balls and for 19 of 20 seeds of Bank Ball. The exception, seed 117 of Bank Ball, failed in all 5 fresh processes
(the obstacle slips out of the gripper) and succeeded in all 12 episodes that followed a reset. So the first episode of a process is not exactly the same as later ones. In the runs above, 1 episode
in 25 is the first of its process.
The simulator is not exactly repeatable: the same seed can take a different course in details.

## How to repeat the runs

On a machine with Isaac Sim 5.1.0 and the benchmark installed. With 8 CPU cores and 34 GB of memory an episode takes about 2 s for Catch Balls and up to 9 s for Bank Ball:

    python.sh ruabench/rua.py rua-catch tasks/rua-catch.py 200000 200500 8 out.json
    python.sh ruabench/rua.py rua-bank  tasks/rua-bank.py  200000 200500 8 out.json
    python.sh ruabench/rua.py rua-catch tasks/rua-catch.py 100 120 8 out.json --per 1       (a fresh process for every seed)

`rua.py record TASK PROGRAM SEED FOLDER` saves the scene and the poses of all bodies. The recordings on the web page were drawn from these files with Blender and the benchmark's own USD models.
