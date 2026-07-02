# Portfolio Package Audit

Generated: 2026-07-02

## Status

- package_path: `funding-arbitrage-research/`
- package_scope: `RESEARCH_ONLY_RETAIL_FUNDING_ARBITRAGE_COST_VIABILITY_STUDY`
- research_logic_modified: false
- numerical_results_modified: false
- methodology_modified: false
- src_modified: false
- config_modified: false
- total_files: 33
- total_size_MB: 0.3255 MB
- public_release_ready: true

## Included Reports

- `reports/base_case_report.md`
- `reports/break_even_report.md`
- `reports/funding_arbitrage_report.md`

## Featured Charts

- `charts/gross_funding_vs_total_cost.png`
- `charts/fee_sensitivity.png`
- `charts/funding_multiple_sensitivity.png`
- `charts/maker_fill_sensitivity.png`

The figures are offline diagnostics and sensitivity analyses. They do not imply deployable arbitrage.

## Included Compact Outputs

- `data/base_case_summary.csv`
- `data/base_case_trades.csv`
- `data/break_even_summary.csv`
- `data/bucket_summary.csv`

## Excluded Public Material

- all seven files formerly under `data/raw/`
- the 40-file duplicate `archive/funding_arbitrage_mvp/` package
- Python bytecode and Matplotlib runtime cache contained in that archive

The excluded material was backed up and checksum-verified before removal. See `data/manifests/EXTERNAL_DATA_MANIFEST.md`.

## Validation Results

- secret_scan_result: `PASS; no credential values, API secrets, private keys, or environment files detected`
- large_file_check_result: `PASS; 0 files over 25 MB; largest file is 46,610 bytes`
- runtime_artifact_check_result: `PASS; no Python bytecode, caches, logs, temporary state, or databases detected`
- archive_check_result: `PASS; duplicate historical package absent`
- trading_capability_check_result: `PASS; public market-data retrieval and offline simulation only; no account access, order submission, or live execution`
- manifest_result: `PASS; 33 files listed with matching paths and byte sizes`
- automated_tests_result: `NOT_RUN; no test suite is included`

## Public-Safety Verdict

`READY_FOR_PUBLIC_RELEASE`

No commit, push, GitHub metadata change, or GitHub release was performed.
