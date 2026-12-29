# Retained battery-aging rank margins

29 December 2026. Apply the [signed history distinction](https://github.com/Parveen117/Publications/blob/b881b5ceb8f60432a738e2e8864646cb80a89cb9/papers/signed-seam-history/THEOREM.md) and [exact robust threshold logic](https://github.com/Parveen117/Publications/blob/b881b5ceb8f60432a738e2e8864646cb80a89cb9/papers/entropy-gates/THEOREM.md) to frozen E01-EXP-3 CALCE stage summaries. This is a deterministic sensitivity audit of the **existing** rank pattern, not a new discovery statistic, change of preregistration, re-test of NASA data, or new p-value. The EXP3 and all earlier outcomes remain unchanged. This derivative audit is stored outside the frozen E01 results namespace and has its own exact replay gate; the original canonical root is preserved.

For each cell, the six normalized transverse-response shares x_i have 15 signed pair differences x_j−x_i. With additive summary perturbations |delta_i|<=e, each pair can change by at most 2e. Thus if e<min_(i<j)|x_j−x_i|/2, every pair sign and hence the original untied Kendall rank pattern is unchanged. At equality the closest pair can tie by moving both readings toward their midpoint, proving sharpness independently of a probabilistic model. A positive endpoint increase survives for e<(x_6−x_1)/2; this statement does not preserve intermediate ordering. Two constructed six-stage sequences have identical endpoints and different rank histories, and a tie sequence has zero rank margin.

The exact decimal-rational audit retains all 90 signed pair differences from the frozen six-cell summary. Five cells have zero inversions, CS2_34 exactly one, as already reported. The common open radius preserving all six full rank patterns is approximately 0.00002952985 normalized share units, versus approximately 0.08761821 for just the direction of all six endpoint increases. The former is much tighter because early consecutive readings may be close. This does not assert that real instrument or fit uncertainties are within either radius, nor that the original combined p-value survives arbitrary outside-box corrections. Use the exact rational certificate rather than rounded explanatory numbers.

A future independent campaign can preregister a calibrated summary uncertainty profile and assess these bounds without selecting or altering the historical significance statistic. For the historical NASA/CALCE data, the stopping rules and source deviations continue to apply. No battery-life prediction, intervention control, or measured new device capability is claimed.

```sh
python -B scripts/replay_calce_rank_margin.py --self-test
python -B scripts/replay_calce_rank_margin.py
```

[Exact certificate](CALCE_RANK_MARGIN.json) · [Original E01-EXP-3 certificate](../results/E01_EXP3_CERTIFICATE.json).
