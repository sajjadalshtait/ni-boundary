# Published interval check • 0.3.0

## What was tested

Can the programs compare a supplied two-sided interval with a supplied
noninferiority boundary, and how does that comparison relate to the conclusion
recorded during extraction? The programs do not extract the evidence themselves.

## Sampling and interpretation

PubMed ESearch, 14 December 2026, default ordering, retmax 1000:
`noninferiority[tiab] AND margin[tiab] AND randomized controlled trial[pt]`.
The query returned 3,207 hits. [Screen](screen.csv) freezes the first 1,000
PMIDs. PubMed EFetch XML abstracts were retrieved in batches of up to 80.
Numeric patterns for margins, 90% or 95% CIs and noninferiority language
were used to shortlist examples. An AI assistant selected a convenience
sample after viewing numbers and claim language. Unselected records were
not adjudicated as exclusions. This was not a systematic review.

[Sources](sources.csv) links to PubMed and gives nominal interval levels,
NCT identifiers when detected in abstracts and selected contrast notes.
Match the CI endpoints in [benchmark.csv](benchmark.csv) to the abstract.
One contrast was selected per PMID. No repeated extracted NCT number across
reports was identified. Not every report supplied an NCT number, so distinct
PMIDs do not establish distinct underlying trials. These are published
aggregate numbers, not patient data. The original two examples in published.csv
are excluded from these counts.

* Retain reported numeric units (e.g. percentage points as points). For
  differences, put the signed limit on the unacceptable side of zero.
  A positive margin magnitude for a beneficial response becomes a negative
  lower boundary. Direction refers to the **reported contrast**, which may
  reverse arm order or represent a reduction. For ratios the null is 1.
* Code an explicit positive conclusion for the selected comparison as met.
  Failure to demonstrate NI or inconclusive evidence is not_met, not proof
  of inferiority. Compare at printed precision. Equality needs review.
* Labels were assigned with intervals visible. No blinded second extraction,
  clinical adjudication, protocol review or independent validation was done.
  Selection and interpretation can inflate agreement. Do not infer diagnostic
  accuracy, sensitivity, specificity, or prevalence from these counts.

## Results

|Selected comparisons|Reported met|Reported not established|Agreement|
|---|---:|---:|---:|
|Difference, higher favorable|65|11|76/76|
|Difference, lower favorable|13|7|20/20|
|Ratio, lower favorable|4|1|5/5|
|Total|82|19|101/101|

92 intervals at 95%, 9 at 90%. No higher-favorable ratio in this sample.
The CLI and browser produced the same decisions. This is apparent agreement
on selected examples. The arithmetic cross-check uses rational numbers on
the same inputs, not independently sourced reference data.

## Two additional context tests

These were deliberately separated because the comparisons are not simple
binary claim checks. They are retained in [context.csv](context.csv).

* [PMID 40683298](https://pubmed.ncbi.nlm.nih.gov/40683298/). The modified
  intention-to-treat lower limit of -9.1 clears -12. The per-protocol lower
  limit of -12.8 does not. Pairing only the former with the overall negative
  conclusion deliberately triggers review_claim. This is a scope mismatch,
  not evidence of a publication error.
* [PMID 40412428](https://pubmed.ncbi.nlm.nih.gov/40412428/). The printed
  risk ratio upper limit and boundary both equal 1.15. The abstract uses
  qualified language, so the claim was left unknown. review_precision
  means obtain unrounded estimates and check the planned test.

## Reproduce

From the extracted directory run:

    python benchmark.py
    python -m unittest -v

The first command checks source IDs and independently computes signed
clearance using fractions. To check numbers against original records, export
PubMed XML for the PMIDs in sources.csv, then run:

    python check_sources.py records.xml

Multiple XML files may be supplied. This checks only that the printed pair
appears together and the margin magnitude occurs near "margin". It cannot
verify units, sign interpretation, population, choice of endpoint or claim.
The initial check used the retrieved XML, which is not bundled.

Optional UI tests require Python Playwright with NI_CHROMIUM set to a local
Chromium executable. With that environment variable set, run the unittest
command above. The browser tests compare all 109 rows (101 + 2 context +
4 synthetic + 2 earlier illustrations), including flags and deciding limits.
Use independent, prespecified, blinded human extraction and trial-level
deduplication before attempting performance estimation.

## 0.4.0 implementation checks

The published examples above apply to the NI interval check only. Planning
is a separate normal approximation. The optional browser suite compares
729 input combinations with SciPy normal quantiles and CDFs. Install SciPy
alongside Playwright for this check. Browser tests also exercise strict
equivalence containment, threshold contact, mixed-scale plot filtering,
Excel template round-trip and review export. These tests do not validate
study assumptions or replace independent scientific review.
