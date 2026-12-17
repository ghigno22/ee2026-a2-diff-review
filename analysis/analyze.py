"""Analysis of Experiment 2 (unified vs side-by-side diff).

Usage:  python3 analysis/analyze.py data/participants.csv data/trials.csv

Writes to results/:
  participants_summary.txt        who took part (counts per track, group, background)
  descriptives.csv                five-number summary + mean + SD per condition (per-participant values)
  tests.txt                       paired t-tests with Cohen's d (H1-H4), preference counts, ratings
  fig_accuracy.png, fig_time.png, fig_location.png, fig_ratings.png, fig_ecdf_time.png

Analysis decisions (reported in the paper):
  * only runs with mode == "live" are analysed (pilot/test runs excluded)
  * unit of analysis = participant: for each participant and layout we compute
      accuracy  = % correct decisions (8 tasks per layout)
      detection = % of the 4 modifications with an unintended change that were rejected AND located
      time      = median response time (s) of the CORRECT decisions only
  * participants whose median response time over the 16 tasks is below 2 s are excluded as non-compliant:
    reading a request and a five-line modification in less than 2 s is not possible, and these participants
    answered at chance level (run with --all to analyse everybody, as a sensitivity check)
  * response times longer than 120 s are treated as interruptions and excluded from the time analysis
  * paired (dependent) t-test, two-tailed, alpha = 0.05 (Lecture 9), effect size Cohen's d for paired data
    d = mean(differences) / SD(differences)
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

MAX_RT_S = 120
MIN_MEDIAN_RT_S = 2.0
LAYOUTS = ["unified", "sbs"]
NAMES = {"unified": "Unified", "sbs": "Side-by-side"}
OUT = Path("results")
ALL = "--all" in sys.argv
if ALL:
    OUT = Path("results_all")


def five(x):
    x = pd.Series(x).dropna()
    return dict(n=len(x), min=x.min(), q1=x.quantile(.25), median=x.median(), q3=x.quantile(.75), max=x.max(),
                mean=x.mean(), sd=x.std(ddof=1))


def paired_test(df, col, label, lines):
    """df: one row per participant with columns <col>_unified and <col>_sbs."""
    d = df[[f"{col}_unified", f"{col}_sbs"]].dropna()
    if len(d) < 3:
        lines.append(f"{label}: not enough participants (n={len(d)})")
        return
    diff = d[f"{col}_sbs"] - d[f"{col}_unified"]
    t, p = stats.ttest_rel(d[f"{col}_sbs"], d[f"{col}_unified"])
    sd = diff.std(ddof=1)
    dz = diff.mean() / sd if sd > 0 else float("nan")
    lines.append(f"{label}: n={len(d)}, mean unified={d[f'{col}_unified'].mean():.2f}, mean side-by-side="
                 f"{d[f'{col}_sbs'].mean():.2f}, mean difference (sbs - unified)={diff.mean():.2f}, "
                 f"t({len(d) - 1})={t:.2f}, p={p:.3f}, Cohen's d={dz:.2f}"
                 + ("  -> significant" if p < 0.05 else "  -> not significant"))


def main(p_path, t_path):
    OUT.mkdir(exist_ok=True)
    P = pd.read_csv(p_path)
    T = pd.read_csv(t_path)
    P = P[P["mode"] == "live"].copy()
    T = T[(T["mode"] == "live") & T["participant_id"].isin(P["participant_id"])].copy()
    # keep only participants who completed all 16 tasks
    complete = T.groupby("participant_id").size()
    keep = complete[complete == 16].index
    P, T = P[P.participant_id.isin(keep)], T[T.participant_id.isin(keep)]
    T["rt_s"] = T["rt_ms"] / 1000
    med = T.groupby("participant_id")["rt_s"].median()
    acc = T.groupby("participant_id")["is_correct"].mean()
    rushed = med[med < MIN_MEDIAN_RT_S].index
    excl_note = (f"Participants with median response time < {MIN_MEDIAN_RT_S} s: {len(rushed)} "
                 f"(median RT {med[rushed].min():.2f}-{med[rushed].max():.2f} s, accuracy "
                 f"{100 * acc[rushed].min():.0f}-{100 * acc[rushed].max():.0f}%; "
                 f"tracks: {P.set_index('participant_id').loc[rushed, 'track'].value_counts().to_dict()})"
                 if len(rushed) else "No participant below the response-time threshold.")
    OUT.mkdir(exist_ok=True)
    fig, ax = plt.subplots(figsize=(6, 4))
    trk = T.groupby("participant_id")["track"].first()
    for tr, mk, colr in [("code", "o", "#1f77b4"), ("text", "^", "#d62728")]:
        ids = trk[trk == tr].index
        ax.scatter(med[ids], 100 * acc[ids], marker=mk, color=colr, s=40, label=f"{tr} track", zorder=3)
    ax.axvline(MIN_MEDIAN_RT_S, color="#555", ls="--", lw=1)
    ax.axhline(50, color="#aaa", ls=":", lw=1)
    ax.text(MIN_MEDIAN_RT_S * 1.05, 35, f"exclusion threshold ({MIN_MEDIAN_RT_S:g} s)", fontsize=9, color="#555")
    ax.text(0.32, 51.5, "chance level", fontsize=9, color="#888")
    ax.set_xscale("log"); ax.set_xlabel("Median response time over the 16 tasks (s, log scale)")
    ax.set_ylabel("Correct decisions (%)"); ax.set_ylim(25, 103); ax.grid(alpha=.3); ax.legend(loc="lower right")
    ax.set_title("Participants: speed vs accuracy")
    fig.tight_layout(); fig.savefig(OUT / "fig_exclusion.png", dpi=160)
    if not ALL and len(rushed):
        P, T = P[~P.participant_id.isin(rushed)], T[~T.participant_id.isin(rushed)]
        excl_note += " -> EXCLUDED"

    # ------------------------------------------------------------------ participants
    s = [excl_note, f"Participants analysed: {len(P)}"]
    for col in ["track", "version", "block_order", "age_group", "gender", "occupation",
                "programming_experience", "diff_familiarity", "preferred_layout", "easier_layout"]:
        if col in P:
            s.append(f"\n{col}:\n" + P[col].value_counts().to_string())
    P["group"] = P["version"] + " / " + P["block_order"]
    s.append("\nGroups (version / block order) x track:\n" + pd.crosstab(P["group"], P["track"]).to_string())
    s.append(f"\nSession duration (min): median {P['total_seconds'].median() / 60:.1f}, "
             f"min {P['total_seconds'].min() / 60:.1f}, max {P['total_seconds'].max() / 60:.1f}")
    long_rt = (T["rt_s"] > MAX_RT_S).sum()
    s.append(f"\nResponse times > {MAX_RT_S} s excluded from time analysis: {long_rt} of {len(T)}")
    (OUT / "participants_summary.txt").write_text("\n".join(s))

    # ------------------------------------------------------------------ per-participant measures
    rows = []
    for (pid, lay), g in T.groupby(["participant_id", "layout"]):
        bad = g[g["expected_answer"] == "No"]
        ok_rt = g[(g["is_correct"] == 1) & (g["rt_s"] <= MAX_RT_S)]["rt_s"]
        r = dict(participant_id=pid, layout=lay, track=g["track"].iloc[0],
                 accuracy=100 * g["is_correct"].mean(),
                 detection=100 * bad["detected"].astype(float).mean(),
                 time=ok_rt.median() if len(ok_rt) else np.nan)
        for loc in ["adjacent", "distant"]:
            b = bad[bad["kind"] == loc]
            r[f"detection_{loc}"] = 100 * b["detected"].astype(float).mean()
        rows.append(r)
    M = pd.DataFrame(rows)
    W = M.pivot(index="participant_id", columns="layout",
                values=["accuracy", "detection", "time", "detection_adjacent", "detection_distant"])
    W.columns = [f"{a}_{b}" for a, b in W.columns]
    W = W.join(P.set_index("participant_id")[["track"]])
    for lay in LAYOUTS:   # location effect per layout: distant minus adjacent
        W[f"locgap_{lay}"] = W[f"detection_distant_{lay}"] - W[f"detection_adjacent_{lay}"]
    W.to_csv(OUT / "per_participant.csv")

    # ------------------------------------------------------------------ descriptives
    D = []
    for measure, unit in [("accuracy", "%"), ("detection", "%"), ("time", "s")]:
        for track in ["all", "code", "text"]:
            sub = M if track == "all" else M[M["track"] == track]
            for lay in LAYOUTS:
                D.append(dict(measure=f"{measure} ({unit})", track=track, layout=NAMES[lay],
                              **five(sub[sub["layout"] == lay][measure])))
    for loc in ["adjacent", "distant"]:
        for lay in LAYOUTS:
            D.append(dict(measure=f"detection {loc} (%)", track="all", layout=NAMES[lay],
                          **five(M[M["layout"] == lay][f"detection_{loc}"])))
    for q in ["ease", "confidence", "effort"]:
        for lay in LAYOUTS:
            if f"{lay}_{q}" in P:
                D.append(dict(measure=f"rating {q} (1-5)", track="all", layout=NAMES[lay], **five(P[f"{lay}_{q}"])))
    pd.DataFrame(D).round(2).to_csv(OUT / "descriptives.csv", index=False)

    # ------------------------------------------------------------------ tests
    L = ["Paired t-tests, two-tailed, alpha = 0.05; difference = side-by-side minus unified.", ""]
    for track in ["all", "code", "text"]:
        sub = W if track == "all" else W[W["track"] == track]
        L.append(f"== Track: {track} (n={len(sub)})")
        paired_test(sub, "accuracy", "H1 accuracy (% correct)", L)
        paired_test(sub, "detection", "Detection (% located)", L)
        paired_test(sub, "time", "H2 time of correct decisions (s, median per participant)", L)
        L.append("")
    paired_test(W, "locgap", "H3 location gap (distant - adjacent detection, %) compared between layouts", L)
    L.append("")
    for q in ["ease", "confidence", "effort"]:
        if f"unified_{q}" in P:
            Q = P.set_index("participant_id")[[f"unified_{q}", f"sbs_{q}"]]
            Q.columns = [f"{q}_unified", f"{q}_sbs"]
            paired_test(Q, q, f"Rating {q} (1-5, ordinal: exploratory)", L)
    L.append("\nPreferred layout:\n" + P["preferred_layout"].value_counts().to_string())
    L.append("\nEasier layout:\n" + P["easier_layout"].value_counts().to_string())
    L.append("\nAccuracy per scenario (all participants):\n"
             + T.groupby(["scenario_id", "kind"])["is_correct"].mean().round(2).to_string())
    (OUT / "tests.txt").write_text("\n".join(L))

    # ------------------------------------------------------------------ figures
    def paired_plot(ax, col, ylabel, title):
        for _, r in W.iterrows():
            ax.plot([0, 1], [r[f"{col}_unified"], r[f"{col}_sbs"]], color="#999", alpha=.4, lw=1)
        data = [W[f"{col}_unified"].dropna(), W[f"{col}_sbs"].dropna()]
        ax.boxplot(data, positions=[0, 1], widths=.35, tick_labels=[NAMES[l] for l in LAYOUTS])
        for k, lay in enumerate(LAYOUTS):
            for tr, mk, colr in [("code", "o", "#1f77b4"), ("text", "^", "#d62728")]:
                y = W[W["track"] == tr][f"{col}_{lay}"]
                ax.scatter(np.full(len(y), k) + np.random.uniform(-.06, .06, len(y)), y, s=22, marker=mk,
                           color=colr, label=f"{tr} track" if k == 0 else None, alpha=.85, zorder=3)
        ax.set_ylabel(ylabel); ax.set_title(title); ax.grid(axis="y", alpha=.3)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    paired_plot(axes[0], "accuracy", "Correct decisions (%)", "Decision accuracy per participant")
    paired_plot(axes[1], "detection", "Unintended changes located (%)", "Detection per participant")
    axes[0].legend(loc="center left")
    fig.tight_layout(); fig.savefig(OUT / "fig_accuracy.png", dpi=160)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    paired_plot(axes[0], "time", "Median time of correct decisions (s)", "Response time per participant")
    axes[0].legend(loc="upper left")
    for lay in LAYOUTS:
        v = np.sort(T[(T.layout == lay) & (T.is_correct == 1) & (T.rt_s <= MAX_RT_S)]["rt_s"])
        axes[1].step(v, np.arange(1, len(v) + 1) / len(v), where="post", label=NAMES[lay])
    axes[1].set_xlabel("Response time of correct decisions (s)"); axes[1].set_ylabel("Cumulative proportion of tasks")
    axes[1].set_title("ECDF of all correct decisions"); axes[1].legend(loc="lower right"); axes[1].grid(alpha=.3)
    fig.tight_layout(); fig.savefig(OUT / "fig_time.png", dpi=160)

    fig, ax = plt.subplots(figsize=(6, 4.2))
    x = np.arange(2)
    for k, lay in enumerate(LAYOUTS):
        means = [M[M.layout == lay][f"detection_{loc}"].mean() for loc in ["adjacent", "distant"]]
        ax.bar(x + (k - .5) * .35, means, .35, label=NAMES[lay])
    ax.set_xticks(x, ["Adjacent", "Distant"]); ax.set_xlabel("Location of the unintended change")
    ax.set_ylabel("Mean detection (%)"); ax.set_ylim(0, 110); ax.legend(loc="upper center", ncol=2); ax.grid(axis="y", alpha=.3)
    ax.set_title("Detection by location and layout")
    fig.tight_layout(); fig.savefig(OUT / "fig_location.png", dpi=160)

    fig, ax = plt.subplots(figsize=(7, 4))
    qs = [q for q in ["ease", "confidence", "effort"] if f"unified_{q}" in P]
    data, pos, labels = [], [], []
    for i, q in enumerate(qs):
        for k, lay in enumerate(LAYOUTS):
            data.append(P[f"{lay}_{q}"].dropna()); pos.append(i * 3 + k); labels.append(f"{q}\n{NAMES[lay]}")
    if data:
        ax.boxplot(data, positions=pos, tick_labels=labels)
    ax.set_ylabel("Rating (1-5)"); ax.set_title("Ratings after each part"); ax.grid(axis="y", alpha=.3)
    fig.tight_layout(); fig.savefig(OUT / "fig_ratings.png", dpi=160)

    fig, ax = plt.subplots(figsize=(6, 4.2))
    for lay in LAYOUTS:
        v = np.sort(T[(T.layout == lay) & (T.is_correct == 1) & (T.rt_s <= MAX_RT_S)]["rt_s"])
        ax.step(v, np.arange(1, len(v) + 1) / len(v), where="post", label=NAMES[lay])
    ax.set_xlabel("Response time of correct decisions (s)"); ax.set_ylabel("Cumulative proportion of tasks")
    ax.set_title("ECDF of response times"); ax.legend(); ax.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(OUT / "fig_ecdf_time.png", dpi=160)

    print((OUT / "participants_summary.txt").read_text()[:600])
    print((OUT / "tests.txt").read_text()[:2500])


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(args[0] if len(args) > 0 else "data/participants.csv",
         args[1] if len(args) > 1 else "data/trials.csv")
