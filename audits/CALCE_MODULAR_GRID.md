# RSE v0.2 — Exact CALCE stage residual reconstruction

31 December 2026 · Monty.

The [frozen six-cell summary](../results/E01_EXP3_CERTIFICATE.json)
and declared first-stage reference, q=9/10 and center 2 from the
v0.1 pilot are retained. The [pinned merged modular engine](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/9b8709fda15130109ca8cab4163b7e354f0b31a5/applications/recognition_spectral/MODULAR_GRIDS.md)
uses grids 3 and 4 on each six-stage nominal weighted relative vector.
Rank 6 is exactly sufficient: all 36 nominal coefficients are reconstructed
exactly. 42 occupied raw bin values reduce to 36 additive channels, which
ties the six direct values per cell and excludes shared metadata.
The inverse squared-energy factor is 12 for each six-index support contract
(the tree has seven occupied residue vertices). An independent dense residue
sum and direct pointwise vector match all six cells; the smaller-grid blind
control is rejected. Exact rational absolute bounds are in the certificate.

    PYTHONPATH=/path/to/pinned/RKF/applications python scripts/calce_modular_grid_replay.py --verify

[Certificate](CALCE_MODULAR_GRID_CERTIFICATE.json).
These are stage-index serialized nominal values, not newly acquired Hz
waveforms. Squared mathematical coefficient energy is not physical joules;
a hardware/measurement error model, calibrated absolute tolerance and
matched real-time benchmark are required before any operational claim.
