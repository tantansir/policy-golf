{
const $ = id => document.getElementById(id), $$ = (q, r = document) => [...r.querySelectorAll(q)];
const D = JSON.parse($("data").textContent), L = D.text, calm = matchMedia("(prefers-reduced-motion:reduce)").matches;
const fill = (s, o) => s.replace(/\{(\w+)\}/g, (_, k) => o[k]);

/* tooltips for everything that carries data-tip */
{
  const tip = document.body.appendChild(Object.assign(document.createElement("div"), { className: "tip" }));
  const show = el => { tip.textContent = el.dataset.tip; tip.classList.add("on"); const r = el.getBoundingClientRect(), w = tip.offsetWidth, h = tip.offsetHeight;
    tip.style.left = Math.max(8, Math.min(innerWidth - w - 8, r.left + r.width / 2 - w / 2)) + "px"; tip.style.top = (r.top - h - 9 < 4 ? r.bottom + 9 : r.top - h - 9) + "px" };
  const hide = () => tip.classList.remove("on"), at = e => e.target.closest?.("[data-tip]");
  document.addEventListener("pointerover", e => at(e) ? show(at(e)) : hide()); document.addEventListener("focusin", e => at(e) ? show(at(e)) : hide()); addEventListener("scroll", hide, { passive: true });
}

/* hero: the code block is the playlist of the player */
{
  const P = $("player"), vids = $$("video", P), bar = P.querySelector(".bar i"), progs = $$(".prog");
  let i = -1, front = 0, playing = !calm;
  const plates = n => { const s = document.createElement("span"); s.className = "plates"; s.innerHTML = [...String(n)].map(c => "<b>" + c + "</b>").join(""); return s };
  function go(k, user) {
    k = (k + progs.length) % progs.length; if (k === i && !user) return;
    progs[i]?.classList.remove("is"); i = k; progs[i].classList.add("is");
    const t = D.tasks[i]; $("now-name").textContent = t.name; $("now-meta").textContent = t.fam + " · " + fill(L.solved, { k: t.ok, n: t.n }); $("now-plates").replaceChildren(plates(t.b));
    const next = vids[1 - front], old = vids[front]; next.poster = "clips/" + t.k + ".jpg"; next.src = "clips/" + t.k + ".mp4"; front = 1 - front;
    const swap = () => { next.classList.add("on"); old.classList.remove("on"); old.pause() };
    next.onloadeddata = swap; setTimeout(swap, 500); bar.style.width = 0;
    if (playing) next.play().catch(() => {});
    if (user && innerWidth <= 860) return;
    if (!user && innerWidth > 860) { const r = progs[i].getBoundingClientRect(); if (r.bottom < 80 || r.top > innerHeight) return }
  }
  const pause = on => { playing = !on; P.classList.toggle("paused", on); $("pp").setAttribute("aria-label", on ? L.play : L.pause); on ? vids[front].pause() : vids[front].play().catch(() => {}) };
  vids.forEach(v => { v.addEventListener("timeupdate", () => { if (v === vids[front] && v.duration) bar.style.width = v.currentTime / v.duration * 100 + "%" }); v.addEventListener("ended", () => { if (v === vids[front]) go(i + 1) }) });
  progs.forEach((a, k) => a.addEventListener("click", e => { if (e.metaKey || e.ctrlKey) return; e.preventDefault(); if (!playing) pause(false); go(k, true) }));
  $("prev").onclick = () => go(i - 1, true); $("next").onclick = () => go(i + 1, true); $("pp").onclick = () => pause(playing);
  new IntersectionObserver(([e]) => { if (!playing) return; e.isIntersecting ? vids[front].play().catch(() => {}) : vids[front].pause() }).observe(P);
  const start = Math.max(0, D.tasks.findIndex(t => t.k == "fetch-pick")); go(start, true); if (calm) pause(true);
}

/* tiles: play what is on screen */
{
  let on = !calm; const seen = new Set(), stop = $("stop");
  const play = v => { if (!v.src) v.src = v.dataset.src; v.play().catch(() => {}) };
  const io = new IntersectionObserver(es => es.forEach(e => { const v = e.target; e.isIntersecting ? (seen.add(v), on && play(v)) : (seen.delete(v), v.pause()) }), { rootMargin: "80px", threshold: .25 });
  const all = $$("#grid video, .trio video"); all.forEach(v => { io.observe(v); v.addEventListener("click", () => v.paused ? play(v) : v.pause()) });
  const label = () => { stop.textContent = on ? L.stop : L.start; stop.setAttribute("aria-pressed", !on) }; label();
  stop.onclick = () => { on = !on; label(); all.forEach(v => on ? seen.has(v) && play(v) : v.pause()) };
  const chips = $$("#chips .chip"); chips.forEach(c => c.onclick = () => { chips.forEach(x => x.setAttribute("aria-pressed", x === c)); $$(".tile").forEach(t => t.hidden = !!c.dataset.g && t.dataset.g !== c.dataset.g) });
}

/* PushT: recorded episodes, with the five contact points that the program weighs */
{
  const cv = $("arena"), g = cv.getContext("2d"), small = Object.assign(document.createElement("canvas"), { width: 96, height: 96 }), sg = small.getContext("2d");
  let ALL = null, kind = "pusht", ep = 0, t = 0, run = !calm, last = 0, hold = 0;
  const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim(), mul = (a, b) => [a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0]], conj = a => [a[0], -a[1]];
  const COL = { bg: "#e5ece7", goal: "#a8d4b5", block: "#52685d", push: "#e4482f", ring: "#176046", pick: "#0b1c15" };
  const tee = (c, x, y, a, f) => { c.save(); c.translate(x, y); c.rotate(a); c.fillStyle = f; c.fillRect(-60, 0, 120, 30); c.fillRect(-15, 30, 30, 90); c.restore() };
  const scene = (c, s) => { c.fillStyle = COL.bg; c.fillRect(0, 0, 512, 512); tee(c, 256, 256, Math.PI / 4, COL.goal); tee(c, s[2], s[3], s[4], COL.block); c.beginPath(); c.arc(s[0], s[1], 15, 0, 7); c.fillStyle = COL.push; c.fill() };
  /* the same arithmetic as the 257-byte program: contact p, outward normal n, both in the block's frame */
  const CONTACT = [[[60, -84], [0, -1]], [[99, -30], [1, 0]], [[0, 114], [0, 1]], [[-60, -84], [0, -1]], [[-99, -30], [-1, 0]]];
  function weigh(s) {
    const a = s[4] * .64 * Math.PI / 2, r = [Math.cos(a), Math.sin(a)], b = [s[2] - 45 * r[1], s[3] + 45 * r[0]], q = Math.SQRT1_2;
    const out = CONTACT.map(([p, n]) => { const w = mul(p, [q, q]), d = mul([w[0] + 224 - b[0], w[1] + 288 - b[1]], conj(r)), e = mul([d[0] - p[0], d[1] - p[1]], conj(n)), at = mul(r, p), dir = mul(r, n); return { need: -e[0], x: b[0] + at[0], y: b[1] + at[1], dx: -dir[0], dy: -dir[1] } });
    return { out, best: out.reduce((m, c, i) => c.need > out[m].need ? i : m, 0) };
  }
  function draw() {
    const E = ALL[kind], P = E[ep].path, i = Math.min(Math.floor(t), P.length - 1), s = P[i], end = i >= P.length - 1;
    g.setTransform(1, 0, 0, 1, 0, 0);
    if (kind == "pusht-pixels") { sg.setTransform(96 / 512, 0, 0, 96 / 512, 0, 0); scene(sg, s); g.imageSmoothingEnabled = false; g.drawImage(small, 0, 0, cv.width, cv.height) }
    else {
      g.scale(cv.width / 512, cv.height / 512); scene(g, s);
      if (!end) { const { out, best } = weigh(s); out.map((c, k) => [c, k]).sort((a, b) => (a[1] == best) - (b[1] == best)).forEach(([c, k]) => { const m = k == best, len = Math.max(0, Math.min(58, c.need * 1.15)); const mark = (col, w, r) => { g.strokeStyle = g.fillStyle = col; g.lineWidth = w; g.lineJoin = "round"; g.beginPath(); g.arc(c.x, c.y, r, 0, 7); g.stroke();
          if (len > 2) { const h = m ? 7 : 5, x = c.x + c.dx * (len + 9), y = c.y + c.dy * (len + 9), px = -c.dy, py = c.dx; g.beginPath(); g.moveTo(c.x + c.dx * r, c.y + c.dy * r); g.lineTo(x, y); g.stroke(); g.beginPath(); g.moveTo(x + c.dx * h * 1.5, y + c.dy * h * 1.5); g.lineTo(x + px * h, y + py * h); g.lineTo(x - px * h, y - py * h); g.closePath(); g.stroke(); g.fill() } };
        g.globalAlpha = m ? 1 : .55; if (m) mark(COL.bg, 8, 8); mark(m ? COL.pick : COL.ring, m ? 3.2 : 1.8, m ? 8 : 5) }); g.globalAlpha = 1 }
    }
    $("info").textContent = fill(end ? L.done : L.info, { e: ep + 1, n: E.length, i });
  }
  const step = now => { if (run && ALL) { const P = ALL[kind][ep].path; if (t < P.length - 1) t += Math.min(50, now - last) * .03; else if ((hold += now - last) > 1300) { hold = 0; ep = (ep + 1) % ALL[kind].length; t = 0 } draw() } last = now; requestAnimationFrame(step) };
  const lab = () => $("play").textContent = run ? L.pause : L.play; lab();
  $("play").onclick = () => { run = !run; lab() }; $("again").onclick = () => { if (!ALL) return; ep = (ep + 1) % ALL[kind].length; t = 0; hold = 0; draw() };
  const sw = $$("[data-k]"); sw.forEach(b => b.onclick = () => { kind = b.dataset.k; ep = 0; t = 0; hold = 0; sw.forEach(c => c.setAttribute("aria-pressed", c === b)); ALL && draw() });
  (async () => { try { ALL = await (await fetch("replays.json")).json() } catch { $("info").textContent = L.fail; return } if (calm) t = 30; draw(); requestAnimationFrame(step) })();
}
}
