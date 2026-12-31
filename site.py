"""Build the public page (docs/index.html in English, docs/zh.html in Chinese) from the same result files as the report.

    python site.py

docs/ is served by GitHub Pages. docs/replays.json is written by record.py; the pictures and the video are copied from assets/."""
import json, os, shutil
import meta, report as rp
R = os.path.dirname(os.path.abspath(__file__))
ver = rp.ver
T = sorted(rp.T, key=lambda t: (ver[t]["bytes"], t))
N, TOTAL, LO, HI, TWEET = rp.N, rp.TOTAL, rp.LO, rp.HI, rp.TWEET
REPO = "https://github.com/tantansir/policy-golf"
SHORT = {"en": {"classic": "classic control", "fetch": "Fetch arm", "metaworld": "Meta-World", "pusht": "PushT", "robosuite": "robosuite", "hand": "Shadow hand"},
         "zh": {"classic": "经典控制", "fetch": "Fetch 机械臂", "metaworld": "Meta-World", "pusht": "PushT", "robosuite": "robosuite", "hand": "灵巧手"}}
S = {
 "en": dict(
  html_lang="en", file="index.html", other=("zh.html", "中文"), title="Policy golf: how much code does a manipulation task need?",
  desc=f"{N} classic control and robot manipulation tasks, each solved by a Python program of {LO} to {HI} bytes with no neural network; {TOTAL:,} bytes in total. Every program in full, with its size and its success on unseen episodes, next to published results of learning methods, and a replay of PushT.",
  h1="How much code does a manipulation task need?",
  lead='Jiayi Weng made a dexterous hand spin a pen with 365 bytes of Python and wrote that the method "can indeed apply to any robotic task right now". This page tries it on the classic manipulation benchmarks and asks one thing of each task: with no neural network, how small can the program be? Every program is printed in full below.',
  s1=(f"{N} tasks", "reaching, pushing, sliding, pick-and-place, peg insertion, drawers, doors, stacking, nut assembly, in-hand rotation, PushT"),
  s2=(f"{TOTAL:,} bytes", "all programs together"), s3=(f"{LO} to {HI}", f"bytes per program; {TWEET} of the {N} fit in a tweet"),
  video="All tasks at once, each driven by its program. Real simulator runs on unseen episodes, time-scaled to six seconds.",
  bytes="bytes", h_cmp="Next to learned policies",
  p_cmp="Success is counted on 500 fresh episodes that no program was tuned on. The last column is the published result of a learning method on the same task, for orientation only: those methods learn from reward or demonstrations, some from pixels, and some numbers are for earlier versions of the environments.",
  th=("Task", "Bytes", "Success", "Published result of a learning method"),
  h_push="Watch it push the T", pause="Pause", play="Play", next="Next episode",
  b_state="Block pose given, {b} bytes", b_pix="Picture only, {b} bytes",
  push=["PushT is the signature task of the Diffusion Policy paper: push the grey T onto the green goal; covering more than 95% of it counts as success.",
        "The program that reads the block pose has no import. It watches five contact points on the T, computes how far each still has to be pushed inward, goes round to the one that needs it most and pushes it home.",
        "The picture-only program gets a 96x96 image and the pusher position. It picks the block's pixels by colour, takes their centroid as the position and their third moment as the angle, and then applies the same rule. The Diffusion Policy checkpoint that sees the same picture reaches 65.4%.",
        "The replay shows trajectories recorded in the real simulator, at three times the real speed."],
  info="episode {e} of {n}, step {i}", done=", on the goal", fail="The replay did not load. Please reload the page.",
  h_one="One byte apart", p_one="The agents kept the cruder programs they passed on the way. Size and success do not trade off smoothly: in several tasks one byte separates a program that mostly fails from one that never does.",
  fig="assets/size_vs_success.png", h_rules="Rules",
  rules=["A program is one Python file that defines <code>play(obs)</code>. Its size is the size of the file in bytes, imports included.", "Standard library only. Only the PushT picture entry imports numpy.",
         "No neural network, no learned weights, no demonstrations.", "Programs see the current observation only. Only in-hand rotation keeps a step counter.",
         "What counts as success follows each benchmark's own paper.", "Programs were developed on one set of episodes, tested once on held-out ones, and re-run by a separate process on 500 fresh ones."],
  h_origin="Where this comes from",
  origin=["The method is Jiayi Weng's Heuristic Learning: a coding agent edits a program against a fixed evaluator, and the program is the policy. He calls it a candidate for the next paradigm. These programs were written and shrunk by Claude coding agents in simulation, one agent per group of tasks.",
          "PushT without a neural network was first done by Xie, Chen and Goldberg at Berkeley. Scripted policies for Fetch and Meta-World have existed for years. What is new here is the size of each task, measured side by side.",
          "Weng wrote that such programs can still overfit to environment details. These programs were tested in simulation only and read the simulator's state."],
  more="Code, rules, readable versions and the full report", gh="GitHub repository"),
 "zh": dict(
  html_lang="zh-CN", file="zh.html", other=("index.html", "English"), title="Policy golf：一个操作任务要多少代码",
  desc=f"{N} 个经典的机器人控制和操作任务，每个用一段 {LO} 到 {HI} 字节、不带神经网络的 Python 程序解决，全部程序加起来 {TOTAL:,} 字节。页面列出每一个程序的全文、字节数和在没见过的题目上的成功率，和已发表的学习方法成绩并排，并可以看 PushT 的回放。",
  h1="一个操作任务要多少代码",
  lead="翁家翌用 365 字节的 Python 让灵巧手转起了笔，并说这种方法现在就可以用到任何机器人任务上。这里把经典的操作任务挨个试了一遍，每个任务只问一件事：不用神经网络，程序最小能有多小。下面是全部程序的全文。",
  s1=(f"{N} 个任务", "够点、推、滑、抓放、插销、抽屉、开门、堆积木、套螺母、手内旋转、PushT"),
  s2=(f"{TOTAL:,} 字节", "全部程序加在一起"), s3=(f"{LO} 到 {HI}", f"单个程序的字节数；{N} 个里有 {TWEET} 个放得进一条推文"),
  video="所有任务同时播放，每个都由它自己的程序控制。画面来自真实仿真器里没见过的题目，时间统一压到六秒。",
  bytes="字节", h_cmp="和训练出来的方法放在一起",
  p_cmp="成功率是在 500 局全新的题目上统计的，没有任何程序在这些题目上调过。最后一列是论文里学习方法在同一任务上的成绩，只供参照：它们靠奖励或示范来学，有的看图像，有些出自环境的早期版本。",
  th=("任务", "字节", "成功率", "已发表的学习方法成绩"),
  h_push="看它推 T 形块", pause="暂停", play="播放", next="换一局",
  b_state="读方块位姿，{b} 字节", b_pix="只看画面，{b} 字节",
  push=["PushT 是 Diffusion Policy 论文的招牌任务：把灰色的 T 形块推进绿色的目标位置，盖住 95% 以上算成功。",
        "读位姿的版本没有任何 import。它盯着 T 形块上的五个受力点，算出每个点还要往里推多远，绕到最需要推的那个点，把它推到位。",
        "只看画面的版本拿到的只有一张 96×96 的图和推杆坐标。它用颜色挑出方块的像素，由像素的重心得到位置，由三阶矩得到角度，然后用同一条规则。看同样画面的 Diffusion Policy 是 65.4%。",
        "回放的是真实仿真器里记录下来的轨迹，播放速度是实际的三倍。"],
  info="第 {e} 局，共 {n} 局　第 {i} 步", done="，推到位了", fail="回放没有载入成功，请刷新再试。",
  h_one="只差一个字节", p_one="智能体把一路上经过的更粗糙的程序也留了下来。程序大小和成功率之间没有平滑的过渡：好几个任务里，只差一个字节，程序就从多半失败变成每次都成。",
  fig="assets/size_vs_success.zh.png", h_rules="规则",
  rules=["一个程序是一个 Python 文件，定义 <code>play(obs)</code>。大小按文件字节数算，import 也算。", "只用标准库。只有 PushT 画面版 import 了 numpy。", "不用神经网络，不用训练出来的权重，不用示范。",
         "程序只看当前这一步的观测。只有手内旋转记了一个步数。", "怎样算成功，沿用各个基准自己论文的规定。", "在一批题目上开发，定稿后在没用过的题目上测一次，再由另一个进程在全新的 500 局上重测。"],
  h_origin="来历",
  origin=["方法是翁家翌提出的 Heuristic Learning：编程智能体对着固定的评测反复改程序，最后充当策略的是程序。他称它是下一个范式的候选。这些程序由 Claude 编程智能体在仿真里写出来再压缩，每类任务一个智能体。",
          "不用神经网络做成 PushT，最早是伯克利的 Xie、Chen、Goldberg 做到的。Fetch 和 Meta-World 上的手写脚本也早就有。这里新做的是把各个任务最小的程序并排量出来。",
          "翁家翌自己写过，这类程序仍然可能过拟合到环境细节。这里的程序只在仿真里测过，读的是仿真器的状态。"],
  more="代码、规则、易读版和完整报告", gh="GitHub 仓库"),
}
PAGE = r"""<!DOCTYPE html>
<html lang="__LANG__">
<head>
<meta charset="utf-8">
<title>__TITLE__</title>
<meta name="description" content="__DESC__">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta property="og:title" content="__TITLE__">
<meta property="og:description" content="__DESC__">
<meta property="og:image" content="https://tantansir.github.io/policy-golf/assets/bytes_per_task.png">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@400;500;700&family=Noto+Serif+SC:wght@900&family=Source+Serif+4:opsz,wght@8..60,800&family=JetBrains+Mono:wght@400;500&display=swap">
<style>
:root { color-scheme: light; --bg: #ffffff; --ink: #14181d; --soft: #5d6772; --line: #dfe4e9; --blue: #2f5fd0; --pale: #f3f6f8 }
* { box-sizing: border-box; min-width: 0 }
body { margin: 0; background: var(--bg); color: var(--ink); font: 17px/1.75 "Segoe UI", system-ui, -apple-system, "Noto Sans SC", "PingFang SC", "Microsoft YaHei", sans-serif; overflow-x: clip }
.in { max-width: 1240px; margin: 0 auto; padding: 0 max(18px, 3vw) }
h1, h2 { font-family: "Source Serif 4", "Noto Serif SC", "Songti SC", Georgia, serif; font-weight: 900; line-height: 1.2; margin: 0 }
:lang(zh-CN) h1, :lang(zh-CN) h2 { word-break: keep-all }
:lang(zh-CN) h1 { font-size: clamp(30px, 5.2vw, 60px) }
h1 { font-size: clamp(34px, 5.2vw, 60px) }
h2 { font-size: clamp(25px, 3vw, 34px); margin-bottom: 14px }
p { margin: 0 0 14px; max-width: 46em }
a { color: var(--blue) }
nav { display: flex; gap: 18px; justify-content: flex-end; font-size: 15px; padding-top: 14px }
header { padding-top: clamp(8px, 2vw, 22px) }
header p { font-size: 18px; margin: 12px 0 8px }
.sum { display: flex; flex-wrap: wrap; gap: 6px clamp(18px, 4vw, 56px); margin: 6px 0 20px }
.sum > div { max-width: 26em }
.sum b { display: block; font-size: clamp(32px, 4.8vw, 58px); line-height: 1.1; font-weight: 700; color: var(--blue); font-variant-numeric: tabular-nums; white-space: nowrap }
.sum span { color: var(--soft); font-size: 15px; line-height: 1.5; display: block }
video, .fig { display: block; width: 100%; height: auto; border: 1px solid var(--line) }
figure { margin: 0 0 22px } figcaption { color: var(--soft); font-size: 14.5px; margin-top: 6px }
.wall { columns: 3; column-gap: 14px }
.card { break-inside: avoid; background: var(--pale); border: 1px solid var(--line); padding: 12px 14px; margin: 0 0 14px }
.card h3 { margin: 0; font-size: 17px; font-weight: 700; line-height: 1.4 }
.card h3 small { font-weight: 400; color: var(--soft); font-size: 13px; margin-left: 6px }
.card pre { margin: 8px 0; font: 500 12.5px/1.55 "JetBrains Mono", ui-monospace, Consolas, monospace; white-space: pre-wrap; word-break: break-all; background: #fff; border: 1px solid var(--line); padding: 8px 10px }
.card .num { font-variant-numeric: tabular-nums; font-size: 15px }
.card .num b { color: var(--blue); font-size: 19px }
.card p { font-size: 14px; line-height: 1.6; color: var(--soft); margin: 6px 0 0 }
section { border-top: 1px solid var(--line); padding-block: clamp(30px, 4vw, 52px) }
header + section { margin-top: 26px }
table { border-collapse: collapse; width: 100%; font-size: 16px }
th { text-align: left; font-weight: 500; color: var(--soft); font-size: 14px; padding: 0 10px 8px 0 }
td { padding: 6px 10px 6px 0; border-top: 1px solid var(--line); vertical-align: top; line-height: 1.5 }
td.r, th.r { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap }
tr.g td { font-weight: 700; padding-top: 18px; border-top: 0 }
td.b { color: var(--soft); font-size: 14.5px }
.stage { display: grid; grid-template-columns: minmax(0, 440px) minmax(0, 1fr); gap: clamp(18px, 3.4vw, 48px); align-items: start }
#arena { width: 100%; aspect-ratio: 1; display: block; background: var(--pale); border: 1px solid var(--line) }
.row { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin-top: 12px }
button { font: inherit; font-size: 16px; min-height: 44px; padding: 6px 16px; border: 1.5px solid var(--ink); background: transparent; color: var(--ink); cursor: pointer }
button[aria-pressed=true], #play { background: var(--ink); color: #fff }
:focus-visible { outline: 3px solid var(--blue); outline-offset: 2px }
#info { color: var(--soft); font-size: 15px; font-variant-numeric: tabular-nums }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: clamp(20px, 4vw, 54px) }
ol { margin: 0; padding-left: 1.3em; max-width: 44em } li { margin-bottom: 8px }
code { font: 500 .88em "JetBrains Mono", ui-monospace, Consolas, monospace }
footer { border-top: 1px solid var(--line); padding: 26px 0 46px; font-size: 16px }
@media (max-width: 980px) { .wall { columns: 2 } .stage, .two { grid-template-columns: minmax(0, 1fr) } }
@media (max-width: 620px) { .wall { columns: 1 } table { font-size: 14px } td.b { font-size: 13px } th { font-size: 12px } }
</style>
</head>
<body>
<div class="in"><nav><a href="board.html">__BOARD__</a><a href="__OTHER_HREF__">__OTHER__</a><a href="__REPO__">GitHub</a></nav></div>
<header><div class="in">
  <h1>__H1__</h1>
  <p>__LEAD__</p>
  <div class="sum">
    <div><b>__S1A__</b><span>__S1B__</span></div>
    <div><b>__S2A__</b><span>__S2B__</span></div>
    <div><b>__S3A__</b><span>__S3B__</span></div>
  </div>
  __VIDEO__
  <div class="wall" id="wall"></div>
</div></header>

<section><div class="in">
  <h2>__H_CMP__</h2>
  <p>__P_CMP__</p>
  <table id="tab"><tr><th>__TH0__</th><th class="r">__TH1__</th><th class="r">__TH2__</th><th>__TH3__</th></tr></table>
</div></section>

<section><div class="in">
  <h2>__H_PUSH__</h2>
  <div class="stage">
    <div>
      <canvas id="arena" width="512" height="512" role="img" aria-label="__H_PUSH__"></canvas>
      <div class="row"><button type="button" id="play">__PAUSE__</button><button type="button" id="next">__NEXT__</button><span id="info"></span></div>
    </div>
    <div>
      <div class="row" style="margin-top:0"><button type="button" data-k="pusht" aria-pressed="true">__B_STATE__</button><button type="button" data-k="pusht-pixels" aria-pressed="false">__B_PIX__</button></div>
      <p style="margin-top:16px">__PUSH0__</p><p>__PUSH1__</p><p>__PUSH2__</p><p>__PUSH3__</p>
    </div>
  </div>
</div></section>

<section><div class="in">
  <h2>__H_ONE__</h2>
  <p>__P_ONE__</p>
  <img class="fig" src="__FIG__" alt="__H_ONE__" loading="lazy">
</div></section>

<section><div class="in two">
  <div><h2>__H_RULES__</h2><ol>__RULES__</ol></div>
  <div><h2>__H_ORIGIN__</h2>__ORIGIN__</div>
</div></section>

<footer><div class="in">__MORE__: <a href="__REPO__">__GH__</a></div></footer>

<script type="application/json" id="data">__DATA__</script>
<script>
{
const $ = id => document.getElementById(id), D = JSON.parse($("data").textContent), L = D.text;
const el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e };
for (const c of D.cards) {
  const d = el("div", "card"), h = el("h3", "", c.name), s = el("small", "", c.g), n = el("div", "num"), b = el("b", "", c.bytes + " " + L.bytes);
  h.append(s); n.append(b, "  " + c.ok + " / " + c.n);
  d.append(h, el("pre", "", c.code), n);
  if (c.rule) d.append(el("p", "", c.rule));
  $("wall").append(d);
}
for (const r of D.rows) {
  const tr = el("tr", r.group ? "g" : "");
  if (r.group) { const td = el("td", "", r.group); td.colSpan = 4; tr.append(td) }
  else tr.append(el("td", "", r.name), el("td", "r", r.bytes), el("td", "r", r.rate + "%"), el("td", "b", r.base));
  $("tab").append(tr);
}
// replay of episodes recorded in the real simulator: each step is [pusher x, pusher y, block x, block y, block angle]
const g = $("arena").getContext("2d");
let ALL = null, kind = "pusht", ep = 0, t = 0, playing = !matchMedia("(prefers-reduced-motion:reduce)").matches, last = 0, hold = 0;
const tee = (x, y, a, fill) => { g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = fill; g.fillRect(-60, 0, 120, 30); g.fillRect(-15, 30, 30, 90); g.restore() };
function draw() {
  const E = ALL[kind], P = E[ep].path, i = Math.min(Math.floor(t), P.length - 1), s = P[i];
  g.clearRect(0, 0, 512, 512);
  tee(256, 256, Math.PI / 4, "#8fdc8f"); tee(s[2], s[3], s[4], "#778899");
  g.beginPath(); g.arc(s[0], s[1], 15, 0, 7); g.fillStyle = "#2f5fd0"; g.fill();
  $("info").textContent = L.info.replace("{e}", ep + 1).replace("{n}", E.length).replace("{i}", i) + (i >= P.length - 1 ? L.done : "");
}
function tick(now) {
  if (playing && ALL) {
    const P = ALL[kind][ep].path;
    if (t < P.length - 1) t += Math.min(50, now - last) * .03;
    else if ((hold += now - last) > 1200) { hold = 0; ep = (ep + 1) % ALL[kind].length; t = 0 }
    draw();
  }
  last = now; requestAnimationFrame(tick);
}
$("play").onclick = () => { playing = !playing; $("play").textContent = playing ? L.pause : L.play };
$("next").onclick = () => { ep = (ep + 1) % ALL[kind].length; t = 0; hold = 0; draw() };
for (const b of document.querySelectorAll("[data-k]")) b.onclick = () => {
  kind = b.dataset.k; ep = 0; t = 0; hold = 0;
  for (const c of document.querySelectorAll("[data-k]")) c.setAttribute("aria-pressed", c == b);
  draw();
};
(async () => {
  try { ALL = await (await fetch("replays.json")).json() } catch { $("info").textContent = L.fail; return }
  $("play").textContent = playing ? L.pause : L.play;
  if (!playing) t = 1e9;
  draw(); requestAnimationFrame(tick);
})();
}
</script>
</body>
</html>
"""


def build(lang):
    s = S[lang]; k = 1 if lang == "en" else 2; rk = 4 if lang == "en" else 5
    cards = [dict(g=SHORT[lang][meta.TASKS[t][0]], name=meta.TASKS[t][k], bytes=ver[t]["bytes"], ok=ver[t]["success"], n=ver[t]["n"], code=rp.src(t), rule=meta.TASKS[t][rk]) for t in T]
    rows = []
    for g, gen, gzh in meta.GROUPS:
        ts = rp.order(g)
        if ts:
            rows.append(dict(group=gen if lang == "en" else gzh))
            rows += [dict(name=meta.TASKS[t][k], bytes=ver[t]["bytes"], rate=round(100 * ver[t]["rate"], 1), base=rp.baseline(t, lang)) for t in ts]
    data = json.dumps(dict(cards=cards, rows=rows, text={x: s[x] for x in ("bytes", "pause", "play", "info", "done", "fail")}), ensure_ascii=False).replace("</", "<\\/")
    video = (f'<figure><video src="assets/wall.mp4" poster="assets/wall_poster.jpg" autoplay loop muted playsinline controls></video><figcaption>{s["video"]}</figcaption></figure>'
             if os.path.exists(f"{R}/docs/assets/wall.mp4") else "")
    rep = {"__BOARD__": "Leaderboard" if lang == "en" else "排行榜", "__LANG__": s["html_lang"], "__TITLE__": s["title"], "__DESC__": s["desc"], "__OTHER_HREF__": s["other"][0], "__OTHER__": s["other"][1], "__REPO__": REPO, "__H1__": s["h1"], "__LEAD__": s["lead"],
           "__S1A__": s["s1"][0], "__S1B__": s["s1"][1], "__S2A__": s["s2"][0], "__S2B__": s["s2"][1], "__S3A__": s["s3"][0], "__S3B__": s["s3"][1], "__VIDEO__": video,
           "__H_CMP__": s["h_cmp"], "__P_CMP__": s["p_cmp"], "__TH0__": s["th"][0], "__TH1__": s["th"][1], "__TH2__": s["th"][2], "__TH3__": s["th"][3],
           "__H_PUSH__": s["h_push"], "__PAUSE__": s["pause"], "__NEXT__": s["next"], "__B_STATE__": s["b_state"].format(b=ver["pusht"]["bytes"]), "__B_PIX__": s["b_pix"].format(b=ver["pusht-pixels"]["bytes"]),
           "__PUSH0__": s["push"][0], "__PUSH1__": s["push"][1], "__PUSH2__": s["push"][2], "__PUSH3__": s["push"][3], "__H_ONE__": s["h_one"], "__P_ONE__": s["p_one"], "__FIG__": s["fig"],
           "__H_RULES__": s["h_rules"], "__RULES__": "".join(f"<li>{x}</li>" for x in s["rules"]), "__H_ORIGIN__": s["h_origin"], "__ORIGIN__": "".join(f"<p>{x}</p>" for x in s["origin"]),
           "__MORE__": s["more"], "__GH__": s["gh"], "__DATA__": data}
    page = PAGE
    for a, b in rep.items():
        page = page.replace(a, b)
    open(f"{R}/docs/{s['file']}", "w", encoding="utf8", newline="\n").write(page)
    return s["file"], len(page.encode("utf8"))


if __name__ == "__main__":
    os.makedirs(f"{R}/docs/assets", exist_ok=True)
    for f in ("bytes_per_task.png", "size_vs_success.png", "size_vs_success.zh.png", "wall.mp4", "wall_poster.jpg"):
        if os.path.exists(f"{R}/assets/{f}"):
            shutil.copyfile(f"{R}/assets/{f}", f"{R}/docs/assets/{f}")
    print([build(lang) for lang in ("en", "zh")], N, "tasks,", TOTAL, "bytes")
