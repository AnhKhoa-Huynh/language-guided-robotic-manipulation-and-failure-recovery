import csv
import matplotlib.pyplot as plt
from run import cfg, json, Path, np


def wilson(k, n):
    z = 1.96
    p = k / n
    center = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return np.array([center - half, center + half])


rows = sum(
    [
        json.loads(Path(f"results/{i}.json").read_text())
        for i in range(cfg["first_seed"], cfg["first_seed"] + cfg["count"])
    ],
    [],
)
assert (
    len({(r["seed"], r["case"], r["policy"]) for r in rows})
    == len(rows)
    == cfg["count"] * 15
)
with open("results/trials.csv", "w") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0])[:13], extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
for j, p in enumerate(cfg["policies"]):
    allp = [r for r in rows if r["policy"] == p]
    rr = [r for r in allp if r["case"] != "ambiguous"]
    print(
        p,
        sum(r["success"] for r in rr),
        sum(r["wrong"] for r in allp),
        sum(r["clarify"] for r in allp),
    )
    left = 0
    for status, color in zip(
        ["complete", "unverified miss", "miss", "ik", "clarify"],
        ["#007e78", "#e59937", "#ce594d", "#573580", "#a5b2bd"],
    ):
        n = sum(r["status"] == status for r in allp)
        axes[0].barh(j, n, left=left, color=color, label=status if not j else None)
        if n:
            axes[0].text(
                left + n / 2,
                j,
                str(n),
                ha="center",
                va="center",
                color="white",
                weight="bold",
            )
        left += n
    for i, c in enumerate(["shift", "jam"]):
        rs = [r for r in rr if r["case"] == c]
        k = sum(r["recovered"] for r in rs)
        t = [r["seconds"] for r in rs]
        print(
            c,
            k,
            wilson(k, len(rs)),
            np.mean(t),
            np.std(t, ddof=1),
            np.mean([r["attempts"] for r in rs]),
        )
        x = k / len(rs)
        axes[1].errorbar(
            x,
            j + i * 0.24 - 0.12,
            xerr=abs(wilson(k, len(rs)) - x)[:, None],
            fmt="o",
            capsize=4,
            color=["#007e78", "#ce594d"][i],
            label=c if not j else None,
        )
for a, title in zip(
    axes, ["Outcomes  /  trials", "Recovered after first miss  /  fraction"]
):
    a.set_yticks(range(3), cfg["policies"])
    a.set_title(title, loc="left", pad=16)
    a.spines[["right", "top"]].set_visible(False)
    a.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.13),
        ncol=3,
        frameon=False,
        fontsize=8,
    )
axes[1].set_xlim(-0.05, 1.05)
fig.savefig("media/outcomes.png", dpi=180)
err = sum([r["errors_mm"] for r in rows], [])
print(
    len(err),
    sum(len(r["observations"]) for r in rows),
    np.mean(err),
    np.percentile(err, 95),
    max(err),
)

paired = []
for seed in sorted({r["seed"] for r in rows}):
    delta = sum(
        (1 if r["policy"] == "adaptive" else -1) * r["success"]
        for r in rows
        if r["seed"] == seed and r["policy"] != "verify" and r["case"] != "ambiguous"
    )
    paired.append(delta / 4)
print("Paired gain and sample SD", np.mean(paired), np.std(paired, ddof=1))

for name in ["language", "revised"]:
    record = Path(f"results/{name}.json")
    if record.exists():
        scores = json.loads(record.read_text())
        print(
            name,
            "correct predictions by class",
            [sum(r["llm"] == r["label"] == c for r in scores) for c in "ABC"],
        )

repeat = Path("results/repeat.json")
if repeat.exists():
    extra = json.loads(repeat.read_text())
    assert len(extra) == 2 * cfg["count"]
    for r in extra:
        match = next(
            t
            for t in rows
            if t["seed"] == r["seed"]
            and t["case"] == r["case"]
            and t["policy"] == "adaptive"
        )
        assert r["observations"][:2] == match["observations"][:2]
        assert r["actions"][0][1:] == r["actions"][1][1:]
    for case in ["jam", "shift"]:
        print(
            case,
            "repeat completions",
            sum(r["success"] for r in extra if r["case"] == case),
        )
