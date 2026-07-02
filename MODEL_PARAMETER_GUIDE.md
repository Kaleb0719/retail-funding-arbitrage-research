# Model Parameter Guide

`config.yaml` defines offline research and sensitivity assumptions. It is not a live trading configuration.

## Scope And Paths

- `lookback_days`: cached research-window request used during data collection.
- `data_dir`: local research-data directory.
- `output_dir`: local generated-output directory.

## Capital And Leverage

- `capital_usdt`: hypothetical capital levels used for scenario analysis.
- `leverage`: hypothetical leverage values used to scale modeled exposure and stress calculations.

These values do not control an account or exchange position.

## Timing Assumptions

- `entry_minutes_before_funding`: hypothetical entry timing before settlement.
- `exit_seconds_after_funding`: hypothetical exit timing after settlement.
- `api_delay_seconds`: modeled delay used in risk-cost calculations.

No scheduler or live timing loop is included.

## Research Thresholds

- `thresholds.base`
- `thresholds.conservative`
- `thresholds.very_conservative`

These are offline classification thresholds for simulated net returns, not trade triggers.

## Fees And Execution Modes

- `fees`: modeled maker and taker fee rates for Binance and Bybit.
- `execution_modes`: hypothetical maker/taker combinations and fill rates.

Terms such as `all_taker`, `both_maker`, and `fill_rate` describe cost scenarios. They do not submit, amend, or cancel orders.

## Asset Buckets

- Bucket A: major-coin reference universe.
- Bucket B: medium-cap comparison universe.
- `C_seed`: candidate symbols reserved for research scoping; Bucket C is not part of the final tested conclusion.

## Slippage And Risk Buffers

- `slippage_bps`: assumed slippage by liquidity bucket.
- `risk_buffers_bps`: modeled penalties for partial fills, one-leg exposure, API delay, basis, and residual delta.

These parameters convert execution uncertainty into conservative simulated costs.

## Stress Inputs

- `slippage_multipliers`
- `funding_multipliers`
- `wick_shocks`
- `maintenance_penalty_bps`
- `order_fail_penalty_bps`

These are offline stress-test inputs. “Order failure” is a hypothetical penalty term; there is no order-submission implementation.

## Safety Boundary

The configuration contains no API keys, secrets, account identifiers, private endpoints, live-operation flags, or execution credentials.
