# Verification at companion preparation

- Python 3.12.16, Matplotlib available.
- Source compiled successfully; 14 unittest tests passed with zero skips and zero failures. Tests covered schema validation, zero citation preservation, CSV roundtrips, DOI deduplication, ambiguous duplicate handling, screening, known citation ranking, graphs, statistics, time holdout, qualitative agreement/triangulation, local JSONL conversion, SQLite idempotence and end-to-end CLI including pending-only output.
- Synthetic bibliometric run seed 42: 185 input records including five duplicates, 180 canonical, 147 included, 60 candidates. Exclusions: 11 relevance, 13 non-journal, 9 pending. Input invented solely for software checks. Synthetic holdout MAE 0.514 for loglinear vs 0.500 for naive baseline, illustrating that extrapolation need not outperform a simple baseline.
- Separate local event demo: 120 invented events, processed locally using SQLite. No cloud or production-scale performance claim.
- No actual corpus or coding sample examined, no historical study metrics reproduced, no coverage percentage measured.
- For real-data release, run full tests, verify source permission and snapshot dates, obtain human review and actual annotations, report missingness and interpret independently. Do not alter test data or code to force published counts.

## Independent re-verification (2026-12-16)

Rebuilt from the supplied bundle (24 of 24 files) and re-run on Windows 11, Python 3.11.9, Matplotlib 3.11.2.

- `compileall`: clean.
- **First run: 14 tests, 1 error.** `stream_demo.process` used `with sqlite3.connect(...)`, which commits or rolls back but never closes the connection. On Windows the database file stayed locked and could not be deleted. Fixed with `contextlib.closing`; regression test `test_stream_releases_database_file` added, including the error path (invalid event).
- **After the fix: 15 tests, 0 failures, 0 skipped.**
- Measured line and branch coverage of `bdais`: **93%** (484 statements, 192 branches; `coverage` 7.x).
- Synthetic run (seed 42) reproduces the earlier counts: 185 raw, 180 canonical, 147 included, 60 shortlisted. Screen counts: 11 relevance, 13 non-journal, 9 pending. Forecast holdout MAE 0.514 vs naive 0.500.
- `overview.png` and `keyword_network.png` inspected: both render and carry the "SYNTHETIC software fixture" label.
- Static scan: no network imports, no credentials, all SQL values bound by parameter.
- Not done: no real corpus, no Linux or CI run, no reproduction of the paper's figures.
