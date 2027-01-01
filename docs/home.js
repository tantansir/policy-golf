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

/* hero: the scale is the playlist. The flag stands on the program that is playing and carries its size. */
{
  const P = $("player"), H = $("scale"), vids = $$("video", P), bar = P.querySelector(".bar i"), sk = $$(".sk"), field = H.querySelector(".field"), flag = H.querySelector(".flag"), code = $("now-code"), N = D.tasks.length;
  const cols = +getComputedStyle(field).getPropertyValue("--cols"), rows = +getComputedStyle(field).getPropertyValue("--rows");
  const tour = "otb mt50-id otb-ball-capture adroit-hammer h1-walk mw-peg-insert-side hand-rotz fetch-pick pusht mountaincar rs-NutAssemblySquare pix-push fetch-slide mw-basketball h1-stand adroit-relocate rs-Stack mw-assembly acrobot adroit-pen mw-door-open fetch-push mw-stick-pull rs-PickPlaceCan cartpole mw-soccer".split(" ").map(k => D.tasks.findIndex(t => t.k == k)).filter(k => k >= 0);
  const order = [...D.tasks.keys()].sort((a, b) => D.tasks[a].b - D.tasks[b].b || a - b);      // along the scale, for the two arrows
  let i = -1, front = 0, playing = !calm, timer = 0;
  const plates = n => { const s = document.createElement("span"); s.className = "plates"; s.innerHTML = [...String(n)].map(c => "<b>" + c + "</b>").join(""); return s };
  const fit = () => { const box = code.parentElement, h = box.clientHeight - 26; let f = innerWidth < 861 ? 21 : 25; do code.style.fontSize = f + "px"; while (code.scrollHeight > h && (f -= .5) > 8) };
  function plant(a) {
    const all = a.classList.contains("all"), x = all ? +a.dataset.x : (+a.dataset.c + .5) / cols, foot = all ? +a.dataset.up + 2.5 : +a.dataset.r + .5, head = all ? +a.dataset.up + 4.4 : +a.dataset.h + .95;
    flag.style.left = "calc(" + x * 100 + "% - 1px)"; flag.style.bottom = foot / rows * 100 + "%"; flag.style.height = (head - foot) / rows * 100 + "%"; flag.classList.toggle("left", x > .9);
  }
  function go(k) {
    k = (k + N) % N; clearTimeout(timer); sk[i]?.classList.remove("is"); i = k; sk[i].classList.add("is"); plant(sk[i]);
    const t = D.tasks[i]; $("now-name").textContent = t.name; $("now-meta").textContent = t.fam + " · " + fill(L.solved, { k: t.ok, n: t.n }); $("now-plates").replaceChildren(plates(t.b)); flag.firstChild.textContent = t.b; code.innerHTML = t.c; fit();
    const next = vids[1 - front], old = vids[front]; next.poster = "clips/" + t.k + ".jpg"; front = 1 - front; bar.style.width = 0;
    const swap = () => { next.classList.add("on"); old.classList.remove("on"); old.pause() };
    if (t.clip) { next.src = "clips/" + t.k + ".mp4"; next.onloadeddata = swap; setTimeout(swap, 500); if (playing) next.play().catch(() => {}) }
    else { next.removeAttribute("src"); next.load(); setTimeout(swap, 60); if (playing) timer = setTimeout(auto, 7000) }
  }
  const auto = () => { const p = tour.indexOf(i); go(p < 0 ? tour[0] : tour[(p + 1) % tour.length]) }, along = d => go(order[(order.indexOf(i) + d + N) % N]);
  const pause = on => { playing = !on; H.classList.toggle("paused", on); $("pp").setAttribute("aria-label", on ? L.play : L.pause); clearTimeout(timer); if (on) vids[front].pause(); else D.tasks[i].clip ? vids[front].play().catch(() => {}) : timer = setTimeout(auto, 4000) };
  vids.forEach(v => { v.addEventListener("timeupdate", () => { if (v === vids[front] && v.duration) bar.style.width = v.currentTime / v.duration * 100 + "%" }); v.addEventListener("ended", () => { if (v === vids[front]) auto() }) });
  /* a click takes the nearest picture, so small pictures are easy to hit; a finger can slide along the scale */
  const near = e => { let best = null, m = 1e9; for (const a of sk) { const r = a.getBoundingClientRect(), d = Math.hypot(Math.max(r.left - e.clientX, 0, e.clientX - r.right), Math.max(r.top - e.clientY, 0, e.clientY - r.bottom)); if (d < m) { m = d; best = a } } return m < 40 ? best : null };
  const pick = a => { if (!a || +a.dataset.i === i) return; if (!playing) pause(false); go(+a.dataset.i) };
  field.addEventListener("click", e => { if (e.metaKey || e.ctrlKey) return; const a = e.target.closest(".sk") || near(e); if (a) { e.preventDefault(); pick(a) } });
  field.addEventListener("pointermove", e => { if (e.pointerType == "touch") pick(near(e)) });
  $("prev").onclick = () => along(-1); $("next").onclick = () => along(1); $("pp").onclick = () => pause(playing); addEventListener("resize", fit); document.fonts?.ready.then(fit);
  new IntersectionObserver(([e]) => { if (!playing) return; clearTimeout(timer); if (!e.isIntersecting) vids[front].pause(); else D.tasks[i].clip ? vids[front].play().catch(() => {}) : timer = setTimeout(auto, 5000) }).observe(P);
  go(tour[0]); if (calm) pause(true);
}

/* tiles: play what is on screen */
{
  let on = !calm; const seen = new Set(), stop = $("stop");
  const play = v => { if (!v.src) v.src = v.dataset.src; v.play().catch(() => {}) };
  const io = new IntersectionObserver(es => es.forEach(e => { const v = e.target; e.isIntersecting ? (seen.add(v), on && play(v)) : (seen.delete(v), v.pause()) }), { rootMargin: "80px", threshold: .25 });
  const all = $$("#grid video, .trio video, .fourteen video"); all.forEach(v => { io.observe(v); v.addEventListener("click", () => v.paused ? play(v) : v.pause()) });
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
