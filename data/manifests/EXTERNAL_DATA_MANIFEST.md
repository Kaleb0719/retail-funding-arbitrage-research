# External Data Manifest

Cached public-market inputs and the duplicate historical development package are intentionally excluded from this public portfolio repository.

A verified backup archive was created before cleanup. It preserves original relative paths and per-file SHA-256 checksums. Its local location is intentionally omitted from public documentation.

## Excluded Raw Data

| Path | Purpose | Archived size | Public status |
|---|---|---:|---|
| `data/raw/klines.csv` | Cached Binance and Bybit kline observations | 4,719,467 bytes | Excluded |
| `data/raw/funding.csv` | Cached aligned funding histories | 222,923 bytes | Excluded |
| `data/raw/binance_instruments.csv` | Binance instrument metadata | 30,700 bytes | Excluded |
| `data/raw/bybit_instruments.csv` | Bybit instrument metadata | 26,473 bytes | Excluded |
| `data/raw/orderbooks.csv` | Cached spread and depth snapshots | 3,903 bytes | Excluded |
| `data/raw/tickers.csv` | Cached ticker and funding metadata | 4,164 bytes | Excluded |
| `data/raw/universe.csv` | Research bucket membership | 352 bytes | Excluded |

## Excluded Historical Package

`archive/funding_arbitrage_mvp/` contained a duplicate historical package with copied source code, raw datasets, reports, outputs, charts, Python bytecode, and Matplotlib runtime cache. It was backed up and removed from the public package to avoid duplicate authority and runtime artifacts.

## Included Evidence

- `data/base_case_summary.csv`
- `data/base_case_trades.csv`
- `data/break_even_summary.csv`
- `data/bucket_summary.csv`
- three historical Markdown reports
- six generated charts, with four featured in the README

## Reproducibility Boundary

The included compact outputs preserve the reported numerical results and negative conclusion. Full pipeline regeneration requires restoring the archived public-market snapshots under `data/raw/`.

Complete byte-for-byte regeneration from the public repository alone is not claimed. The public-data collection code requires no API keys, account identifiers, or private exchange access.
