# Adaptive retained order on the frozen CALCE battery summaries

30 December 2026. Additive application of the recognition/complementary-memory
distinction from [adaptive EMK geometry](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/blob/bb6aac5f08f8ca6d2d8312ecb85eda57a2fc5e3b/calculus/04-emk-connection/ADAPTIVE_EMK_GEOMETRY.md)
and [global adaptive acquisition phase II](https://github.com/Monty-Dabas/Recognition-Kernel-Framework/pull/25)
to the existing [rank stability audit](CALCE_RANK_MARGIN.md). This is a
deterministic retrospective structural result on six frozen real-data cell
summaries, not a new battery measurement or discovery statistic.

## Exact recognition and minimum retained comparisons

Let x_i be the normalized stage share, with independently additive errors
|d_i| <= e as in the earlier audit. Define i <_e j iff x_j-x_i > 2e.
This is equivalent to strict inequality in every error-box state: its
minimum difference is x_j-x_i-2e, attained at the box vertex d_i=e,d_j=-e.
At equality strict order is not guaranteed. The relation is asymmetric and
transitive (summing two strictly positive margins exceeds 4e, hence 2e).
Every finite strict partial order has a unique transitive reduction: keep
i -> j exactly when no k satisfies i <_e k <_e j. By induction on the
number of intervening elements, all other relations are recovered by paths
of retained edges. Any edge set drawn from the order and reconstructing it
by transitivity must contain every cover: a longer path would contradict
the definition of a cover. This proves both sufficiency and minimality
for this **comparison-only** representation, not minimal physical samples,
unrestricted encodings or storage bytes.

For a strict total order on six stages, five adjacent-in-value comparisons
suffice instead of all fifteen. This retains chronological inversions because
the cover labels remain original stage indices. Under wider uncertainty the
order need not be total; the actual transitive reduction is computed instead
of assuming a five-edge chain. The original 90 numeric differences remain
in their original certificate; a sign-only representation cannot recover
their magnitudes, the rank margins, or experimental statistics.

## Exact retrospective replay

The actual frozen E01-EXP3 certificate is read with decimal-rational parsing
and verified against SHA256 230a25d88d8b55ecfaf43be5c260fd40a3867537931fd7039a84c3e32bac9c55.
The original six cells have the recorded five monotone patterns and one
inversion. In the strict full-rank common radius, all 90 relations reconstruct
from 30 cover edges. At the exact rank radius one strict pair becomes
undetermined. The endpoint radius preserves fewer pair relations, and at its
boundary at least one endpoint may tie. The numerical box choices are
diagnostic, not measured instrument uncertainty.

| Closed box radius | Robust strict pairs | Essential cover pairs |
|---|---:|---:|
| 0 | 90 | 30 |
| Half of full-rank radius | 90 | 30 |
| Exact full-rank radius | 89 | 30 |
| Exact endpoint radius | 25 | 25 |
| 1/4 | 0 | 0 |

The 90-to-30 count concerns comparison relations, not battery data acquisition,
storage volume, degradation prediction or power efficiency. A matched conventional
partial-order transitive reduction yields the identical result.

Independent controls enumerate all box vertices and all candidate comparison
subsets on 64 three-stage vectors at three radii (192 exact cases), verify the
unique minimal reduction, and test same-endpoint/different-history and boundary
tie controls. Original evidence and significance criteria unchanged.

    python -B scripts/replay_calce_recognition_order.py --self-test
    python -OB scripts/replay_calce_recognition_order.py --self-test
    python -B scripts/replay_calce_recognition_order.py

[Exact certificate](CALCE_RECOGNITION_ORDER.json).
