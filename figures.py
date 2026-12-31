"""Draw the two figures of the report from the result files, in English and in Chinese.

    python figures.py   -> assets/bytes_per_task.png, assets/size_vs_success.png and the same with .zh.png

Needs matplotlib. Every number comes from results/verified.json and results/frontier.json."""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import meta

R = os.path.dirname(os.path.abspath(__file__))
J = lambda n: json.load(open(f"{R}/results/{n}.json", encoding="utf8"))
ver, fro = J("verified"), J("frontier")
INK, INK2, GRID, AXIS, MAIN, OTHER = "#11221b", "#56685e", "#e3e9e4", "#a9b8af", "#176046", "#bccbc2"        # the colours of the site
plt.rcParams.update({"font.family": ["Segoe UI", "Microsoft YaHei", "DejaVu Sans"], "font.size": 11, "text.color": INK, "axes.edgecolor": AXIS,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.labelcolor": INK2, "savefig.facecolor": "white", "axes.unicode_minus": False})
SHORT = {"en": {"pusht": "PushT, block pose given", "pusht-pixels": "PushT, 96x96 image only", "hand-rotz": "Shadow hand, rotate block", "pendulum": "Pendulum swing-up"},
         "zh": {"pusht": "PushT，给方块位姿", "pusht-pixels": "PushT，只给 96×96 图像", "hand-rotz": "灵巧手 手内旋转"}}
PREFIX = {"en": {"metaworld": "Meta-World ", "robosuite": "robosuite "}, "zh": {"metaworld": "Meta-World ", "robosuite": "robosuite ", "fetch": "Fetch "}}
TXT = {"en": dict(col="success on fresh episodes", x="size of the whole program, bytes",
                  title="{n} tasks, {total:,} bytes of Python in total, no neural network",
                  sub="Smallest program found for each task. Success is measured on 500 episodes that the program was not developed on.",
                  y="success, %", title2="Success of successively larger programs for the same task",
                  sub2="Dark bar and bold size: the entry in the main table. Light bars: other programs kept on the way. Each bar is the same 500 fresh episodes."),
       "zh": dict(col="全新题目上的成功率", x="整个程序的大小（字节）",
                  title="{n} 个任务，Python 代码一共 {total:,} 字节，没有神经网络",
                  sub="每个任务找到的最小程序。成功率是在程序开发时没用过的 500 局题目上测的。",
                  y="成功率 %", title2="同一个任务里，程序逐步变大时的成功率",
                  sub2="深色柱和加粗的字节数：主表里的那个程序。浅色柱：一路上留下的其他程序。每根柱子都是同样的 500 局新题。")}


def name(t, lang):
    return SHORT[lang].get(t, PREFIX[lang].get(meta.TASKS[t][0], "") + meta.TASKS[t][1 if lang == "en" else 2])


def pct(x):
    return f"{100 * x:.1f}%".replace(".0%", "%")


def bytes_per_task(lang, path=None, title=True):
    """All tasks from the smallest program to the largest, in three columns with one common scale."""
    tx = TXT[lang]
    ts = sorted((t for t in meta.TASKS if t in ver and meta.TASKS[t][0] != "suite"), key=lambda t: (ver[t]["bytes"], t))
    n = len(ts); cols = 3 if n > 40 else 1; rows = -(-n // cols)
    W, H = (15.5, 0.262 * rows + 1.75) if cols == 3 else (10, 0.36 * n + 2.0)          # inches
    fs = 9.6 if cols == 3 else 11; top = max(ver[t]["bytes"] for t in ts); right = top * 1.42
    fig = plt.figure(figsize=(W, H), dpi=200)
    for c in range(cols):
        part = ts[c * rows:(c + 1) * rows]; w = 1 / cols
        ax = fig.add_axes([c * w + w * .455, .5 / H, w * .525, 1 - 1.62 / H])
        ax.set_xlim(0, right); ax.set_ylim(rows - 0.4, -0.6)
        for x in range(0, top + 1, 200):
            ax.plot([x, x], [-.6, rows - .4], color=GRID, lw=0.8, zorder=0)
        ax.text(right, -1.1, tx["col"], ha="right", va="center", fontsize=8.8, color=INK2)
        for i, t in enumerate(part):
            v = ver[t]
            ax.barh(i, v["bytes"], height=0.6, color=MAIN, zorder=2, lw=0)
            ax.text(v["bytes"] + top * 0.018, i, f"{v['bytes']} B", va="center", ha="left", fontsize=fs, fontweight="bold", color=INK, zorder=3, bbox=dict(fc="white", ec="none", pad=.8))
            ax.text(right, i, pct(v["rate"]), va="center", ha="right", fontsize=fs, color=INK)
            ax.text(-top * 0.022, i, name(t, lang), va="center", ha="right", fontsize=fs, color=INK)
        ax.set_yticks([]); ax.set_xticks(range(0, top + 1, 200)); ax.tick_params(length=0, labelsize=8.8)
        if c == cols // 2:
            ax.set_xlabel(tx["x"])
        for q in ("top", "right", "left", "bottom"):
            ax.spines[q].set_visible(False)
    total = sum(ver[t]["bytes"] for t in ts)
    if title:
        fig.text(0.02, 1 - 0.34 / H, tx["title"].format(n=n, total=total), fontsize=15, fontweight="bold", va="center")
        fig.text(0.02, 1 - 0.66 / H, tx["sub"], fontsize=10, color=INK2, va="center")
    fig.savefig(path or f"{R}/assets/bytes_per_task{'' if lang == 'en' else '.zh'}.png")
    plt.close(fig)


def size_vs_success(lang, path=None, title=True):
    tx = TXT[lang]
    order = ["fetch-reach", "fetch-push", "fetch-pick", "fetch-slide", "mw-drawer-close", "mw-peg-insert-side", "pusht", "hand-rotz"]
    order = [t for t in order if t in fro and t in ver]
    cols = 4; rows = -(-len(order) // cols)
    H = 2.9 * rows + 1.25
    fig, axes = plt.subplots(rows, cols, figsize=(12, H), dpi=200, sharey=True, squeeze=False)
    for ax, t in zip(axes.ravel(), order):
        pts = sorted({(x["bytes"], x["rate"], False) for x in fro[t]} | {(ver[t]["bytes"], ver[t]["rate"], True)})
        for i, (b, r, main) in enumerate(pts):
            ax.bar(i, 100 * r, width=0.62, color=MAIN if main else OTHER, lw=0, zorder=2)
            ax.text(i, 100 * r + 2.5, pct(r), ha="center", va="bottom", fontsize=9.5 if len(pts) < 7 else 8.5, color=INK, fontweight="bold" if main else "normal")
        ax.set_xticks(range(len(pts))); ax.set_xticklabels([f"{b} B" for b, _, _ in pts], fontsize=9.5 if len(pts) < 7 else 8.5)
        for lab, (_, _, main) in zip(ax.get_xticklabels(), pts):
            if main:
                lab.set_fontweight("bold"); lab.set_color(INK)
        ax.set_ylim(0, 118); ax.set_yticks([0, 50, 100]); ax.set_xlim(-0.6, len(pts) - 0.4)
        ax.set_title(name(t, lang), fontsize=11.5, loc="left", color=INK, pad=6)
        ax.grid(axis="y", color=GRID, lw=0.8, zorder=0); ax.tick_params(length=0)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
    for ax in axes.ravel()[len(order):]:
        ax.set_visible(False)
    for ax in axes[:, 0]:
        ax.set_ylabel(tx["y"])
    if title:
        fig.text(0.03, 1 - 0.36 / H, tx["title2"], fontsize=15, fontweight="bold", va="center")
        fig.text(0.03, 1 - 0.72 / H, tx["sub2"], fontsize=10, color=INK2, va="center")
    fig.tight_layout(rect=(0.015, 0, 1, 1 - (1.0 if title else 0.1) / H), h_pad=2.4)
    fig.savefig(path or f"{R}/assets/size_vs_success{'' if lang == 'en' else '.zh'}.png")
    plt.close(fig)


if __name__ == "__main__":
    os.makedirs(f"{R}/assets", exist_ok=True)
    for lang in ("en", "zh"):
        bytes_per_task(lang); size_vs_success(lang)
    print("wrote assets/bytes_per_task(.zh).png and assets/size_vs_success(.zh).png")
