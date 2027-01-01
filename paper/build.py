"""Build the generated parts of the paper from the result files, then compile it.

    python paper/build.py            -> paper/gen/*.tex, paper/figs/*, paper/policy-golf.pdf, paper/arxiv-source.zip (needs tectonic)
    python paper/build.py --no-pdf   only the generated files

The text is in paper/sec; every number in it is a macro defined in paper/gen/macros.tex. The layout is the XeLaTeX style
agenticlearning-xelatex.sty. The figures use its fonts when the OTF files are in media/fonts, and DejaVu Sans otherwise."""
import glob, json, os, re, shutil, statistics, subprocess, sys, zipfile
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, R)
import meta, report as rp, board
P = f"{R}/paper"
ver, fro, base, extra = rp.ver, rp.fro, rp.base, rp.extra
T = sorted(rp.T, key=lambda t: (ver[t]["bytes"], t))
rate = lambda t: ver[t]["success"] / ver[t]["n"]
CORE, NEW = rp.CORE, rp.NEW                                  # state input and grippers; camera input, five-fingered hands and the humanoid, which have a section of their own
BLUE, LIGHT, GRAY, DARK, RED = "#3b82f6", "#bfdbfe", "#6b7280", "#2c2c2c", "#ef4444"
mw = lambda names: ["mw-" + x for x in names.split()]
# programs that close the fingers on an object and carry or drag it
GRASP = ["fetch-pick", "rs-Lift", "rs-PickPlaceCan", "rs-Stack", "rs-NutAssemblySquare", "rs-NutAssemblyRound"] + mw(
    "push pick-place peg-insert-side assembly basketball bin-picking box-close coffee-pull coffee-push disassemble hand-insert peg-unplug-side pick-out-of-hole pick-place-wall "
    "push-back push-wall shelf-place soccer stick-pull stick-push sweep sweep-into")
GRASPCAM = ["pix-push", "pix-pick-place", "pix-peg-insert-side"]       # the same from the camera
# Meta-World tasks in which the hand presses, turns or slides something without closing the fingers on it
CONTACT = mw("drawer-close drawer-open window-close window-open button-press-topdown button-press-topdown-wall button-press button-press-wall coffee-button dial-turn door-close door-open door-lock "
             "door-unlock faucet-close faucet-open handle-press handle-press-side handle-pull handle-pull-side lever-pull plate-slide plate-slide-back plate-slide-back-side plate-slide-side")
SUITES = rp.SUITES                                           # one program for a whole benchmark
NUM = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]
OPEN5 = ["hand-reach", "hand-egg", "hand-pen", "hand-xyz", "h1-run"]      # tasks on which the search failed
SHOWN = ["pix-reach", "pix-push", "adroit-hammer", "adroit-pen", "h1-stand", "h1-walk"]            # printed in the text of the section on camera, hands and humanoid
word = lambda n: NUM[n] if n < len(NUM) else str(n)
OTV = ver["otb"]; OTT = OTV["official_test"]["tasks"]                # OnTimeBench: the joint program, its successes on the 100 official test scenes of each task
nsolved = lambda v: sum(k >= .9 * v["episodes_per_task"] for k in v["tasks"].values())


def tex(s):
    for a, b in (("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("$", r"\$"), ("#", r"\#"), ("_", r"\_"), ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}"), ("^", r"\textasciicircum{}")):
        s = s.replace(a, b)
    return s.replace("96x96", r"$96\times96$")


pct = lambda x: f"{100 * x:.1f}".rstrip("0").rstrip(".") + r"\%"
SHORT = {"pusht": "PushT, block pose", "pusht-pixels": "PushT, image", "hand-rotz": "In-hand rotation"}
short = lambda t: SHORT.get(t, meta.TASKS[t][1])
full = lambda t: {"metaworld": "Meta-World ", "robosuite": "robosuite "}.get(meta.TASKS[t][0], "") + short(t)
LEARN = lambda t: [x for x in base.get(t, []) if not x["method"].startswith("agent-written")]


def published():
    """(tasks with a visible difference, tasks where both are at 99% or more), each as (task, ours, all published learning results)."""
    show, ties = [], []
    for t in [t for t in T if t in CORE or t == "hand-rotz"]:
        b = LEARN(t)
        if b:
            best = max(x["value"] for x in b)
            (ties if 100 * rate(t) >= 99 and best >= 99 else show).append((t, 100 * rate(t), b, best))
    return sorted(show, key=lambda x: x[3] - x[1]), ties


def macros():
    tot = json.load(open(f"{R}/docs/board.json", encoding="utf8"))["totals"]
    mw = [t for t in T if t.startswith("mw-")]; off = extra["official_metaworld_bytes"]; cost = extra["agent_cost"]["agents"]
    ratios = [off[t[3:]] / ver[t]["bytes"] for t in mw if t[3:] in off]; show, ties = published(); ob = rp.OB; assert ob[0][1] == "fetch-reach" and ob[1][0] < .9 <= ob[2][0]      # one byte less: two tasks are lost, the others stay above the bar
    record = lambda t: min([ver[t]["bytes"]] * (rate(t) >= .9) + [x["bytes"] for x in fro.get(t, []) if x["rate"] >= .9])
    ninety, otn, tenr = sum(map(record, mw)), sum(map(record, rp.OTB)), sum(record("mw-" + t) for t in ver["mt10-id"]["tasks"])      # the smallest programs that reach the bar
    small = [min([rp.src(t)] * (rate(t) >= .9) + [open(f"{R}/{x['file']}", encoding="ascii").read() for x in fro.get(t, []) if x["rate"] >= .9], key=len) for t in mw]; head = lambda s: re.match(r"play=lambda [^:]*:|def play\([^)]*\):", s).end()
    bare, jbare = sum(len(s) - head(s) for s in small), ver["mt50-id"]["bytes"] - head(rp.src("mt50-id")); assert sum(map(len, small)) == ninety      # the same without the function headers
    new = [t for t in T if t in NEW and t.startswith(("pix-", "adroit-")) and LEARN(t)]; assert len(new) == 14
    PIX = [t for t in T if t.startswith("pix-")]; count = lambda k: sum(t.startswith(k) for t in T); frac = lambda q: pct(int(q.split("/")[0]) / int(q.split("/")[1]))
    total = sum(ver[t]["bytes"] for t in mw); low = min(T, key=rate); nt = sum(rate(t) >= .9 for t in T); rng = lambda ts: (min(ver[t]["bytes"] for t in ts), max(ver[t]["bytes"] for t in ts))
    m = {"NTasks": len(T), "TotalBytes": f"{sum(ver[t]['bytes'] for t in T):,}", "MinBytes": min(ver[t]["bytes"] for t in T), "MaxBytes": max(ver[t]["bytes"] for t in T),
         "NPerfect": sum(ver[t]["success"] == ver[t]["n"] for t in T), "NSolved": sum(rate(t) >= .9 for t in T), "NUnderHundred": sum(ver[t]["bytes"] < 100 for t in T), "NGrasp": word(len(GRASP + GRASPCAM)),
         "NMW": len(mw), "MWMin": min(ver[t]["bytes"] for t in mw), "MWMax": max(ver[t]["bytes"] for t in mw), "MWRatioMin": round(min(ratios)), "MWRatioMax": round(max(ratios)),
         "MWTotal": f"{total:,}", "MWScripts": f"{sum(off.values()):,}", "MWRatioAll": round(sum(off.values()) / total), "NRS": sum(t.startswith("rs-") for t in T), "NAgents": len(cost),
         "NPerfectWord": f"{sum(ver[t]['success'] == ver[t]['n'] for t in T)} programs", "NSolvedPhrase": "all succeed in at least 90\\% of them" if nt == len(T) else f"{nt} succeed in at least 90\\% of them", "NLadder": sum(t in fro for t in T), "MWNinety": f"{ninety:,}",
         "LowestRate": pct(rate(low)), "LowestTask": tex(full(low)), "NContact": len(CONTACT), "ContactMin": rng(CONTACT)[0], "ContactMax": rng(CONTACT)[1], "GraspMin": rng(GRASP)[0], "GraspMax": rng(GRASP)[1],
         "TableBytes": rp.TAB("mt50-id"), "Rows": rp.TAB("mt50-id") // 2, "RuleBytes": ver["mt50-id"]["bytes"] - rp.TAB("mt50-id"), "RecogBytes": ver["mt50"]["bytes"] - ver["mt50-id"]["bytes"], "WeakTen": pct(rp.worst10(ver["mt50-id"])),
         "BestPair": extra["joint"]["cover_curve"][0], "NCover": len(extra["joint"]["cover_curve"]), "NMapsM": f"{extra['joint']['maps_tried'] / 1e6:.2f}", "NinetyBare": f"{bare:,}", "JointBare": jbare, "SharedBare": f"{100 * (1 - jbare / bare):.0f}\\%", "NTried": len(T) + len(OPEN5), "NGroups": extra["joint"]["groups"], "NGroupsFive": extra["joint"]["groups_5mm"], "Tol": extra["joint"]["tolerance_mm"], "SharedPct": f"{100 * (1 - ver['mt50-id']['bytes'] / ninety):.0f}\\%",
         "PixMin": rng(PIX)[0], "PixMax": rng(PIX)[1], "NPixPhrase": "all ten tasks" if sum(rate(t) >= .9 for t in PIX) == 10 else f"{word(sum(rate(t) >= .9 for t in PIX))} of the ten tasks",
         "RetWalk": f"{ver['h1-walk']['mean_return']:.0f}", "RetStand": f"{ver['h1-stand']['mean_return']:.0f}", "RetWalkLong": f"{next(x for x in fro['h1-walk'] if x['bytes'] == 134)['mean_return']:.0f}", "PenClean": frac(extra["pen_shift"]["start_unchanged"]), "PenNoisy": frac(extra["pen_shift"]["start_shifted"]),
         "PenHold": pct(extra["goal_at_the_end"]["adroit-pen"]["last_step"] / 500), "PenHoldOld": pct(extra["goal_at_the_end"]["adroit-pen_439"]["last_step"] / 500), "RotHold": extra["goal_at_the_end"]["hand-rotz"]["last_10_steps"], "RotOk": ver["hand-rotz"]["success"],
         "NPix": len(PIX), "NAdroit": count("adroit-"), "NShadow": count("hand-"), "NHuman": count("h1-"), "NClockWord": word(sum(t in meta.MEMORY for t in T)).capitalize(),
         "NEpisodes": 500, "NPrograms": len(T) + sum(len(v) for t, v in fro.items() if t in T), "BoardTasks": tot["tasks"], "BoardOpen": tot["open"],
         "AgentTokens": f"{sum(c[1] for c in cost) / 1e6:.1f}", "AgentHours": f"{sum(c[3] for c in cost):.0f}", "AgentHoursMin": f"{min(c[3] for c in cost):.1f}", "AgentHoursMax": f"{max(c[3] for c in cost):.1f}",
         "PixPos": extra["pixel_estimation"]["position_median"], "PixAng": f"{extra['pixel_estimation']['angle_median_deg']:.2f}",
         "OneByteLow": pct(ob[1][0]), "OneByteTask": short(ob[1][1]), "OneByteRest": word(len(ob) - 2), "NShorter": sum(record(t) < ver[t]["bytes"] for t in T), "MTtenRecords": tenr, "MTtenShared": f"{100 * (1 - ver['mt10-id']['bytes'] / tenr):.0f}\\%",
         "HShort": pct(extra["within_150_steps"]["mt50"]["mean"]), "HShortTen": pct(extra["within_150_steps"]["mt10"]["mean"]), "PlateMin": rng([t for t in T if t.startswith("mw-plate")])[0], "PlateMax": rng([t for t in T if t.startswith("mw-plate")])[1], "NReactive": len(T) - sum(t in meta.MEMORY for t in T),
         "NTies": len(ties), "NPublished": len(show) + len(ties), "NAbove": sum(us > best - 1e-6 for _, us, _, best in show + ties), "NExceptWord": word(sum(us < best - 1e-6 for _, us, _, best in show + ties)),
         "OtTest": pct(OTV["official_test"]["mean"]), "OtTestLow": f"{min(OTT.values())}\\%", "OtTestLowTask": min(OTT, key=OTT.get).replace("-", " "), "OtBest": f"{rp.PM['FoveaWAM']['mean']}\\%", "OtParams": rp.PM["FoveaWAM"]["params_million"],
         "OtSum": sum(ver[t]["bytes"] for t in rp.OTB), "OtMin": rng(rp.OTB)[0], "OtMax": rng(rp.OTB)[1], "OtNinety": otn, "OtShared": f"{100 * (1 - OTV['bytes'] / otn):.0f}\\%", "NOt": len(rp.OTB), "OtLowTask": min(OTV["tasks"], key=OTV["tasks"].get).replace("-", " "), "VOneBytes": f"{rp.V1B:,}", "NLater": tot["tasks"] - len(T) - len(SUITES), "NRua": count("rua-"),
         "NBelowNew": word(sum(100 * rate(t) < max(x["value"] for x in LEARN(t)) - .25 for t in new))}
    s = "% generated by paper/build.py; do not edit\n" + "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in m.items()) + "\\makeatletter\n"
    for t in T:
        v = ver[t]; s += f"\\@namedef{{B@{t}}}{{{v['bytes']}}}\\@namedef{{S@{t}}}{{{pct(rate(t))}}}\\@namedef{{K@{t}}}{{{v['success']} of {v['n']}}}\n"
        s += "".join(f"\\@namedef{{F@{t}@{x['bytes']}}}{{{pct(x['rate'])}}}\n" for x in fro.get(t, []))
    for t in [t for t in fro if t not in T and t not in SUITES]:      # tasks without an entry
        s += "".join(f"\\@namedef{{F@{t}@{x['bytes']}}}{{{pct(x['rate'])}}}\n" for x in fro[t])
    for t in SUITES:                                       # @M mean success, @L lowest task, @N tasks solved; the same for the cruder joint programs with their size
        v = ver[t]; s += f"\\@namedef{{B@{t}}}{{{v['bytes']}}}\\@namedef{{M@{t}}}{{{pct(v['rate'])}}}\\@namedef{{L@{t}}}{{{pct(v['worst'])}}}\\@namedef{{N@{t}}}{{{nsolved(v)}}}\\@namedef{{NW@{t}}}{{{'all ' + str(len(v['tasks'])) if nsolved(v) == len(v['tasks']) else f"{nsolved(v)} of the {len(v['tasks'])}"}}}\\@namedef{{W@{t}}}{{{min(v['tasks'], key=v['tasks'].get)}}}\\@namedef{{LK@{t}}}{{{min(v['tasks'].values())}}}\n"
        s += "".join(f"\\@namedef{{M@{t}@{x['bytes']}}}{{{pct(x['rate'])}}}\\@namedef{{N@{t}@{x['bytes']}}}{{{nsolved(x)}}}\\@namedef{{LK@{t}@{x['bytes']}}}{{{min(x['tasks'].values())}}}\n" for x in fro.get(t, []))
    s += "\\newcommand{\\LowK}[1]{\\@nameuse{LK@#1}}\\newcommand{\\Fk}[2]{\\@nameuse{LK@#1@#2}}\\newcommand{\\Mean}[1]{\\@nameuse{M@#1}}\\newcommand{\\Low}[1]{\\@nameuse{L@#1}}\\newcommand{\\LowTask}[1]{\\@nameuse{W@#1}}\\newcommand{\\Nt}[1]{\\@nameuse{N@#1}}\\newcommand{\\NtWord}[1]{\\@nameuse{NW@#1}}\\newcommand{\\Fm}[2]{\\@nameuse{M@#1@#2}}\\newcommand{\\Fn}[2]{\\@nameuse{N@#1@#2}}\n"
    s += "\\newcommand{\\B}[1]{\\@nameuse{B@#1}}\\newcommand{\\Sr}[1]{\\@nameuse{S@#1}}\\newcommand{\\Kn}[1]{\\@nameuse{K@#1}}\\newcommand{\\Fr}[2]{\\@nameuse{F@#1@#2}}\n\\makeatother\n"
    b = rp.below("fetch-reach"); s += f"\\newcommand{{\\BelowFetchReach}}{{{b}}}\\newcommand{{\\RateBelowFetchReach}}{{{pct(next(x['rate'] for x in fro['fetch-reach'] if x['bytes'] == b))}}}\n"
    write("macros", s); return m


def write(name, s):
    open(f"{P}/gen/{name}.tex", "w", encoding="utf8", newline="\n").write(s)


def tables():
    d = ""; s = ""; n = 0
    line = lambda name, ts: (f"{name} & {len(ts)} & {min(ver[t]['bytes'] for t in ts)} & {statistics.median(ver[t]['bytes'] for t in ts):g} & {max(ver[t]['bytes'] for t in ts)} & {sum(ver[t]['bytes'] for t in ts):,} & "
                             f"{100 * sum(map(rate, ts)) / len(ts):.1f} & {100 * min(map(rate, ts)):.1f} & {sum(rate(t) == 1 for t in ts)} \\\\\n")
    for i, (name, _, g, key) in enumerate(rp.FAMILY):
        ts = rp.members(g, key); n += len(ts); s += ("\\rowgray " if i % 2 else "") + line(name.removesuffix(", state version"), ts)
    assert n == len(T); write("family_table", s + "\\midrule\n" + line("All tasks", T))
    for g, *_ in meta.GROUPS:
        for t in [t for t in T if meta.TASKS[t][0] == g]:
            v = ver[t]; lo, hi = board.wilson(v["success"], v["n"])
            d += f"{tex(full(t))} & {v['bytes']} & {v['tokens']} & {v['ast_nodes']} & {v['success']} & {100 * lo:.1f} to {100 * hi:.1f} & {v['mean_steps']:.0f} \\\\\n"
    write("details", d)
    off = extra["official_metaworld_bytes"]
    ts = [t for t in T if t.startswith("mw-")]; half = (len(ts) + 1) // 2
    line = lambda i, t: ("\\rowgray " if i % 2 else "") + f"{tex(t[3:])} & {off[t[3:]]:,} & {ver[t]['bytes']} & {off[t[3:]] / ver[t]['bytes']:.0f} \\\\\n"
    write("mw_left", "".join(line(i, t) for i, t in enumerate(ts[:half]))); write("mw_right", "".join(line(i, t) for i, t in enumerate(ts[half:])))
    # joint programs next to published multi-task policies
    num = lambda x: "" if x is None else f"{x:.1f}"; ours = {}
    for t in ("mt10-id", "mt50-id"):                        # only these are told the task, as the learned policies are
        for x in [ver[t]] + fro.get(t, []):
            ours.setdefault(x["bytes"], {})[t.removesuffix("-id")] = 100 * x["rate"]
    weak = {x["bytes"]: 100 * rp.worst10(x) for x in [ver["mt50-id"]] + fro.get("mt50-id", [])}
    dash = lambda x: num(x) or "--"; how = {"reward": "Networks trained from reward"}; s = "\\group{Programs} & & & & \\\\\n"
    s += "".join(f"\\textbf{{Program of {b} bytes}} & number & {dash(d.get('mt10'))} & {dash(d.get('mt50'))} & {dash(weak.get(b))} \\\\\n" for b, d in sorted(ours.items()))
    cite = {"Multi-task SAC": "yu2019metaworld", "CARE": "sodhani2021care", "PaCo": "sun2022paco", "Soft Modularization": "yang2020softmodule", "MOORE": "hendawy2024moore", "ARS with LoRA": "cho2025ars", "ARS, wide network": "cho2025ars", "TOPPO": "li2026toppo", "Evo-1": "lin2025evo", "Gato specialist": "reed2022gato"}
    for title, sel in (("Networks trained from reward", True), ("Networks trained from demonstrations", False)):
        s += f"\\group{{{title}}} & & & & \\\\\n" + "".join(f"{x['method']}~\\citep{{{cite[x['method']]}}} & {x['task']} & {dash(x['mt10'])} & {dash(x['mt50'])} & {dash(x['worst10'])} \\\\\n" for x in extra["multitask_published"] if (x["learns"] == "reward") == sel)
    write("multi_table", s)
    v, u, gato = ver["mt50-id"], ver["mt50"], extra["gato_metaworld"]; ts = sorted(v["tasks"], key=lambda t: (v["tasks"][t], t)); half = (len(ts) + 1) // 2
    line = lambda i, t: ("\\rowgray " if i % 2 else "") + f"{t} & {100 * v['tasks'][t] / v['episodes_per_task']:.1f} & {100 * gato[t]:.1f} & {100 * u['tasks'][t] / u['episodes_per_task']:.1f} \\\\\n"
    write("pertask_left", "".join(line(i, t) for i, t in enumerate(ts[:half]))); write("pertask_right", "".join(line(i, t) for i, t in enumerate(ts[half:])))
    s = ""; W = rp.WHO
    for i, t in enumerate(rp.OTB):
        o = max((m for m in rp.PM if m != "FoveaWAM"), key=lambda m: rp.PM[m]["tasks"][i]); nm = W.get(o, o).replace("π", "$\\pi_{").replace("0.5", "0.5}$") if "π" in W.get(o, o) else W.get(o, o).replace("α", "$\\alpha$")
        s += ("\\rowgray " if i % 2 else "") + f"{short(t)} & {ver[t]['bytes']} & {ver[t]['official_test']['success']} & {OTT[t[4:]]} & {rp.PM['FoveaWAM']['tasks'][i]} & {rp.PM[o]['tasks'][i]} ({nm}) \\\\\n"
    f1 = lambda v: f"{v:.1f}"; best = max((m for m in rp.PM if m != "FoveaWAM"), key=lambda m: rp.PM[m]["mean"])
    s += f"\\midrule\nAll 14 tasks & {sum(ver[t]['bytes'] for t in rp.OTB)} & {f1(sum(ver[t]['official_test']['success'] for t in rp.OTB) / 14)} & {f1(100 * OTV['official_test']['mean'])} & {f1(rp.PM['FoveaWAM']['mean'])} & {f1(rp.PM[best]['mean'])} ({best}) \\\\\n"
    write("ontime_table", s)
    again = {"pendulum": "pendulum_25", "mw-reach-wall": "mw-reach-wall_31b", "h1-stand": "h1-stand_43", "rs-Lift": "rs-Lift_41"}; s = ""      # the second search: its programs next to the smallest ones of the first
    for i, (t, f) in enumerate(again.items()):
        new = next(x for x in fro[t] if x["file"].endswith(f"/{f}.py")); b, r = min([(ver[t]["bytes"], rate(t))] + [(x["bytes"], x["rate"]) for x in fro[t] if x["rate"] >= .9 and not x["file"].endswith(tuple(v + ".py" for v in again.values()))])
        s += ("\\rowgray " if i % 2 else "") + f"{tex(full(t))} & {b} & {pct(r)} & {new['bytes']} & {pct(new['rate'])} \\\\\n"
    write("again_table", s)
    write("digits_table", "".join(("\\rowgray " if i % 2 else "") + f"{a} & \\code{{{tex(e)}}} & {c} \\\\\n" for i, (a, e, c) in enumerate(extra["mt50_digits"])))
    top = lambda t: f"{max(x['value'] for x in LEARN(t)):g}\\%" if LEARN(t) else "--"
    s = ""; cam = sorted((t for t in NEW if t.startswith("pix-")), key=lambda t: (ver[t]["bytes"], t))      # the camera tasks next to the same tasks with state input
    for i, t in enumerate(cam):
        s += ("\\rowgray " if i % 2 else "") + f"{t[4:]} & {ver['mw-' + t[4:]]['bytes']} & {ver[t]['bytes']} & {pct(rate(t))} & {top(t)} & {tex(extra['camera_reads'][t])} \\\\\n"
    write("camera_table", s); s = ""
    for title, key in (("Adroit hand", "adroit-"), ("Shadow hand", "hand-"), ("Humanoid H1", "h1-")):
        ts = [t for t in T if t in NEW and t.startswith(key)]; s += f"\\group{{{title}}} & & & & & & \\\\\n" if ts else ""
        s += "".join(f"{tex(short(t).removeprefix('Adroit ').removeprefix('H1 '))} & {extra['bodies'][t][0]} & {ver[t]['bytes']} & {pct(rate(t))} & {pct(extra['goal_at_the_end'][t]['last_step'] / extra['goal_at_the_end'][t]['n']) if t in extra['goal_at_the_end'] else '--'} & {top(t)} & {tex(extra['bodies'][t][1])} \\\\\n" for t in ts)
    write("bodies_table", s)
    for t in SUITES + [t for t in SHOWN if t in T]:        # the joint programs and the others that the text prints
        write("prog_" + t, "\\begin{listing}\n" + rp.src(t) + "\n\\end{listing}\n")
    s = ""; i = 0
    for g, gen, _ in meta.GROUPS:
        for t in [t for t in T if meta.TASKS[t][0] == g and t in fro]:
            pts = sorted([(x["bytes"], x["rate"], False) for x in fro[t]] + [(ver[t]["bytes"], rate(t), True)])
            s += ("\\rowgray " if i % 2 else "") + f"{tex(full(t))} & " + ", ".join((r"\textbf{%d}: \textbf{%s}" if main else "%d: %s") % (b, pct(r)) for b, r, main in pts) + " \\\\\n"; i += 1
    write("frontier_table", s)
    write("cost_table", "".join(("\\rowgray " if i % 2 else "") + f"{tex(n)} & {tok / 1e6:.2f} & {calls} & {h:.1f} \\\\\n" for i, (n, tok, calls, h) in enumerate(extra["agent_cost"]["agents"])))
    how = {"figure": " (read from a figure)", "table": ""}; by = {}
    for t in T:
        for x in base.get(t, []):
            by.setdefault((x["source"] + how[x["how"]], x["method"]), []).append((t, x["value"]))

    def listing(v):
        if len(v) == 50:
            return "Meta-World: all 50 tasks, see \\Cref{tab:pertask}"
        out = {}; perfect = [t for t, val in v if val == 100]
        if len(perfect) > 12:                                 # a long list of tasks at 100% is given as a number
            out["Meta-World: "] = [f"100 on {len(perfect)} tasks"]; v = [x for x in v if x[1] < 100]; assert all(t.startswith("mw-") for t in perfect)
        for t, val in v:
            out.setdefault({"metaworld": "Meta-World: ", "robosuite": "robosuite: ", "vision": "Meta-World from a camera: "}.get(meta.TASKS[t][0], ""), []).append(f"{tex(short(t).removesuffix(' (camera)'))} {val:g}")
        return "; ".join(k + ", ".join(x) for k, x in out.items())
    keys = {"Chi et al. 2023, arXiv:2303.04137": "chi2023diffusion", "Mandlekar et al. (MimicGen), arXiv:2310.17596": "mandlekar2023mimicgen", "Mandlekar et al. 2021, arXiv:2108.03298": "mandlekar2021matters", "Nasiriany et al. (MAPLE), arXiv:2110.03655": "nasiriany2021maple",
            "Plappert et al. 2018, arXiv:1802.09464": "plappert2018multigoal", "Xie, Chen, Goldberg, arXiv:2608.18227": "xie2026pusht", "Yu et al., arXiv:1910.10897v2": "yu2019metaworld",
            "Seo et al. 2022, arXiv:2206.14244": "seo2022mwm", "Zhao et al. 2026, arXiv:2502.19544": "zhao2026ncrl", "Huang et al. 2025, arXiv:2410.14972": "huang2025mentor", "Rajeswaran et al. 2018, arXiv:1709.10087": "rajeswaran2018dapg",
            "Wang et al. 2022, arXiv:2202.10324": "wang2022vrl3", "Ze et al. 2023, arXiv:2310.01404": "ze2023hindex", "Yin et al. 2026, arXiv:2611.31705": "yin2026foveawam", "Reed et al. 2022, arXiv:2205.06175": "reed2022gato"}

    def src(s_):
        for a, k in keys.items():
            if s_.startswith(a):
                return f"\\citet{{{k}}}" + tex(s_[len(a):])
        return tex(s_.replace("huggingface.co/lerobot/", "LeRobot model card "))
    write("baseline_table", "".join(("\\rowgray " if i % 2 else "") + f"{src(s_)} & {tex(m_)} & {listing(v)} \\\\\n" for i, ((s_, m_), v) in enumerate(sorted(by.items(), key=lambda kv: (kv[0][0].startswith("hugging"), kv[0])))))
    s = ""
    for g, gen, _ in meta.GROUPS:
        ts = [t for t in T if meta.TASKS[t][0] == g]
        if ts:
            s += f"\\subsection*{{{tex(gen)}}}\n"
        for t in ts:
            s += (f"\\begin{{minipage}}{{\\linewidth}}\n{{\\sffamily\\bfseries {tex(short(t))}}} \\hfill {ver[t]['bytes']} bytes, {ver[t]['success']} of {ver[t]['n']}\\\\[-1.1em]\n"
                  f"\\begin{{listing}}\n{rp.src(t)}\n\\end{{listing}}\n\\vspace{{-0.5em}}{tex(meta.TASKS[t][4])}\n\\end{{minipage}}\\par\\vspace{{0.9em}}\n")
    write("programs", s)


def figs():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager as fm
    F = f"{R}/media/fonts"
    for f in glob.glob(f"{F}/LibertinusSans-*.otf"):
        fm.fontManager.addfont(f)
    plt.rcParams.update({"font.family": ["Libertinus Sans", "DejaVu Sans"] if glob.glob(f"{F}/LibertinusSans-*.otf") else ["DejaVu Sans"], "font.size": 9, "text.color": DARK, "axes.edgecolor": "#9ca3af", "axes.linewidth": .6,
                         "xtick.color": GRAY, "ytick.color": GRAY, "axes.labelcolor": GRAY, "pdf.fonttype": 42})
    f1 = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")
    # success of programs of increasing size
    order = [t for t in ["fetch-reach", "pusht", "fetch-pick", "fetch-push", "mw-peg-insert-side", "mw-drawer-close", "fetch-slide", "hand-rotz"] if t in fro and t in ver]
    fig, axes = plt.subplots(2, 4, figsize=(6.5, 3.05), sharey=True)
    for ax, t in zip(axes.ravel(), order):
        pts = sorted([(x["bytes"], 100 * x["rate"], False) for x in fro[t]] + [(ver[t]["bytes"], 100 * rate(t), True)])
        for i, (b, r, main) in enumerate(pts):
            ax.bar(i, max(r, .6), width=.74, color=BLUE if main else LIGHT, lw=0); ax.text(i, r + 2.5, f1(r), ha="center", va="bottom", fontsize=6.6, color=DARK, fontweight="bold" if main else "normal")
        ax.set_xticks(range(len(pts))); ax.set_xticklabels([p[0] for p in pts], fontsize=7); ax.set_ylim(0, 114); ax.set_yticks([0, 50, 100]); ax.tick_params(length=0, pad=2); ax.set_xlim(-.6, max(4, len(pts)) - .4)
        for lab, p in zip(ax.get_xticklabels(), pts):
            if p[2]:
                lab.set_fontweight("bold"); lab.set_color(DARK)
        ax.set_title(short(t), fontsize=8.6, loc="left", pad=4, fontweight="bold"); ax.grid(axis="y", color="#e5e7eb", lw=.6); ax.set_axisbelow(True)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
    for ax in axes[:, 0]:
        ax.set_ylabel("success (%)", fontsize=7.6)
    fig.tight_layout(h_pad=1.3, w_pad=.9); fig.savefig(f"{P}/figs/ladder.pdf"); plt.close(fig)
    # next to published results
    show, _ = published(); n = len(show)
    fig, ax = plt.subplots(figsize=(6.1, (.27 if n < 16 else .205) * n + .62))
    for i, (t, us, b, best) in enumerate(show):
        ax.plot([best, us], [i, i], color="#d1d5db", lw=1.4, zorder=1, solid_capstyle="round")
        for x in b:
            ax.plot(x["value"], i, "o", ms=5, mfc="white" if x["value"] != best else GRAY, mec=GRAY, mew=.9, zorder=2)
        ax.plot(us, i, "o", ms=7, color=BLUE, mec="white", mew=.8, zorder=3)
        ax.text(105, i, f1(us), va="center", ha="right", fontsize=8.6, fontweight="bold", color=DARK); ax.text(113, i, f1(best), va="center", ha="right", fontsize=8.6, color=GRAY)
    ax.text(105, -.95, "entry", ha="right", fontsize=7.6, color=BLUE, fontweight="bold"); ax.text(113, -.95, "best publ.", ha="right", fontsize=7.6, color=GRAY)
    ax.set_yticks(range(n)); ax.set_yticklabels([full(t) for t, *_ in show], fontsize=8.6, color=DARK); ax.set_ylim(n - .5, -1.25); ax.set_xlim(30, 113); ax.set_xticks([40, 60, 80, 100]); ax.set_xlabel("success (%)", fontsize=7.8, x=.42); ax.tick_params(length=0); ax.grid(axis="x", color="#e5e7eb", lw=.6); ax.set_axisbelow(True)
    h = [plt.Line2D([], [], marker="o", ls="", ms=6.5, color=BLUE), plt.Line2D([], [], marker="o", ls="", ms=5, color=GRAY), plt.Line2D([], [], marker="o", ls="", ms=5, mfc="white", mec=GRAY)]
    ax.legend(h, ["our entry", "best published learning result", "other published results"], loc="lower left", bbox_to_anchor=(-.01, 1.0), ncol=3, frameon=False, fontsize=7.8, handletextpad=.2, columnspacing=1.3)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    fig.savefig(f"{P}/figs/published.pdf", bbox_inches="tight", pad_inches=.02); plt.close(fig)
    # how many settings of the joint rule are needed for the 50 tasks
    y = extra["joint"]["cover_curve"]; fig, ax = plt.subplots(figsize=(6.3, 1.9)); x = range(1, len(y) + 1)
    ax.bar(x, y, width=.72, color=[BLUE if v == 50 else LIGHT for v in y], lw=0)
    for a, b in zip(x, y):
        ax.text(a, b + 1.2, str(b), ha="center", va="bottom", fontsize=7.6, color=DARK, fontweight="bold" if b == 50 else "normal")
    ax.set_xticks(list(x)); ax.set_xlim(.4, len(y) + .6); ax.set_ylim(0, 57); ax.set_yticks([0, 25, 50]); ax.set_xlabel("number of different settings", fontsize=8); ax.set_ylabel("tasks solved", fontsize=8); ax.tick_params(length=0, labelsize=7.6); ax.grid(axis="y", color="#e5e7eb", lw=.6); ax.set_axisbelow(True)
    for q in ("top", "right", "left"):
        ax.spines[q].set_visible(False)
    fig.savefig(f"{P}/figs/settings.pdf", bbox_inches="tight", pad_inches=.02); plt.close(fig)
    teaser(F); overview(F)


def faces(F, *names):
    """The fonts of the pictures, cut down to ASCII here, because the subsetters of PyMuPDF 1.27 lose the capital B or stop at a monospaced font. Built-in fonts when the files are missing."""
    import fitz, io
    from fontTools import subset
    if not all(os.path.exists(f"{F}/{n}.otf") for n in names):
        return [fitz.Font({"Regular": "helv", "Bold": "hebo"}[n.split("-")[1]] if "Mono" not in n else "cour") for n in names]
    out = []
    for n in names:
        o = subset.Options(); f = subset.load_font(f"{F}/{n}.otf", o); s = subset.Subsetter(o); s.populate(text="".join(map(chr, range(32, 127)))); s.subset(f); b = io.BytesIO(); f.save(b); out.append(fitz.Font(fontbuffer=b.getvalue()))
    return out


def teaser(F):
    """All tasks as pictures with their sizes; JPEG pictures and real text in one PDF page."""
    import fitz, io
    from PIL import Image
    cols = 12 if len(T) > 72 else 10 if len(T) > 28 else 7; W, gap = 468., 5.; w = (W - gap * (cols - 1)) / cols; fs = {12: 5.9, 10: 6., 7: 6.9}[cols]; lab = 3.4 * fs + 2; rows = -(-len(T) // cols); H = rows * (w + lab) + (rows - 1) * 4
    doc = fitz.open(); pg = doc.new_page(width=W, height=H)
    a, b = faces(F, "LibertinusSans-Regular", "LibertinusSans-Bold"); grey, blue = (.17, .17, .17), (.231, .51, .965)

    def split(name):
        """one line, or two lines broken at a space, a hyphen or a capital letter"""
        if a.text_length(name, fs) <= w:
            return [name]
        cut = [i for i in range(3, len(name) - 1) if name[i - 1] in " -" or name[i].isupper() and name[i - 1].islower()]
        best = min(cut, key=lambda i: max(a.text_length(name[:i].rstrip(), fs), a.text_length(name[i:], fs)), default=None)
        return [name] if best is None else [name[:best].rstrip(), name[best:]]
    for i, t in enumerate(T):
        x, y = i % cols * (w + gap), i // cols * (w + lab + 4); im = Image.open(f"{R}/docs/clips/{t}.jpg").convert("RGB").resize((330, 330), Image.LANCZOS); buf = io.BytesIO(); im.save(buf, "JPEG", quality=86)
        pg.insert_image(fitz.Rect(x, y, x + w, y + w), stream=buf.getvalue()); ls = split(short(t).removesuffix(' (camera)'))
        for k, (line, font, size, col) in enumerate([(l, a, fs, grey) for l in ls] + [(f"{ver[t]['bytes']}", b, fs + .5, blue)]):
            tw = fitz.TextWriter(pg.rect); tw.append((x, y + w + fs * 1.12 * (k + 1) + .6), line, font=font, fontsize=size); tw.write_text(pg, color=col)
    doc.save(f"{P}/figs/teaser.pdf", garbage=4, deflate=True)


def overview(F):
    """The benchmark in one picture: task families, a program, its fresh episodes and the score."""
    import fitz, io
    from PIL import Image
    W, H, fam = 468., 148., [("Classic control", "cartpole"), ("Fetch arm", "fetch-pick"), ("Meta-World", "mw-assembly"), ("PushT", "pusht"), ("robosuite", "rs-Stack"), ("Shadow hand", "hand-rotz"), ("Adroit hand", "adroit-hammer"), ("Humanoid H1", "h1-walk"), ("OnTimeBench", "otb-full-wire-passage"), ("RUABench", "rua-catch")]
    doc = fitz.open(); pg = doc.new_page(width=W, height=H); reg, bold, mono = faces(F, "LibertinusSans-Regular", "LibertinusSans-Bold", "LMMono10-Regular")
    ink, grey, blue, line = (.17, .17, .17), (.42, .45, .5), (.231, .51, .965), (.82, .84, .87)

    def text(x, y, s, font=reg, size=7., col=ink, mid=False):
        t = fitz.TextWriter(pg.rect); t.append((x - font.text_length(s, size) / 2 if mid else x, y), s, font=font, fontsize=size); t.write_text(pg, color=col)

    def arrow(x0, y0, x1, y1):
        d = 3.2; pg.draw_line((x0, y0), (x1, y1), color=grey, width=.9); ux, uy = (1, 0) if y0 == y1 else (0, 1)
        pg.draw_polyline([(x1 - d * ux - d * .7 * uy, y1 - d * uy - d * .7 * ux), (x1, y1), (x1 - d * ux + d * .7 * uy, y1 - d * uy + d * .7 * ux)], color=grey, width=.9)
    s, g = 31., 4.5                                          # 1: the families
    text(0, 8, "1  Choose a task", bold, 8.2); text(0, 18, f"{len(T)} tasks from ten families, or a whole set", reg, 7, grey)
    for i, (name, t) in enumerate(fam):
        x, y = i % 5 * (s + g), 26 + i // 5 * (s + 17); im = Image.open(f"{R}/docs/clips/{t}.jpg").convert("RGB").resize((300, 300), Image.LANCZOS); b = io.BytesIO(); im.save(b, "JPEG", quality=88)
        pg.insert_image(fitz.Rect(x, y, x + s, y + s), stream=b.getvalue()); text(x + s / 2, y + s + 7, name, reg, 5.3, ink, True)
    t = "mw-push"; code = rp.src(t); x0, w = 196., 132.       # 2: a program
    text(x0, 8, "2  Write a program", bold, 8.2); text(x0, 18, "one Python file, no neural network", reg, 7, grey)
    text(x0 + w / 2, 37, "observation: state or camera image", reg, 6.6, ink, True); arrow(x0 + w / 2, 41, x0 + w / 2, 53); pg.draw_rect(fitz.Rect(x0, 55, x0 + w, 88), color=line, fill=(.97, .975, .985), width=.7, radius=.06)
    n = 28; rows = [code[k:k + n] for k in range(0, len(code), n)]
    for k, r in enumerate(rows):
        text(x0 + 8, 55 + 33 / 2 + 2.4 + (k - (len(rows) - 1) / 2) * 10, r, mono, 7.8)
    arrow(x0 + w / 2, 90, x0 + w / 2, 102); text(x0 + w / 2, 111, "action, at every step", reg, 6.6, ink, True)
    x1, c, k = 352., 4.64, 25                                # 3: its episodes, one square each
    text(x1, 8, "3  Run fresh episodes", bold, 8.2); text(x1, 18, f"solved: at least 90% of {ver[t]['n']} succeed", reg, 7, grey)
    for i in range(ver[t]["n"]):
        x, y = x1 + i % k * c, 26 + i // k * c; pg.draw_rect(fitz.Rect(x, y, x + c - 1, y + c - 1), color=None, fill=blue if i < ver[t]["success"] else line, width=0)
    arrow(183, 66, 192, 66); arrow(x0 + w + 6, 71, x0 + w + 16, 71)
    text(x0, 139, "Score of the task: ", bold, 8.2); text(x0 + bold.text_length("Score of the task: ", 8.2) + 1, 139, f"{ver[t]['bytes']} bytes", bold, 10.5, blue); text(x1, 139, f"{ver[t]['success']} of {ver[t]['n']} succeed, smaller is better", reg, 7, grey)
    pg.draw_line((x0, 124), (W, 124), color=line, width=.7)
    doc.save(f"{P}/figs/overview.pdf", garbage=4, deflate=True)


def ready():
    """Nothing is built from placeholders or from results that belong to another version of a program."""
    for f in glob.glob(f"{P}/sec/*.tex") + [f"{R}/meta.py"]:
        if "@@" in open(f, encoding="utf8").read():
            print("PLACEHOLDER left in", f)
    for t in T + SUITES:
        if len(rp.src(t).encode()) != ver[t]["bytes"]:
            print("SIZE of", t, "differs from the result file:", len(rp.src(t).encode()), ver[t]["bytes"])


def compile_pdf():
    env = dict(os.environ, TECTONIC_CACHE_DIR=os.environ.get("TECTONIC_CACHE_DIR", f"{R}/media/tectonic")); os.makedirs(env["TECTONIC_CACHE_DIR"], exist_ok=True)
    r = subprocess.run(["tectonic", "-X", "compile", "--keep-intermediates", "main.tex"], capture_output=True, text=True, env=env, cwd=P, encoding="utf8", errors="replace")
    log = open(f"{P}/main.log", encoding="utf8", errors="replace").read() if os.path.exists(f"{P}/main.log") else ""
    print("\n".join(l for l in (r.stdout + r.stderr).splitlines() if "error" in l.lower() or "undefined" in l.lower())[-1500:]); print("overfull boxes:", log.count("Overfull \\hbox"), " undefined:", log.count("undefined"))
    for l in log.splitlines():
        if l.startswith("Overfull \\hbox"):
            print("  ", l[:120])
    if r.returncode == 0:
        shutil.move(f"{P}/main.pdf", f"{P}/policy-golf.pdf")
        z = zipfile.ZipFile(f"{P}/arxiv-source.zip", "w", zipfile.ZIP_DEFLATED)
        for f in ["main.tex", "main.bbl", "main.bib", "agenticlearning-xelatex.sty", "00README.json"] + [os.path.relpath(x, P) for x in sorted(glob.glob(f"{P}/sec/*.tex") + glob.glob(f"{P}/gen/*.tex") + glob.glob(f"{P}/figs/*"))]:
            z.write(f"{P}/{f}", f.replace("\\", "/"))
        z.close()
    for ext in ("aux", "log", "out", "blg", "bbl"):
        if os.path.exists(f"{P}/main.{ext}"):
            os.remove(f"{P}/main.{ext}")
    return r.returncode == 0 and os.path.getsize(f"{P}/policy-golf.pdf")


if __name__ == "__main__":
    os.makedirs(f"{P}/gen", exist_ok=True); os.makedirs(f"{P}/figs", exist_ok=True)
    for f in glob.glob(f"{P}/gen/*.tex"):
        os.remove(f)                                       # nothing from an older build stays behind
    ready(); m = macros(); tables(); figs()
    print({k: m[k] for k in ("NTasks", "TotalBytes", "NPerfect", "NSolved", "NAbove", "NPublished", "NTies", "NShorter", "MTtenShared", "OtShared", "BoardTasks", "BoardOpen")})
    if "--no-pdf" not in sys.argv:
        print("pdf bytes:", compile_pdf())
