"""Build the public pages docs/index.html (English), docs/zh.html (Chinese) and docs/paper/ (the paper) from the same result files as the report.

    python site.py

docs/ is served by GitHub Pages. Styles are in docs/style.css, behaviour in docs/home.js; docs/board.html is the leaderboard
(docs/board.js, data from board.py). docs/replays.json is written by record.py, the clips in docs/clips are recorded from the
simulators."""
import html, io, json, keyword, math, os, re, tokenize
import meta, report as rp

R = os.path.dirname(os.path.abspath(__file__))
ver, fro, base = rp.ver, rp.fro, rp.base
T = sorted(rp.T, key=lambda t: (ver[t]["bytes"], t))
N, TOTAL, LO, HI = rp.N, rp.TOTAL, rp.LO, rp.HI
REPO = "https://github.com/tantansir/policy-golf"
SITE = "https://tantansir.github.io/policy-golf/"
E = html.escape
FAM = {"en": {"suite": "One program, many tasks", "ontime": "OnTimeBench", "ruabench": "RUABench (state)", "classic": "Classic control", "fetch": "Fetch arm", "metaworld": "Meta-World", "pusht": "PushT", "robosuite": "robosuite", "vision": "Meta-World (camera)", "hand": "Dexterous hand", "humanoid": "Humanoid", "mujoco": "MuJoCo"},
       "zh": {"suite": "一个程序，多个任务", "ontime": "OnTimeBench", "ruabench": "RUABench（状态版）", "classic": "经典控制", "fetch": "Fetch 机械臂", "metaworld": "Meta-World", "pusht": "PushT", "robosuite": "robosuite", "vision": "Meta-World（看图像）", "hand": "灵巧手", "humanoid": "人形机器人", "mujoco": "MuJoCo"}}
NAME = {"en": {"pusht": "PushT, block pose given", "pusht-pixels": "PushT, image and pusher position", "hand-rotz": "In-hand rotation"},
        "zh": {"pusht": "PushT，给方块位姿", "pusht-pixels": "PushT，给图像和推杆坐标", "hand-rotz": "手内旋转"}}
LOGO = ('<svg viewBox="0 0 22 26" aria-hidden="true"><ellipse cx="8.5" cy="23" rx="7.5" ry="2.4" fill="var(--mute)"/><path d="M8 23V2" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>'
        '<path d="M8 2.2 20.5 7 8 11.8Z" fill="var(--flag)"/></svg>')
name = lambda t, l: NAME[l].get(t, meta.TASKS[t][1 if l == "en" else 2])
rate = lambda t: ver[t]["success"] / ver[t]["n"]
pct = lambda x: f"{100 * x:.1f}".rstrip("0").rstrip(".") + "%"
V1 = rp.J("v1"); VT = json.load(open(f"{R}/docs/board.json", encoding="utf8"))["version"]      # version 1.0 of the benchmark: 100 tasks, and the bytes of their records
OT = ver["otb"]; OTEST = OT["official_test"]; OTB = rp.OTB; PM = rp.PM; BEST = PM["FoveaWAM"]["mean"]; JOINT = ["otb", "mt50-id"]      # the programs for a whole benchmark that stand on the scale
clip = lambda t: os.path.exists(f"{R}/docs/clips/{t}.mp4")


def plates(v, cls="", label=""):
    """A number as a row of plates, readable as one number by a screen reader."""
    out = "".join(f"<b>{c}</b>" if c != "," else "<i>,</i>" for c in f"{v:,}")
    return f'<span class="plates {cls}"><span class="sr">{v:,}{label}</span><span aria-hidden="true" style="display:contents">{out}</span></span>'


def hl(code):
    """Light syntax colouring: keywords, numbers, strings."""
    starts = [0]
    for ln in code.split("\n"):
        starts.append(starts[-1] + len(ln) + 1)
    out, pos = [], 0
    for t in tokenize.generate_tokens(io.StringIO(code).readline):
        a, b = starts[t.start[0] - 1] + t.start[1], starts[t.end[0] - 1] + t.end[1]
        c = "k" if t.type == tokenize.NAME and t.string in keyword.kwlist else "n" if t.type == tokenize.NUMBER else "s" if t.type == tokenize.STRING else ""
        if not c or a < pos:
            continue
        out += [E(code[pos:a]), f'<span class="{c}">{E(code[a:b])}</span>']; pos = b
    return "".join(out) + E(code[pos:])


S = {
 "en": dict(
  lang="en", file="index.html", other="zh.html", other_name="中文", brand="Policy golf", nav=("Programs", "Leaderboard", "Paper"),
  title="Policy Golf 1.0: how many bytes does robotic intelligence need?",
  desc=f"One Python program of {OT['bytes']} bytes solves all 14 tasks of OnTimeBench with a mean success of {pct(OTEST['mean'])} on its official test scenes; the best published network reaches {BEST}%. Another one of {ver['mt50-id']['bytes']} bytes solves all 50 tasks of Meta-World MT50. No neural network. {N} single tasks take {LO} to {HI} bytes each. All programs in full, with recordings and an open leaderboard.",
  h1="How many bytes does robotic intelligence need?",
  answer=f"One Python program of <b>{OT['bytes']} bytes</b> solves all 14 tasks of <a href='{meta.LINKS['ontime']}'>OnTimeBench</a>, where the target keeps moving while the robot decides. Mean success on its official test: {pct(OTEST['mean'])}. The best published network reaches {BEST}%.",
  lead=f"Both are given the exact position of the target, and the network sees camera images as well. A second program of {ver['mt50-id']['bytes']} bytes solves all 50 tasks of <a href='{meta.LINKS['metaworld']}'>Meta-World</a> MT50 with {pct(ver['mt50-id']['rate'])}. No neural network, no demonstrations. Taken one by one, {N} tasks need {LO} to {HI} bytes.",
  scale=f"Each picture is a task, placed at the size of its program in bytes. {rp.TWEET} of the {N} programs fit into one tweet.", whole="The whole program", joint={"otb": ("All 14 tasks of OnTimeBench", "one program for 14 tasks", "OnTimeBench"), "mt50-id": ("All 50 tasks of Meta-World", "one program for 50 tasks", "MT50")},
  go="Open the leaderboard", paper="Read the paper", bytes="bytes", prev="Previous program", next="Next program", pause="Pause", play="Play", of="of", ep="episodes solved",
  h_prog=f"{N} robot tasks in {{plates}} bytes of code", p_prog="One file per task, printed whole. The plates give its size in bytes. Success is counted on 500 episodes that the program was not developed on. Each entry is the smallest of the programs that did best in development; smaller ones that pass 90% are on the leaderboard.",
  all="All", stop="Pause all clips", start="Play all clips", solved="{k} of {n} episodes", readable="Commented", entries="Entries",
  h_new="From a camera, with five fingers, on two legs", p_new="The same rules applied to three groups of tasks that are usually considered harder.",
  new=[("pix-push", "Ten tasks from a camera", "The program gets one image of 128 by 128 pixels, shown in the corner, and the position and finger opening of its own hand. {pixels} are solved, with {lo} to {hi} bytes. To push a puck, the program picks one pixel by its colour and computes the position from the number of that pixel."),
       ("adroit-hammer", "A hand with five fingers", "The arm presses the open hand onto the hammer. The contact bends one finger, all others follow its angle, and the hand closes by itself. Picking up the hammer and driving in the nail takes {hammer} bytes. Turning a pen within the hand takes {pen} bytes: the hand stands the pen up, then corrects the error that remains until the pen points at the goal, and holds it there."),
       ("h1-walk", "A humanoid with 19 joints", "The Unitree H1 stands with {stand} bytes. It reaches the target of the walking task with {walk} bytes by hopping on both legs, because the reward asks for speed and an upright body and says nothing about the gait. The running task is still open.")],
  h_chk="What the tests check", p_chk="A short program shows which parts of a task a policy can ignore. Six of the ten camera tasks, for example, are solved without reading the image.",
  chk=[("mw-hammer", "A nail without the hammer", "The task is called hammer, and its test looks at how far the nail has moved. {ham} bytes drive the gripper straight into the nail. The hammer stays on the table."),
       ("pix-reach", "A camera task without the image", "The goal is the red ball, and its place changes in every episode. The program never reads the image. It counts steps and sweeps the hand through every place where the goal can be."),
       ("mw-push", "One routine for {n51} tasks", "Go to the object, close the fingers, go to the goal. The same 51 bytes, without any change, solve {n51} of the 50 tasks of Meta-World, among them closing a window and sliding a plate.")],
  h_byte="What one byte is worth", p_byte="Programs of other sizes for the same tasks, run on the same 500 episodes. " + rp.ONE_EN + ".",
  byte_key=("the entry for this task", "programs of other sizes", "Under each bar: size in bytes. Above it: success."), byte_tip="{b} bytes: {r}",
  h_ot=f"14 moving targets, one Python program of {OT['bytes']} bytes", p_ot=f"In the tasks of <a href=\"{meta.LINKS['ontime']}\">OnTimeBench</a> the target keeps moving while the robot decides: a block on a belt, a tray that turns, a wire that turns, a ball in the air. Every command takes effect at least 50 ms after the observation it was computed from.",
  ot=("All 14 tasks, told the number of the task", "Four rules. The first covers seven tasks: the hand follows the target, and one number that grows with the clock is both the speed in height and the command for the fingers, so the hand sinks with open fingers and rises with closed ones. Putting a block into a tray is the same rule with the fingers the other way round. The other three lead a ring along a wire with heights from a table of 16 characters, wait below a ramp, and follow a puck. As 14 separate files the tasks take {sep} bytes."),
  h_otm="Mean success on the 1,400 official test scenes", ot_pose=" parameters, given the target pose", ot_par=" parameters", ot_us="given the target pose and the task number", ot_best="network {v}", ot_rest="The other {k} networks are at {lo} to {hi}%. ", ot_cap="The same program on every task, at real speed. Large: its success on the 100 official test scenes. Small: the best of ten published networks on the same scenes.",
  p_otm=f"The networks learned from 11,200 demonstrations and see camera images. The program was written by a coding agent with access to the simulator. On 7,000 new scenes its mean is {pct(OT['rate'])}, and its weakest task is at {pct(OT['worst'])}.",
  h_many=f"50 robot tasks, one Python program of {ver['mt50-id']['bytes']} bytes", p_many="Most of the logic of a task is also the logic of its neighbours. Here one file has to solve a whole set of <a href=\"https://meta-world.github.io/\">Meta-World</a> tasks. The standard benchmark tells the policy the number of the task; the second version tells it nothing.",
  told=("All 50 tasks of MT50, told the number of the task", "One rule and a table with two characters for each task, one for the way to the object and one for the way to the goal. It solves {got}, with a mean success of {m} and {l} on the weakest. As 50 separate files the same tasks take {sep} bytes, and the scripts shipped with the benchmark take {scripts}."),
  h_blind="Not told which task it is", p_blind="These programs show how much the tasks have in common and what the observation gives away about them.",
  many=[("The push program on all 50 tasks", "Go to the object, squeeze slowly, go to the goal. Without any change it solves {got} of MT50, with a mean success of {m}."),
        ("All ten tasks of MT10", "The hand comes from above, and an object counts as held when the fingers have stopped moving, whatever its width. The mean success is {m}, the lowest {l}."),
        ("The 50 tasks of MT50", "The program keeps the first observation and computes the row of the table from it, mostly from two heights, that of the object and that of the goal. A door handle, a drawer handle and a puck on the table lie at different heights, so the heights act as an implicit label of the task. It solves {got}, with a mean success of {m}, and misses the bar on {miss}.")],
  h_mt="Mean success on MT50", p_mt="Every policy here is told the task. Episodes have 500 steps; several networks were evaluated with 150. With 150 steps the wide network of ARS reaches 91.0% and the program of {b} bytes {h}.", mt_prog="{b} bytes", mt_ver="solves {k} of {n} tasks", mt_from={"reward": "learned from reward", "demo": "learned from demonstrations"},
  h_cmp="Next to learned policies", p_cmp="Published results of learning methods on the same tasks. They learn from reward or demonstrations, some of them from images. The programs read the simulator's state, except for the eleven that receive an image: PushT from an image and the ten camera tasks.",
  cmp_key=("program", "best published learning result", "other published results"), ties="On the other {n} manipulation tasks both are at 99% or more: {names}.", table="Every number as a table",
  th=("Task", "Bytes", "Success", "Published results (%)"), cmp_head=("", "Success, %", "Program", "Published"),
  h_push="How the PushT program decides", b_state="Block pose given, {b} bytes", b_pix="Image and pusher position, {b} bytes",
  push=["PushT comes from the Diffusion Policy paper. A round pusher has to move the dark T onto the pale one, and covering more than 95% of it counts as success.",
        "The program considers five contact points on the T. For each it computes how far the block still has to be pushed there, shown by the arrows. It goes round to the point that needs it most, drawn bold, and pushes.",
        "The second version is given an image of 96 by 96 pixels and the position of the pusher. It finds the block by colour, takes the centroid of its pixels as the position and their third moment as the angle, and then applies the same rule. The Diffusion Policy checkpoint that sees the same image is reported at 65.4%."],
  next_ep="Next episode", info="Episode {e} of {n}, step {i}", done="Episode {e} of {n}, on the goal after {i} steps", fail="The recording did not load. Please reload the page.", speed="Recorded in the simulator, shown at three times real speed.",
  h_board="Policy Golf 1.0: 100 tasks, {v} bytes to beat", p_board="Version 1.0 fixes 100 tasks and five tracks for programs that solve a whole benchmark. All 100 tasks are solved, and the record programs add up to {v} bytes. So far I have measured all of these programs myself, and there are very likely smaller or more accurate ones. Use the benchmark and send yours. A submission is a pull request with one file. After the merge it is scored on 500 episodes whose seeds come from the hash of the merge commit, so nobody can tune to them.",
  submit="How to submit", key=("record size in bytes", "open, no solving program yet"),
  h_rules="How it is measured",
  rules=[("Size", "The size of the whole file in bytes, imports included."), ("Libraries", "The Python standard library. Only the PushT image program imports numpy, and the import counts."), ("No learning", "No neural network and no demonstrations. One table of numbers found by search is allowed, and it counts."),
         ("Memory", "Most programs see the current observation only. A few also count steps or remember the last one, and the MT50 program that is not told the task keeps its first observation."), ("Success", "The test of each benchmark's own paper. A program error counts as a failed episode."), ("Episodes", "Developed on one set, then run by a separate process on 500 fresh episodes that no agent had used.")],
  h_cite="Cite", copy=("Copy BibTeX", "Copied"), h_origin="Where it comes from",
  origin=["The method is Jiayi Weng's Heuristic Learning: a coding agent edits a program against a fixed evaluator, and the program is the policy. Weng wrote that it \"can indeed apply to any robotic task right now\". These programs were written and shrunk by Claude coding agents in simulation, one agent per group of tasks.",
          "PushT without a learned policy was first done by Xie, Chen and Goldberg at Berkeley, from the block pose (100%) and from the image (97.2%). The authors of Pixel Code Policy then reached 99.0% from the image. Scripted policies for these benchmarks have existed for years. What is new here is the size of the program for each task, measured side by side.",
          "All tasks are simulated."],
  foot="Policy golf, MIT licence", hole="{name}: {b} bytes", hole_open="{name}: open"),
 "zh": dict(
  lang="zh-CN", file="zh.html", other="index.html", other_name="English", brand="Policy golf", nav=("全部程序", "排行榜", "论文"),
  title="Policy Golf 1.0：机器人智能需要多少字节？",
  desc=f"一个 {OT['bytes']} 字节的 Python 程序，做完 OnTimeBench 的全部 14 个任务，官方测试题平均成功率 {pct(OTEST['mean'])}，论文里最好的网络是 {BEST}%。另一个 {ver['mt50-id']['bytes']} 字节的程序做完 Meta-World MT50 的全部 50 个任务。没有神经网络。还有 {N} 个单项任务，每个 {LO} 到 {HI} 字节。这里有全部程序的全文、运行录像和一个开放的排行榜。",
  h1="机器人智能<br>需要多少字节？",
  answer=f"一个 <b>{OT['bytes']} 字节</b>的 Python 程序，做完 <a href='{meta.LINKS['ontime']}'>OnTimeBench</a> 的全部 14 个任务，这些任务里目标一直在动，不等机器人算完。官方测试题平均成功率 {pct(OTEST['mean'])}，论文里最好的网络是 {BEST}%。",
  lead=f"两边都直接拿到目标的准确位置，网络另外还看相机图像。另一个 {ver['mt50-id']['bytes']} 字节的程序，做完 <a href='{meta.LINKS['metaworld']}'>Meta-World</a> MT50 的全部 50 个任务，成功率 {pct(ver['mt50-id']['rate'])}。没有神经网络，也不用示范。分开来量，{N} 个任务每个要 {LO} 到 {HI} 字节。",
  scale=f"每张小图是一个任务，按程序的字节数排在标尺上。{N} 个程序里有 {rp.TWEET} 个，一条推文就装得下。", whole="完整程序", joint={"otb": ("OnTimeBench 的 14 个任务", "一个程序，14 个任务", "OnTimeBench"), "mt50-id": ("Meta-World 的 50 个任务", "一个程序，50 个任务", "MT50")},
  go="看排行榜", paper="读论文", bytes="字节", prev="上一个程序", next="下一个程序", pause="暂停", play="播放", of="/", ep="局成功",
  h_prog=f'<span class="nb">{N} 个机器人任务，</span><span class="nb">代码一共 {{plates}} 字节</span>', p_prog="每个任务一个文件，全文都在这里。白色数字牌是文件的字节数，成功率是在程序开发时没用过的 500 局题目上统计的。每个任务列出的是开发时成功率最高的程序里最短的一个；更短但仍过 90% 的在排行榜上。",
  all="全部", stop="暂停所有画面", start="播放所有画面", solved="{n} 局成功 {k} 局", readable="注释版", entries="参赛程序",
  h_new="改看相机图像，换成五根手指，换成两条腿", p_new="同样的规则，拿去试三种通常认为更难的情况。",
  new=[("pix-push", "十个任务，改看相机图像", "程序拿到的是一张 128×128 的图像（画面角上那张），加上自己手的位置和手指张开程度。{pixels}，大小是 {lo} 到 {hi} 字节。推圆饼的程序按颜色挑出一个像素，再用这个像素的编号算出圆饼的位置。"),
       ("adroit-hammer", "五根手指的手", "手臂把张开的手压在锤子上，一根手指被碰弯，其他手指都跟着它的角度走，手就自己合上了。抓起锤子把钉子敲进去，一共 {hammer} 字节。在手里转笔要 {pen} 字节：先把笔立起来，再按剩下的误差一点点修正，对准以后停住。"),
       ("h1-walk", "19 个关节的人形机器人", "宇树 H1 站稳只要 {stand} 字节。行走任务用 {walk} 字节达标，但它是双脚一起往前跳，因为奖励只看速度和身体是否直立，没有规定步态。跑步任务还空着。")],
  h_chk="考题实际在考什么", p_chk="程序一短，就能看出一个任务里哪些部分可以不管。比如十个看相机图像的任务里，有六个不看图像就能解决。",
  chk=[("mw-hammer", "敲钉子，不用锤子", "任务名叫“锤子”，考的是钉子进去了多少。{ham} 字节的程序直接用夹爪把钉子顶进去，锤子一直放在桌上。"),
       ("pix-reach", "给了相机，不用看", "目标是那个红球，每局的位置都不一样。程序从不读图像，只数步数，带着手把目标可能出现的地方扫一遍。"),
       ("mw-push", "一套动作，{n51} 个任务", "走到物体旁边，合上手指，再去目标。同样的 51 字节，一个字不改，能做完 Meta-World 50 个任务里的 {n51} 个，包括关窗和滑盘子。")],
  h_byte="一个字节值多少", p_byte="同一个任务，换成别的大小的程序，在同样的 500 局题目上测。" + rp.ONE_ZH + "。",
  byte_key=("这个任务的正式程序", "其他大小的程序", "柱子下面是字节数，上面是成功率。"), byte_tip="{b} 字节：{r}",
  h_ot=f'<span class="nb">14 个会动的目标，</span><span class="nb">一个 {OT["bytes"]} 字节的程序</span>', p_ot=f"在 <a href=\"{meta.LINKS['ontime']}\">OnTimeBench</a> 的任务里，机器人还在算，目标已经在动：传送带上的方块、边走边转的盒子、转动的弯铁丝、空中的球。每个指令最快也要在看到画面 50 毫秒之后才生效。",
  ot=("14 个任务，告诉它任务编号", "一共四条规则。第一条管七个任务：手跟着目标走，一个随时间变大的数既是升降速度，也是手指的指令，所以手张着手指往下，再合上手指往上；把方块放进盒子，就是同一条规则把手指的指令反过来。另外三条分别是：带着铁环过铁丝（高度查一张 16 个字符的表）、在坡下面等、跟着被撞飞的滑块。同样的任务分开写成 14 个文件要 {sep} 字节。"),
  h_otm="1,400 道官方测试题的平均成功率", ot_pose="个参数，给了目标位姿", ot_par="个参数", ot_us="给了目标位姿和任务编号", ot_best="网络 {v}", ot_rest="其余 {k} 个网络在 {lo}% 到 {hi}% 之间。", ot_cap="同一个程序做每个任务，真实速度。大字是它在 100 道官方测试题上的成功率，小字是同样的题上十个已发表网络里最好的成绩。",
  p_otm=f"网络是从 11,200 条示范里学的，看相机图像。程序是编程智能体在仿真器里写出来的。在 7,000 道全新的题上，平均成功率是 {pct(OT['rate'])}，最弱的任务 {pct(OT['worst'])}。",
  h_many=f"50 个机器人任务，一个 {ver['mt50-id']['bytes']} 字节的程序", p_many="一个任务里的大部分逻辑，也是旁边那些任务的逻辑。这里要用一个文件解决一整组 <a href=\"https://meta-world.github.io/\">Meta-World</a> 任务。标准的基准会告诉策略任务编号；第二个版本什么都不告诉它。",
  told=("MT50 的 50 个任务，告诉它任务编号", "一条规则，加一张每个任务两个字符的表：一个管去物体的路，一个管去目标的路。{got}，平均成功率 {m}，最弱的一个 {l}。同样的任务分开写成 50 个文件要 {sep} 字节，基准自带的脚本要 {scripts} 字节。"),
  h_blind="不告诉它是哪个任务", p_blind="这几个程序说明这些任务有多少共同之处，以及观测本身透露了多少关于任务的信息。",
  many=[("推（push）的程序，拿去做全部 50 个任务", "走到物体旁边，慢慢合爪，再去目标。一个字不改，MT50 的 {got}，平均成功率 {m}。"),
        ("MT10 的十个任务", "手从上方靠近；手指停下不动了，就算抓住，不管物体多宽。平均成功率 {m}，最低的一个 {l}。"),
        ("MT50 的 50 个任务", "程序记住第一眼的观测，用它算出该查表里的哪一行，主要看两个高度：物体的高度和目标的高度。门把手、抽屉把手、桌上的圆饼高度各不相同，所以高度相当于一张隐形的任务标签。{got}，平均成功率 {m}；没过线的是{miss}。")],
  h_mt="MT50 上的平均成功率", p_mt="这里的每个策略都知道当前是哪个任务。每局 500 步；有几个网络当初是按 150 步评测的，只给 150 步时，ARS 的宽网络是 91.0%，{b} 字节的程序是 {h}。", mt_prog="{b} 字节", mt_ver="{n} 个任务里过线 {k} 个", mt_from={"reward": "靠奖励学习", "demo": "靠示范学习"},
  h_cmp="和训练出来的方法放在一起", p_cmp="这里列的是论文里学习方法在同样任务上的成绩。那些方法靠奖励或示范来学，有的看图像。这里的程序读的是仿真器给的状态，看图像的 11 个除外（PushT 图像版和 Meta-World 的十个图像版）。",
  cmp_key=("这里的程序", "论文里最好的学习方法", "论文里其他学习方法"), ties="其余 {n} 个操作任务上，两边都在 99% 以上：{names}。", table="全部数字的表格",
  th=("任务", "字节", "成功率", "已发表的成绩（%）"), cmp_head=("", "成功率 %", "程序", "论文"),
  h_push="PushT 的程序怎么做决定", b_state="给方块位姿，{b} 字节", b_pix="给图像和推杆坐标，{b} 字节",
  push=["PushT 出自 Diffusion Policy 论文：用一个圆头推杆把深色的 T 形块推到浅色的目标上，盖住 95% 以上算成功。",
        "程序盯着 T 形块上的五个受力点，算出每个点还要往里推多远，也就是图上的箭头。它绕到最需要推的那个点（加粗的那个），然后把它推进去。",
        "第二个版本拿到的是 96×96 个像素和推杆的坐标。它按颜色找出方块，用像素的重心当位置，用三阶矩算出角度，再套用同一条规则。看同样图像的 Diffusion Policy 模型，公布的成绩是 65.4%。"],
  next_ep="换一局", info="第 {e} 局，共 {n} 局，第 {i} 步", done="第 {e} 局，共 {n} 局，{i} 步推到位", fail="录像没有载入成功，请刷新再试。", speed="轨迹录自真实仿真器，按三倍速播放。",
  h_board='<span class="nb">Policy Golf 1.0：</span><span class="nb">100 个任务，{v} 字节等你来破</span>', p_board="1.0 版固定了 100 个任务，另加五条“一个程序做完整套基准”的赛道。100 个任务全部解决了，纪录程序加起来是 {v} 字节。目前的程序都是我自己测出来的，很可能有更小、更准的解法，欢迎直接用这个基准，把你的程序传上来。提交就是发一个只含一个文件的 pull request。合并之后在 500 局题目上打分，题目的种子由合并提交的哈希值算出，所以没人能针对它调参数。",
  submit="怎么提交", key=("纪录程序的字节数", "空位，还没有达标的程序"),
  h_rules="怎么测的",
  rules=[("大小", "整个文件的字节数，import 也算。"), ("能用什么", "Python 标准库。只有 PushT 图像版用了 numpy，那一行也计入字节。"), ("不学习", "没有神经网络，也没有示范。可以有一张搜索得到的数字表，照样计入字节。"),
         ("记忆", "大多数程序只看当前这一步的观测。有几个另外数着步数，或者记住上一步；不告诉任务编号的 MT50 程序记住了第一眼的观测。"), ("成功", "沿用各个基准自己论文里的标准。程序报错的那一局算失败。"), ("题目", "在一批题目上开发，再由另一个进程在全新的 500 局上测，这些题目没有任何智能体用过。")],
  h_cite="引用", copy=("复制 BibTeX", "已复制"), h_origin="来历",
  origin=["方法是翁家翌提出的 Heuristic Learning：编程智能体对着固定的评测反复改一段程序，最后充当策略的就是这段程序。他写过，这种方法现在就可以用到任何机器人任务上。这里的程序由 Claude 编程智能体在仿真里写出来再压缩，每类任务一个智能体。",
          "不用训练出来的策略做成 PushT，最早是伯克利的 Xie、Chen、Goldberg：给方块位姿是 100%，看图像是 97.2%。之后 Pixel Code Policy 的作者看图像做到了 99.0%。这些基准上的手写脚本也早就有。这里新做的是把每个任务需要多少代码并排量出来。",
          "全部任务都在仿真里。"],
  foot="Policy golf，MIT 许可证", hole="{name}：{b} 字节", hole_open="{name}：空位"),
}
LEARN = lambda t: [x for x in base.get(t, []) if not x["method"].startswith("agent-written")]
METHOD = lambda x, l: (rp.EN_METHOD if l == "en" else rp.ZH_METHOD).get(x["method"], x["method"])


def tiles(l):
    s = S[l]; out = ""
    for t in T:
        m, v = meta.TASKS[t], ver[t]; rd = os.path.exists(f"{R}/tasks/readable/{t}.py")
        pic = (f'<video muted loop playsinline preload="none" poster="clips/{t}.jpg" data-src="clips/{t}.mp4" aria-label="{E(name(t, l))}"></video>' if clip(t) else f'<img src="clips/{t}.jpg" alt="" loading="lazy">')
        out += (f'<article class="tile" id="t-{t}" data-g="{m[0]}"><div class="pic">{pic}</div><div class="cap"><h3>{E(name(t, l))}<small><a href="{meta.link(t)}">{FAM[l][m[0]]}</a></small></h3>{plates(v["bytes"], "", " " + s["bytes"])}</div>'
                f'<pre class="src">{hl(rp.src(t))}</pre><p class="how">{E(m[4 if l == "en" else 5])}</p>'
                f'<p class="meta"><span class="num">{s["solved"].format(k=v["success"], n=v["n"])}</span>' + (f'<a href="{REPO}/blob/main/tasks/readable/{t}.py">{s["readable"]}</a>' if rd else "") + f'<a href="board.html#{t}">{s["entries"]}</a></p></article>\n')
    return out


# ---- the scale at the top of the page: every program as a small picture at its size in bytes, on a logarithmic axis cut into columns
COLS, FROM, TO, SHEET = 24, 19, 481, 12
at = lambda b: math.log(b / FROM) / math.log(TO / FROM)      # position on the axis, 0 to 1


def sheet(px=96):
    """docs/assets/tiles.webp: the thumbnails of all tasks in one picture, in the order of T, the joint programs last."""
    from PIL import Image
    keys = T + JOINT; im = Image.new("RGB", (SHEET * px, -(-len(keys) // SHEET) * px), (229, 236, 231))
    for i, t in enumerate(keys):
        a = Image.open(f"{R}/docs/clips/{t}.jpg").convert("RGB"); w = a.width; c = 0 if t in JOINT else round(.1 * w)
        im.paste(a.crop((c, c, w - c, w - c)).resize((px, px), Image.LANCZOS), (i % SHEET * px, i // SHEET * px))
    im.save(f"{R}/docs/assets/tiles.webp", quality=84, method=6)


def scale(l):
    s = S[l]; pile = [0] * COLS; out = ""; rows = -(-(len(T) + len(JOINT)) // SHEET); cells = []
    for i, t in enumerate(T):
        c = min(COLS - 1, int(COLS * at(ver[t]["bytes"]))); cells.append((i, t, c, pile[c])); pile[c] += 1
    top = max(pile); bg = lambda i: f"--n:{i};--x:{i % SHEET / (SHEET - 1) * 100:.3f}%;--y:{i // SHEET / (rows - 1) * 100:.3f}%"
    for i, t, c, r in cells:
        out += f'<a class="sk" tabindex="-1" href="#t-{t}" data-i="{i}" data-c="{c}" data-r="{r}" data-h="{pile[c]}" style="grid-area:{top - r}/{c + 1};{bg(i)}" data-tip="{E(name(t, l))}{", " if l == "en" else "，"}{ver[t]["bytes"]} {s["bytes"]}" aria-label="{E(name(t, l))}, {ver[t]["bytes"]} {s["bytes"]}"></a>'
    ticks = "".join(f'<i style="left:{100 * at(k):.2f}%"><span{" class=u" if k == 20 else ""}>{k}{"<em> " + s["bytes"] + "</em>" if k == 20 else ""}</span></i>' for k in (20, 30, 50, 100, 200, 400))
    for j, k in enumerate(JOINT):                                 # two larger pictures above the piles, one over the other
        b = ver[k]["bytes"]; x = at(b); up = (6.7, 3.1)[j]; nm, note, _ = s["joint"][k]; i = len(T) + j
        out += (f'<a class="sk all" tabindex="-1" href="#{"ontime" if k == "otb" else "many"}" data-i="{i}" data-x="{x:.4f}" data-up="{up}" style="--up:{up};left:{100 * x:.2f}%;{bg(i)}" aria-label="{E(nm)}, {b} {s["bytes"]}" data-tip="{E(nm)}{", " if l == "en" else "，"}{b} {s["bytes"]}"></a>'
                f'<p class="note" style="--up:{up};right:{100 * (1 - x):.2f}%"><b>{b} {s["bytes"]}</b><br>{note}</p>')
    return f'<div class="field" role="group" aria-label="{E(s["scale"])}" style="--cols:{COLS};--rows:{top};--sheet:{SHEET * 100}% {rows * 100}%">{out}<div class="flag" aria-hidden="true"><b></b></div></div><div class="axis">{ticks}</div>'


def ladders(l):
    s = S[l]; out = ""
    want = ["fetch-reach", "pusht", "fetch-pick", "fetch-push", "mw-peg-insert-side", "mw-drawer-close", "fetch-slide", "hand-rotz"]
    for t in [t for t in want if t in fro and t in ver]:
        pts = sorted([(x["bytes"], x["rate"], False) for x in fro[t]] + [(ver[t]["bytes"], rate(t), True)])
        bars = "".join(f'<li class="{"main" if m else ""}" data-tip="{E(name(t, l))}{", " if l == "en" else "，"}{s["byte_tip"].format(b=b, r=pct(r))}"><span class="plot"><i style="height:{max(1.2, 100 * r):.1f}%"></i><span class="v" style="bottom:{max(1.2, 100 * r):.1f}%">{pct(r)}</span></span><span class="b">{b}</span></li>' for b, r, m in pts)
        out += f'<figure class="ladder"><figcaption>{E(name(t, l))}</figcaption><ol>{bars}</ol></figure>'
    return out


def ontime(l):
    """OnTimeBench: the joint program, its mean next to the published networks, and a recording with the official score for each of the 14 tasks."""
    s = S[l]; f = lambda v: f"{v:.1f}".rstrip("0").rstrip("."); W = rp.WHO if l == "en" else rp.WHOZH; P = lambda m: rp.par(m) if l == "en" else rp.parzh(m)
    card = (f'<article class="joint"><div class="cap"><h3>{s["ot"][0]}</h3>{plates(OT["bytes"], "", " " + s["bytes"])}</div><pre class="src">{hl(rp.src("otb"))}</pre><p class="how">{s["ot"][1].format(sep=sum(ver[t]["bytes"] for t in OTB))}</p>'
            f'<p class="meta"><a href="{REPO}/blob/main/tasks/readable/otb.py">{s["readable"]}</a><a href="board.html#otb">{s["entries"]}</a></p></article>')
    rows = [(100 * OTEST["mean"], s["mt_prog"].format(b=OT["bytes"]), s["ot_us"], "us")] + [(d["mean"], W.get(m, m), P(d["params_million"]) + (s["ot_pose"] if "pose" in d["input"] else s["ot_par"]), "") for m, d in PM.items()]
    rows.sort(reverse=True); rest = [v for v, *_ in rows[6:]]; rest = s["ot_rest"].format(k=rp.WORDS[len(rest)] if l == "en" else len(rest), lo=min(rest), hi=max(rest))
    bars = "".join(f'<li class="{c}"><span class="nm">{E(n)}<small>{E(sub)}</small></span><span class="tr"><i style="width:{v:.1f}%"></i></span><b>{v:.1f}</b></li>' for v, n, sub, c in rows[:6])
    cells = ""
    for i, t in enumerate(OTB):
        us = OTEST["tasks"][t[4:]]; best = max(d["tasks"][i] for d in PM.values())
        cells += (f'<figure><div class="pic"><video muted loop playsinline preload="none" poster="clips/otb/{t[4:]}.jpg" data-src="clips/otb/{t[4:]}.mp4" aria-label="{E(name(t, l))}"></video></div><figcaption><b>{E(name(t, l))}</b><span class="sc"><strong>{f(us)}%</strong><small>{s["ot_best"].format(v=f(best))}%</small></span>'
                  f'<span class="two-bars" aria-hidden="true"><i class="us" style="width:{us}%"></i><i style="width:{best}%"></i></span></figcaption></figure>')
    return card, bars, cells, rest


def many(l):
    """The joint programs, first the one that is told the task, then those that are not, and a list of bars: mean success on MT50 next to published multi-task policies."""
    s = S[l]; off = rp.extra["official_metaworld_bytes"]; mw = [t for t in T if t.startswith("mw-")]; solved = lambda v: sum(k >= .9 * v["episodes_per_task"] for k in v["tasks"].values()); fill = dict(sep=f"{sum(ver[t]['bytes'] for t in mw):,}", scripts=f"{sum(off.values()):,}", rows=rp.TAB("mt50-id") // 2)

    def card(v, code, h, txt, key):
        return (f'<article class="joint"><div class="cap"><h3>{h}</h3>{plates(v["bytes"], "", " " + s["bytes"])}</div><pre class="src">{hl(code)}</pre><p class="how">{txt.format(got=rp.got(v, l), m=pct(v["rate"]), l=pct(v["worst"]), miss=rp.missed(v, l), **fill)}</p>'
                f'<p class="meta"><a href="board.html#{key}">{s["entries"]}</a></p></article>')
    small = min(fro["mt50"], key=lambda x: x["bytes"]); three = ((small, rp.code(small["file"]), "mt50"), (ver["mt10"], rp.src("mt10"), "mt10"), (ver["mt50"], rp.src("mt50"), "mt50"))
    out = card(ver["mt50-id"], rp.src("mt50-id"), *s["told"], "mt50-id") + f'<div class="blind"><h3>{s["h_blind"]}</h3><p>{s["p_blind"]}</p></div>' + "".join(card(v, c, *txt, key) for (v, c, key), txt in zip(three, s["many"]))
    v = ver["mt50-id"]; rows = [(v["rate"] * 100, s["mt_prog"].format(b=v["bytes"]), s["mt_ver"].format(k=solved(v), n=len(v["tasks"])), "us")]
    rows += [(x["mt50"], x["method"], s["mt_from"]["reward" if x["learns"] == "reward" else "demo"], "") for x in rp.extra["multitask_published"]]
    bars = "".join(f'<li class="{c}"><span class="nm">{E(n)}<small>{sub}</small></span><span class="tr"><i style="width:{v:.1f}%"></i></span><b>{v:.1f}</b></li>' for v, n, sub, c in sorted(rows, reverse=True))
    return out, bars


def beyond(l):
    """Camera input, a five-fingered hand and the humanoid, then the tasks that can be solved without what their name suggests: one clip and a few sentences each."""
    s = S[l]; B = lambda t: ver[t]["bytes"]; pix = [t for t in T if t.startswith("pix-")]; k = sum(rate(t) >= .9 for t in pix)
    if len(pix) < 10 or any(t not in ver for t in ("adroit-hammer", "adroit-pen", "h1-stand", "h1-walk")):
        return ""
    fill = dict(lo=min(map(B, pix)), hi=max(map(B, pix)), ham=B("mw-hammer"), n51=rp.N51, hammer=B("adroit-hammer"), pen=B("adroit-pen"), stand=B("h1-stand"), walk=B("h1-walk"),
                pixels=("All ten tasks of MT10" if k == 10 else f"{k} of the ten tasks of MT10") if l == "en" else ("MT10 的十个任务全部解决" if k == 10 else f"MT10 的十个任务解决了 {k} 个"))
    cards = lambda k: "".join(f'<article><div class="pic"><video muted loop playsinline preload="none" poster="clips/{t}.jpg" data-src="clips/{t}.mp4" aria-label="{E(name(t, l))}"></video></div><h3>{E(h.format(**fill))}</h3><p>{E(x.format(**fill))}</p></article>' for t, h, x in s[k])
    return "\n".join(f'<section id="{i}"><div class="in">\n  <div class="head"><h2>{s["h_" + k]}</h2><p>{s["p_" + k]}</p></div>\n  <div class="trio">{cards(k)}</div>\n</div></section>\n' for i, k in (("checks", "chk"), ("beyond", "new")))


def duel(l):
    s = S[l]; rows, ties = [], []; col = ": " if l == "en" else "："
    for t in T:
        b = LEARN(t)
        if not b:
            continue
        best = max(b, key=lambda x: x["value"]); us = 100 * (ver[t]["official_test"]["success"] / ver[t]["official_test"]["n"] if "official_test" in ver[t] else rate(t))      # the published results are for the official test scenes
        (ties if us >= 99 and best["value"] >= 99 else rows).append((us - best["value"], t, us, best, b))
    rows.sort(key=lambda r: -r[0]); f = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")
    out = ""
    for _, t, us, best, b in rows:
        lo, hi = sorted((us, best["value"]))
        dots = "".join(f'<u class="o" style="left:{x["value"]}%" data-tip="{E(METHOD(x, l))}{col}{f(x["value"])}%"></u>' for x in b if x is not best)
        out += (f'<li><span class="nm">{E(name(t, l))}<small>{FAM[l][meta.TASKS[t][0]]}</small></span><span class="tr"><s style="left:{lo}%;width:{hi - lo}%"></s>{dots}<u class="p" style="left:{best["value"]}%" data-tip="{E(METHOD(best, l))}{col}{f(best["value"])}%"></u>'
                f'<u class="us" style="left:{us}%" data-tip="{ver[t]["bytes"]} {s["bytes"]}{col}{f(us)}%"></u></span><b>{f(us)}</b><span class="pv">{f(best["value"])}</span></li>')
    sep = ", " if l == "en" else "、"
    pre = {"metaworld": "Meta-World ", "robosuite": "robosuite ", "fetch": "" if l == "en" else "Fetch "}
    label = lambda t: pre.get(meta.TASKS[t][0], "") + name(t, l)
    return out, s["ties"].format(n=len(ties), names=sep.join(E(label(t)) for _, t, *_ in sorted(ties, key=lambda r: r[1]))) if ties else ""


def table(l):
    s = S[l]; out = "<table><thead><tr>" + "".join(f'<th class="{"r" if i in (1, 2) else ""}">{x}</th>' for i, x in enumerate(s["th"])) + "</tr></thead><tbody>"
    for t in T:
        b = ("; " if l == "en" else "；").join(f"{METHOD(x, l)} {x['value']:g}" for x in base.get(t, []))
        out += f'<tr><td>{E(name(t, l))} <span class="q">{FAM[l][meta.TASKS[t][0]]}</span></td><td class="r">{ver[t]["bytes"]}</td><td class="r">{pct(rate(t))}</td><td class="q">{E(b)}</td></tr>'
    return out + "</tbody></table>"


def bench(g, l):
    """The name of a group of tasks, as a link to the page of the benchmark."""
    return f'<a href="{meta.LINKS[g]}">{FAM[l][g]}</a>' if g in meta.LINKS else FAM[l][g]


def course(l):
    """The scoreboard: every task of the leaderboard as a plate (record size) or an open hole."""
    s = S[l]; d = json.load(open(f"{R}/docs/board.json", encoding="utf8")); out = ""
    for g in d["groups"]:
        ts = [t for t in d["tasks"] if t["group"] == g["key"]]
        ts.sort(key=lambda t: (t["records"]["90"] is None, t["entries"][t["records"]["90"]]["bytes"] if t["records"]["90"] is not None else 0, t["key"]))
        holes = ""
        for t in ts:
            i = t["records"]["90"]; nm = (t["name"] if l == "en" else t["name_zh"]); late = "" if t["v1"] else " later"
            holes += (f'<a class="hole{late}" href="board.html#{t["key"]}" data-tip="{E(s["hole"].format(name=nm, b=t["entries"][i]["bytes"]))}" aria-label="{E(s["hole"].format(name=nm, b=t["entries"][i]["bytes"]))}">{t["entries"][i]["bytes"]}</a>' if i is not None
                      else f'<a class="hole open{late}" href="board.html#{t["key"]}" data-tip="{E(s["hole_open"].format(name=nm))}" aria-label="{E(s["hole_open"].format(name=nm))}"></a>')
        solved = sum(t["records"]["90"] is not None for t in ts)
        out += f'<h3>{bench(g["key"], l)}<small class="num">{solved} / {len(ts)}</small></h3><div class="holes">{holes}</div>'
    return out, d["totals"]


def page(l):
    s = S[l]; duel_rows, ties = duel(l); crs, tot = course(l); joint, bars = many(l); ot_card, ot_bars, ot_cells, ot_rest = ontime(l)
    groups = [g for g, *_ in meta.GROUPS if any(meta.TASKS[t][0] == g for t in T)]
    chips = f'<button type="button" class="chip" data-g="" aria-pressed="true">{s["all"]}<span>{N}</span></button>' + "".join(
        f'<button type="button" class="chip" data-g="{g}" aria-pressed="false">{FAM[l][g]}<span>{sum(meta.TASKS[t][0] == g for t in T)}</span></button>' for g in groups)
    data = dict(tasks=[dict(k=t, name=name(t, l), fam=FAM[l][meta.TASKS[t][0]], b=ver[t]["bytes"], ok=f'{ver[t]["success"]:,}', n=f'{ver[t]["n"]:,}', clip=clip(t), c=hl(rp.src(t))) for t in T] + [dict(k=k, name=s["joint"][k][0], fam=s["joint"][k][2], b=ver[k]["bytes"], ok=f'{sum(OTEST["tasks"].values()) if k == "otb" else ver[k]["success"]:,}', n=f'{1400 if k == "otb" else ver[k]["n"]:,}', clip=clip(k), c=hl(rp.src(k))) for k in JOINT],
                text={k: s[k] for k in ("pause", "play", "stop", "start", "info", "done", "fail", "solved")})
    return f"""<!DOCTYPE html>
<html lang="{s["lang"]}">
<head>
<meta charset="utf-8">
<title>{E(s["title"])}</title>
<meta name="description" content="{E(s["desc"])}">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#f9faf8" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#0b1411" media="(prefers-color-scheme: dark)">
<meta property="og:type" content="website"><meta property="og:title" content="{E(s["title"])}"><meta property="og:description" content="{E(s["desc"])}">
<meta property="og:image" content="{SITE}assets/card.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/icon.svg" type="image/svg+xml">
<link rel="preload" href="fonts/archivo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="alternate" hreflang="{"zh" if l == "en" else "en"}" href="{SITE}{s["other"] if l == "en" else ""}">
<link rel="stylesheet" href="style.css"><link rel="stylesheet" href="home.css">
</head>
<body>
<header class="top"><div class="in"><a class="brand" href="{s["file"]}">{LOGO}{s["brand"]}<small>{V1["version"]}</small></a>
<nav><a href="#programs">{s["nav"][0]}</a><a href="board.html{"" if l == "en" else "?lang=zh"}">{s["nav"][1]}</a><a href="paper/">{s["nav"][2]}</a><a href="{REPO}">GitHub</a><a href="{s["other"]}" lang="{"zh-CN" if l == "en" else "en"}">{s["other_name"]}</a></nav></div></header>
<main>
<section class="hero"><div class="in">
  <div class="say"><h1>{s["h1"]}</h1><p class="answer">{s["answer"]}</p><p>{s["lead"]}</p>
  <div class="cta"><a class="btn go" href="board.html{"" if l == "en" else "?lang=zh"}">{s["go"]}</a><a class="btn line" href="paper/">{s["paper"]}</a></div></div>
  <div class="scale" id="scale">{scale(l)}<div class="under"><p>{s["scale"]}</p><div class="ctl"><button type="button" id="prev" aria-label="{s["prev"]}"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M13 4 6 10l7 6" /></svg></button><button type="button" id="pp" aria-label="{s["pause"]}"><svg viewBox="0 0 20 20" aria-hidden="true"><path class="pa" d="M7 4v12M13 4v12"/><path class="pl" d="M6 4l10 6-10 6z"/></svg></button><button type="button" id="next" aria-label="{s["next"]}"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="m7 4 7 6-7 6"/></svg></button></div></div></div>
  <div class="player" id="player"><div class="pic"><video muted playsinline preload="auto"></video><video muted playsinline preload="auto"></video></div><div class="bar"><i></i></div>
    <div class="now"><div><strong id="now-name"></strong><span id="now-meta"></span></div><span id="now-plates"></span></div>
    <div class="code" aria-label="{s["whole"]}"><pre class="src" id="now-code"></pre></div></div>
</div></section>

<section id="ontime"><div class="in">
  <div class="head"><h2>{s["h_ot"]}</h2><p>{s["p_ot"]}</p></div>
  <div class="split2"><div class="joints">{ot_card}</div>
  <div class="mt"><h3>{s["h_otm"]}</h3><ol>{ot_bars}</ol><p class="fine">{ot_rest}{s["p_otm"]}</p></div></div>
  <div class="fourteen">{ot_cells}</div><p class="fine">{s["ot_cap"]}</p>
</div></section>

<section id="many"><div class="in">
  <div class="head"><h2>{s["h_many"]}</h2><p>{s["p_many"]}</p></div>
  <div class="split2"><div class="joints">{joint}</div>
  <div class="mt"><h3>{s["h_mt"]}</h3><ol>{bars}</ol><p class="fine">{s["p_mt"].format(b=ver["mt50-id"]["bytes"], h=pct(rp.H150))}</p></div></div>
</div></section>

<section id="programs"><div class="in">
  <div class="head"><h2>{s["h_prog"].format(plates=plates(TOTAL, "big"))}</h2><p>{s["p_prog"]}</p></div>
  <div class="tools"><div class="chips" id="chips">{chips}</div><button type="button" class="chip" id="stop">{s["stop"]}</button></div>
  <div class="grid" id="grid">
{tiles(l)}  </div>
</div></section>

{beyond(l)}
<section id="byte"><div class="in">
  <div class="head"><h2>{s["h_byte"]}</h2><p>{s["p_byte"]}</p></div>
  <div class="ladders">{ladders(l)}</div>
  <p class="legend"><span><i class="m"></i>{s["byte_key"][0]}</span><span><i></i>{s["byte_key"][1]}</span><span>{s["byte_key"][2]}</span></p>
</div></section>

<section id="learned"><div class="in split">
  <div class="head"><h2>{s["h_cmp"]}</h2><p>{s["p_cmp"]}</p><p class="legend col"><span><i class="us"></i>{s["cmp_key"][0]}</span><span><i class="p"></i>{s["cmp_key"][1]}</span><span><i class="o"></i>{s["cmp_key"][2]}</span></p></div>
  <div><div class="duel-head"><span></span><span class="ax"><i>0</i><i>50</i><i>100%</i></span><b>{s["cmp_head"][2]}</b><span>{s["cmp_head"][3]}</span></div><ol class="duel">{duel_rows}</ol><p class="ties">{ties}</p>
  <details><summary>{s["table"]}</summary><div class="scroll">{table(l)}</div></details></div>
</div></section>

<section id="pusht"><div class="in stage">
  <div><canvas id="arena" width="1024" height="1024" role="img" aria-label="{s["h_push"]}"></canvas>
    <div class="row"><button type="button" class="btn line" id="play">{s["pause"]}</button><button type="button" class="btn line" id="again">{s["next_ep"]}</button><span id="info" class="num"></span></div></div>
  <div><h2>{s["h_push"]}</h2><div class="chips seg"><button type="button" class="chip" data-k="pusht" aria-pressed="true">{s["b_state"].format(b=ver["pusht"]["bytes"])}</button><button type="button" class="chip" data-k="pusht-pixels" aria-pressed="false">{s["b_pix"].format(b=ver["pusht-pixels"]["bytes"])}</button></div>
    <p>{s["push"][0]}</p><p>{s["push"][1]}</p><p>{s["push"][2]}</p><p class="fine">{s["speed"]}</p></div>
</div></section>

<section class="teaser" id="board"><div class="panel"><div class="in">
  <div class="head"><h2>{s["h_board"].format(v=f"{VT['bytes']:,}")}</h2><p>{s["p_board"].format(v=f"{VT['bytes']:,}")}</p></div>
  <div class="course">{crs}</div>
  <div class="key"><span><b class="hole" aria-hidden="true">{ver[T[0]]["bytes"]}</b>{s["key"][0]}</span><span><b class="hole open" aria-hidden="true"></b>{s["key"][1]}</span></div>
  <div class="cta"><a class="btn go" href="board.html{"" if l == "en" else "?lang=zh"}">{s["go"]}</a><a class="btn on" href="{REPO}/blob/main/CONTRIBUTING.md">{s["submit"]}</a></div>
</div></div></section>

<section id="about"><div class="in two">
  <div><h2>{s["h_rules"]}</h2><dl>{"".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in s["rules"])}</dl></div>
  <div><h2>{s["h_origin"]}</h2>{"".join(f"<p>{x}</p>" for x in s["origin"])}</div>
</div></section>

<section id="cite"><div class="in">
  <div class="head"><h2>{s["h_cite"]}</h2></div>
  {cite(*s["copy"])}
</div></section>
</main>
<footer class="foot"><div class="in"><span>{s["foot"]}</span><a href="{REPO}">GitHub</a><a href="paper/">{s["nav"][2]}</a><a href="board.html{"" if l == "en" else "?lang=zh"}">{s["nav"][1]}</a></div></footer>
<script type="application/json" id="data">{json.dumps(data, ensure_ascii=False).replace("</", "<\\/")}</script>
<script src="home.js"></script>
</body>
</html>
"""


def cite(copy, done):
    """The reference in BibTeX with a button that copies it."""
    return (f'<pre class="bib" id="bib">{E(rp.BIB.replace("```bibtex", "").strip("`" + chr(10)))}</pre>'
            f'<button type="button" class="btn line" data-done="{done}" onclick="navigator.clipboard.writeText(document.getElementById(\'bib\').textContent).then(() => this.textContent = this.dataset.done)">{copy}</button>')


def abstract():
    """The abstract of the paper as plain text, with the numbers of paper/gen/macros.tex filled in."""
    g = open(f"{R}/paper/gen/macros.tex", encoding="utf8").read(); a = open(f"{R}/paper/sec/0_abstract.tex", encoding="utf8").read()
    plain = dict(re.findall(r"\\newcommand\{\\(\w+)\}\{(.*)\}", g)); by = dict(re.findall(r"\\@namedef\{([^}]*)\}\{((?:[^{}]|\{[^}]*\})*)\}", g))
    a = re.sub(r"\\(?:begin|end)\{abstract\}", "", a); a = re.sub(r"\\Fn\{([^}]*)\}\{([^}]*)\}", lambda q: by[f"N@{q[1]}@{q[2]}"], a)
    a = re.sub(r"\\(B|Mean|NtWord)\{([^}]*)\}", lambda q: by[dict(B="B", Mean="M", NtWord="NW")[q[1]] + "@" + q[2]], a)
    a = " ".join(re.sub(r"\\([A-Z]\w+)\{\}", lambda q: plain[q[1]], a).replace("\\%", "%").split()); assert "\\" not in a and "{" not in a, a
    return a


def paper():
    """docs/paper/: a page of its own for the paper, with the whole abstract at the top and the PDF beside it, which is what Google Scholar asks for
    (scholar.google.com/intl/en/scholar/inclusion.html). The citation_* tags are read by Google Scholar, Zotero and Mendeley, the JSON-LD by Google Search.
    Run paper/build.py before."""
    import filecmp, fitz, shutil
    from PIL import Image
    D, src, url = f"{R}/docs/paper", f"{R}/paper/policy-golf.pdf", f"{SITE}paper/"; dst = f"{D}/policy-golf.pdf"; os.makedirs(D, exist_ok=True)
    if not (os.path.exists(dst) and filecmp.cmp(src, dst, shallow=False)):
        shutil.copyfile(src, dst)
        for n, f, w in (("page", src, 640), ("overview", f"{R}/paper/figs/overview.pdf", 1800)):
            p = fitz.open(f)[0]; z = w / p.rect.width; q = p.get_pixmap(matrix=fitz.Matrix(z, z), alpha=False); Image.frombytes("RGB", (q.width, q.height), q.samples).save(f"{D}/{n}.webp", quality=86, method=6)
    title, author, inst = re.search(r"title\s*= \{(.*)\}", rp.BIB)[1], "Kaizhen Tan", "New York University"; last, first = re.search(r"author\s*= \{(.*), (.*)\}", rp.BIB).groups(); assert author == f"{first} {last}"
    a, y = abstract(), rp.DATE; day = f"{int(y[8:])} {'January February March April May June July August September October November December'.split()[int(y[5:7]) - 1]} {y[:4]}"; pages = len(fitz.open(dst)); mb = os.path.getsize(dst) / 1e6; assert mb < 5
    data = {"@context": "https://schema.org", "@type": "ScholarlyArticle", "headline": title, "name": title, "abstract": a, "author": [{"@type": "Person", "name": author, "affiliation": {"@type": "Organization", "name": inst}}],
            "datePublished": y, "inLanguage": "en", "url": url, "mainEntityOfPage": url, "image": [f"{SITE}assets/card.png"], "isAccessibleForFree": True, "encoding": {"@type": "MediaObject", "contentUrl": f"{url}policy-golf.pdf", "encodingFormat": "application/pdf"}}
    short = a[:a.index(". ", 150) + 1]
    html_ = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{E(title)}</title>
<meta name="description" content="{E(short)}">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="citation_title" content="{E(title)}">
<meta name="citation_author" content="{E(last)}, {E(first)}">
<meta name="citation_publication_date" content="{y.replace("-", "/")}">
<meta name="citation_abstract_html_url" content="{url}">
<meta name="citation_pdf_url" content="{url}policy-golf.pdf">
<meta name="citation_language" content="en">
<meta name="robots" content="max-image-preview:large">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#f9faf8" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#0b1411" media="(prefers-color-scheme: dark)">
<meta property="og:type" content="article"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(short)}"><meta property="article:published_time" content="{y}">
<meta property="og:image" content="{SITE}assets/card.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="../assets/icon.svg" type="image/svg+xml">
<link rel="preload" href="../fonts/archivo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="../style.css">
<script type="application/ld+json">{json.dumps(data, ensure_ascii=False).replace("</", "<\\/")}</script>
</head>
<body>
<header class="top"><div class="in"><a class="brand" href="../index.html">{LOGO}{S["en"]["brand"]}<small>{V1["version"]}</small></a>
<nav><a href="../index.html#programs">{S["en"]["nav"][0]}</a><a href="../board.html">{S["en"]["nav"][1]}</a><a href="./" aria-current="page">{S["en"]["nav"][2]}</a><a href="{REPO}">GitHub</a></nav></div></header>
<main class="in sheet">
<article>
  <h1 class="citation_title">{E(title)}</h1>
  <p class="citation_author">{author}</p>
  <p class="when">{inst}, {day}</p>
  <h2>Abstract</h2>
  <p>{E(a)}</p>
</article>
<aside>
  <a class="first" href="policy-golf.pdf"><img src="page.webp" width="640" height="828" alt="First page of the paper"></a>
  <a class="btn go" href="policy-golf.pdf">PDF, {pages} pages, {mb:.1f} MB</a><a class="btn line" href="{REPO}">Code and all programs</a><a class="btn line" href="../board.html">Leaderboard</a>
</aside>
<figure><img src="overview.webp" alt="Choose a task, write one Python file without a neural network, run 500 fresh episodes. The score is the size of the file in bytes." loading="lazy"><figcaption>Figure 1 of the paper. The score of a task is the size in bytes of the smallest program that solves it.</figcaption></figure>
<section id="cite"><h2>Cite</h2>{cite(*S["en"]["copy"])}</section>
</main>
<footer class="foot"><div class="in"><span>{S["en"]["foot"]}</span><a href="{REPO}">GitHub</a><a href="../index.html">{S["en"]["nav"][0]}</a><a href="../board.html">{S["en"]["nav"][1]}</a></div></footer>
</body>
</html>
"""
    open(f"{D}/index.html", "w", encoding="utf8", newline="\n").write(html_); print("paper/index.html", len(html_.encode("utf8")), f"abstract {len(a)} characters")


if __name__ == "__main__":
    sheet(); paper()
    for l in ("en", "zh"):
        p = page(l); open(f"{R}/docs/{S[l]['file']}", "w", encoding="utf8", newline="\n").write(p); print(S[l]["file"], len(p.encode("utf8")))
    print(N, "tasks,", TOTAL, "bytes")
