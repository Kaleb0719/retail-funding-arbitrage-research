from __future__ import annotations


def round_trip_fee_rate(fees: dict, binance_liquidity: str, bybit_liquidity: str) -> float:
    return 2 * fees["binance"][binance_liquidity] + 2 * fees["bybit"][bybit_liquidity]


def fee_usdt(notional: float, fee_rate: float) -> float:
    return notional * fee_rate
