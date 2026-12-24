"""Consistency checks for S1 Raw Data of Ongaro et al., PLoS ONE 12: e0187441 (2017).

Reads s1_raw_data.csv (the transcription of pone.0187441.s003.mat) and compares the values'
summaries with what the paper prints.  Items 1 and 2 use the generator; the rest need none.
Writes figure_comparison.csv (Fig 5 table compared with the file).
Run:  python checks.py
"""

import csv
import glob
import math
import re
from pathlib import Path

import numpy as np

from replay import generate, matlab_randn, standardise, VELOCITY, PATH, DRAG, PATH_START

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "s1_raw_data.csv", encoding="utf-8")))
D = {}
for r in rows:
    D.setdefault(r["variable"], []).append(float(r["value"]))
D = {k: np.array(v) for k, v in D.items()}
L = {"100": 0.1, "250": 0.25, "750": 0.75, "980": 0.98}          # tip-to-tip size, mm
GRIPPER = {"980": "6-finger (980 um)", "250": "6-finger (250 um)",
           "100": "6-finger (100 um)", "750": "2-finger (750 um)"}


def sd(x):
    return float(np.std(x, ddof=1))


n = 0


def item(title):
    global n
    n += 1
    print(f"\n{n}. {title}")


# 1 -------------------------------------------------------------------------------------------
item("The MATLAB randn re-implementation")
z = matlab_randn(425)
print(f"   first draws {' '.join(f'{v:.4f}' for v in z[:4])}; MATLAB documents 0.5377 1.8339 -2.2588 0.8622 "
      "for rng('default'); randn")
kit = sorted(glob.glob(str(HERE / "rngdetect_replay_kit" / "matlab_matlab_normal_seed0_*.txt")))
if kit:
    same = tot = 0
    worst = 0.0
    for f in kit:
        a, b = map(int, re.search(r"_(\d+)-(\d+)\.txt$", f).groups())
        v = np.loadtxt(f, ndmin=1)
        d = v - z[a:b + 1]
        same += int((d == 0).sum())
        tot += len(v)
        worst = max(worst, float(np.abs(d).max()))
    print(f"   against the {tot} draws exported from MATLAB itself in rngdetect_replay_kit/: "
          f"{same} bit-identical, largest difference {worst:.1e}")
    zx = z.copy()
    for f in kit:
        a, b = map(int, re.search(r"_(\d+)-(\d+)\.txt$", f).groups())
        zx[a:b + 1] = np.loadtxt(f, ndmin=1)
    _, gx, _ = generate(zx)
    bit = sum(int(gx[r["variable"]][int(r["row"]) - 1] == float(r["value"])) for r in rows)
    print(f"   the recipe run on MATLAB's own draws (draw 314, not in the export, from the re-implementation): "
          f"{bit} of {len(rows)} values bit-identical")
    for r in rows:
        pv, gv = float(r["value"]), gx[r["variable"]][int(r["row"]) - 1]
        if pv != gv:
            print(f"     {r['variable']} row {r['row']}: differs by {abs(pv - gv) / np.spacing(pv):.0f} unit(s) in the last place")

# 2 -------------------------------------------------------------------------------------------
item("Why the screen's fitted constants are not round: each group of draws is standardised first")
_, gen, draws = generate()
for name, start, cnt, *_ in VELOCITY + [(d[0], d[1], d[2]) for d in DRAG]:
    x = z[start:start + cnt]
    print(f"   {name:24s} draws {start}-{start + cnt - 1}: raw draws mean {x.mean():+.3f}, SD {sd(x):.3f}")
x = z[PATH_START:PATH_START + 60]
print(f"   TravelledPath (all four)  draws {PATH_START}-{PATH_START + 59}: raw draws mean {x.mean():+.3f}, SD {sd(x):.3f}")
print("   The file's values equal mean + SD x (z - mean(z)) / std(z) with a chosen mean and SD (items 3-5),")
print("   so a straight fit value = a + b*z gives the non-round a and b that the screen reported.")

# 3 -------------------------------------------------------------------------------------------
item("Drag coefficients: the mean and SD of each column equal Table 1")
table1 = {"980": "0.04±0.01", "250": "0.06±0.02", "100": "0.37±0.03", "750": "0.07±0.02"}
for g in ["980", "250", "100", "750"]:
    v = D[f"DragCoeff{g}"]
    print(f"   DragCoeff{g}: n = {len(v)}, mean {v.mean():.15g}, SD {sd(v):.15g}   Table 1 {GRIPPER[g]}: {table1[g]}")

# 4 -------------------------------------------------------------------------------------------
item("Average velocities: in body lengths per second (value / tip-to-tip size) the mean and SD are round "
     "numbers, and round to the Fig 5 table")
fig5_avg = {"980": "2.6±0.6", "250": "2.4±0.2", "100": "0.8±0.1", "750": "2.2±0.1"}
fig_rows = []
for g in ["980", "250", "100", "750"]:
    v = D[f"AvgTestVelocity{g}_mm"]
    bl = v / L[g]
    m, s = bl.mean(), sd(bl)
    shown = f"{m:.1f}±{s:.1f}"
    agree = shown == fig5_avg[g]
    print(f"   AvgTestVelocity{g}_mm: n = {len(v)}, mean {v.mean():.6g} mm/s, SD {sd(v):.6g} mm/s; "
          f"/ {L[g]} mm = {m:.6g} ± {s:.6g} bl/s -> {shown}; Fig 5 prints {fig5_avg[g]}"
          f" ({'same' if agree else 'differs'})")
    fig_rows.append({"panel": "Fig 5 table, Average velocity (bl/s)", "gripper": GRIPPER[g],
                     "printed": fig5_avg[g], "file_mean": f"{m:.6g}", "file_sd": f"{s:.6g}",
                     "file_rounded": shown, "file_n": len(v), "agrees": "yes" if agree else "no"})
print(f"   largest per-trial value: {max(D['AvgTestVelocity980_mm'] / 0.98):.3f} bl/s (980 um); the Conclusions "
      "say \"velocities up to 3.4 body-lengths per second\", and the Fig 5 table gives maximum velocity "
      "3.4±0.8 bl/s for this gripper. The file has no maximum-velocity variable.")

# 5 -------------------------------------------------------------------------------------------
item("Travelled path: the four columns pooled, in body lengths, are exactly 216.7 ± 30 (Discussion: "
     "\"averagely traveled 216.7±30 bl per trial\")")
pooled = np.concatenate([D[f"TravelledPath{g}_mm"] / L[g] for g in ["100", "250", "750", "980"]])
print(f"   pooled n = {len(pooled)}: mean {pooled.mean():.15g} bl, SD {sd(pooled):.15g} bl")
for g in ["100", "250", "750", "980"]:
    v = D[f"TravelledPath{g}_mm"] / L[g]
    print(f"   TravelledPath{g}_mm / {L[g]} mm: mean {v.mean():.2f} bl, SD {sd(v):.2f} bl")
print("   The per-gripper means differ; only the pooled 60 values have a round mean and SD, as when 60")
print("   draws are standardised together and then split into four groups of 15.")

# 6 -------------------------------------------------------------------------------------------
item("Number of values per gripper")
for k, v in D.items():
    print(f"   {k:24s} {len(v)} values")
print("   Methods: \"Ten experiments are performed for each of the four different designs.\" (motion control);")
print("   the velocity and path variables hold 15 values per gripper, the drag variables 10.")

# 7 -------------------------------------------------------------------------------------------
item("Stream layout (0-based draw positions of MATLAB randn after rng('default'))")
used = sorted((a, b, k) for k, (a, b) in draws.items())
prev = 0
for a, b, k in used:
    if a > prev:
        print(f"   {prev:3d}-{a - 1:3d}  ({a - prev} draws) not used by any value in the file")
    print(f"   {a:3d}-{b:3d}  {k}")
    prev = b + 1
print(f"   {sum(b - a + 1 for a, b, _ in used)} draws used, {used[-1][1] + 1 - sum(b - a + 1 for a, b, _ in used)} "
      f"of the first {used[-1][1] + 1} not used")

# 8 -------------------------------------------------------------------------------------------
item("Drag ratios quoted in the Discussion")
t = {g: D[f"DragCoeff{g}"].mean() for g in L}
print(f"   \"increases by half, as the size decreases by 3.9 times\": 0.98/0.25 = {0.98 / 0.25:.2f}; "
      f"mean drag 250/980 = {t['250'] / t['980']:.2f}")
print(f"   \"by eight times as the size decreases by 9.8 times\": 0.98/0.1 = {0.98 / 0.1:.1f}; "
      f"mean drag 100/980 = {t['100'] / t['980']:.2f}")

with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(fig_rows[0]))
    w.writeheader()
    w.writerows(fig_rows)
print(f"\nwrote figure_comparison.csv ({sum(r['agrees'] == 'yes' for r in fig_rows)} of {len(fig_rows)} "
      "Fig 5 average-velocity entries equal the file's values rounded as printed)")
