# Policy Golf 1.0：机器人智能需要多少字节？

![一个 340 字节的 Python 程序做 OnTimeBench 的 14 个任务](assets/fourteen.gif)

Policy Golf 是一个基准：一个机器人任务的分数，就是不用神经网络、能完成它的最小 Python 程序有多少字节。1.0 版有 100 个仿真任务，来自十类基准；另有五条赛道，要求一个程序做完整套任务。

- **一个 340 字节的程序，做完 [OnTimeBench](https://github.com/ArrebolBlack/OnTimeBench) 的全部 14 个任务**，这些任务里目标一直在动；官方测试题平均成功率 98.1%，论文里最好的网络是 82.1%。
- **一个 302 字节的程序，做完 [Meta-World](https://meta-world.github.io/) MT50 的全部 50 个任务**，平均成功率 99.1%。
- **100 个任务全部解决，每个 20 到 360 字节。**目前已知的最小程序加起来 6,764 字节。
- **名字不同的任务，控制逻辑大部分是同一套。**一个 51 字节的程序，不告诉它是哪个任务，就能做完 Meta-World 50 个任务里的 22 个。两个“一个程序做完整套”的程序，比分开写分别小 86% 和 62%。
- **短程序能看出考题实际在考什么。**十个看相机图像的任务里，有六个不看图像就能解决；“锤子”任务不用锤子也能过。

到现在为止，所有成绩都是我自己用编程 agent 测出来的，很可能有更小、更准的解法。欢迎直接用这个基准，把[你的程序传上来](#提交一个程序)。

[排行榜](https://tantansir.github.io/policy-golf/board.html) · [网页，可以看回放](https://tantansir.github.io/policy-golf/zh.html) · [论文](https://tantansir.github.io/policy-golf/paper/)（[PDF](paper/policy-golf.pdf)）· [全部任务和程序](results/table.md) · [English](README.md)

## 一个程序做完整套基准

### [OnTimeBench](https://github.com/ArrebolBlack/OnTimeBench)

机械臂要对付会动的东西：从传送带上拿物体、把方块放进转动的盒子、让圆环沿着铁丝走、接住从斜坡掉下来的东西。策略在计算的时候，世界不会停下来等它。

| 策略 | 输入 | 大小 | 1,400 道官方测试题的平均成功率 |
|---|---|---:|---:|
| **一个 Python 程序** | 物体位姿、机器人状态 | **340 字节** | **98.1%** |
| FoveaWAM | 相机图像、机器人状态、物体位姿 | 2.7 亿个参数 | 82.1% |
| PUMA | 相机图像、机器人状态 | 45.2 亿个参数 | 61.4% |
| π0.5，加物体位姿 | 相机图像、机器人状态、物体位姿 | 33.6 亿个参数 | 58.7% |
| π0.5 | 相机图像、机器人状态 | 33.5 亿个参数 | 54.4% |
| DynamicVLA | 相机图像、机器人状态 | 9,910 万个参数 | 51.1% |
| OpenWAM-α | 相机图像、机器人状态 | 60.2 亿个参数 | 46.1% |
| DynamicWAM，加物体位姿 | 相机图像、机器人状态、物体位姿 | 9.9 亿个参数 | 41.7% |
| ACT | 相机图像、机器人状态 | 8,390 万个参数 | 41.6% |
| DynamicWAM | 相机图像、机器人状态 | 9.9 亿个参数 | 41.1% |
| Diffusion Policy | 相机图像、机器人状态 | 2.9 亿个参数 | 31.9% |

这些网络从 11,200 条示范里学习。我们的程序是编程 agent 在仿真器里写出来的。其他各行引自[基准的论文](https://arxiv.org/abs/2611.31705)。

```python
def play(o,i):x,y,z,a,b,c,d,f,_,X,Y,Z,_,_,S,*_,n=o;return([[(X-x)*1.2,(Y-y)*1.4+.005,w:=(n-41)/850/3**(q:=i>4),.06-c,d,(S+q*a)*i*i/20,w*(.5-q)]]*7+[[.0204,Y-y,b"PScZGO_dXH]OJ9PP"[int(n/6-i*9/4)%16]/440-z,0,0,0,n%89-6]]*2+[[X-x,0,.03//f-(t:=Y*125+34-3*(r:=i>11)>n)/20+Z**4*9,0,0,-r/4,t]]*4+[[*o[9:12]*[1+S/9,1,n/70%1]-o[:3],0,3*d,S+a,y]])[i]
```

### [Meta-World](https://meta-world.github.io/) MT50

![一个 302 字节的 Python 程序做 Meta-World 的 50 个任务](assets/fifty.gif)

程序读仿真器里的状态，并且知道任务编号，这和多任务网络在这个基准上的条件一样。括号里是达到 90% 的任务数。

| 策略 | MT10 | MT50 | MT50 里最弱的十个任务 |
|---|---:|---:|---:|
| **105 字节** | 99.4% (10/10) |  |  |
| **302 字节** |  | 99.1% (50/50) | 95.8% |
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

Multi-task SAC、CARE、PaCo 和 MOORE 每局只给 150 步，我们的程序给 500 步。同样只给 150 步时，ARS 的宽网络在 MT50 上是 91.0%，我们的程序是 71.6%。出处见 [`results/extra.json`](results/extra.json)。

```python
def play(o,i):s=b'~;g?G.G///3p;#*^Cg/3g//7"77"G773o3o#soC{7G/OG";77#C}}y/M/G3zC1|7Ccg?"CcGGI~OOy=O&CfCf%KfcGO=gRs=:[OS'[i::50];c=o[3]<sum(s)%17/42+.4;n=s[c];x,y,z=o[4-c*(7-14*(o[0]<.14<o[11])):][:3]-o[:3];A=n%4;return x*A*A+(i<c)-(i==39)/3,y*(A*A+n%5),z*(9-n%7)+(x*x+y*y)*(n&28)*2+(n%11-4)/7,n//32/20+c
```

如果不告诉程序是哪个任务，362 字节能做成 50 个里的 49 个，因为场景里物体的高度就暴露了任务。MT10 的十个任务，告诉编号要 105 字节，不告诉要 108 字节。

## 单个任务

![100 个任务，每个程序 20 到 360 字节](assets/wall.gif)

| 类别 | 任务数 | 每个任务的字节 | 合计字节 | 平均成功率 | 最低 |
|---|---:|---:|---:|---:|---:|
| [经典控制](https://gymnasium.farama.org/environments/classic_control/) | 5 | 20 到 37 | 133 | 98.3% | 91.6% |
| [Fetch 机械臂](https://robotics.farama.org/envs/fetch/) | 4 | 26 到 319 | 512 | 99% | 95.8% |
| [Meta-World](https://meta-world.github.io/) | 50 | 22 到 86 | 2,244 | 99.8% | 95.4% |
| [PushT](https://github.com/huggingface/gym-pusht) | 2 | 257 到 360 | 617 | 99.7% | 99.4% |
| [robosuite](https://robosuite.ai/) | 6 | 49 到 186 | 659 | 99.4% | 98.2% |
| [Meta-World，看相机图像](https://meta-world.github.io/) | 10 | 22 到 148 | 728 | 98.5% | 94.2% |
| [Shadow 五指手](https://robotics.farama.org/envs/shadow_dexterous_hand/) | 1 | 290 | 290 | 97.8% | 97.8% |
| [Adroit 五指手](https://robotics.farama.org/envs/adroit_hand/) | 4 | 71 到 209 | 500 | 98.8% | 96.6% |
| [人形机器人 H1](https://humanoid-bench.github.io/) | 2 | 46 到 75 | 121 | 99.5% | 99.4% |
| [OnTimeBench](https://github.com/ArrebolBlack/OnTimeBench) | 14 | 50 到 86 | 911 | 99% | 96.6% |
| [RUABench，状态版](https://github.com/RLinf/RUABench) | 2 | 101 到 253 | 354 | 97.1% | 95.8% |
| **全部任务** | 100 | 20 到 360 | 7,069 | 99.3% | 91.6% |

成功率在每个任务 500 局上统计，用的是开发时没碰过的随机种子。[`results/table.md`](results/table.md) 列出了每个任务、学习方法已发表的成绩、途中留下的更短但更差的程序，以及全部程序和解释。中文解释在[网页](https://tantansir.github.io/policy-golf/zh.html#programs)上。

同一个 51 字节的文件，能做 Meta-World 的"推"和"抓放"两个任务：

```python
play=lambda o:[*(o[4-7*(o[3]<.6):][:3]-o[:3])*9,.1]
```

手先去 `o[4:7]`，也就是物体的位置。等手指的张开程度 `o[3]` 表明已经夹住物体，切片就改从 -3 开始，手转而去目标位置。常数 `.1` 让手指从第一步起就慢慢合拢。

## 运行一个程序

```
pip install -r requirements.txt
python common.py mw-push tasks/mw-push.py 300000 300500 8      # task, program, first seed, last seed, processes
python common.py mt50-id tasks/mt50-id.py 400000 400500 8      # one program on all 50 tasks of Meta-World
python verify.py 8                                             # every program on its official seeds

pip install -r requirements-ontime.txt                         # OnTimeBench, in an environment of its own
python ontime.py all tasks/otb.py 8 --test-set                 # one program on the 1,400 official test scenes
python ontime.py all tasks/otb.py 700000 700500 8 --test-like  # and on 500 new scenes of every task
```

## 提交一个程序

1. 写一个文件，里面定义 `play(obs)`，存成 `entries/任务名/你的名字.py`。0 号往上的种子可以随便用来开发。
2. 提一个 pull request。系统会自动检查文件，并跑一些练习局。
3. 合并之后在 500 局上正式打分。种子由合并提交的哈希值算出，事先没人能知道。

规则简单说是下面几条，完整版（包括真机的规则）见 [`CONTRIBUTING.md`](CONTRIBUTING.md)。

- 大小就是文件的字节数，import 也算。
- 不能用神经网络（指两层或更多层权重），也不能用示范。可以有一张靠搜索得到的数表，所有常数都计入字节。
- 成功率到 90% 算解决，解决任务的最小程序就是纪录。排行榜另外保留 99% 和 100% 两档纪录。
- 任务清单固定不变（[`results/v1.json`](results/v1.json)），所以成绩可以一直比下去。榜上另外 15 个任务是以后版本的候选。

## 这些程序是怎么来的

程序由编程 agent（Anthropic 的 Claude）写成，方法是翁家翌说的 [Heuristic Learning](https://github.com/Trinkle23897/learning-beyond-gradients)：agent 对着固定的评测反复改程序，程序本身就是策略。agent 先测量任务的动力学，写出能用的控制器，看它在哪里失败，再把程序改短。另一个 agent 事先定好规则，最后把每个程序在评测种子上跑一次。问题和任务由人选定，方向由人把握。

## 前人的工作

- 翁家翌 365 字节的[转笔程序](https://github.com/Trinkle23897/beating-neural-nets/tree/main/unitree)，以及他说的"this method can indeed apply to any robotic task right now"，是这个项目的起点。[社区列表](https://github.com/lyra-one/awesome-heuristic-learning)里还有 Lixin Xu 的 103 字节手内旋转程序。
- PushT 最早由 Xie、Chen 和 Goldberg 用 agent 写的程序完全解决（[arXiv:2608.18227](https://arxiv.org/abs/2608.18227)），[Pixel Code Policy](https://github.com/Jianghanxiao/PixelCodePolicy) 只看图像做到 99.0%。
- [AGenCode](https://arxiv.org/abs/2612.20951) 有手内旋转和人形机器人的程序，翁家翌也有一个 MuJoCo 人形机器人的程序。
- Fetch、Meta-World 和 robosuite 的手写脚本早就有了。Meta-World 自带的脚本一共 91,793 字节，这里的程序一共 2,244 字节。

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

```bibtex
@misc{tan2027policygolf,
  title  = {Policy Golf: How Many Bytes Does Robotic Intelligence Need?},
  author = {Tan, Kaizhen},
  year   = {2027},
  url    = {https://tantansir.github.io/policy-golf/paper/}
}
```

## 更新记录

- 2027-01-01。1.0 版：任务清单固定为 100 个任务和五条赛道。新增：一个程序做 OnTimeBench 的 14 个任务，每个任务单独的程序，以及 RUABench 的两个任务。
- 2026-12-31。看相机图像的 Meta-World、Adroit 五指手、人形机器人 H1、Meta-World 全部 50 个任务，以及联合程序的赛道。
- 2026-12-30。第一版，26 个任务，排行榜上线。
