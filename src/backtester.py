from __future__ import annotations

import pandas as pd


BASE_SYMBOLS = ["BTCUSDT", "ETHUSDT", "SOLUSDT"]
CAPITAL = 1000.0
LEVERAGE = 1.0
NOTIONAL = CAPITAL * LEVERAGE


def align_base_funding(funding: pd.DataFrame) -> pd.DataFrame:
    if funding.empty:
        return pd.DataFrame()
    f = funding[funding["symbol"].isin(BASE_SYMBOLS)].copy()
    if f.empty:
        return pd.DataFrame()
    f["funding_time"] = pd.to_datetime(f["funding_time"], utc=True, format="mixed").dt.floor("s")
    wide = (
        f.pivot_table(
            index=["symbol", "funding_time"],
            columns="exchange",
            values="funding_rate",
            aggfunc="last",
        )
        .reset_index()
        .dropna(subset=["binance", "bybit"])
    )
    return wide.sort_values(["symbol", "funding_time"]).reset_index(drop=True)


def precompute_proxies(config: dict, frames: dict[str, pd.DataFrame]) -> dict[str, dict[str, float]]:
    orderbooks = frames.get("orderbooks", pd.DataFrame())
    klines = frames.get("klines", pd.DataFrame())
    proxies: dict[str, dict[str, float]] = {}
    basis_by_symbol = _basis_proxy_by_symbol(klines)

    for symbol in BASE_SYMBOLS:
        bucket = "A" if symbol in {"BTCUSDT", "ETHUSDT"} else "B"
        spread_proxy = _spread_proxy(orderbooks, symbol)
        depth_penalty = _depth_penalty(orderbooks, symbol, NOTIONAL)
        slippage_proxy = config["slippage_bps"][bucket]["base"] / 10000
        proxies[symbol] = {
            "bucket": bucket,
            "basis_proxy": basis_by_symbol.get(symbol, 0.0003),
            "spread_proxy": spread_proxy,
            "depth_penalty": depth_penalty,
            "slippage_proxy": slippage_proxy,
        }
    return proxies


def _basis_proxy_by_symbol(klines: pd.DataFrame) -> dict[str, float]:
    if klines.empty:
        return {}
    k = klines[klines["symbol"].isin(BASE_SYMBOLS)].copy()
    if k.empty:
        return {}
    k["time"] = pd.to_datetime(k["time"], utc=True, format="mixed")
    out: dict[str, float] = {}
    for symbol, g in k.groupby("symbol"):
        closes = g.pivot_table(index="time", columns="exchange", values="close", aggfunc="last").dropna()
        if {"binance", "bybit"}.issubset(closes.columns) and not closes.empty:
            out[symbol] = float((closes["binance"] / closes["bybit"] - 1).abs().median())
    return out


def _spread_proxy(orderbooks: pd.DataFrame, symbol: str) -> float:
    if orderbooks.empty or "spread_bps" not in orderbooks.columns:
        return 0.0002
    rows = orderbooks[orderbooks["symbol"] == symbol]
    vals = pd.to_numeric(rows["spread_bps"], errors="coerce").dropna()
    if vals.empty:
        return 0.0002
    return float(vals.mean() / 10000)


def _depth_penalty(orderbooks: pd.DataFrame, symbol: str, notional: float) -> float:
    if orderbooks.empty or "depth_1pct_usdt" not in orderbooks.columns:
        return 0.0005
    rows = orderbooks[orderbooks["symbol"] == symbol]
    vals = pd.to_numeric(rows["depth_1pct_usdt"], errors="coerce")
    vals = vals[vals > 0].dropna()
    if vals.empty:
        return 0.0005
    min_depth = float(vals.min())
    if notional <= min_depth * 0.01:
        return 0.0
    if notional <= min_depth * 0.05:
        return 0.0005
    return 0.002


def choose_legs(binance_rate: float, bybit_rate: float) -> tuple[str, str, float, float, float]:
    # Funding cashflow: long pays rate, short receives rate. Negative rates invert cashflow.
    option_short_binance = binance_rate - bybit_rate
    option_short_bybit = bybit_rate - binance_rate
    if option_short_binance >= option_short_bybit:
        long_exchange = "bybit"
        short_exchange = "binance"
        leg_cashflows = [binance_rate, -bybit_rate]
    else:
        long_exchange = "binance"
        short_exchange = "bybit"
        leg_cashflows = [-binance_rate, bybit_rate]
    received_rate = sum(x for x in leg_cashflows if x > 0)
    paid_rate = abs(sum(x for x in leg_cashflows if x < 0))
    gross_rate = received_rate - paid_rate
    return long_exchange, short_exchange, received_rate, paid_rate, gross_rate


def run_base_case(config: dict, frames: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, pd.DataFrame]:
    events = align_base_funding(frames.get("funding", pd.DataFrame()))
    proxies = precompute_proxies(config, frames)
    rows = []

    taker_fee_rate = config["fees"]["binance"]["taker"] + config["fees"]["bybit"]["taker"]
    threshold = config["thresholds"]["base"]

    for _, event in events.iterrows():
        symbol = event["symbol"]
        proxy = proxies[symbol]
        long_exchange, short_exchange, received_rate, paid_rate, gross_rate = choose_legs(
            float(event["binance"]),
            float(event["bybit"]),
        )

        open_fee = NOTIONAL * taker_fee_rate
        close_fee = NOTIONAL * taker_fee_rate
        spread_cost = NOTIONAL * proxy["spread_proxy"]
        slippage_cost = NOTIONAL * (2 * proxy["slippage_proxy"])
        basis_cost = NOTIONAL * proxy["basis_proxy"]
        depth_cost = NOTIONAL * proxy["depth_penalty"]
        total_cost = open_fee + close_fee + spread_cost + slippage_cost + basis_cost + depth_cost
        funding_received = NOTIONAL * received_rate
        funding_paid = NOTIONAL * paid_rate
        gross_funding_spread = funding_received - funding_paid
        net_pnl = gross_funding_spread - total_cost
        net_return = net_pnl / NOTIONAL
        pass_or_skip = "PASS" if net_return > threshold else "SKIP"
        skip_reason = "" if pass_or_skip == "PASS" else f"net_return <= base threshold {threshold:.4%}"

        rows.append(
            {
                "symbol": symbol,
                "funding_time": event["funding_time"],
                "long_exchange": long_exchange,
                "short_exchange": short_exchange,
                "funding_received": funding_received,
                "funding_paid": funding_paid,
                "gross_funding_spread": gross_funding_spread,
                "open_fee": open_fee,
                "close_fee": close_fee,
                "spread_cost": spread_cost,
                "slippage_cost": slippage_cost,
                "basis_cost": basis_cost + depth_cost,
                "net_return": net_return,
                "net_pnl": net_pnl,
                "pass_or_skip": pass_or_skip,
                "skip_reason": skip_reason,
            }
        )

    trades = pd.DataFrame(rows)
    return trades, summarize_base_case(trades)


def summarize_base_case(trades: pd.DataFrame) -> pd.DataFrame:
    columns = [
        "trade_count",
        "win_rate",
        "avg_gross_funding",
        "avg_total_cost",
        "avg_net_return",
        "total_net_pnl",
        "best_symbol",
        "worst_symbol",
    ]
    if trades.empty:
        return pd.DataFrame([{col: None for col in columns}])

    total_cost = trades[["open_fee", "close_fee", "spread_cost", "slippage_cost", "basis_cost"]].sum(axis=1)
    by_symbol = trades.groupby("symbol")["net_pnl"].sum()
    row = {
        "trade_count": int(len(trades)),
        "win_rate": float((trades["net_pnl"] > 0).mean()),
        "avg_gross_funding": float((trades["gross_funding_spread"] / NOTIONAL).mean()),
        "avg_total_cost": float((total_cost / NOTIONAL).mean()),
        "avg_net_return": float(trades["net_return"].mean()),
        "total_net_pnl": float(trades["net_pnl"].sum()),
        "best_symbol": str(by_symbol.idxmax()),
        "worst_symbol": str(by_symbol.idxmin()),
    }
    return pd.DataFrame([row], columns=columns)
