# Contributing to NI Boundary

Run the suite from the repository root with python -m unittest -v.
Include the Python version and a minimal synthetic CSV in bug reports.
Specify contrast direction, units, interval level, expected flag and why.
Never post patient data, unpublished extracts or credentials.

For methodological changes, open an issue describing the source and the
decision rule first. Provide a stable citation and exact table or figure,
analysis population, estimand and margin. Explain any conversion explicitly.
Add tests for both directions, equality and a counterexample. Document any
changes in output or exit status in CHANGELOG.md.

For a proposed validation set, keep the expected decisions separate from
software output. Record independent reviewers and resolve disagreements
before comparing classifications. Do not label examples as external validation.
