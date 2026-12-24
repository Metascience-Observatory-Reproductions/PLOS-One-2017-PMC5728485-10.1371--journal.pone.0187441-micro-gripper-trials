# Reproducing data in "Design, characterization and control of thermally-responsive and magnetically-actuated micro-grippers at the air-water interface" with a random number generator

**Summary**

- All 160 values in the paper's raw-data file, S1 Raw Data (`pone.0187441.s003.mat`, 12 variables: average velocity, travelled path and drag coefficient for each of the four micro-grippers), equal the output of MATLAB's default random stream (`rng('default')`, `randn`). All 160 reproduce to within 4.1e-16 of their size; 133 are bit-identical.
- Recipe: consecutive normal draws, standardised within each group to mean 0 and SD 1, then scaled to a chosen mean and SD: drag coefficients to the Table 1 values (0.04±0.01, 0.06±0.02, 0.37±0.03, 0.07±0.02); average velocities to 2.6±0.6, 2.3975±0.216, 0.782±0.118 and 2.224±0.124 body lengths/s, times the gripper's size in mm; travelled path, all 60 values together, to 216.7±30 body lengths, times the size in mm.
- The paper calls the file "The raw data leading to the results presented in the paper", and its data availability statement points to the Supporting Information files. It does not say that any values were simulated.
- The summaries the paper prints follow from the recipe's constants. Each drag column's mean and SD equal Table 1 exactly. The pooled travelled path is exactly the Discussion's "216.7±30 bl". The velocity means and SDs, rounded, are the Fig 5 table's average velocities.

## Paper

Federico Ongaro, Stefano Scheggi, Arijit Ghosh, Alper Denasi, David H. Gracias, Sarthak Misra.
"Design, characterization and control of thermally-responsive and magnetically-actuated micro-grippers at the air-water interface". *PLoS ONE* 12(12): e0187441 (2017).
DOI: [10.1371/journal.pone.0187441](https://doi.org/10.1371/journal.pone.0187441) · Europe PMC: [PMC5728485](https://europepmc.org/article/PMC/PMC5728485)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** On the article page ([doi.org/10.1371/journal.pone.0187441](https://doi.org/10.1371/journal.pone.0187441)), under Supporting information, download "S1 Raw Data" (`pone.0187441.s003.mat`, a MATLAB file, direct link: <https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0187441.s003>). It holds 12 column vectors: `AvgTestVelocity100_mm`, `AvgTestVelocity250_mm`, `AvgTestVelocity750_mm`, `AvgTestVelocity980_mm` (15 values each), `DragCoeff100`, `DragCoeff250`, `DragCoeff750`, `DragCoeff980` (10 each) and `TravelledPath100_mm`, `TravelledPath250_mm`, `TravelledPath750_mm`, `TravelledPath980_mm` (15 each). `s1_raw_data.csv` in this repository is a transcription of all 160 values at full stored precision (one row per value: variable, row, value), so you can check it against the file (`load('pone.0187441.s003.mat')` in MATLAB or Octave, `scipy.io.loadmat` in Python).
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/PLOS-One-2017-PMC5728485-10.1371--journal.pone.0187441-micro-gripper-trials.git
   cd PLOS-One-2017-PMC5728485-10.1371--journal.pone.0187441-micro-gripper-trials
   ```
3. **Install.** Python 3, then
   ```
   pip install -r requirements.txt
   ```
   `replay.py` needs only NumPy. It rebuilds MATLAB's `randn` (the ziggurat algorithm) from the 32-bit outputs of NumPy's legacy `RandomState(5489)`, which is the same Mersenne Twister as MATLAB's `rng('default')`. `replay.m` runs in MATLAB or GNU Octave.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   MATLAB randn after rng('default'), first draws: 0.5377 1.8339 -2.2588 0.8622
   AvgTestVelocity980_mm    draws 105-119: 15 of 15 reproduced (15 bit-identical)
   AvgTestVelocity750_mm    draws 120-134: 15 of 15 reproduced (11 bit-identical)
   AvgTestVelocity100_mm    draws 165-179: 15 of 15 reproduced (14 bit-identical)
   AvgTestVelocity250_mm    draws 180-194: 15 of 15 reproduced (15 bit-identical)
   TravelledPath100_mm      draws 255-269: 15 of 15 reproduced (14 bit-identical)
   TravelledPath250_mm      draws 270-284: 15 of 15 reproduced (15 bit-identical)
   TravelledPath750_mm      draws 285-299: 15 of 15 reproduced (15 bit-identical)
   TravelledPath980_mm      draws 300-314: 15 of 15 reproduced (14 bit-identical)
   DragCoeff980             draws 385-394: 10 of 10 reproduced (8 bit-identical)
   DragCoeff250             draws 395-404: 10 of 10 reproduced (7 bit-identical)
   DragCoeff100             draws 405-414: 10 of 10 reproduced (2 bit-identical)
   DragCoeff750             draws 415-424: 10 of 10 reproduced (3 bit-identical)

   largest relative |published - generated|: 4.0e-16
   bit-identical: 133 of 160
   160 of 160 values reproduced.
   ```
   Success is the last line `160 of 160 values reproduced.` with exit status 0. A value counts as reproduced when it equals the generated value to within 1e-13 of its size. The script writes `compare.csv` with the published value, the generated value and their difference for every value.
5. **Check it by hand, without this repository's code.** In MATLAB:
   ```matlab
   rng('default');                          % = rng(0)
   z = randn(425, 1);
   x = z(386:395);                          % draws 386-395 (1-based)
   DragCoeff980 = 0.04 + 0.01 * (x - mean(x)) / std(x);
   fprintf('%.15g\n', DragCoeff980(1:4))
   ```
   Output (MATLAB was not available to us. We ran the same lines in GNU Octave, with the first two lines replaced by this repository's MATLAB-`randn` rebuild, `zig_randn_from_state.m`. Octave's own `randn` is a different algorithm):
   ```
   0.0596546540945208
   0.0500123491712626
   0.0484344660546683
   0.0313218527251361
   ```
   These are the first four values of `DragCoeff980` in S1 Raw Data (rows 1–4: 0.0596546540945208, 0.0500123491712626, 0.0484344660546683, 0.0313218527251361 at 15 significant digits).
6. **The other language.** `octave --no-gui --quiet replay.m` (or `replay` in MATLAB) prints `160 of 160 values reproduced.` as its last line.

## Dataset

S1 Raw Data is the only data file of the paper. The Supporting information describes it as "S1 Raw Data The raw data leading to the results presented in the paper. (MAT)". The data availability statement says "All relevant data are within the paper and its Supporting Information files." The variable names give the gripper by its tip-to-tip size (100, 250 and 980 µm six-finger grippers, 750 µm two-finger gripper). The `_mm` variables are in millimetres (path) and millimetres per second (velocity); dividing by the size in mm gives body lengths (bl), the unit the paper uses.

What the paper says these quantities are:

- **Drag coefficient** (Methods, "Characterization of the micro-grippers"): "For characterization, the grippers are accelerated up to 1 body-length/s ( bl / s ), then the coils are turned off." and "it is possible to estimate C D ( Table 1 ) by analyzing the position and velocity of the gripper over time." Table 1 gives the drag coefficient as mean ± SD ("Unless noted, measurements are reported in the form: mean value ± standard deviation.", Introduction).
- **Velocity and travelled path** (Methods, "Motion control in dynamic and unstructured scenario"): "All the designed grippers have to fully-autonomously move inside a virtual maze from a starting position towards four pseudo-random reference positions." and "Ten experiments are performed for each of the four different designs." Discussion: "the mean and maximum velocity of the micro-grippers—which averagely traveled 216.7±30 bl per trial—is found to be in line with their drag coefficient ( Fig 5 )". Fig 5 legend: "Radar graph summarizing the experimental results of the study for the four designed micro-grippers." and "For consistent scaling, the velocity measurements are reported in body-lengths per second ( bl / s )."

The only random wording in the article is the "four pseudo-random reference positions" of the virtual maze, which are targets, not measured quantities. The article does not mention MATLAB, simulated trials or generated values.

## Finding

```matlab
% S1 Raw Data (pone.0187441.s003.mat): all 12 variables from one stream of normal draws
rng('default');                      % Mersenne Twister, seed 5489 (same as rng(0))
z = randn(425, 1);                   % draws 1-425 (1-based)

% Average velocity (mm/s) = size (mm) x velocity in body lengths/s;
% each group of 15 draws is standardised and scaled to a chosen mean and SD in bl/s
x = z(106:120);                      % 6-finger 980 um: 2.6 +- 0.6 bl/s
zs = (x - mean(x)) / std(x);
AvgTestVelocity980_mm = 0.98*2.6 + 0.98*0.6*zs;

x = z(121:135);                      % 2-finger 750 um: 2.224 +- 0.124 bl/s
zs = (x - mean(x)) / std(x);
AvgTestVelocity750_mm = 0.75*2.224 + 0.75*0.124*zs;

% draws 136-165 are not in the file

x = z(166:180);                      % 6-finger 100 um: 0.782 +- 0.118 bl/s
zs = (x - mean(x)) / std(x);
AvgTestVelocity100_mm = 0.1*0.782 + 0.1*0.118*zs;

x = z(181:195);                      % 6-finger 250 um: 2.3975 +- 0.216 bl/s
zs = (x - mean(x)) / std(x);
AvgTestVelocity250_mm = 0.25*2.3975 + 0.25*0.216*zs;

% draws 196-255 are not in the file

% Travelled path (mm): 60 draws standardised together to 216.7 +- 30 body lengths,
% then 15 values per gripper, times its size in mm
x = z(256:315);
zs = (x - mean(x)) / std(x);
path_bl = 216.7 + 30*zs;
TravelledPath100_mm = path_bl(1:15) * 0.1;
TravelledPath250_mm = path_bl(16:30) * 0.25;
TravelledPath750_mm = path_bl(31:45) * 0.75;
TravelledPath980_mm = path_bl(46:60) * 0.98;

% draws 316-385 are not in the file

% Drag coefficient: each group of 10 draws standardised and scaled to the Table 1 mean and SD
x = z(386:395);                      % 6-finger 980 um: 0.04 +- 0.01
zs = (x - mean(x)) / std(x);
DragCoeff980 = 0.04 + 0.01*zs;

x = z(396:405);                      % 6-finger 250 um: 0.06 +- 0.02
zs = (x - mean(x)) / std(x);
DragCoeff250 = 0.06 + 0.02*zs;

x = z(406:415);                      % 6-finger 100 um: 0.37 +- 0.03
zs = (x - mean(x)) / std(x);
DragCoeff100 = 0.37 + 0.03*zs;

x = z(416:425);                      % 2-finger 750 um: 0.07 +- 0.02
zs = (x - mean(x)) / std(x);
DragCoeff750 = 0.07 + 0.02*zs;
```

- **Distributions.** Every variable is normal draws rescaled so that its sample mean and SD (n − 1) take a chosen value exactly. Because each group is standardised first, a straight fit `value = a + b·z` gives non-round `a` and `b`; that is what the screen reported (for example `0.0403335873 + 0.0102888451·z` for `DragCoeff980`). The standardised form has the chosen means and SDs as its constants (`checks.py` items 2–5).
- **Units.** Velocity and path are scaled in body lengths and then multiplied by the gripper's size in mm (0.1, 0.25, 0.75, 0.98). The multiplication order in the code above gives the most bit-identical values. Drag coefficients have no unit.
- **Stream positions.** One run of the stream, in this order: velocities of the 980 and 750 µm grippers (draws 105–134, 0-based), 30 unused draws, velocities of the 100 and 250 µm grippers (165–194), 60 unused draws, the 60 travelled paths (255–314), 70 unused draws, the four drag columns (385–424). The 105 draws before the first block are not in the file either.
- **Counts.** Velocity and path have 15 values per gripper and drag 10, while the Methods say "Ten experiments are performed for each of the four different designs" (`checks.py` item 6).
- The paper does not say that any of these values were simulated or generated.

"How to reproduce" above shows how to run and check it.

## Published vs generated values

All values are at full double precision. The first two and the last value of each variable are shown; all 160 are in `compare.csv`. The table is printed by `readme_table.py`.

<table>
<tr><th>variable</th><th>row</th><th>draw (0-based)</th><th>published</th><th>generated</th><th>difference</th></tr>
<tr><td>AvgTestVelocity100_mm</td><td>1</td><td>165</td><td>0.0859797065729118</td><td>0.0859797065729118</td><td>0</td></tr>
<tr><td>AvgTestVelocity100_mm</td><td>2</td><td>166</td><td>0.06636417799166788</td><td>0.06636417799166788</td><td>0</td></tr>
<tr><td colspan="6">rows 3–14 of AvgTestVelocity100_mm in compare.csv</td></tr>
<tr><td>AvgTestVelocity100_mm</td><td>15</td><td>179</td><td>0.09293111448791702</td><td>0.09293111448791702</td><td>0</td></tr>
<tr><td>AvgTestVelocity250_mm</td><td>1</td><td>180</td><td>0.5023617552358113</td><td>0.5023617552358113</td><td>0</td></tr>
<tr><td>AvgTestVelocity250_mm</td><td>2</td><td>181</td><td>0.634409618705064</td><td>0.634409618705064</td><td>0</td></tr>
<tr><td colspan="6">rows 3–14 of AvgTestVelocity250_mm in compare.csv</td></tr>
<tr><td>AvgTestVelocity250_mm</td><td>15</td><td>194</td><td>0.6050639954646326</td><td>0.6050639954646326</td><td>0</td></tr>
<tr><td>AvgTestVelocity750_mm</td><td>1</td><td>120</td><td>1.8795854685473241</td><td>1.8795854685473243</td><td>-2.22e-16</td></tr>
<tr><td>AvgTestVelocity750_mm</td><td>2</td><td>121</td><td>1.7251439791022372</td><td>1.7251439791022372</td><td>0</td></tr>
<tr><td colspan="6">rows 3–14 of AvgTestVelocity750_mm in compare.csv</td></tr>
<tr><td>AvgTestVelocity750_mm</td><td>15</td><td>134</td><td>1.684862418727495</td><td>1.684862418727495</td><td>0</td></tr>
<tr><td>AvgTestVelocity980_mm</td><td>1</td><td>105</td><td>2.3019933515776514</td><td>2.3019933515776514</td><td>0</td></tr>
<tr><td>AvgTestVelocity980_mm</td><td>2</td><td>106</td><td>2.830579056545896</td><td>2.830579056545896</td><td>0</td></tr>
<tr><td colspan="6">rows 3–14 of AvgTestVelocity980_mm in compare.csv</td></tr>
<tr><td>AvgTestVelocity980_mm</td><td>15</td><td>119</td><td>2.007461379746474</td><td>2.007461379746474</td><td>0</td></tr>
<tr><td>DragCoeff100</td><td>1</td><td>405</td><td>0.3668761903357082</td><td>0.3668761903357081</td><td>5.55e-17</td></tr>
<tr><td>DragCoeff100</td><td>2</td><td>406</td><td>0.40196820559190377</td><td>0.4019682055919038</td><td>-5.55e-17</td></tr>
<tr><td colspan="6">rows 3–9 of DragCoeff100 in compare.csv</td></tr>
<tr><td>DragCoeff100</td><td>10</td><td>414</td><td>0.36845436342592036</td><td>0.3684543634259203</td><td>5.55e-17</td></tr>
<tr><td>DragCoeff250</td><td>1</td><td>395</td><td>0.061869180572757636</td><td>0.061869180572757636</td><td>0</td></tr>
<tr><td>DragCoeff250</td><td>2</td><td>396</td><td>0.02739314275821659</td><td>0.027393142758216596</td><td>-6.94e-18</td></tr>
<tr><td colspan="6">rows 3–9 of DragCoeff250 in compare.csv</td></tr>
<tr><td>DragCoeff250</td><td>10</td><td>404</td><td>0.05637934108062311</td><td>0.05637934108062311</td><td>0</td></tr>
<tr><td>DragCoeff750</td><td>1</td><td>415</td><td>0.10487822865189197</td><td>0.10487822865189199</td><td>-1.39e-17</td></tr>
<tr><td>DragCoeff750</td><td>2</td><td>416</td><td>0.06486701069577339</td><td>0.06486701069577339</td><td>0</td></tr>
<tr><td colspan="6">rows 3–9 of DragCoeff750 in compare.csv</td></tr>
<tr><td>DragCoeff750</td><td>10</td><td>424</td><td>0.09741654492541792</td><td>0.09741654492541789</td><td>2.78e-17</td></tr>
<tr><td>DragCoeff980</td><td>1</td><td>385</td><td>0.059654654094520795</td><td>0.059654654094520795</td><td>0</td></tr>
<tr><td>DragCoeff980</td><td>2</td><td>386</td><td>0.05001234917126256</td><td>0.05001234917126256</td><td>0</td></tr>
<tr><td colspan="6">rows 3–9 of DragCoeff980 in compare.csv</td></tr>
<tr><td>DragCoeff980</td><td>10</td><td>394</td><td>0.030983644755789245</td><td>0.030983644755789245</td><td>0</td></tr>
<tr><td>TravelledPath100_mm</td><td>1</td><td>255</td><td>21.130563571443542</td><td>21.130563571443542</td><td>0</td></tr>
<tr><td>TravelledPath100_mm</td><td>2</td><td>256</td><td>27.306568019074305</td><td>27.306568019074305</td><td>0</td></tr>
<tr><td colspan="6">rows 3–14 of TravelledPath100_mm in compare.csv</td></tr>
<tr><td>TravelledPath100_mm</td><td>15</td><td>269</td><td>23.559299908438213</td><td>23.559299908438213</td><td>0</td></tr>
<tr><td>TravelledPath250_mm</td><td>1</td><td>270</td><td>56.67601553415182</td><td>56.67601553415182</td><td>0</td></tr>
<tr><td>TravelledPath250_mm</td><td>2</td><td>271</td><td>61.83765843124469</td><td>61.83765843124469</td><td>0</td></tr>
<tr><td colspan="6">rows 3–14 of TravelledPath250_mm in compare.csv</td></tr>
<tr><td>TravelledPath250_mm</td><td>15</td><td>284</td><td>60.79351600956555</td><td>60.79351600956555</td><td>0</td></tr>
<tr><td>TravelledPath750_mm</td><td>1</td><td>285</td><td>168.23896418378212</td><td>168.23896418378212</td><td>0</td></tr>
<tr><td>TravelledPath750_mm</td><td>2</td><td>286</td><td>149.17674365221103</td><td>149.17674365221103</td><td>0</td></tr>
<tr><td colspan="6">rows 3–14 of TravelledPath750_mm in compare.csv</td></tr>
<tr><td>TravelledPath750_mm</td><td>15</td><td>299</td><td>115.79323235467788</td><td>115.79323235467788</td><td>0</td></tr>
<tr><td>TravelledPath980_mm</td><td>1</td><td>300</td><td>215.55214224591285</td><td>215.55214224591285</td><td>0</td></tr>
<tr><td>TravelledPath980_mm</td><td>2</td><td>301</td><td>188.01203949365745</td><td>188.01203949365745</td><td>0</td></tr>
<tr><td colspan="6">rows 3–14 of TravelledPath980_mm in compare.csv</td></tr>
<tr><td>TravelledPath980_mm</td><td>15</td><td>314</td><td>156.54182996420224</td><td>156.54182996420224</td><td>0</td></tr>
</table>

## Figure 5 compared with S1 Raw Data

Fig 5 is a raster image: a radar graph and a table. Two of its quantities can be recomputed from the file: average velocity (AvgTestVelocity divided by the gripper size, in bl/s) and drag. Maximum velocity, grasp reliability, size and width-to-thickness ratio are not in the file.

| panel | printed | file (mean ± SD, n) | agrees at the printed precision |
|---|---|---|---|
| Fig 5 table, average velocity, 6-finger (980 µm) | 2.6±0.6 | 2.6 ± 0.6 bl/s, n = 15 | yes |
| Fig 5 table, average velocity, 6-finger (250 µm) | 2.4±0.2 | 2.3975 ± 0.216 bl/s, n = 15 | yes |
| Fig 5 table, average velocity, 6-finger (100 µm) | 0.8±0.1 | 0.782 ± 0.118 bl/s, n = 15 | yes |
| Fig 5 table, average velocity, 2-finger (750 µm) | 2.2±0.1 | 2.224 ± 0.124 bl/s, n = 15 | yes |

- **Table in Fig 5, "Average velocity (bl/s)".** All four entries equal the file's mean ± SD rounded to one decimal (`figure_comparison.csv`, `checks.py` item 4).
- **Radar graph.** The file's mean drag (0.04, 0.06, 0.37, 0.07) and mean average velocity (2.6, 2.3975, 0.782, 2.224 bl/s) are drawn on the radar's Drag and Average velocity axes. The axes are calibrated on the figure's own labelled grid rings (".1" and ".5"; "2.0" and "4"). The 100 µm gripper's drag vertex (red polygon) lies at the file's 0.37. The velocity vertices lie within about one grid ring (0.4 bl/s) of the file's means. The polygons overlap, so we did not read their vertices numerically.

## Figure overlays

The top panel is the published figure. In the bottom panel, red open circles mark the means of the S1 Raw Data values, with bars at ± SD (all of these values are reproduced by the generator), and red text below each average velocity in the table gives the file's mean ± SD.

![Fig. 5: published, and with the S1 Raw Data values drawn on top](overlays/figure_5_overlay.png)

Fig. 5 of Ongaro et al. 2017 (CC BY 4.0), with the S1 Raw Data values drawn on top.

## Supporting observations (`python checks.py`)

2. **The raw draws are not standardised; the file's values are.** For example, draws 105–119 have mean −0.093 and SD 1.213, yet `AvgTestVelocity980_mm` / 0.98 has mean 2.6 and SD 0.6 exactly.
3. **Drag coefficients equal Table 1.** Each `DragCoeff` column (n = 10) has mean and SD equal to the Table 1 entry: 0.04 and 0.01 (980 µm), 0.06 and 0.02 (250 µm), 0.37 and 0.03 (100 µm), 0.07 and 0.02 (750 µm), to 15 significant digits.
4. **Average velocities.** In bl/s, the four columns have mean ± SD 2.6 ± 0.6, 2.3975 ± 0.216, 0.782 ± 0.118 and 2.224 ± 0.124 (980, 250, 100, 750 µm). Rounded, these are the Fig 5 table's 2.6±0.6, 2.4±0.2, 0.8±0.1 and 2.2±0.1. The largest single value is 3.493 bl/s (980 µm). The Conclusions say "velocities up to 3.4 body-lengths per second", and the Fig 5 table gives a maximum velocity of 3.4±0.8 bl/s for this gripper.
5. **Travelled path.** The 60 values together, in body lengths, have mean 216.7 and SD 30 exactly. The Discussion says "averagely traveled 216.7±30 bl per trial". The per-gripper means (216.48, 226.26, 203.01, 221.05 bl) are not round: the four columns were standardised as one vector.
6. **Counts.** 15 values per gripper for velocity and path and 10 for drag, against "Ten experiments are performed for each of the four different designs".
7. **Stream layout.** 160 of the first 425 draws are used. The 265 unused draws are 0–104, 135–164, 195–254 and 315–384.
8. **Drag ratios in the Discussion.** "increases by half, as the size decreases by 3.9 times" agrees with the file's 0.06/0.04 = 1.50 (0.98/0.25 = 3.92). "by eight times as the size decreases by 9.8 times" compares with 0.37/0.04 = 9.25.

## Not explained

- **The 265 unused draws** (0–104, 135–164, 195–254, 315–384). The two middle gaps are 30 and 60 draws, multiples of the 15 values per gripper. They may have been used for quantities not in the file, such as the per-trial maximum velocities summarised in Fig 5 (3.4±0.8, 3.3±0.7, 1±0.2, 2.9±0.2 bl/s). The file holds no maximum-velocity values to test this.
- **Why 15 values per gripper** for velocity and path, when the Methods describe ten experiments per design.
- **Why the values equal standardised draws.** They may be placeholder values, an illustration, or the output of a procedure the paper does not describe. The repository cannot tell these apart.
- **Table 1's other columns** (weight, cross section, surface area, magnetic dipole moment, maximum force) and the grasp results are not in the file and were not tested.

## Open checks

- An earlier or later version of this work (for example a chapter of the first author's PhD thesis, or a conference paper) could show another version of these data. We could not search for one: web access to the university repository was not available to us.
- Whether the radar polygons in Fig 5 were drawn from the means of the file's values. The overlay shows them close, but the vertices were not read numerically.

## Technical notes

- MATLAB's `rng(0)` and `rng('default')` both select the Mersenne Twister initialised with 5489. `randn` uses a 256-layer Marsaglia–Tsang ziggurat on 32-bit words: two words per attempt, plus extra words in the wedge and tail branches. The number of words per draw is therefore not constant.
- MATLAB's `randn` is not publicly specified. `replay.py` rebuilds it on NumPy's `RandomState(5489)` words, with the layer edges rounded to 15 significant digits. Against MATLAB's own draws for this paper (exported by `rngdetect`) it is bit-identical for most draws and otherwise within about 1e-14 (`checks.py` item 1). That residual is why 27 of the 160 values differ from the file in the last bits. With MATLAB's own draws, the recipe gives 158 of the 160 values bit-for-bit, and the other two differ by one unit in the last place (`checks.py` item 1).
- `replay.m` calls MATLAB's own `randn` in MATLAB. Under Octave, whose `randn` is a different algorithm, it loads `mt19937_seed5489_state.txt` into `zig_randn_from_state.m`, which implements the same ziggurat.
- `mean` and `std` are computed as MATLAB does for short vectors: sums in order, SD with n − 1. A pairwise sum (NumPy's default) changes some values in the last bit.
- The kit's "Generator details" table below lists one block per variable with the fitted `a + b·draw`. The standardised recipe above replaces those fits. It also covers the 15th `TravelledPath980_mm` value (draw 314), which the screen's block did not claim.
- The generic note in "Generator details" that normal draws use NumPy's polar method applies to NumPy streams. This stream is MATLAB's ziggurat, as described above. `rngdetect_replay_kit/` uses draws exported from MATLAB into text files, whereas `replay.py` regenerates them.
- Draw positions are 0-based in `replay.py`, `compare.csv` and the text, and 1-based in the MATLAB code.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-file screen, 2026-12-22).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | pone.0187441.s003.mat [AvgTestVelocity10 | `matlab:normal`, seed 0, value = `0.082124243 + 0.0125366596 * draw` | — | 165–179 | 15 of 15 |
| F2B1 | pone.0187441.s003.mat [AvgTestVelocity25 | `matlab:normal`, seed 0, value = `0.6013359763 + 0.0726846023 * draw` | — | 180–194 | 15 of 15 |
| F3B1 | pone.0187441.s003.mat [AvgTestVelocity75 | `matlab:normal`, seed 0, value = `1.6639529382 + 0.0741512843 * draw` | — | 120–134 | 15 of 15 |
| F4B1 | pone.0187441.s003.mat [AvgTestVelocity98 | `matlab:normal`, seed 0, value = `2.5930383863 + 0.4848111896 * draw` | — | 105–119 | 15 of 15 |
| F5B1 | pone.0187441.s003.mat [DragCoeff100], co | `matlab:normal`, seed 0, value = `0.3631000893 + 0.0344350678 * draw` | — | 405–414 | 10 of 10 |
| F6B1 | pone.0187441.s003.mat [DragCoeff250], co | `matlab:normal`, seed 0, value = `0.0667292142 + 0.0231543369 * draw` | — | 395–404 | 10 of 10 |
| F7B1 | pone.0187441.s003.mat [DragCoeff750], co | `matlab:normal`, seed 0, value = `0.0754028682 + 0.0360091761 * draw` | — | 415–424 | 10 of 10 |
| F8B1 | pone.0187441.s003.mat [DragCoeff980], co | `matlab:normal`, seed 0, value = `0.0403335873 + 0.0102888451 * draw` | — | 385–394 | 10 of 10 |
| F9B1 | pone.0187441.s003.mat [TravelledPath100_ | `matlab:normal`, seed 0, value = `21.776692142 + 2.732569442 * draw` | — | 255–269 | 15 of 15 |
| F10B1 | pone.0187441.s003.mat [TravelledPath250_ | `matlab:normal`, seed 0, value = `54.441730354 + 6.831423606 * draw` | — | 270–284 | 15 of 15 |
| F11B1 | pone.0187441.s003.mat [TravelledPath750_ | `matlab:normal`, seed 0, value = `163.32519106 + 20.49427082 * draw` | — | 285–299 | 15 of 15 |
| F12B1 | pone.0187441.s003.mat [TravelledPath980_ | `matlab:normal`, seed 0, value = `213.41158299 + 26.77918054 * draw` | — | 300–313 | 14 of 14 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `s1_raw_data.csv` | transcription of all 160 values of S1 Raw Data (`pone.0187441.s003.mat`) |
| `replay.py` | NumPy-only regeneration of the 160 values; writes `compare.csv`; exits non-zero on any mismatch |
| `replay.m`, `zig_randn_from_state.m`, `mt19937_seed5489_state.txt` | the same recipe in MATLAB / GNU Octave |
| `compare.csv` | variable, row, draw, published, generated (exact) and difference for every value |
| `checks.py` | the supporting observations above; writes `figure_comparison.csv` |
| `figure_comparison.csv` | Fig 5 table entries compared with the file |
| `make_overlays.py`, `overlays/figure_5_overlay.png` | Fig 5 with the file's values drawn on top (reads `sources/fig5.png`) |
| `readme_table.py` | prints the published-vs-generated table above from `compare.csv` |
| `requirements.txt` | `numpy`; `matplotlib` and `pillow` for `make_overlays.py` |
| `sources/` | downloaded material (article PDF, Fig 5 image, S1 Raw Data, S1 Text); not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
python make_overlays.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This project (ROBOTAR) has received funding from the European Research Council (ERC, https://erc.europa.eu/) under the European Union’s Horizon 2020 Research and Innovation programme (Grant Agreement #638428). The research was also supported by the National Institute of Biomedical Imaging and Bioengineering of the National Institutes of Health (NIH, https://www.nih.gov/) under Award Number R01EB017742. The content is solely the responsibility of the authors and does not necessarily represent the official views of the NIH. The funders had no role in study design, data collection and analysis, decision to publish, or preparation of the manuscript."
