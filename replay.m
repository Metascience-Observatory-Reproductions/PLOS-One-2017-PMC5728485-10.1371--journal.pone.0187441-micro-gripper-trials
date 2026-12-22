% Regenerate all 160 values of S1 Raw Data (pone.0187441.s003.mat) of Ongaro et al.,
% "Design, characterization and control of thermally-responsive and magnetically-actuated
% micro-grippers at the air-water interface", PLoS ONE 12(12): e0187441 (2017),
% https://doi.org/10.1371/journal.pone.0187441, from MATLAB's default random stream.
% Runs in MATLAB and in GNU Octave.
%
% MATLAB: rng('default') (the Mersenne Twister seeded with 5489, same as rng(0)); randn is MATLAB's own.
% Octave's randn is a different algorithm, so there the same Mersenne Twister state
% (mt19937_seed5489_state.txt: 624 words, then a position line) is loaded into
% zig_randn_from_state.m, which rebuilds MATLAB's ziggurat transform.
% Draw numbers below are 1-based (draw k here is position k-1 in replay.py).

nz = 425;
if exist('OCTAVE_VERSION', 'builtin')
  z = zig_randn_from_state(nz, 'mt19937_seed5489_state.txt');
else
  rng('default');
  z = randn(nz, 1);
end
printf('first draws: %.4f %.4f %.4f %.4f  (MATLAB: 0.5377 1.8339 -2.2588 0.8622)\n', z(1:4));

% ---- the recipe -----------------------------------------------------------------------------
G = struct();
% average velocity (mm/s) = body length (mm) x (mean + SD x standardised draws), in bl/s
x = z(106:120); zs = (x - mean(x)) / std(x); G.AvgTestVelocity980_mm = 0.98*2.6   + 0.98*0.6*zs;
x = z(121:135); zs = (x - mean(x)) / std(x); G.AvgTestVelocity750_mm = 0.75*2.224 + 0.75*0.124*zs;
x = z(166:180); zs = (x - mean(x)) / std(x); G.AvgTestVelocity100_mm = 0.1*0.782  + 0.1*0.118*zs;
x = z(181:195); zs = (x - mean(x)) / std(x); G.AvgTestVelocity250_mm = 0.25*2.3975 + 0.25*0.216*zs;
% travelled path: 60 draws standardised together to 216.7 +- 30 body lengths, then x body length
x = z(256:315); zs = (x - mean(x)) / std(x); path_bl = 216.7 + 30*zs;
G.TravelledPath100_mm = path_bl(1:15) * 0.1;
G.TravelledPath250_mm = path_bl(16:30) * 0.25;
G.TravelledPath750_mm = path_bl(31:45) * 0.75;
G.TravelledPath980_mm = path_bl(46:60) * 0.98;
% drag coefficient: standardised draws scaled to the Table 1 mean and SD
x = z(386:395); zs = (x - mean(x)) / std(x); G.DragCoeff980 = 0.04 + 0.01*zs;
x = z(396:405); zs = (x - mean(x)) / std(x); G.DragCoeff250 = 0.06 + 0.02*zs;
x = z(406:415); zs = (x - mean(x)) / std(x); G.DragCoeff100 = 0.37 + 0.03*zs;
x = z(416:425); zs = (x - mean(x)) / std(x); G.DragCoeff750 = 0.07 + 0.02*zs;

% ---- compare with the transcription of S1 Raw Data --------------------------------------------
fid = fopen('s1_raw_data.csv'); fgetl(fid);
C = textscan(fid, '%s %f %f', 'Delimiter', ','); fclose(fid);
names = C{1}; rows = C{2}; vals = C{3};
n_ok = 0; n_all = numel(vals);
for i = 1:n_all
  g = G.(names{i})(rows(i));
  n_ok = n_ok + (abs(vals(i) - g) <= 1e-13 * max(1, abs(vals(i))));
end
f = fieldnames(G);
for j = 1:numel(f)
  sel = strcmp(names, f{j});
  ok = sum(abs(vals(sel) - G.(f{j})(rows(sel))) <= 1e-13 * max(1, abs(vals(sel))));
  printf('%-24s %d of %d reproduced\n', f{j}, ok, sum(sel));
end
printf('\n%d of %d values reproduced.\n', n_ok, n_all);
