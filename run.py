import json, sys
from goals import test, rules, local
from world import Bench, pads, colors, np, Path

cfg = json.loads(Path("config.json").read_text())


def mapping(code):
    return dict(zip(colors, list(pads) if code == "A" else list(pads)[::-1]))


def near(x, y):
    return np.linalg.norm(x - y) < cfg["threshold"]


def plan(obs, goal):
    # Ground a transfer only with visible objects, free pad and empty hand at rest.
    if obs.keys() != colors.keys():
        return []
    occupied = {p for p, t in pads.items() if any(near(x, t) for x in obs.values())}
    actions = []
    for c, p in goal.items():
        if near(obs[c], pads[p]):
            continue
        if p in occupied:
            return []
        actions.append((c, obs[c], p))
        occupied.add(p)
    return actions


def trial(w, seed, case, policy, record=False, command=None):
    i = 8 + seed % 4 if case == "ambiguous" else seed % 8
    s, label = test[i]
    code = rules(s)
    if command:
        s, code = command
        label = rules(s)
        if code != label:
            code = "C"
    w.reset(seed, case == "reversed", record)
    errors = []
    trace = []

    def truth(c):
        return w.d.body(c).xpos.copy()

    def see():
        obs = w.observe()
        errors.extend(
            float(np.linalg.norm(x - truth(c)[:2]) * 1000) for c, x in obs.items()
        )
        trace.append({c: x.tolist() for c, x in obs.items()})
        return obs

    obs = see()
    actions = plan(obs, mapping(code)) if code in ("A", "B") else []
    if case == "shift":
        # One external relocation before actuation, away from the snapshot.
        w.d.qpos[9] += 0.095 if w.d.qpos[9] < 0.445 else -0.095
        w.step(150)
    attempts = 0
    fault = ""
    wrong = 0
    events = []
    while actions and attempts < cfg["budget"]:
        c, x, p = actions.pop(0)
        if not (0.28 < x[0] < 0.57 and abs(x[1]) < 0.31):
            fault = "workspace"
            break
        attempts += 1
        wrong += int(label == "C" or mapping(label)[c] != p)
        events.append([round(w.d.time, 3), c, x.tolist(), p])
        try:
            w.transfer(x, pads[p], case == "jam" and attempts == 1)
        except ValueError:
            fault = "ik"
            break
        if policy != "open":
            obs = see()
            if len(obs) != 2:
                fault = "vision"
                break
            if not near(obs[c], pads[p]):
                fault = "miss"
                if policy == "repeat" and attempts == 1:
                    actions.insert(0, (c, x, p))
                if policy == "verify":
                    break
            if policy == "adaptive":
                actions = plan(obs, mapping(code))
    ask = code == "C"
    done = label != "C" and all(
        near(truth(c)[:2], pads[p]) and abs(truth(c)[2] - 0.02) < 0.005
        for c, p in mapping(label).items()
    )
    return dict(
        seed=seed,
        case=case,
        policy=policy,
        instruction=s,
        code=code,
        attempts=attempts,
        wrong=wrong,
        clarify=ask,
        success=bool(done),
        recovered=bool(done and fault == "miss"),
        status=(
            "clarify"
            if ask
            else (
                "complete"
                if done
                else fault or ("vision" if len(obs) < 2 else "unverified miss")
            )
        ),
        seconds=round(w.d.time, 3),
        steps=round(w.d.time * 500),
        errors_mm=errors,
        observations=trace,
        actions=events,
        final={c: truth(c).tolist() for c in colors},
    )


def main():
    args = sys.argv[1:]
    if not args or not (
        (args[0] == "batch" and len(args) in [1, 3])
        or (args[0] == "command" and len(args) in [2, 3])
        or (
            len(args) == 3
            and args[0].isdigit()
            and args[1] in cfg["conditions"]
            and args[2] in cfg["policies"]
        )
    ):
        sys.exit(
            "Usage: python run.py batch [worker total] | command 'instruction' [model.gguf] | SEED CONDITION POLICY"
        )
    w = Bench()
    try:
        if sys.argv[1] == "batch":
            for seed in range(cfg["first_seed"], cfg["first_seed"] + cfg["count"]):
                if len(sys.argv) > 2 and seed % int(sys.argv[3]) != int(sys.argv[2]):
                    continue
                file = Path(f"results/{seed}.json")
                if file.exists():
                    continue
                rows = [
                    trial(w, seed, c, p)
                    for c in cfg["conditions"]
                    for p in cfg["policies"]
                ]
                file.with_suffix(".tmp").write_text(json.dumps(rows, indent=2))
                file.with_suffix(".tmp").replace(file)
                print(seed, flush=True)
        elif sys.argv[1] == "command":
            s = sys.argv[2]
            pred = local(sys.argv[3])(s) if len(sys.argv) > 3 else rules(s)
            print("proposal", pred)
            if pred == "C" or pred != rules(s):
                print("Which cube should go north and which should go south?")
            print(
                json.dumps(
                    trial(w, 42, "nominal", "adaptive", command=(s, pred)), indent=2
                )
            )
        else:
            seed, c, p = sys.argv[1:]
            print(json.dumps(trial(w, int(seed), c, p), indent=2))
    finally:
        w.cam.close()


if __name__ == "__main__":
    main()
