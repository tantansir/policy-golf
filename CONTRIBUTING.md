# Submitting to the leaderboard

The board is at https://tantansir.github.io/policy-golf/board.html. For every task it keeps the smallest program that
solves it, and every other program that was submitted.

## What an entry is

- One Python file that defines `play(obs)` and returns the action for the current step. [`common.py`](common.py) fixes
  the environment, the observation handed to `play`, the action clipping, the episode length and the success test of
  every task. The task names are the keys in [`meta.py`](meta.py).
- Its size is the size of the file in bytes. ASCII only, no newline at the end of the file, at most 4,096 bytes.
- No neural network, by which we mean two or more layers of weights. One table of numbers that is found by search and multiplied
  with simple features is allowed. Constants and tables count as bytes.
- An episode in which the program raises an error counts as failed.
- A function of the current observation is preferred. Module-level state is allowed and should be mentioned in the note;
  a fresh copy of the program is loaded for every episode.
- Only `numpy`, `math` and `cmath` may be imported, and the import counts as bytes. The observation is a numpy array, so
  its operators and methods need no import.
- The file must pass the static check, which allows ordinary expressions, `lambda`, `def`, loops and comprehensions, a
  list of builtins (`abs`, `min`, `max`, `sum`, `len`, `range`, `sorted`, ...), a list of array attributes (`.real`,
  `.clip`, `.max`, `.mean`, `.dot`, ...) and a list of numpy and math functions. Names containing `__`, `eval`, `exec`,
  `open`, `getattr`, file access and everything else outside the lists are refused. The lists are at the top of
  [`board.py`](board.py); ask in an issue if a harmless name is missing.

## One program for many tasks

Five tracks ask for one file that solves a whole set of tasks. In the first three the program is told the number of
the task, as in the standard form of these benchmarks, so its result can be put next to multi-task policies. In the other two it
is told nothing. Those tracks are about compression, and a program there may use whatever the observation gives away about the
task, such as the height of an object, which differs from task to task and works as an implicit label.

| Track | Tasks | Called as |
|---|---|---|
| `otb` | the 14 tasks of OnTimeBench | `play(obs, i)`, with the number `i` of the task in the order of the benchmark (`TASKS` in `ontime.py`) |
| `mt10-id` | the ten tasks of MT10 | `play(obs, i)`, with the number `i` of the task in the order of the benchmark (`MT10` and `MT50` in `common.py`) |
| `mt50-id` | the 50 tasks of MT50 | `play(obs, i)` |
| `mt10` | the ten tasks of MT10 | `play(obs)`: the program is not told which task it is in |
| `mt50` | the 50 tasks of MT50 | `play(obs)` |

Every gain, table and special case counts as bytes. A program reaches a bar only if it reaches it on every single task.
The board also shows the mean success over the tasks, the score used in the literature, and the success on each task.

## Camera, hands and humanoids

- `pix-NAME` (ten Meta-World tasks): `play(o)` is given a dict with one 128x128 colour image, `o["pixels"]`, and the position and
  opening of the robot's own hand, `o["agent_pos"]`. The positions of object and goal are not given. The workflow renders the
  image in software, so a pixel can differ by a few grey levels from the one on your graphics card.
- `adroit-NAME`: the four tasks of the Adroit five-finger hand. An episode counts when the task's own success test holds in more than
  25 of the 200 steps (pen: 20), as in the original evaluation code.
- `h1-stand`, `h1-walk`, `h1-run`: the humanoid Unitree H1 without hands, from HumanoidBench. An episode has 1,000 steps and counts when
  its return reaches the target of the benchmark, 800 for standing and 700 for walking and running. The robot model (15 MB) is downloaded
  on first use and checked against its hashes. Any gait is allowed.

## OnTimeBench and RUABench

- `otb-NAME` and `otb` ([OnTimeBench](https://github.com/ArrebolBlack/OnTimeBench)): the harness is [`ontime.py`](ontime.py), and its first lines describe the 33 numbers of the
  observation and the seven of the action. It needs an environment of its own, `pip install -r requirements-ontime.txt`. The world keeps moving
  while the program computes, and an answer is applied one control step after its observation. Practice on any seeds below 700000:
  `python ontime.py can_capture my.py 0 200 8 --test-like`.
- `rua-catch` and `rua-bank` (two tasks of [RUABench](https://github.com/RLinf/RUABench), in Isaac Sim 5.1.0): the harness and its notes are in [`ruabench/`](ruabench).
  The program is given the exact poses of the objects, so a result here is not an entry for the leaderboard of that benchmark.
- The workflow cannot run these simulators. It makes the static check, and the 500 episodes after the merge are run by hand, on the
  seeds that the merge commit fixes.

## Real robots

All tasks of the board are simulated, because we have no robot. If you have one, you can open this track. The aim stays the same, the
smallest program that solves a task, and these are the rules.

- **Task.** Describe it in an issue first: robot and gripper, objects (with a link to buy or print them), the area in which they are
  placed, the success test and the time limit. The key is `real-NAME`. Results are compared only within one description.
- **Program.** One Python file with `play(obs)`, with the same static check and byte count as for the other tasks. `obs` holds what the
  driver of the robot reports (joint angles, gripper opening, force) and, if there is a camera, its raw image. The driver and the
  inverse kinematics of the manufacturer do not count and are named in the entry. Everything else between the sensors and the action
  counts, for example a detector, a filter or a calibration matrix.
- **Trials.** 50 trials in a row. The commit that adds the program fixes the start positions, so nobody can choose them:
  `python board.py places COMMIT` prints three numbers from 0 to 1 for each trial, two for the place along the sides of the area and
  one for the turn. Every trial counts. A person may reset the scene between two trials; touching the robot or the object during a
  trial makes it a failure.
- **Evidence.** One uncut video of all trials that shows the number of the trial, and a log with the observation and the action of every
  step.
- **Bar.** 45 of 50 trials. The result is published with its 95% interval, which for 45 successes is 79 to 96%.

## Try it

```
pip install -r requirements.txt
python board.py check my.py                         # the static check, no simulator needed
python common.py fetch-pick my.py 300000 300500 8   # 500 practice episodes with 8 processes
python common.py mt50-id my.py 300000 300020 8      # one program on 20 episodes of each of the 50 tasks
```

Seeds 300000 to 300499 are the public practice set. The founding entries were scored on them when they were still
unused; later versions of the programs for MT50 were scored on seeds 400000 to 400499 and 500000 to 500499, those for OnTimeBench on
700000 to 700499 and those for RUABench on 200000 to 200499.

## Submit

1. Put the file at `entries/TASK/YOURNAME.py` (any file name; several entries per task are fine).
2. Optionally add `entries/TASK/YOURNAME.json` with `{"author": "your GitHub name", "tool": "what wrote it, for example
   a model name or by hand", "note": "one line"}`.
3. Open a pull request that changes nothing outside `entries/`. A check runs the static test and 200 practice episodes
   and prints the result (50 episodes per task for MT10 and 10 per task for MT50).

## Scoring

After the merge, the program runs 500 episodes, or 500 of every task in the tracks for many tasks. Their seeds are derived
from the hash of the merge commit, which is created after the submission (`board.py`, `added` and `fresh_seeds`). Nobody can know these seeds in advance, and anybody can reproduce them afterwards. The
result goes to `results/board.json` and the board updates by itself.

- A task is solved at 90% success or more. The record is the solved entry with the fewest bytes; ties go to the earlier
  entry. The board also keeps records at 99% and at 100%.
- Every entry stays on the board, with its 95% interval, so the size against success frontier of each task is visible.
- The same program text is scored once. Results are produced by the workflow on Linux; the founding results were
  produced on Windows, and physics simulators can differ in the last digits between platforms.

## New tasks

Version 1.0 consists of 100 tasks and five tracks (`results/v1.json`) and does not change. Proposals are collected for the next version.
Open an issue with: the environment (installable with pip, deterministic given a seed), the observation to hand to the
program, and the benchmark's own success test. Tasks with no entry are listed as open on the board.

By submitting you agree that your entry is published under the MIT licence of this repository.
