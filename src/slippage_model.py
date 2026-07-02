from __future__ import annotations


def bucket_slippage_rate(config: dict, bucket: str, multiplier: float = 1.0) -> float:
    return config["slippage_bps"][bucket]["base"] / 10000 * multiplier


def spread_rate(orderbooks, symbol: str) -> float:
    rows = orderbooks[orderbooks.symbol == symbol] if not orderbooks.empty else orderbooks
    vals = [float(x) for x in rows.get("spread_bps", []) if x == x]
    if not vals:
        return 0.0002
    return sum(vals) / len(vals) / 10000


def depth_penalty_rate(orderbooks, symbol: str, notional: float) -> float:
    rows = orderbooks[orderbooks.symbol == symbol] if not orderbooks.empty else orderbooks
    vals = [float(x) for x in rows.get("depth_1pct_usdt", []) if x == x and float(x) > 0]
    if not vals:
        return 0.0005
    min_depth = min(vals)
    if notional <= min_depth * 0.01:
        return 0.0
    if notional <= min_depth * 0.05:
        return 0.0005
    return 0.002
