"""Independent checks against the committed raw records and decoded films."""

import json, subprocess
from pathlib import Path
from run import mapping, pads, np, near, colors, cfg

for seed in range(cfg["first_seed"], cfg["first_seed"] + cfg["count"]):
    rows = json.loads(Path(f"results/{seed}.json").read_text())
    for row in rows:
        if row["code"] == "C":
            assert not row["actions"] and row["clarify"]
            continue
        ok = all(
            near(np.array(row["final"][c][:2]), pads[p])
            and abs(row["final"][c][2] - 0.02) < 0.005
            for c, p in mapping(row["code"]).items()
        )
        assert row["success"] == ok
        assert len(row["actions"]) == row["attempts"]
        assert row["steps"] == round(500 * row["seconds"])
    for case in cfg["conditions"]:
        matched = [x for x in rows if x["case"] == case]
        assert len(matched) == 3 and all(
            x["observations"][0] == matched[0]["observations"][0] for x in matched
        )

shots = json.loads(Path("shots.json").read_text())
shots["comparison"] = shots["replan"]
for name, (seed, c, p, *_) in shots.items():
    log = next(
        r
        for r in json.loads(Path(f"results/{seed}.json").read_text())
        if r["case"] == c and r["policy"] == p
    )
    data = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-count_frames",
                "-show_streams",
                "-of",
                "json",
                f"media/{name}.mp4",
            ]
        )
    )
    (stream,) = data["streams"]
    frames = int(stream["nb_read_frames"])
    assert frames == (log["steps"] // 20 + 1) // 2
    assert stream["codec_name"] == "h264" and stream["r_frame_rate"] == "25/1"
    assert (
        stream["width"] == (1920 if name == "comparison" else 960)
        and stream["height"] == 540
    )
    print(name, frames, stream["duration"])
