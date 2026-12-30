"""Post-hoc control for the extra attempt. Reuse the stale pose once."""

from run import Bench, trial, cfg, Path, json

if __name__ == "__main__":
    w = Bench()
    try:
        rows = [
            trial(w, seed, case, "repeat")
            for seed in range(cfg["first_seed"], cfg["first_seed"] + cfg["count"])
            for case in ("shift", "jam")
        ]
        Path("results/repeat.json").write_text(json.dumps(rows, indent=2))
        for case in ("shift", "jam"):
            print(case, sum(r["success"] for r in rows if r["case"] == case))
    finally:
        w.cam.close()
