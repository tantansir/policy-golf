"""Record a few PushT episodes of the two PushT programs for the replay on the page (true poses are stored only for drawing).
python record.py -> docs/replays.json"""
import json, os, sys, warnings
import numpy as np
warnings.filterwarnings("ignore"); sys.dont_write_bytecode = True
import common
R = os.path.dirname(os.path.abspath(__file__))
final = json.load(open(f"{R}/results/final.json"))
import gymnasium as gym, gym_pusht
out = {}
for task in ("pusht", "pusht-pixels"):
    eps = []
    for seed in range(300000, 300008):
        play = common.load(f"{R}/{final[task]}")
        env = gym.make("gym_pusht/PushT-v0", obs_type="state" if task == "pusht" else "pixels_agent_pos")
        o, _ = env.reset(seed=seed); u = env.unwrapped
        st = lambda: [round(float(v), 1) for v in (*u.agent.position, *u.block.position)] + [round(float(u.block.angle), 3)]
        path = [st()]
        for t in range(300):
            o, r, term, trunc, info = env.step(np.clip(np.asarray(play(o), np.float32), 0, 512))
            path.append(st())
            if term or trunc:
                break
        eps.append(dict(seed=seed, ok=bool(term), path=path)); env.close()
    out[task] = eps
    print(task, [(e["seed"], e["ok"], len(e["path"]) - 1) for e in eps])
json.dump(out, open(f"{R}/docs/replays.json", "w"), separators=(",", ":"))
print("docs/replays.json", os.path.getsize(f"{R}/docs/replays.json"), "bytes")
