"""Build the public pages docs/index.html (English) and docs/zh.html (Chinese) from the same result files as the report.

    python site.py

docs/ is served by GitHub Pages. Styles are in docs/style.css, behaviour in docs/home.js; docs/board.html is the leaderboard
(docs/board.js, data from board.py). docs/replays.json is written by record.py, the clips in docs/clips are recorded from the
simulators."""
import html, io, json, keyword, os, tokenize
import meta, report as rp

R = os.path.dirname(os.path.abspath(__file__))
ver, fro, base = rp.ver, rp.fro, rp.base
T = sorted(rp.T, key=lambda t: (ver[t]["bytes"], t))
N, TOTAL, LO, HI = rp.N, rp.TOTAL, rp.LO, rp.HI
REPO = "https://github.com/tantansir/policy-golf"
SITE = "https://tantansir.github.io/policy-golf/"
E = html.escape
FAM = {"en": {"classic": "Classic control", "fetch": "Fetch arm", "metaworld": "Meta-World", "pusht": "PushT", "robosuite": "robosuite", "hand": "Shadow hand", "mujoco": "MuJoCo"},
       "zh": {"classic": "经典控制", "fetch": "Fetch 机械臂", "metaworld": "Meta-World", "pusht": "PushT", "robosuite": "robosuite", "hand": "灵巧手", "mujoco": "MuJoCo"}}
NAME = {"en": {"pusht": "PushT, block pose given", "pusht-pixels": "PushT, image only", "hand-rotz": "In-hand rotation"},
        "zh": {"pusht": "PushT，给方块位姿", "pusht-pixels": "PushT，只给图像", "hand-rotz": "手内旋转"}}
LOGO = ('<svg viewBox="0 0 22 26" aria-hidden="true"><ellipse cx="8.5" cy="23" rx="7.5" ry="2.4" fill="var(--mute)"/><path d="M8 23V2" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>'
        '<path d="M8 2.2 20.5 7 8 11.8Z" fill="var(--flag)"/></svg>')
name = lambda t, l: NAME[l].get(t, meta.TASKS[t][1 if l == "en" else 2])
rate = lambda t: ver[t]["success"] / ver[t]["n"]
pct = lambda x: f"{100 * x:.1f}".rstrip("0").rstrip(".") + "%"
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
  title=f"Policy golf: {N} robot tasks in {TOTAL:,} bytes of code",
  desc=f"{N} classic control and robot manipulation tasks, each solved by one Python program of {LO} to {HI} bytes with no neural network. All programs in full, with recordings, results on unseen episodes and an open leaderboard.",
  h1=f"{N} robot tasks in<br>{{plates}} bytes of code",
  lead="Each task is solved by one small Python program with no neural network. The block below is every program in full. Pick one to see the robot it drives.",
  go="Open the leaderboard", paper="Read the paper", bytes="bytes", prev="Previous program", next="Next program", pause="Pause", play="Play", of="of", ep="episodes solved",
  h_prog="The programs, smallest first", p_prog="One file per task, printed whole. The plates give its size in bytes. Success is counted on 500 episodes that the program was not developed on.",
  all="All", stop="Pause all clips", start="Play all clips", solved="{k} of {n} episodes", readable="Commented", entries="Entries",
  h_byte="What one byte is worth", p_byte="The cruder programs found on the way were kept and run on the same 500 episodes. " + rp.ONE_EN + ".",
  byte_key=("the entry for this task", "other programs that were kept", "Under each bar: size in bytes. Above it: success."), byte_tip="{b} bytes: {r}",
  h_cmp="Next to learned policies", p_cmp="Published results of learning methods on the same tasks, for orientation only. Those methods learn from reward or demonstrations, some of them from images, and some numbers are for earlier versions of the environments. The programs read the simulator's state, except PushT from an image.",
  cmp_key=("program", "best published learning result", "other published results"), ties="On the other {n} manipulation tasks both are at 99% or more: {names}.", table="Every number as a table",
  th=("Task", "Bytes", "Success", "Published results (%)"), cmp_head=("", "Success, %", "Program", "Published"),
  h_push="How the PushT program decides", b_state="Block pose given, {b} bytes", b_pix="Image only, {b} bytes",
  push=["PushT comes from the Diffusion Policy paper. A round pusher has to move the dark T onto the pale one, and covering more than 95% of it counts as success.",
        "The program considers five contact points on the T. For each it computes how far the block still has to be pushed there, shown by the arrows. It goes round to the point that needs it most, drawn bold, and pushes.",
        "The image-only version is given 96 by 96 pixels and the pusher's position. It finds the block by colour, takes the centroid of its pixels as the position and their third moment as the angle, and then applies the same rule. The Diffusion Policy checkpoint that sees the same image is reported at 65.4%."],
  next_ep="Next episode", info="Episode {e} of {n}, step {i}", done="Episode {e} of {n}, on the goal after {i} steps", fail="The recording did not load. Please reload the page.", speed="Recorded in the simulator, shown at three times real speed.",
  h_board="{n} tasks, {o} still open", p_board="The leaderboard keeps the smallest program that solves each task. A submission is a pull request with one file. After the merge it is scored on 500 episodes whose seeds come from the hash of the merge commit, so nobody can tune to them.",
  submit="How to submit", key=("record size in bytes", "open, no solving program yet"),
  h_rules="How it is measured",
  rules=[("Size", "The size of the whole file in bytes, imports included."), ("Libraries", "The Python standard library. Only the PushT image program imports numpy, and the import counts."), ("No learning", "No neural network, no learned weights, no demonstrations."),
         ("Memory", "A program sees the current observation only. In-hand rotation also keeps a step counter."), ("Success", "The test of each benchmark's own paper."), ("Episodes", "Developed on one set, tested once on a second, and run by a separate process on 500 fresh ones.")],
  h_origin="Where it comes from",
  origin=["The method is Jiayi Weng's Heuristic Learning: a coding agent edits a program against a fixed evaluator, and the program is the policy. Weng wrote that it \"can indeed apply to any robotic task right now\". These programs were written and shrunk by Claude coding agents in simulation, one agent per group of tasks.",
          "PushT without a neural network was first done by Xie, Chen and Goldberg at Berkeley, and scripted policies for these benchmarks have existed for years. What is new here is the size of each task, measured side by side.",
          "Weng also wrote that such programs can still overfit to environment details. These were tested in simulation only."],
  foot="Policy golf, MIT licence", hole="{name}: {b} bytes", hole_open="{name}: open"),
 "zh": dict(
  lang="zh-CN", file="zh.html", other="index.html", other_name="English", brand="Policy golf", nav=("全部程序", "排行榜", "论文"),
  title=f"Policy golf：{N} 个机器人任务，代码一共 {TOTAL:,} 字节",
  desc=f"{N} 个经典的机器人控制和操作任务，每个由一段 {LO} 到 {HI} 字节、不带神经网络的 Python 程序完成。这里有全部程序的全文、运行录像、在没见过的题目上的成绩，以及一个开放的排行榜。",
  h1=f"{N} 个机器人任务，<br>代码一共 {{plates}} 字节",
  lead="每个任务由一段很小的 Python 程序完成，没有神经网络。下面这一整块文字就是全部程序，点其中任何一段，看它控制的机器人。",
  go="看排行榜", paper="读论文", bytes="字节", prev="上一个程序", next="下一个程序", pause="暂停", play="播放", of="/", ep="局成功",
  h_prog="全部程序，从小到大", p_prog="每个任务一个文件，全文都在这里。白色数字牌是文件的字节数，成功率是在程序开发时没用过的 500 局题目上统计的。",
  all="全部", stop="暂停所有画面", start="播放所有画面", solved="{n} 局成功 {k} 局", readable="注释版", entries="参赛程序",
  h_byte="一个字节值多少", p_byte="一路上经过的更粗糙的程序都留了下来，并在同样的 500 局题目上重测。" + rp.ONE_ZH + "。",
  byte_key=("这个任务的正式程序", "一路上留下的其他程序", "柱子下面是字节数，上面是成功率。"), byte_tip="{b} 字节：{r}",
  h_cmp="和训练出来的方法放在一起", p_cmp="这里列的是论文里学习方法在同样任务上的成绩，只供参照。那些方法靠奖励或示范来学，有的看图像，有些数字出自环境的早期版本。这里的程序读的是仿真器给的状态，只有 PushT 图像版除外。",
  cmp_key=("这里的程序", "论文里最好的学习方法", "论文里其他学习方法"), ties="其余 {n} 个操作任务上，两边都在 99% 以上：{names}。", table="全部数字的表格",
  th=("任务", "字节", "成功率", "已发表的成绩（%）"), cmp_head=("", "成功率 %", "程序", "论文"),
  h_push="PushT 的程序怎么做决定", b_state="给方块位姿，{b} 字节", b_pix="只给图像，{b} 字节",
  push=["PushT 出自 Diffusion Policy 论文：用一个圆头推杆把深色的 T 形块推到浅色的目标上，盖住 95% 以上算成功。",
        "程序盯着 T 形块上的五个受力点，算出每个点还要往里推多远，也就是图上的箭头。它绕到最需要推的那个点（加粗的那个），然后把它推进去。",
        "只给图像的版本拿到的是 96×96 个像素和推杆的坐标。它按颜色找出方块，用像素的重心当位置，用三阶矩算出角度，再套用同一条规则。看同样图像的 Diffusion Policy 模型，公布的成绩是 65.4%。"],
  next_ep="换一局", info="第 {e} 局，共 {n} 局，第 {i} 步", done="第 {e} 局，共 {n} 局，{i} 步推到位", fail="录像没有载入成功，请刷新再试。", speed="轨迹录自真实仿真器，按三倍速播放。",
  h_board="{n} 个任务，{o} 个还空着", p_board="排行榜为每个任务保留能解决它的最小程序。提交就是发一个只含一个文件的 pull request。合并之后在 500 局题目上打分，题目的种子由合并提交的哈希值算出，所以没人能针对它调参数。",
  submit="怎么提交", key=("纪录程序的字节数", "空位，还没有达标的程序"),
  h_rules="怎么测的",
  rules=[("大小", "整个文件的字节数，import 也算。"), ("能用什么", "Python 标准库。只有 PushT 图像版用了 numpy，那一行也计入字节。"), ("不学习", "没有神经网络，没有训练出来的参数，没有示范。"),
         ("记忆", "程序只看当前这一步的观测。手内旋转另外记了一个步数。"), ("成功", "沿用各个基准自己论文里的标准。"), ("题目", "在一批题目上开发，在第二批上只测一次，再由另一个进程在全新的 500 局上重测。")],
  h_origin="来历",
  origin=["方法是翁家翌提出的 Heuristic Learning：编程智能体对着固定的评测反复改一段程序，最后充当策略的就是这段程序。他写过，这种方法现在就可以用到任何机器人任务上。这里的程序由 Claude 编程智能体在仿真里写出来再压缩，每类任务一个智能体。",
          "不用神经网络做成 PushT，最早是伯克利的 Xie、Chen、Goldberg。这些基准上的手写脚本也早就有。这里新做的是把每个任务需要多少代码并排量出来。",
          "翁家翌也写过，这类程序仍然可能过拟合到环境细节。这里的程序只在仿真里测过。"],
  foot="Policy golf，MIT 许可证", hole="{name}：{b} 字节", hole_open="{name}：空位"),
}
LEARN = lambda t: [x for x in base.get(t, []) if not x["method"].startswith("agent-written")]
METHOD = lambda x, l: (rp.EN_METHOD if l == "en" else rp.ZH_METHOD).get(x["method"], x["method"])


def tiles(l):
    s = S[l]; out = ""
    for t in T:
        m, v = meta.TASKS[t], ver[t]; rd = os.path.exists(f"{R}/tasks/readable/{t}.py")
        pic = (f'<video muted loop playsinline preload="none" poster="clips/{t}.jpg" data-src="clips/{t}.mp4" aria-label="{E(name(t, l))}"></video>' if clip(t) else f'<img src="clips/{t}.jpg" alt="" loading="lazy">')
        out += (f'<article class="tile" id="t-{t}" data-g="{m[0]}"><div class="pic">{pic}</div><div class="cap"><h3>{E(name(t, l))}<small>{FAM[l][m[0]]}</small></h3>{plates(v["bytes"], "", " " + s["bytes"])}</div>'
                f'<pre class="src">{hl(rp.src(t))}</pre><p class="how">{E(m[4 if l == "en" else 5])}</p>'
                f'<p class="meta"><span class="num">{s["solved"].format(k=v["success"], n=v["n"])}</span>' + (f'<a href="{REPO}/blob/main/tasks/readable/{t}.py">{s["readable"]}</a>' if rd else "") + f'<a href="board.html#{t}">{s["entries"]}</a></p></article>\n')
    return out


def corpus(l):
    out = []
    for i, t in enumerate(T):
        code = E(rp.src(t)).replace("\n", '<i class="nl">↵</i>')
        out.append(f'<a class="prog" href="#t-{t}" data-i="{i}" aria-label="{E(name(t, l))}, {ver[t]["bytes"]} {S[l]["bytes"]}">{code}</a>')
    return " ".join(out)


def ladders(l):
    s = S[l]; out = ""
    want = ["fetch-reach", "pusht", "fetch-pick", "fetch-push", "mw-peg-insert-side", "mw-drawer-close", "fetch-slide", "hand-rotz"]
    for t in [t for t in want if t in fro and t in ver]:
        pts = sorted([(x["bytes"], x["rate"], False) for x in fro[t]] + [(ver[t]["bytes"], rate(t), True)])
        bars = "".join(f'<li class="{"main" if m else ""}" data-tip="{E(name(t, l))}, {s["byte_tip"].format(b=b, r=pct(r))}"><span class="plot"><i style="height:{max(1.2, 100 * r):.1f}%"></i><span class="v" style="bottom:{max(1.2, 100 * r):.1f}%">{pct(r)}</span></span><span class="b">{b}</span></li>' for b, r, m in pts)
        out += f'<figure class="ladder"><figcaption>{E(name(t, l))}</figcaption><ol>{bars}</ol></figure>'
    return out


def duel(l):
    s = S[l]; rows, ties = [], []
    for t in T:
        b = LEARN(t)
        if not b:
            continue
        best = max(b, key=lambda x: x["value"]); us = 100 * rate(t)
        (ties if us >= 99 and best["value"] >= 99 else rows).append((us - best["value"], t, us, best, b))
    rows.sort(key=lambda r: -r[0]); f = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")
    out = ""
    for _, t, us, best, b in rows:
        lo, hi = sorted((us, best["value"]))
        dots = "".join(f'<u class="o" style="left:{x["value"]}%" data-tip="{E(METHOD(x, l))}: {f(x["value"])}%"></u>' for x in b if x is not best)
        out += (f'<li><span class="nm">{E(name(t, l))}<small>{FAM[l][meta.TASKS[t][0]]}</small></span><span class="tr"><s style="left:{lo}%;width:{hi - lo}%"></s>{dots}<u class="p" style="left:{best["value"]}%" data-tip="{E(METHOD(best, l))}: {f(best["value"])}%"></u>'
                f'<u class="us" style="left:{us}%" data-tip="{ver[t]["bytes"]} {s["bytes"]}: {f(us)}%"></u></span><b>{f(us)}</b><span class="pv">{f(best["value"])}</span></li>')
    sep = ", " if l == "en" else "、"
    pre = {"metaworld": "Meta-World ", "robosuite": "robosuite ", "fetch": "" if l == "en" else "Fetch "}
    label = lambda t: pre.get(meta.TASKS[t][0], "") + name(t, l)
    return out, s["ties"].format(n=len(ties), names=sep.join(E(label(t)) for _, t, *_ in sorted(ties, key=lambda r: r[1]))) if ties else ""


def table(l):
    s = S[l]; out = "<table><thead><tr>" + "".join(f'<th class="{"r" if i in (1, 2) else ""}">{x}</th>' for i, x in enumerate(s["th"])) + "</tr></thead><tbody>"
    for t in T:
        b = "; ".join(f"{METHOD(x, l)} {x['value']:g}" for x in base.get(t, []))
        out += f'<tr><td>{E(name(t, l))} <span class="q">{FAM[l][meta.TASKS[t][0]]}</span></td><td class="r">{ver[t]["bytes"]}</td><td class="r">{pct(rate(t))}</td><td class="q">{E(b)}</td></tr>'
    return out + "</tbody></table>"


def course(l):
    """The scoreboard: every task of the leaderboard as a plate (record size) or an open hole."""
    s = S[l]; d = json.load(open(f"{R}/docs/board.json", encoding="utf8")); out = ""
    for g in d["groups"]:
        ts = [t for t in d["tasks"] if t["group"] == g["key"]]
        ts.sort(key=lambda t: (t["records"]["90"] is None, t["entries"][t["records"]["90"]]["bytes"] if t["records"]["90"] is not None else 0, t["key"]))
        holes = ""
        for t in ts:
            i = t["records"]["90"]; nm = t["name"] if l == "en" else t["name_zh"]
            holes += (f'<a class="hole" href="board.html#{t["key"]}" data-tip="{E(s["hole"].format(name=nm, b=t["entries"][i]["bytes"]))}" aria-label="{E(s["hole"].format(name=nm, b=t["entries"][i]["bytes"]))}">{t["entries"][i]["bytes"]}</a>' if i is not None
                      else f'<a class="hole open" href="board.html#{t["key"]}" data-tip="{E(s["hole_open"].format(name=nm))}" aria-label="{E(s["hole_open"].format(name=nm))}"></a>')
        solved = sum(t["records"]["90"] is not None for t in ts)
        out += f'<h3>{FAM[l][g["key"]]}<small class="num">{solved} / {len(ts)}</small></h3><div class="holes">{holes}</div>'
    return out, d["totals"]


def page(l):
    s = S[l]; duel_rows, ties = duel(l); crs, tot = course(l)
    groups = [g for g, *_ in meta.GROUPS if any(meta.TASKS[t][0] == g for t in T)]
    chips = f'<button type="button" class="chip" data-g="" aria-pressed="true">{s["all"]}<span>{N}</span></button>' + "".join(
        f'<button type="button" class="chip" data-g="{g}" aria-pressed="false">{FAM[l][g]}<span>{sum(meta.TASKS[t][0] == g for t in T)}</span></button>' for g in groups)
    data = dict(tasks=[dict(k=t, name=name(t, l), fam=FAM[l][meta.TASKS[t][0]], b=ver[t]["bytes"], ok=ver[t]["success"], n=ver[t]["n"], clip=clip(t)) for t in T],
                text={k: s[k] for k in ("pause", "play", "stop", "start", "info", "done", "fail", "solved")})
    h1 = s["h1"].format(plates=plates(TOTAL, "big"))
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
<header class="top"><div class="in"><a class="brand" href="{s["file"]}">{LOGO}{s["brand"]}</a>
<nav><a href="#programs">{s["nav"][0]}</a><a href="board.html{"" if l == "en" else "?lang=zh"}">{s["nav"][1]}</a><a href="{REPO}/blob/main/paper/policy-golf.pdf">{s["nav"][2]}</a><a href="{REPO}">GitHub</a><a href="{s["other"]}" lang="{"zh-CN" if l == "en" else "en"}">{s["other_name"]}</a></nav></div></header>
<main>
<section class="hero"><div class="in">
  <div class="say"><h1>{h1}</h1><p>{s["lead"]}</p>
  <div class="cta"><a class="btn go" href="board.html{"" if l == "en" else "?lang=zh"}">{s["go"]}</a><a class="btn line" href="{REPO}/blob/main/paper/policy-golf.pdf">{s["paper"]}</a></div></div>
  <div class="player" id="player"><div class="pic"><video muted playsinline preload="auto"></video><video muted playsinline preload="auto"></video></div><div class="bar"><i></i></div>
    <div class="now"><div><strong id="now-name"></strong><span id="now-meta"></span></div><span id="now-plates"></span></div>
    <div class="ctl"><button type="button" id="prev" aria-label="{s["prev"]}"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M13 4 6 10l7 6" /></svg></button><button type="button" id="pp" aria-label="{s["pause"]}"><svg viewBox="0 0 20 20" aria-hidden="true"><path class="pa" d="M7 4v12M13 4v12"/><path class="pl" d="M6 4l10 6-10 6z"/></svg></button><button type="button" id="next" aria-label="{s["next"]}"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="m7 4 7 6-7 6"/></svg></button></div></div>
  <div class="corpus" id="corpus">{corpus(l)}</div>
</div></section>

<section id="programs"><div class="in">
  <div class="head"><h2>{s["h_prog"]}</h2><p>{s["p_prog"]}</p></div>
  <div class="tools"><div class="chips" id="chips">{chips}</div><button type="button" class="chip" id="stop">{s["stop"]}</button></div>
  <div class="grid" id="grid">
{tiles(l)}  </div>
</div></section>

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
  <div class="head"><h2>{s["h_board"].format(n=tot["tasks"], o=tot["open"])}</h2><p>{s["p_board"]}</p></div>
  <div class="course">{crs}</div>
  <div class="key"><span><b class="hole" aria-hidden="true">{ver[T[0]]["bytes"]}</b>{s["key"][0]}</span><span><b class="hole open" aria-hidden="true"></b>{s["key"][1]}</span></div>
  <div class="cta"><a class="btn go" href="board.html{"" if l == "en" else "?lang=zh"}">{s["go"]}</a><a class="btn on" href="{REPO}/blob/main/CONTRIBUTING.md">{s["submit"]}</a></div>
</div></div></section>

<section id="about"><div class="in two">
  <div><h2>{s["h_rules"]}</h2><dl>{"".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in s["rules"])}</dl></div>
  <div><h2>{s["h_origin"]}</h2>{"".join(f"<p>{x}</p>" for x in s["origin"])}</div>
</div></section>
</main>
<footer class="foot"><div class="in"><span>{s["foot"]}</span><a href="{REPO}">GitHub</a><a href="{REPO}/blob/main/paper/policy-golf.pdf">{s["nav"][2]}</a><a href="board.html{"" if l == "en" else "?lang=zh"}">{s["nav"][1]}</a></div></footer>
<script type="application/json" id="data">{json.dumps(data, ensure_ascii=False).replace("</", "<\\/")}</script>
<script src="home.js"></script>
</body>
</html>
"""


if __name__ == "__main__":
    for l in ("en", "zh"):
        p = page(l); open(f"{R}/docs/{S[l]['file']}", "w", encoding="utf8", newline="\n").write(p); print(S[l]["file"], len(p.encode("utf8")))
    print(N, "tasks,", TOTAL, "bytes")
