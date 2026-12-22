"""Draw the S1 Raw Data values on Fig 5 of Ongaro et al., PLoS ONE 12: e0187441 (2017).

Fig 5 is a raster image (a radar graph plus a table).  It is read from sources/fig5.png, the
publisher's large figure image (2000 x 1088 px):
https://journals.plos.org/plosone/article/figure/image?size=large&id=10.1371/journal.pone.0187441.g005

Two axes of the radar graph carry values that are in the file:
  * "Average velocity" (bl/s; the axis runs from the centre down to the right),
  * "Drag" (the axis runs from the centre to the right).
For each gripper the file's mean (value / tip-to-tip size for the velocity) is drawn as an open
red circle on that axis, with caps at mean +- SD along the axis.  Next to the "Average velocity
(bl/s)" column of the table, the file's mean +- SD is written in red.

Axis calibration uses the figure's own labelled grid rings (pixel positions measured on the image;
each label sits just inside the ring it names):
  Drag axis: horizontal at y = 584 px; ring ".1" meets it at x = 591 px, ring ".5" at x = 949 px.
  Average velocity axis: ring "2.0" at y = 752 px, ring "4" at y = 940 px; the axis runs at 60
  degrees below the horizontal through the outer vertex (743, 942) px.
Set CHECK_TICKS = False to draw a short mark at every labelled ring value (used to check the
calibration; off in the published image).

Run:  python make_overlays.py      (writes overlays/figure_5_overlay.png)
"""

import csv
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
FIG = HERE / "sources" / "fig5.png"
OUT = HERE / "overlays" / "figure_5_overlay.png"
CHECK_TICKS = False

# --- calibration (pixels of sources/fig5.png) ---------------------------------------------------
DRAG_Y = 584.0
DRAG_X_01, DRAG_X_05 = 591.0, 949.0          # rings ".1" and ".5"
VEL_Y_20, VEL_Y_40 = 752.0, 940.0            # rings "2.0" and "4"
VEL_VERTEX = (743.0, 942.0)                  # outer vertex of the Average velocity axis
COT60 = 1 / math.tan(math.radians(60))

L = {"980": 0.98, "250": 0.25, "100": 0.1, "750": 0.75}
LABEL = {"980": "980 µm", "250": "250 µm", "100": "100 µm", "750": "750 µm"}
# table rows of the "Average velocity (bl/s)" column (pixel y of each row's text)
TABLE_Y = {"980": 386, "250": 581, "100": 767, "750": 955}
TABLE_X = 1465


def drag_xy(v):
    return DRAG_X_01 + (v - 0.1) / 0.4 * (DRAG_X_05 - DRAG_X_01), DRAG_Y


def vel_xy(v):
    y = VEL_Y_20 + (v - 2.0) / 2.0 * (VEL_Y_40 - VEL_Y_20)
    return VEL_VERTEX[0] - (VEL_VERTEX[1] - y) * COT60, y


def load():
    vals = {}
    for r in csv.DictReader(open(HERE / "s1_raw_data.csv", encoding="utf-8")):
        vals.setdefault(r["variable"], []).append(float(r["value"]))
    reproduced = {}
    for r in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")):
        d = 0.0 if r["diff"] == "0" else float(r["diff"])
        p = float(r["published"])
        reproduced.setdefault(r["variable"], []).append(abs(d) <= 1e-13 * max(1.0, abs(p)))
    return {k: np.array(v) for k, v in vals.items()}, reproduced


def main():
    vals, reproduced = load()
    img = plt.imread(FIG)
    h, w = img.shape[:2]
    scale = 0.6                                  # output pixels per figure pixel
    pw, ph = w * scale, h * scale                # one panel, in output pixels
    title_h, note_h = 34, 30
    W, H = pw, 2 * (ph + title_h) + note_h
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    axes = [fig.add_axes([0, (note_h + ph + title_h) / H, 1, ph / H]),
            fig.add_axes([0, note_h / H, 1, ph / H])]
    for ax in axes:
        ax.imshow(img)
        ax.set_xlim(0, w)
        ax.set_ylim(h, 0)
        ax.axis("off")
    axes[0].set_title("Fig 5 as published", fontsize=12)
    ax = axes[1]
    agree = sum(1 for r in csv.DictReader(open(HERE / "figure_comparison.csv", encoding="utf-8")) if r["agrees"] == "yes")
    ax.set_title(f"Fig 5 with the S1 Raw Data values drawn on top: {agree} of 4 average velocities in the table "
                 f"equal the file's mean±SD", fontsize=12)

    if CHECK_TICKS:
        for v in np.arange(0.1, 0.501, 0.05):
            x, y = drag_xy(v)
            ax.plot([x, x], [y - 12, y + 12], color="yellow", lw=1.5)
        for v in np.arange(0.8, 4.01, 0.4):
            x, y = vel_xy(v)
            ax.plot([x - 15, x + 15], [y, y], color="yellow", lw=1.5)

    for g in ["980", "250", "100", "750"]:
        col = "red" if all(reproduced[f"AvgTestVelocity{g}_mm"]) else "blue"
        bl = vals[f"AvgTestVelocity{g}_mm"] / L[g]
        m, s = bl.mean(), bl.std(ddof=1)
        (x0, y0), (x1, y1), (x2, y2) = vel_xy(m), vel_xy(m - s), vel_xy(m + s)
        ax.plot([x1, x2], [y1, y2], color=col, lw=1.5)
        for xc, yc in [(x1, y1), (x2, y2)]:
            ax.plot([xc - 9, xc + 9], [yc, yc], color=col, lw=1.5)
        ax.plot(x0, y0, "o", mfc="none", mec=col, mew=1.6, ms=8)
        lx, ly = x0 + 70, y0 + {"750": -40, "250": 0, "980": 40, "100": 0}[g]
        ax.plot([x0 + 8, lx], [y0, ly], color=col, lw=0.6)
        ax.text(lx, ly, f"{LABEL[g]}: {m:.3g}", color=col, fontsize=8, va="center",
                bbox=dict(fc="white", ec="none", alpha=0.8, pad=1))
        ax.text(TABLE_X, TABLE_Y[g] + 48, f"file: {m:.4g}±{s:.3g}", color="red", fontsize=9, ha="center",
                bbox=dict(fc="white", ec="none", alpha=0.85, pad=1.5))

        col = "red" if all(reproduced[f"DragCoeff{g}"]) else "blue"
        dv = vals[f"DragCoeff{g}"]
        m, s = dv.mean(), dv.std(ddof=1)
        (x0, y0), (x1, _), (x2, _) = drag_xy(m), drag_xy(m - s), drag_xy(m + s)
        dy = {"980": -30, "250": -60, "750": -90, "100": -30}[g]
        ax.plot([x1, x2], [y0 + dy, y0 + dy], color=col, lw=1.5)
        for xc in (x1, x2):
            ax.plot([xc, xc], [y0 + dy - 8, y0 + dy + 8], color=col, lw=1.5)
        ax.plot([x0, x0], [y0, y0 + dy], color=col, lw=0.8, ls=":")
        ax.plot(x0, y0 + dy, "o", mfc="none", mec=col, mew=1.6, ms=8)
        ax.text(x2 + 10, y0 + dy, f"{LABEL[g]}: {m:.2f}", color=col, fontsize=8, va="center",
                bbox=dict(fc="white", ec="none", alpha=0.75, pad=1))

    ax.plot([], [], "o", mfc="none", mec="red", mew=2, ms=10, label="S1 Raw Data mean (all values reproduced by the generator)")
    ax.plot([], [], color="red", lw=2, label="± SD of the same values")
    ax.legend(loc="lower left", fontsize=9, framealpha=0.9)
    fig.text(0.005, 0.008, "Average velocity = AvgTestVelocity / tip-to-tip size (bl/s); Drag = DragCoeff; "
             "drag markers sit above the Drag axis (dotted line to their axis position).", fontsize=9)
    OUT.parent.mkdir(exist_ok=True)
    fig.savefig(OUT, dpi=100)
    # 256-colour palette keeps the image under 1 MB
    from PIL import Image
    Image.open(OUT).convert("RGB").quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG).save(OUT, optimize=True)
    print(f"wrote {OUT.relative_to(HERE)}")


if __name__ == "__main__":
    main()
