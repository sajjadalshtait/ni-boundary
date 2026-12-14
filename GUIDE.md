# NI Boundary 0.4.0 • Quick start

[Launch](https://sajjadalshtait.github.io/ni-boundary/) → **Try demo** → choose
**Needs review**. Compare pain_PP and recovery. The first upper limit exceeds
the boundary and the second interval touches it. Check unrounded values
before drawing conclusions. Clear synthetic rows before importing.

### Inputs and privacy

No account is required. The application processes data in the browser and
contains no analytics. GitHub hosts the page and can receive web requests.
Use a downloaded copy for offline work. Do not enter patient identifiers.
Use synthetic inputs when opening a public issue. Report version, platform,
expected rule and observed behavior. Never include unpublished patient data.

Use a seven-column CSV or a values-only one-sheet XLSX based on the template.
Enter percentages as **plain numbers in percentage points**, not formatted
spreadsheet percentages. Cells are read as stored, not as displayed.
Avoid dates, exponent notation, macros and formulas. Use simple text IDs.
The XLSX reader expects sheet1.xml and supports common numeric and text cells.
It is not a general workbook converter. Exports include extra outcome fields
and are not input templates. Always verify the imported rows against the source.
The bundled Excel compression library is fflate 0.8.4, MIT, with its notice
in index.html.

### Interpretation

The interval plot compares each pair of limits with a row-specific threshold.
Dots are thresholds, not point estimates. No pooling, weighting or model fitting
occurs. Filter to comparable contrasts first. Print includes the current
filter and expanded panels. Verify page breaks and use JSON for a full record.

The equivalence panel requires both prespecified limits and a matching confidence
interval (e.g. 90% for two one-sided 5% tests under usual test/CI duality).
Equality is flagged conservatively. Alternative NI margins are exploratory.
They cannot replace the prospectively specified margin.

The planning panel is separate from the interval check. For common SD s,
positive margin m, expected difference d (higher favorable), and standard
normal quantile z, required analyzable n per arm is the ceiling of
2 × [s × (z(1−α) + z(power)) / (m+d)]², minimum two.
Power at planned n is Φ[√(n/2) × (m+d)/s − z(1−α)].
This is a known-variance normal approximation, not an exact t calculation.
It assumes independent equal arms, m+d > 0, no dropouts and one test.
It is unsuitable for binary outcomes, survival, clusters, repeated measures
and formal protocol decisions without specialist review.

References: [equivalence and NI](https://pmc.ncbi.nlm.nih.gov/articles/PMC2701110/)
and [CONSORT extension](https://pubmed.ncbi.nlm.nih.gov/23268518/).
The eight reporting prompts are a partial aid, not a compliance certificate.

### Distribution and maintenance

To install the Python CLI locally from the extracted project, run
`python -m pip install .`, then `ni-boundary example.csv`.
The CLI checks NI and generates reports. Planning, Excel and equivalence
are web interface features. Cite the version using CITATION.cff or BibTeX.
For maintenance, review issue reports, document resolved cases with tests,
and track GitHub traffic separately from voluntary reports of research use.
Visitors and clones do not establish scientific adoption.
