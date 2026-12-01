# C2 E2 — Same-occurrence controls and two-order matching decomposition

**Scope:** source-locked *retrospective* 2024 EIA D/DF 51 event BA-days, 14
original episodes, frozen 2023 historical controls, genuine candidate ERA5
A/B/C exposure data. The same 600 seeded resamples per BA/proxy and the
same adjacent-month ±2°C primary matching rule are reproduced exactly.
All pseudo-occurrences retain the sampled episode occurrence index, so
repeated original dates are never treated as novel observations.

## Two alternative calculation paths

For each paired original-episode bootstrap draw, define:

- **F:** matched-only original fixed-control mean APE contrast.
- **R:** matched-only reoptimized historical-control mean APE contrast.
- **H:** fixed occurrence set with reoptimized controls on common occurrences.
- **J:** reoptimized occurrence set with original fixed controls on common
  occurrences and reoptimized controls on its exclusive occurrences.

Two algebraically equivalent paths:

`R − F = (H − F) + (R − H)` — replacement first, coverage second.

`R − F = (J − F) + (R − J)` — coverage first, replacement second.

An order-averaged **symmetric accounting** representation is:

`Assignment_symmetric = ((H−F) + (R−J))/2`

`Coverage_symmetric = ((R−H) + (J−F))/2`

`R − F = Assignment_symmetric + Coverage_symmetric`.

This resembles averaging contributions over two ordered paths but
**does not constitute Shapley causal attribution, unique identification,
a correction for selection bias, or a valid confidence interval**.

## Common matched pseudo-occurrence control comparison

On the **intersection of F and R selected pseudo-event occurrence IDs**,
compare the mean `event_ape - fixed_control_ape` with the mean
`event_ape - refitted_control_ape`. Its difference isolates the algebraic
2023 control substitution for the same pseudo-event occurrences and
thus removes differences in event-set composition **within this restricted
intersection**. Nevertheless, the intersection is a selected subgroup
and the two algorithms impose different control reuse constraints outside
the intersection; the result cannot be generalized to all original event days.

## Reproducibility gates

The implementation requires exact replay of the original nine
source-locked A/B/C primary assignments, previous 600-draw pilot's paired
valid sample sizes and matchability/duplication counts, and the previous
real-data forward decomposition's nine aggregate totals. It tests every
nonempty bootstrap draw against the forward, reverse and symmetric
accounting identities to an absolute `1e-10` tolerance.

Source outputs contain all nine BA/proxy estimates, valid common
occurrence draws, and a per-draw audit including gains, losses, substituted
2023 control IDs, both orders, symmetric components and common-only effect.

Code: `scripts/c2_e2_bootstrap_two_order_common_support.py`.
Workflows: `.github/workflows/c2-e2-bootstrap-two-order-common-support.yml`
and `.github/workflows/c2-e2-bootstrap-two-order-common-support-tests.yml`.

The real-source CI run must complete before any numeric findings are
promoted to the paper; the source candidate geometry is not BA-approved,
the historical EIA D/DF first issuance is unverified, and no climate
causality, operational forecast skill, or model-ready data are claimed.
