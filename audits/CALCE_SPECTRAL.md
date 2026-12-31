# CALCE stage-residual spectral recognition

31 December 2026 · Monty · additive engineering pilot.

Uses the [Recognition Spectral Engine v0.1](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/tree/67414a6a5162605124283f27736e3a216c9c932e/applications/recognition_spectral)
at its immutable merged commit. The unchanged source is
[the frozen six-cell summary](../results/E01_EXP3_CERTIFICATE.json),
SHA-256 230a25d88d8b55ecfaf43be5c260fd40a3867537931fd7039a84c3e32bac9c55.
The six stage summaries in each of six cells are serialized decimal
numbers, not newly acquired raw waveforms or physically exact values.

For each cell subtract the first stage value, integer stage center 2,
Gaussian base 9/10, four quarter-turn phases, nominal discard budget
1/10,000. These are declared demonstration choices, not calibrated fault
thresholds. The source provides no hard error radii: results concern nominal
serialized data only.

The finite certificate compares every returned transform to independent
dense quarter-cycle sums and a matched conventional sparse sum. Exact
spectral evaluation retains 30 of 36 relative stage values (zero first-stage
residuals); the budget permits 28. Across four queries per cell: 144 dense
index-query terms, 120 exact nonzero terms, 112 budgeted terms; the matched
sparse baseline ties. Every complex difference is bounded by the recorded
exact discard radius, at most 1/10,000 per cell. Exact bank rank is four per
six-stage query contract, with decoder metadata excluded. The certificate
also checks order, window and alias controls.

Replay from Energy root with the pinned core checked out locally:

    PYTHONPATH=/path/to/Recognition-Kernel-Framework/applications python scripts/calce_spectral_replay.py --verify

This is stage-index spectral analysis, not an Hz waveform. No fault detection,
battery-life forecast improvement, measured hardware joules or better
performance than optimized conventional methods is established. Next:
timestamped raw traces with separately measured uncertainty and independent
labels, matched window/bins and final task, exact/sparse/FFT baselines and
same-hardware peak memory, wall-clock and joule measurement. Existing
aging-trend and interval-order evidence is untouched.

[Exact nominal replay certificate](CALCE_SPECTRAL_CERTIFICATE.json).
