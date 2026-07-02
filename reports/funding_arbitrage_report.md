# Funding Arbitrage Research Overview

This report summarizes the research direction and the final interpretation of the Binance vs Bybit perpetual funding spread arbitrage study under retail execution assumptions.

## Research Scope

- Exchanges: Binance USD-M perpetuals and Bybit USDT perpetuals
- Trader profile: non-VIP retail trader
- Rebates: none
- Execution speed: normal API/manual-style retail execution
- Base execution: all taker
- Base capital: 1000 USDT
- Base leverage: 1x

## Research Stages

1. Base case research on BTCUSDT, ETHUSDT, and SOLUSDT.
2. Break-even and sensitivity analysis across fees, maker fill rates, funding multiples, slippage, timing, and Bucket B symbols.
3. Final conclusion based on whether realistic retail execution can overcome total costs.

## Core Result

The base case produced a strongly negative expected return:

- trade_count: 126
- win_rate: 0.00%
- avg_gross_funding: 0.0043%
- avg_total_cost: 0.2940%
- avg_net_return: -0.2897%
- total_net_pnl: -365.0702 USDT

Break-even analysis did not rescue the strategy:

- No tested fee structure reached break-even.
- Even zero fees remained negative.
- Maker fill rates up to 100% did not break even.
- Funding would need to be roughly 68.4x under all-taker assumptions.
- Bucket B was worse than the major-coin reference set.

## Final Interpretation

Funding spread arbitrage is structurally unsuitable for non-VIP retail traders under realistic execution assumptions. The problem is not fees alone; it is the combination of insufficient funding spread, taker fees, spread, slippage, basis cost, and execution uncertainty.

This is a research conclusion, not trading advice.
