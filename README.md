# NI Boundary · 0.4.0

Check published noninferiority intervals offline, one analysis at a time
or in batches. Research prototype for reviewers. No data upload required.

**[Open the app](https://sajjadalshtait.github.io/ni-boundary/)** · [Quick start](GUIDE.md) · **[Download ZIP](https://github.com/sajjadalshtait/ni-boundary/archive/refs/heads/main.zip)** · [Methods and limitations](METHODS.md) · [Sources](sources.csv)

## Open the graphical tool

1. Choose **Try demo** online. For offline use, extract the ZIP and open **index.html** in a modern browser with BigInt support.
   No Python, server or account needed. GitHub file preview shows source code.
2. Try the example, or enter the signed boundary, interval and reported claim.
   The shaded area shows the favorable side. Inspect exact values in the rule.
3. Import example.csv or benchmark.csv. Use the filter to find rows needing
   review. Select an ID to inspect it. Imports append. Clear before reimporting.
4. Export Excel, print to PDF or save all JSON before closing. Export includes hidden rows too. The interface
   supports plain decimals up to 128 characters and CSV or template XLSX files up to 2 MB
   and 5,000 rows. Use the CLI for exponent notation or larger batches.

![Offline interval review with synthetic examples](preview.png)

## Published examples and verification

101 selected report contrasts and two separate context checks are linked to
PubMed. The selection was unblinded and deliberately illustrative. Read
[METHODS.md](METHODS.md) before interpreting agreement. Run python benchmark.py
for the reproducible counts.

## Python CLI · Offline review reports

Download the repository using **Code → Download ZIP**, extract it and run
the commands below from that directory. Keep ni_audit.py and review_report.py together.

    python ni_audit.py example.csv --format html > review.html
    python ni_audit.py published.csv --format csv > checks.csv

Open review.html locally. Search by ID, filter the review queue, and match
the SHA-256 fingerprint to your source file. Reports include input values.
Store them with the same safeguards as the source. Use UTF-8 output and
different input and output paths. The CSV is a summary keyed by line and ID.
For exact original IDs use JSON (CSV prefixes formula-like IDs with an apostrophe).

**Example review queue** from example.csv

| Analysis | Deciding limit | Strict rule | Action |
|---|---:|---|---|
| pain_ITT | 0.7 | upper < 1 | Consistent |
| pain_PP | 1.2 | upper < 1 | Check reported claim |
| recovery | 0.80 | lower > 0.8 | Check unrounded limit |
| risk | 1.22 | upper < 1.25 | No claim recorded |

## Published examples

[Two worked cases](published.csv) illustrate arithmetic only. Values were
transcribed from abstracts, without patient data or independent adjudication.

* [OVIVA, PMID 30699315](https://pubmed.ncbi.nlm.nih.gov/30699315/), abstract
  Methods and Results, Figure 2 caption. Failure, oral minus IV in percentage
  points. Prespecified 90% CI [-4.9, 2.2]. Upper 2.2 < 7.5, criterion met.
* [PHARE final, PMID 31178155](https://pubmed.ncbi.nlm.nih.gov/31178155/),
  abstract Methods, Findings and Interpretation. As printed, the adjusted
  disease-free survival hazard ratio interval [0.93, 1.25] contains 1.15.
  Upper 1.25 exceeds the margin, so noninferiority was not demonstrated.
  This checks the printed interval and boundary only. Verify group ordering
  against the full analysis before reusing this contrast.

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
usage error. All rows sharing a trimmed ID are invalid. Always resolve duplicates.

## Reproducibility

Run python -m unittest -v from the repository root. The suite includes
630 sign-reversal comparisons, reciprocal ratio cases, published examples,
the original JSON fixture, malformed rows and output escaping.
[Change history](CHANGELOG.md) · [Contributing](CONTRIBUTING.md)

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
