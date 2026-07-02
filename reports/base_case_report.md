# Base Case Funding Arbitrage Research

Scope: Binance vs Bybit, BTCUSDT/ETHUSDT/SOLUSDT only.

Fixed assumptions:
- capital = 1000 USDT
- leverage = 1x
- execution = all taker
- entry = funding before 5 minutes
- exit = funding after 1 minute
- slippage = base assumption
- funding stress = normal

## Summary

| trade_count | win_rate | avg_gross_funding | avg_total_cost | avg_net_return | total_net_pnl | best_symbol | worst_symbol |
|---:|---:|---:|---:|---:|---:|---|---|
| 126 | 0.0000% | 0.0043% | 0.2940% | -0.2897% | -365.0702 | ETHUSDT | SOLUSDT |

## Conclusion

Base case result: win_rate=0.0000%, avg_gross_funding=0.0043%, avg_total_cost=0.2940%, avg_net_return=-0.2897%, total_net_pnl=-365.0702 USDT.

## Output Files

- `data/base_case_trades.csv`
- `data/base_case_summary.csv`
- `base_case_report.md`

## Warnings
- Rebuilt from cached raw CSV data.