{
const REPO = "https://github.com/tantansir/policy-golf", RAW = "https://raw.githubusercontent.com/tantansir/policy-golf/main/docs/board.json";
const S = {
  en: { lang: "中文", nav: ["Programs", "Leaderboard", "Paper"], title: "Policy Golf 1.0 leaderboard", h1: "Policy Golf 1.0",
    lead: "100 robot tasks and five tracks for programs that solve a whole benchmark. One question for each: with no neural network, what is the smallest Python program that solves it?",
    stats: ["tasks", "solved", "bytes for all of them", "programs"], stats_some: "bytes for the solved ones", mine: "So far I have measured all of these programs myself. There are very likely smaller or more accurate ones. Use the benchmark and send yours.", mine_b: "Submit a program", later: "not part of version 1.0", v1: "Version 1.0 was fixed on {d}, so results stay comparable. The {k} other tasks on this page are candidates for the next version.", tier: ["A program counts when it succeeds in at least 90% of 500 fresh episodes.", "Records among programs that succeed in at least 99% of 500 fresh episodes.", "Records among programs that succeed in all 500 fresh episodes."],
    key: ["record size in bytes", "open, no program reaches the bar yet"], records: "Records", records_p: "Open a row for the program itself, a recording, every other entry and how size trades against success.",
    all: "All", states: ["All", "Solved", "Open"], search: "Search a task", none: "No task matches.", th: ["", "Task", "Record", "Success", "Held by", "Made with", "Since", "Official script"],
    open: "open", bytes: "bytes", of: "of", first: "No program yet. The first one above the bar takes the record.", ref: "{b} bytes",
    prog: "Record program", best: "Best program so far, below the bar", copy: "Copy", copied: "Copied", pub: "Published results: ", official: "On the {n} official test scenes of the benchmark: {a}.", sep: "; ", from: "How the {b}-byte program of the overview works: ", chart: "Success against size", all_e: "All entries", clip: "Recording of the first program for this task ({b} bytes).", still: "The scene at the start of an episode.", group: "The tasks of this benchmark. One file has to solve all of them.", bar: "Every task counts: the program holds the record only if each of its tasks reaches the bar.", per: "Success on each task", low: "{n} of {m} tasks reach {v}%. Mean {a}, lowest {l}.",
    eth: ["Bytes", "Episodes solved", "95% interval", "Author", "Date", "File"], eth2: ["Bytes", "Mean success", "Tasks at the bar", "Author", "Date", "File"], record: "record", sol: "episodes solved",
    stand: "Standings", stand_p: "Records held at each bar, tasks solved, and the bytes of each author's smallest solving programs added up.", sth: ["Author", "90%", "99%", "100%", "Solved", "Bytes"],
    hist: "Record log", hist_p: "The latest records at the chosen bar.", how: "Submit a program", how_p: "One file, one pull request. The rest runs by itself.",
    steps: [["Write a file that defines <code>play(obs)</code> and try it on the public practice episodes.", "python common.py TASK my.py 300000 300500 8"], ["Add it to the repository and open a pull request. A check reads the code and runs 200 practice episodes.", "entries/TASK/yourname.py"],
      ["After the merge it is scored on 500 episodes whose seeds come from the hash of the merge commit, so they cannot be known in advance. The board then updates.", "results/board.json"]],
    rules: "Read the rules", issue: "Propose a task", foot: "Data of {d}. MIT licence", home: "Overview", fail: "The leaderboard data did not load. Please reload the page.", hole: "{n}: {b} bytes, {a}", hole_open: "{n}: open" },
  zh: { lang: "English", nav: ["全部程序", "排行榜", "论文"], title: "Policy Golf 1.0 排行榜", h1: "Policy Golf 1.0",
    lead: "100 个机器人任务，另加五条“一个程序做完整套基准”的赛道。每一项只比一件事：不用神经网络，能完成它的 Python 程序最小能有多小。",
    stats: ["个任务", "个已解决", "字节，全部加起来", "个程序"], stats_some: "字节，已解决的加起来", mine: "目前榜上的程序都是我自己测出来的，很可能有更小、更准的解法。欢迎直接用这个基准，把你的程序传上来。", mine_b: "提交程序", later: "不在 1.0 里", v1: "1.0 版的任务在 {d} 固定下来，不再变动，所以成绩可以一直比下去。本页另外 {k} 个任务是下一版的候选。", tier: ["在 500 局全新题目上成功率达到 90% 的程序才算数。", "在 500 局全新题目上成功率达到 99% 的程序里的纪录。", "在 500 局全新题目上全部成功的程序里的纪录。"],
    key: ["纪录程序的字节数", "空位，还没有程序达标"], records: "纪录", records_p: "点开一行，可以看到程序全文、运行录像、其他所有参赛程序，以及大小和成功率的关系。",
    all: "全部", states: ["全部", "已解决", "空位"], search: "搜索任务", none: "没有符合条件的任务。", th: ["", "任务", "纪录", "成功率", "保持者", "用什么做的", "日期", "官方脚本"],
    open: "空位", bytes: "字节", of: "/", first: "还没有程序。第一个达标的程序就是纪录。", ref: "{b} 字节",
    prog: "纪录程序", best: "目前最好的程序，还没达标", copy: "复制", copied: "已复制", pub: "论文里的成绩：", official: "在基准自带的 {n} 道官方测试题上：{a}。", sep: "；", from: "总览页上 {b} 字节的那个程序是这样做的：", chart: "成功率和大小", all_e: "全部参赛程序", clip: "录像里是这个任务的第一个程序（{b} 字节）。", still: "一局开始时的场景。", group: "这个基准的全部任务，要由同一个文件解决。", bar: "每个任务都要算：只有全部任务都达标，才能拿纪录。", per: "每个任务的成功率", low: "{m} 个任务里有 {n} 个达到 {v}%。平均 {a}，最低 {l}。",
    eth: ["字节", "成功局数", "95% 区间", "作者", "日期", "文件"], eth2: ["字节", "平均成功率", "达标的任务", "作者", "日期", "文件"], record: "纪录", sol: "局成功",
    stand: "选手榜", stand_p: "每位作者在三档标准下各保持多少项纪录，解决了多少个任务，以及这些任务上最小程序的字节数之和。", sth: ["作者", "90%", "99%", "100%", "已解决", "字节"],
    hist: "纪录日志", hist_p: "当前这一档标准下最近的纪录。", how: "提交一个程序", how_p: "一个文件，一个 pull request，剩下的自动完成。",
    steps: [["写一个文件，里面定义 <code>play(obs)</code>，先在公开的练习题上试一下。", "python common.py 任务名 my.py 300000 300500 8"], ["把它加进仓库，提一个 pull request。系统会自动检查代码，并跑 200 局练习题。", "entries/任务名/你的名字.py"],
      ["合并之后在 500 局题目上正式打分。题目的种子由合并提交的哈希值算出，事先没人能知道。打完分榜单自动更新。", "results/board.json"]],
    rules: "看完整规则", issue: "提议新任务", foot: "数据更新于 {d}，MIT 许可证", home: "总览", fail: "榜单数据没有载入成功，请刷新再试。", hole: "{n}：{b} 字节，{a}", hole_open: "{n}：空位" } };
const FAM = { en: { suite: "One program, many tasks", ontime: "OnTimeBench", ruabench: "RUABench (state)", classic: "Classic control", fetch: "Fetch arm", metaworld: "Meta-World", pusht: "PushT", robosuite: "robosuite", vision: "Meta-World (camera)", hand: "Dexterous hand", humanoid: "Humanoid", mujoco: "MuJoCo" }, zh: { suite: "一个程序，多个任务", ontime: "OnTimeBench", ruabench: "RUABench（状态版）", classic: "经典控制", fetch: "Fetch 机械臂", metaworld: "Meta-World", pusht: "PushT", robosuite: "robosuite", vision: "Meta-World（看图像）", hand: "灵巧手", humanoid: "人形机器人", mujoco: "MuJoCo" } };
const $ = id => document.getElementById(id), calm = matchMedia("(prefers-reduced-motion:reduce)").matches;
const el = (t, c, ...x) => { const e = document.createElement(t); if (c) e.className = c; e.append(...x.filter(v => v != null)); return e };
const fill = (s, o) => s.replace(/\{(\w+)\}/g, (_, k) => o[k]), pct = r => (Math.round(r * 1000) / 10).toString() + "%", num = n => n.toLocaleString("en");
const plates = n => { const s = el("span", "plates"), v = el("span"); v.style.display = "contents"; v.setAttribute("aria-hidden", "true"); for (const c of String(n)) v.append(el("b", "", c)); s.append(el("span", "sr", String(n)), v); return s };
let D = null, tier = "90", fam = "", state = 0, query = "", sort = "bytes", dir = 1, openKey = decodeURIComponent(location.hash.slice(1));
let lang = new URLSearchParams(location.search).get("lang") || (() => { try { return localStorage.getItem("pg-lang") } catch { return null } })() || ((navigator.language || "").startsWith("zh") ? "zh" : "en"); if (!S[lang]) lang = "en";
const L = () => S[lang], nm = t => lang == "zh" ? t.name_zh : t.name, rec = t => { const i = t.records[tier]; return i == null ? null : t.entries[i] }, val = e => e.mean ?? e.rate, reach = e => Object.values(e.tasks).filter(k => k / e.per_task >= +tier / 100).length;
const who = a => { const l = el("a", "who"), im = el("img"); im.src = "https://github.com/" + encodeURIComponent(a) + ".png?size=56"; im.alt = ""; im.loading = "lazy"; im.onerror = () => im.remove(); l.append(im, a); l.href = "https://github.com/" + a; return l };

/* tooltip */
const tip = document.body.appendChild(el("div", "tip"));
const showTip = (text, r) => { tip.textContent = text; tip.classList.add("on"); const w = tip.offsetWidth, h = tip.offsetHeight; tip.style.left = Math.max(8, Math.min(innerWidth - w - 8, r.left + r.width / 2 - w / 2)) + "px"; tip.style.top = (r.top - h - 9 < 4 ? r.bottom + 9 : r.top - h - 9) + "px" };
const at = e => e.target.closest?.("[data-tip]");
for (const ev of ["pointerover", "focusin"]) document.addEventListener(ev, e => { const a = at(e); a ? showTip(a.dataset.tip, a.getBoundingClientRect()) : tip.classList.remove("on") });
addEventListener("scroll", () => tip.classList.remove("on"), { passive: true });

function course() {
  const s = L(), box = $("course"); box.replaceChildren();
  for (const g of D.groups) {
    const ts = D.tasks.filter(t => t.group == g.key).sort((a, b) => (rec(a)?.bytes ?? 1e9) - (rec(b)?.bytes ?? 1e9) || a.key.localeCompare(b.key)), holes = el("div", "holes");
    for (const t of ts) { const r = rec(t), a = el("a", "hole" + (r ? "" : " open") + (t.v1 ? "" : " later"), r ? r.bytes : null); a.href = "#" + t.key; a.dataset.tip = r ? fill(s.hole, { n: nm(t), b: r.bytes, a: r.author }) : fill(s.hole_open, { n: nm(t) }); if (!t.v1) a.dataset.tip += (lang == "zh" ? "，" : ", ") + s.later; a.setAttribute("aria-label", a.dataset.tip);
      a.onclick = e => { e.preventDefault(); openKey = t.key; fam = ""; state = 0; query = ""; $("q").value = ""; tools(); list(); reveal() }; holes.append(a) }
    const nmg = el(g.url ? "a" : "span", "", FAM[lang][g.key]); if (g.url) nmg.href = g.url; box.append(el("h3", "", nmg, el("small", "num", ts.filter(rec).length + " / " + ts.length)), holes);
  }
}

function chart(t) {
  const box = el("div", "chart"), ns = "http://www.w3.org/2000/svg", s = L();
  const draw = () => {
    const W = Math.max(260, box.clientWidth), H = 246, m = { l: 42, r: 18, t: 30, b: 34 }, es = t.entries, xmax = Math.max(...es.map(e => e.bytes)) * 1.1, r = rec(t);
    const x = b => m.l + b / xmax * (W - m.l - m.r), y = v => m.t + (1 - v) * (H - m.t - m.b), svg = document.createElementNS(ns, "svg"); svg.setAttribute("width", W); svg.setAttribute("height", H); svg.style.height = H + "px"; svg.setAttribute("role", "img"); svg.setAttribute("aria-label", s.chart + ", " + nm(t));
    const add = (tag, o, txt) => { const e = document.createElementNS(ns, tag); for (const k in o) e.setAttribute(k, o[k]); if (txt != null) e.textContent = txt; svg.append(e); return e };
    for (const v of [0, .5, 1]) { add("line", { x1: m.l, x2: W - m.r, y1: y(v), y2: y(v), class: v ? "grid" : "axis" }); add("text", { x: m.l - 8, y: y(v) + 4, "text-anchor": "end" }, pct(v)) }
    const bar = +tier / 100; if (bar < 1 && !es[0].tasks) { add("line", { x1: m.l, x2: W - m.r, y1: y(bar), y2: y(bar), class: "axis", "stroke-dasharray": "3 4" }) }
    const p = 10 ** Math.floor(Math.log10(xmax)), st = p / (xmax / p < 2.5 ? 2 : 1); for (let b = 0; b <= xmax && x(b) < W - m.r - 44; b += st) add("text", { x: x(b), y: H - 12, "text-anchor": "middle" }, b); add("text", { x: W - m.r, y: H - 12, "text-anchor": "end" }, s.bytes);
    const fr = es.filter(e => e.frontier); if (fr.length > 1) add("path", { d: fr.map((e, i) => i ? "H" + x(e.bytes) + "V" + y(val(e)) : "M" + x(e.bytes) + " " + y(val(e))).join(""), fill: "none", stroke: "var(--green)", "stroke-width": 2 });
    for (const e of es) { const a = x(e.bytes), c = y(val(e)); add("circle", { cx: a, cy: c, r: e === r ? 6 : 5, fill: e.frontier ? "var(--green)" : "var(--mute)", stroke: "var(--paper)", "stroke-width": 2 });
      const h = add("circle", { cx: a, cy: c, r: 13, fill: "transparent", tabindex: 0 }); h.dataset.tip = [e.bytes + " " + s.bytes, pct(val(e)), e.author].join(lang == "zh" ? "，" : ", ") }
    if (r) { const a = x(r.bytes), c = y(val(r)), k = Math.min(c - 26, m.t - 26); add("path", { d: `M${a} ${c - 6}V${k}`, stroke: "var(--ink)", "stroke-width": 1.6 }); add("path", { d: `M${a} ${k}l15 5.5-15 5.5Z`, fill: "var(--flag)" }) }
    box.replaceChildren(svg);
  };
  new ResizeObserver(draw).observe(box); return box;
}

function body(t) {
  const s = L(), r = rec(t), main = r || t.entries.reduce((m, e) => !m || val(e) > val(m) ? e : m, null), many = t.group == "suite", b = el("div", "body"), pic = el("div", "pic"), c1 = el("div");
  if (t.clip) { const v = el("video"); v.muted = v.loop = v.playsInline = true; v.poster = "clips/" + t.key + ".jpg"; v.src = "clips/" + t.key + ".mp4"; v.controls = calm; if (!calm) v.autoplay = true; pic.append(v) } else { const i = el("img"); i.src = "clips/" + t.key + ".jpg"; i.alt = ""; i.onerror = () => i.remove(); pic.append(i) }
  c1.append(pic, el("p", "cr", many ? s.group : t.clip ? fill(s.clip, { b: t.clip_bytes || (t.entries.find(e => e.main) || main || {}).bytes }) : s.still)); b.append(c1);
  const c2 = el("div");
  if (main) {
    const cp = el("button", "copy", s.copy); cp.type = "button"; cp.onclick = async () => { try { await navigator.clipboard.writeText(main.code); cp.textContent = s.copied } catch { const g = getSelection(), n = document.createRange(); n.selectNodeContents(c2.querySelector("pre")); g.removeAllRanges(); g.addRange(n) } setTimeout(() => cp.textContent = s.copy, 1500) };
    c2.append(el("div", "rowx", el("h3", "", r ? s.prog : s.best), cp), el("pre", "src", main.code)); const how = lang == "zh" ? t.rule_zh : t.rule, told = t.entries.find(e => e.main); if (how) c2.append(el("p", "", (told && told !== main ? fill(s.from, { b: told.bytes }) : "") + how));
  } else c2.append(el("p", "", s.first));
  if (many) c2.append(el("p", "cr", s.bar));
  if (t.baseline.length) c2.append(el("p", "cr", s.pub + t.baseline.map(x => (lang == "zh" ? x.method_zh.replace(/（v2 环境）$/, "") : x.method.replace(/ \(.*?\)$/, "")) + " " + x.value + "%").join(s.sep)));
  if (main?.official) c2.append(el("p", "cr", fill(s.official, { n: num(main.official.n), a: pct(main.official.rate) })));
  b.append(c2);
  if (t.entries.length) {
    const c3 = el("div"); c3.append(el("h3", "", s.chart), chart(t)); b.append(c3);
    if (many && main) { const g = el("div", "cells"); for (const [k, n] of Object.entries(main.tasks)) { const c = el("a", n / main.per_task >= +tier / 100 ? "" : "no"), key = (t.key == "otb" ? "otb-" : "mw-") + k, o = D.tasks.find(x => x.key == key); c.style.setProperty("--v", n / main.per_task); c.href = "#" + key; c.dataset.tip = (o ? nm(o) : k) + (lang == "zh" ? "：" : ": ") + pct(n / main.per_task); c.setAttribute("aria-label", c.dataset.tip); g.append(c) }
      c3.append(el("h3", "gap", s.per), g, el("p", "cr", fill(s.low, { n: reach(main), m: Object.keys(main.tasks).length, v: tier, a: pct(val(main)), l: pct(main.rate) }))) }
    const tb = el("table"), h = el("tr"); (many ? s.eth2 : s.eth).forEach((x, i) => h.append(el("th", i < 3 ? "r" : "", x))); tb.append(el("thead", "", h)); const bd = el("tbody"); tb.append(bd);
    for (const e of t.entries) { const f = el("a", "", e.file.split("/").pop()); f.href = REPO + "/blob/main/" + e.file; const first = el("td", "r", String(e.bytes)); if (e === r) first.prepend(el("span", "me", s.record + "  ")); bd.append(el("tr", "", first, el("td", "r", many ? pct(val(e)) : e.success + " / " + e.n), el("td", "r", many ? reach(e) + " / " + Object.keys(e.tasks).length : pct(e.lo) + (lang == "zh" ? " 到 " : " to ") + pct(e.hi)), el("td", "", e.author), el("td", "nw", e.date), el("td", "", f))) }
    b.append(el("div", "all scroll", el("h3", "", s.all_e), tb));
  }
  return b;
}

function list() {
  const s = L(), box = $("list"), by = t => { const r = rec(t); return { bytes: r ? r.bytes : 1e9, name: nm(t).toLowerCase(), rate: r ? -val(r) : 1, date: r ? r.date : "9999", ref: -(t.reference[0]?.bytes || 0) }[sort] };
  const rows = D.tasks.filter(t => (!fam || t.group == fam) && (!state || (state == 1) == !!rec(t)) && (!query || (t.name + " " + t.name_zh + " " + t.key).toLowerCase().includes(query)));
  rows.sort((a, b) => (by(a) > by(b) ? 1 : by(a) < by(b) ? -1 : 0) * dir || a.key.localeCompare(b.key)); box.replaceChildren(); $("none").hidden = !!rows.length; $("none").textContent = s.none;
  const h = el("div", "lh"), keys = [null, "name", "bytes", "rate", null, null, "date", "ref"], cls = ["", "", "", "r x2", "x2", "x1", "x1", "x1"];
  s.th.forEach((x, i) => { const c = el("span", cls[i]); if (keys[i]) { const b = el("button", "", x + (sort == keys[i] ? (dir > 0 ? " ↑" : " ↓") : "")); b.type = "button"; if (sort == keys[i]) b.dataset.on = ""; b.onclick = () => { dir = sort == keys[i] ? -dir : 1; sort = keys[i]; list() }; c.append(b) } else c.textContent = x; h.append(c) }); box.append(h);
  for (const t of rows) {
    const r = rec(t), d = el("details", "rec" + (r ? "" : " is-open")), m = el("summary"), th = el("span", "pic th"), im = el("img"); d.id = "r-" + t.key; im.src = "clips/" + t.key + ".jpg"; im.alt = ""; im.loading = "lazy"; im.onerror = () => im.remove(); th.append(im);
    const w = el("span", "x2"); if (r) { const a = who(r.author); a.addEventListener("click", e => e.stopPropagation()); w.append(a) }
    m.append(th, el("span", "nm", nm(t), el("small", "", FAM[lang][t.group])), r ? plates(r.bytes) : el("span", "openmark", s.open), el("span", "rt x2", r ? pct(val(r)) : ""), w, el("span", "sub x1", r ? r.tool : ""), el("span", "sub nw x1", r ? r.date : ""), el("span", "sub nw x1", t.reference[0] ? fill(s.ref, { b: num(t.reference[0].bytes) }) : ""), el("span", "", el("i", "chev")));
    d.append(m); const grow = () => { if (d.open && !d.querySelector(".body")) d.append(body(t)); if (!d.open) d.querySelector(".body")?.remove() };
    d.addEventListener("toggle", () => { grow(); if (d.open) { openKey = t.key; history.replaceState(null, "", location.pathname + location.search + "#" + t.key) } else if (openKey == t.key) { openKey = ""; history.replaceState(null, "", location.pathname + location.search) } });
    if (openKey == t.key) { d.open = true; grow() } box.append(d);
  }
}
const reveal = () => $("r-" + openKey)?.scrollIntoView({ behavior: calm ? "auto" : "smooth", block: "start" });

function tools() {
  const s = L(), chip = (txt, on, fn, n) => { const b = el("button", "chip", txt, n != null ? el("span", "", String(n)) : null); b.type = "button"; b.setAttribute("aria-pressed", on); b.onclick = fn; return b };
  $("fams").replaceChildren(chip(s.all, !fam, () => { fam = ""; tools(); list() }, D.tasks.length), ...D.groups.map(g => chip(FAM[lang][g.key], fam == g.key, () => { fam = g.key; tools(); list() }, D.tasks.filter(t => t.group == g.key).length)));
  $("states").replaceChildren(...s.states.slice(1).map((x, i) => chip(x, state == i + 1, () => { state = state == i + 1 ? 0 : i + 1; tools(); list() })));
  $("tiers").replaceChildren(...D.tiers.map((v, i) => { const b = el("button", "", v + "%"); b.type = "button"; b.setAttribute("aria-pressed", String(v) == tier); b.onclick = () => { tier = String(v); render() }; return b })); $("t-tier").textContent = s.tier[D.tiers.indexOf(+tier)];
}

function render() {
  const s = L(), T = D.totals; document.documentElement.lang = lang == "zh" ? "zh-CN" : "en"; document.title = s.title; const text = { lang: s.lang, "n-prog": s.nav[0], "n-board": s.nav[1], "n-paper": s.nav[2], "f-paper": s.nav[2], "t-h1": s.h1, "t-lead": s.lead, "t-records": s.records, "t-records-p": s.records_p, "t-stand": s.stand, "t-stand-p": s.stand_p, "t-hist": s.hist, "t-hist-p": s.hist_p, "t-how": s.how, "t-how-p": s.how_p, "b-rules": s.rules, "b-issue": s.issue, "f-home": s.home, foot: fill(s.foot, { d: D.generated }) };
  for (const k in text) $(k).textContent = text[k]; $("mine").hidden = D.authors.length > 1; $("t-mine").textContent = s.mine; $("b-mine").textContent = s.mine_b; const home = lang == "zh" ? "zh.html" : "index.html"; $("home").href = $("f-home").href = home; $("n-prog").href = home + "#programs"; $("q").placeholder = s.search; $("q").setAttribute("aria-label", s.search);
  const one = D.tasks.filter(t => t.v1 && t.group != "suite"), done = one.filter(rec), total = done.reduce((a, t) => a + rec(t).bytes, 0);      // version 1.0: the 100 single tasks
  $("stats").replaceChildren(...[[one.length, s.stats[0]], [done.length, s.stats[1]], [total, done.length == one.length ? s.stats[2] : s.stats_some], [T.entries, s.stats[3]]].map(([v, x]) => el("li", "", plates(v), el("span", "", x))));
  $("key").replaceChildren(el("span", "", el("b", "hole", String(Math.min(...D.tasks.filter(rec).map(t => rec(t).bytes)))), s.key[0]), el("span", "", el("b", "hole open"), s.key[1]), el("span", "", el("b", "hole later", "25"), s.later)); $("key").append(el("p", "v1", fill(s.v1, { d: D.version.released, k: D.tasks.filter(t => !t.v1).length })));
  tools(); course(); list();
  const st = $("stand"), hr = el("tr"); s.sth.forEach((x, i) => hr.append(el("th", i ? "r" : "", x))); st.replaceChildren(el("thead", "", hr), el("tbody", "", ...D.authors.map(a => el("tr", "", el("td", "", who(a.author)), ...["90", "99", "100"].map(k => el("td", "r", String(a.records[k]))), el("td", "r", String(a.solved)), el("td", "r", num(a.bytes))))));
  const by = Object.fromEntries(D.tasks.map(t => [t.key, t])); $("hist").replaceChildren(...D.history.filter(x => String(x.tier) == tier).slice(0, 60).map(x => { const a = el("a", "", nm(by[x.task])); a.href = "#" + x.task; a.onclick = e => { e.preventDefault(); openKey = x.task; fam = ""; state = 0; query = ""; tools(); list(); reveal() }; const tm = el("time", "", x.date); return el("li", "", tm, el("span", "", a, el("span", "sub", x.author)), el("b", "", x.bytes + " " + s.bytes)) }));
  $("steps").innerHTML = s.steps.map(([a, c]) => "<li><p>" + a + "</p><pre>" + c + "</pre></li>").join("");
}
$("lang").onclick = () => { lang = lang == "zh" ? "en" : "zh"; try { localStorage.setItem("pg-lang", lang) } catch {} const u = new URL(location); u.searchParams.delete("lang"); history.replaceState(null, "", u); render() };
$("q").oninput = e => { query = e.target.value.trim().toLowerCase(); list() };
addEventListener("hashchange", () => { const k = decodeURIComponent(location.hash.slice(1)); if (D?.tasks.some(t => t.key == k)) { openKey = k; list(); reveal() } });
(async () => {
  const local = /^(127\.|localhost)/.test(location.hostname);
  for (const u of local ? ["board.json"] : [RAW, "board.json"]) { try { const r = await fetch(u, { cache: "no-store" }); if (r.ok) { D = await r.json(); break } } catch {} }
  if (!D) { $("t-h1").textContent = L().fail; return }
  render(); if (openKey) requestAnimationFrame(reveal);
})();
}
