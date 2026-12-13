# NI Boundary

A small offline Python tool for systematic reviewers checking whether published
noninferiority claims agree with reported confidence intervals. One row per
contrast and analysis population. No patient data or third-party dependencies.

## Try it (tested on Python 3.12)

    python ni_audit.py example.csv > report.json
    python -m unittest -v

The synthetic example intentionally exits with code 1. Compare report.json with
example.json. In the pain example lower scores are better. The upper limit is
0.7 in the intention-to-treat analysis but 1.2 in the per-protocol analysis.
Only the first clears the prespecified 1-point boundary. Check the source and
analysis plan before treating a discrepancy as an error.

## CSV contract

Use the exact header in example.csv, UTF-8, decimal points and unique IDs.
Use experimental minus control for difference, experimental divided by control
for ratio. Enter both ordered limits of the relevant interval. Never mix units
(e.g. percentage points and fractions). Use original ratios, not logarithms.

| scale | better | example boundary | strict rule |
|---|---|---:|---|
| difference | higher | -5 | lower > -5 |
| difference | lower | 5 | upper < 5 |
| ratio | higher | 0.80 | lower > 0.80 |
| ratio | lower | 1.25 | upper < 1.25 |

Enter the **signed boundary itself**, not the absolute margin. The examples
are illustrative only. Set claim to met, not_met or unknown. The JSON retains
the input and identifies the deciding bound. Flags are consistent, review_claim,
review_precision (exact contact at published precision), no_claim and invalid.
Exit 0 means all claims agree, 1 means inspect the report, 2 means file or
usage error. A repeated ID flags the later row. Always resolve duplicates.

## Scope and limitations

Research prototype. No independent validation on real publications. Checks
arithmetic only. Failure to demonstrate noninferiority does not prove inferiority.
Rounding can affect even close non-equal results. Check original precision,
confidence level, multiplicity, estimand, prespecification and population manually.
No inference across rows, margin justification, CI estimation or clinical advice.
Unsupported: one-sided incomplete intervals and transformed scales.

Background: [Interpreting the results of noninferiority trials](https://pmc.ncbi.nlm.nih.gov/articles/PMC9643416/).

Contributions welcome. Include a synthetic failing row and expected result
with a rationale. Do not submit identifiable or confidential data.
Initial implementation and tests developed with AI assistance. MIT licensed.
