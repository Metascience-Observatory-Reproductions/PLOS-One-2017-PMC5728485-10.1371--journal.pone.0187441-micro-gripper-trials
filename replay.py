"""Regenerate all 160 values of S1 Raw Data (pone.0187441.s003.mat) of Ongaro et al.,
"Design, characterization and control of thermally-responsive and magnetically-actuated
micro-grippers at the air-water interface", PLoS ONE 12(12): e0187441 (2017),
https://doi.org/10.1371/journal.pone.0187441, from MATLAB's default random stream.

One stream of standard normal draws, z = randn(425, 1) after rng('default') (the Mersenne
Twister seeded with 5489; MATLAB's ziggurat transform for randn), is read in order.  Each group of
draws is standardised to mean 0 and SD 1 (sample SD, n - 1) and then scaled to a round mean and SD:

  draws (0-based) variable                 recipe
  105-119         AvgTestVelocity980_mm    0.98 * (2.6 + 0.6 * zs)        (2.6 +- 0.6 bl/s, x 0.98 mm)
  120-134         AvgTestVelocity750_mm    0.75 * (2.224 + 0.124 * zs)
  165-179         AvgTestVelocity100_mm    0.1  * (0.782 + 0.118 * zs)
  180-194         AvgTestVelocity250_mm    0.25 * (2.3975 + 0.216 * zs)
  255-314         TravelledPath{100,250,750,980}_mm: 60 draws standardised together,
                  path = 216.7 + 30 * zs (body lengths), then 15 values per gripper x 0.1 / 0.25 /
                  0.75 / 0.98 mm
  385-394         DragCoeff980             0.04 + 0.01 * zs
  395-404         DragCoeff250             0.06 + 0.02 * zs
  405-414         DragCoeff100             0.37 + 0.03 * zs
  415-424         DragCoeff750             0.07 + 0.02 * zs

The file stores full double precision, so a value counts as reproduced when it equals the
generated value to 1e-13 of its size (values below 1: to 1e-13); the summary also counts how
many are bit-identical.  MATLAB's randn is re-implemented below on NumPy's RandomState(5489) 32-bit
words (it agrees with MATLAB's own randn to within about 1e-14).

Run:  python replay.py     (needs only numpy; exits non-zero unless every value reproduces)
Writes compare.csv.
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "s1_raw_data.csv"
N_DRAWS = 425
REL_TOL = 1e-13

R_TAIL = 3.6541528853610088        # start of the tail (Marsaglia & Tsang, 256 layers)


def _ziggurat_tables():
    M = 2.0 ** 52
    v = R_TAIL * math.exp(-R_TAIL ** 2 / 2) + math.sqrt(math.pi / 2) * math.erfc(R_TAIL / math.sqrt(2))
    w, k, f = [0.0] * 256, [0.0] * 256, [0.0] * 256
    x1 = R_TAIL
    w[255], f[255] = x1 / M, math.exp(-0.5 * x1 * x1)
    k[0], w[0], f[0] = int(x1 * f[255] / v * M), v / f[255] / M, 1.0
    for i in range(254, 0, -1):
        x = math.sqrt(-2 * math.log(v / x1 + f[i + 1]))
        k[i + 1], w[i], f[i] = int(x / x1 * M), x / M, math.exp(-0.5 * x * x)
        x1 = x
    k[1] = 0.0
    # MATLAB's layer edges behave like 15-significant-digit constants
    w = [float(f"{x * M:.15g}") / M for x in w]
    return w, k, f


def matlab_randn(n, seed=5489):
    """n draws of MATLAB's randn after rng('default') (seed 5489).  Per draw: two 32-bit words a, b;
    layer = (b >> 24) + 1 mod 256; mantissa = ((a >> 3) << 24 | b & 0xFFFFFF) - 2**52 (53 bits,
    signed); accepted when below the layer's bound, else a wedge test with one 53-bit uniform
    (two words) or, in the base layer, the tail algorithm (two uniforms per try)."""
    w, k, f = _ziggurat_tables()
    words = np.random.RandomState(seed).randint(0, 2 ** 32, size=int(n * 2.4) + 400, dtype=np.uint32)
    words = [int(x) for x in words]
    pos = 0

    def nxt():
        nonlocal pos
        pos += 1
        return words[pos - 1]

    def u53():
        a, b = nxt() >> 5, nxt() >> 6
        return (a * 67108864.0 + b) / 9007199254740992.0

    out = np.empty(n)
    for j in range(n):
        while True:
            a, b = nxt(), nxt()
            layer = ((b >> 24) + 1) & 255
            q = (((a >> 3) << 24) | (b & 0xFFFFFF)) - 2 ** 52
            x = q * w[layer]
            if abs(q) < k[layer]:
                break
            if layer == 0:                                   # tail
                while True:
                    xx, yy = -math.log(u53()) / R_TAIL, -math.log(u53())
                    if yy + yy >= xx * xx:
                        break
                x = (R_TAIL + xx) if q > 0 else -(R_TAIL + xx)
                break
            if f[layer] + u53() * (f[layer - 1] - f[layer]) < math.exp(-0.5 * x * x):
                break
        out[j] = x
    return out


def standardise(x):
    """(x - mean(x)) / std(x) as MATLAB computes it for a short vector (sums in order, n - 1)."""
    n = len(x)
    total = 0.0
    for v in x:
        total += v
    mu = total / n
    ss = 0.0
    for v in x:
        ss += (v - mu) ** 2
    sd = math.sqrt(ss / (n - 1))
    return np.array([(v - mu) / sd for v in x])


# variable, first draw (0-based), n, body length L (mm), mean, SD     value = M*L + S*L*zs
VELOCITY = [
    ("AvgTestVelocity980_mm", 105, 15, 0.98, 2.6, 0.6),
    ("AvgTestVelocity750_mm", 120, 15, 0.75, 2.224, 0.124),
    ("AvgTestVelocity100_mm", 165, 15, 0.1, 0.782, 0.118),
    ("AvgTestVelocity250_mm", 180, 15, 0.25, 2.3975, 0.216),
]
PATH_START, PATH_MEAN, PATH_SD = 255, 216.7, 30.0          # 60 draws, body lengths
PATH = [("TravelledPath100_mm", 0.1), ("TravelledPath250_mm", 0.25),
        ("TravelledPath750_mm", 0.75), ("TravelledPath980_mm", 0.98)]
# variable, first draw (0-based), n, mean, SD                 value = M + S*zs
DRAG = [
    ("DragCoeff980", 385, 10, 0.04, 0.01),
    ("DragCoeff250", 395, 10, 0.06, 0.02),
    ("DragCoeff100", 405, 10, 0.37, 0.03),
    ("DragCoeff750", 415, 10, 0.07, 0.02),
]


def generate(z=None):
    if z is None:
        z = matlab_randn(N_DRAWS)
    gen, draws = {}, {}
    for name, start, n, L, M, S in VELOCITY:
        zs = standardise(z[start:start + n])
        gen[name] = M * L + S * L * zs
        draws[name] = (start, start + n - 1)
    zs = standardise(z[PATH_START:PATH_START + 60])
    path_bl = PATH_MEAN + PATH_SD * zs
    for i, (name, L) in enumerate(PATH):
        gen[name] = path_bl[15 * i:15 * i + 15] * L
        draws[name] = (PATH_START + 15 * i, PATH_START + 15 * i + 14)
    for name, start, n, M, S in DRAG:
        zs = standardise(z[start:start + n])
        gen[name] = M + S * zs
        draws[name] = (start, start + n - 1)
    return z, gen, draws


def main():
    rows = list(csv.DictReader(open(DATA, encoding="utf-8")))
    z, gen, draws = generate()
    out, per = [], {}
    n_ok = n_exact = 0
    worst = 0.0
    for r in rows:
        name, i = r["variable"], int(r["row"]) - 1
        p = float(r["value"])
        g = float(gen[name][i])
        d = p - g
        ok = abs(d) <= REL_TOL * max(1.0, abs(p))
        n_ok += ok
        n_exact += d == 0
        worst = max(worst, abs(d) / max(1.0, abs(p)))
        per.setdefault(name, [0, 0, 0])
        per[name][0] += ok
        per[name][1] += d == 0
        per[name][2] += 1
        out.append({"variable": name, "row": i + 1, "draw": draws[name][0] + i,
                    "published": repr(p), "generated": repr(g), "diff": "0" if d == 0 else f"{d:.2e}"})
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(f"MATLAB randn after rng('default'), first draws: {' '.join(f'{v:.4f}' for v in z[:4])}")
    for name in gen:
        ok, ex, n = per[name]
        a, b = draws[name]
        print(f"{name:24s} draws {a}-{b}: {ok} of {n} reproduced ({ex} bit-identical)")
    print(f"\nlargest relative |published - generated|: {worst:.1e}")
    print(f"bit-identical: {n_exact} of {len(rows)}")
    print(f"{n_ok} of {len(rows)} values reproduced.")
    return 0 if n_ok == len(rows) else 1


if __name__ == "__main__":
    sys.exit(main())
