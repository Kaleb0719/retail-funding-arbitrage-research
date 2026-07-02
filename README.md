# Retail Funding Arbitrage Viability Research

Research only. No live trading. No execution. No orders. No account access. Not financial advice. Under the tested non-VIP retail execution assumptions, Binance–Bybit funding spread arbitrage was not economically viable.

## TL;DR

Ordinary funding spreads were much smaller than modeled retail execution costs. In the BTCUSDT, ETHUSDT, and SOLUSDT base case, average gross funding was `0.0043%` while average total cost was `0.2940%`, producing an average net return of `-0.2897%` across `126` aligned events.

Fee reductions, maker-fill assumptions, funding multiples, timing variations, and a separate medium-cap comparison did not rescue the tested thesis. The correct outcome was to reject deployment, preserve the negative result, and treat the project as a cost-viability case study.

## Table of Contents

- [Project Summary](#1-project-summary)
- [Research Question](#2-research-question)
- [Scope Boundary](#3-scope-boundary)
- [Dataset](#4-dataset)
- [Cost Model and Assumptions](#5-cost-model-and-assumptions)
- [Methodology](#6-methodology)
- [Validation Design](#7-validation-design)
- [Results](#8-results)
- [Why This Was Not Deployed](#9-why-this-was-not-deployed)
- [Lessons Learned](#10-lessons-learned)
- [Selected Charts](#11-selected-charts)
- [Model-Parameter Interpretation](#12-model-parameter-interpretation)
- [Reproducibility Scope](#13-reproducibility-scope)
- [Repository Structure](#14-repository-structure)
- [Limitations](#15-limitations)
- [Future Research](#16-future-research)
- [License](#license)

## 1. Project Summary

This repository evaluates whether a non-VIP retail trader could earn positive expected value from Binance–Bybit perpetual funding spread arbitrage after realistic execution costs.

It is an offline research and simulation package, not an arbitrage system. The implementation models hypothetical legs, fees, spread, slippage, basis costs, fill rates, timing, and risk buffers; it does not connect to accounts or submit orders.

The central result is negative: under the tested assumptions, the funding spread was insufficient to overcome total modeled costs.

## 2. Research Question

Can a small retail trader with no VIP fee tier, no rebates, and normal execution speed generate positive expected value from Binance–Bybit perpetual funding spread arbitrage?

## 3. Scope Boundary

The main conclusion is deliberately narrow:

> In BTCUSDT, ETHUSDT, and SOLUSDT during the cached research window, under non-VIP all-taker retail execution assumptions, Binance–Bybit funding spread arbitrage was not viable.

The separate Bucket B comparison tested medium-cap symbols under the same research framework. It was not part of the `126`-event base case.

The study does not claim that every perpetual market, historical period, or rare extreme-funding event is impossible to arbitrage. Those cases require separate event-conditioned evidence and stronger execution modeling.

## 4. Dataset

### Base case

- Exchanges: Binance USD-M and Bybit USDT perpetuals
- Symbols: BTCUSDT, ETHUSDT, SOLUSDT
- Aligned events: `126`
- Inputs: funding history, klines, instrument metadata, tickers, and order-book snapshots

### Bucket B comparison

- Symbols: SOLUSDT, XRPUSDT, DOGEUSDT, ADAUSDT, LINKUSDT, AVAXUSDT, LTCUSDT
- Aligned events: `294`
- Purpose: medium-cap sensitivity comparison, separate from the base case

SOLUSDT appears in both groups as a bridge between the major-coin and medium-cap universes. Bucket C speculative or micro-cap markets were not included in the final conclusion.

Raw public-market snapshots are archived outside the public package. Compact historical result tables remain under `data/`.

## 5. Cost Model and Assumptions

Base assumptions:

- Trader profile: non-VIP, no rebates, no market-maker program
- Capital: `1000 USDT`
- Leverage: `1x`
- Execution: all taker
- Entry: `5` minutes before funding settlement
- Exit: `1` minute after funding settlement
- Modeled costs: exchange fees, spread, slippage, basis proxy, and depth penalty

The model also evaluates alternative fee levels, maker/taker combinations, maker fill rates, funding multiples, slippage multipliers, timing combinations, and stress assumptions.

These are offline scenario inputs. They are not exchange credentials, live settings, recommendations, or instructions to trade. See `MODEL_PARAMETER_GUIDE.md`.

## 6. Methodology

```text
Public Market Data
        |
        v
Funding Event Alignment
        |
        v
Execution Cost Modeling
        |
        v
Base-Case Simulation
        |
        v
Break-Even and Sensitivity Analysis
        |
        v
Bucket Comparison
        |
        v
Research Conclusion
```

The study compares the modeled funding received across two hypothetical perpetual legs with the costs required to open and close those legs. Results are summarized by event, symbol, execution scenario, and sensitivity dimension.

## 7. Validation Design

The research was divided into three phases:

1. A fixed major-coin base case under all-taker retail assumptions
2. Sequential break-even and sensitivity checks
3. A separate Bucket B medium-cap comparison

Sensitivity dimensions were evaluated sequentially rather than as a nested full-grid optimization. This limits combinatorial overfitting and keeps the interpretation tied to specific assumptions.

The decision rule was practical: if ordinary funding income could not cover modeled costs even under increasingly favorable assumptions, the thesis would not proceed to deployment.

## 8. Results

### Base case

| Metric | Result |
|---|---:|
| trade_count | `126` |
| win_rate | `0.00%` |
| avg_gross_funding | `0.0043%` |
| avg_total_cost | `0.2940%` |
| avg_net_return | `-0.2897%` |
| total_net_pnl | `-365.0702 USDT` |

The `0.00%` win rate does not indicate a direction bug. Gross funding spreads were consistently smaller than modeled total costs.

### Break-even and sensitivity checks

- No tested fee structure reached break-even.
- Even zero fees remained negative at approximately `-0.0897%` per event.
- Maker fill rates of `30%`, `50%`, `70%`, and `100%` did not break even.
- The analytical all-taker funding multiple required was approximately `68.4x`.
- The both-maker `100%` fill funding multiple required was approximately `39.5x`.

### Bucket B comparison

| Metric | Result |
|---|---:|
| trade_count | `294` |
| win_rate | `0.00%` |
| avg_gross_funding | `0.0048%` |
| avg_total_cost | `0.3653%` |
| avg_net_return | `-0.3605%` |
| total_net_pnl | `-1059.7896 USDT` |

The slightly larger funding spread in Bucket B was more than offset by higher modeled costs. Moving into medium-cap markets did not improve viability in the tested sample.

## 9. Why This Was Not Deployed

The tested thesis was not economically viable. Average funding income was too small relative to fees, spread, slippage, basis costs, and execution uncertainty.

More favorable fee and maker-fill assumptions still failed to establish break-even performance. Deploying after that evidence would contradict the purpose of the viability test.

No live execution engine, account access, position management, order submission, or autonomous trading capability is included.

## 10. Lessons Learned

- A nominally market-neutral structure is not automatically low-risk or profitable.
- Execution costs can dominate an apparently positive funding spread.
- Fee reduction alone cannot rescue a structurally insufficient edge.
- Maker assumptions require realistic fill and adverse-selection treatment.
- Expanding into less-liquid symbols can increase costs faster than funding income.
- Rejecting an economically invalid thesis is a useful research result.

## 11. Selected Charts

### Gross funding versus total cost

![Gross Funding vs Total Cost](charts/gross_funding_vs_total_cost.png)

This primary diagnostic compares modeled funding income with total execution costs. The cost gap explains the negative base-case result and does not represent a live trading signal.

### Fee sensitivity

![Fee Sensitivity](charts/fee_sensitivity.png)

This simulation shows the effect of reducing fee assumptions. Even the zero-fee scenario remained negative because non-fee costs still exceeded ordinary funding income.

### Funding multiple sensitivity

![Funding Multiple Sensitivity](charts/funding_multiple_sensitivity.png)

This diagnostic shows how much larger funding would need to become before the modeled structure approached break-even. It is a scenario test, not a forecast.

### Maker fill sensitivity

![Maker Fill Sensitivity](charts/maker_fill_sensitivity.png)

This simulation compares hypothetical maker-fill assumptions. A modeled fill-rate improvement does not represent observed execution or a deployable opportunity.

## 12. Model-Parameter Interpretation

`config.yaml` contains offline research assumptions for capital, leverage, fee levels, execution modes, fill rates, timing, slippage, and risk buffers.

The words “execution,” “leverage,” “fill,” and “order failure” describe simulation scenarios only. The configuration contains no API credentials, account identifiers, exchange keys, order endpoints, or live-operation switches.

## 13. Reproducibility Scope

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

After restoring the externally archived public-market cache to `data/raw/`, the base case can be rebuilt with:

```bash
python src/main.py --mode base
```

The break-even analysis can then be run with:

```bash
python src/main.py --mode break-even
```

Compact historical outputs and reports are included. Exact input snapshots and the duplicate development archive are excluded from the public package and preserved in a verified private backup. Complete byte-for-byte regeneration from the public repository alone is therefore not claimed.

No automated test suite is included in this documentation-only release.

## 14. Repository Structure

- `src/`: research-only data retrieval, cost modeling, simulation, sensitivity analysis, and reporting
- `reports/`: base-case, break-even, and final research reports
- `charts/`: diagnostic and sensitivity figures; four are featured in this README
- `data/`: compact historical result tables only
- `data/manifests/`: package inventory and external-data boundary
- `config.yaml`: offline model and sensitivity assumptions
- `MODEL_PARAMETER_GUIDE.md`: interpretation of configuration fields

## 15. Limitations

- The main conclusion covers the tested major-coin and Bucket B samples, not every perpetual market.
- The base case contains `126` aligned events across three symbols.
- Bucket B is a separate comparison and contains `294` events.
- The cached research window is not a multi-year regime study.
- Public REST data does not provide full historical order-book replay.
- Spread and depth use cached snapshots and proxies.
- Slippage is modeled rather than measured from real fills.
- Maker fill rates are sensitivity assumptions, not observed execution.
- Queue position, post-only cancellation, and adverse selection are not fully simulated.
- Cross-exchange portfolio margin and operational risks are simplified.
- Raw input snapshots are excluded from the public package.
- The study establishes non-viability under tested assumptions, not a universal impossibility result.

## 16. Future Research

These are research directions, not deployment plans:

- Event-conditioned study of predefined extreme funding-spread periods
- Longer samples spanning multiple market regimes
- Improved order-book replay and fill-quality modeling
- Cross-exchange comparison under explicitly versioned fee schedules
- Offline robustness checks for liquidity and adverse-selection assumptions

## License

Code and documentation are provided under the MIT License. This remains a research-only educational case study, not financial advice or a trading deployment.
