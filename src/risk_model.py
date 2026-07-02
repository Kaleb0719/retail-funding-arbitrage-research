from __future__ import annotations


def risk_buffer_rate(config: dict, api_delay_seconds: float, fill_rate: float) -> float:
    b = config["risk_buffers_bps"]
    rate_bps = b["basis"] + b["residual_delta"] + b["api_delay_per_second"] * api_delay_seconds
    rate_bps += b["partial_fill"] * (1 - fill_rate)
    rate_bps += b["one_leg"] * (1 - fill_rate)
    return rate_bps / 10000


def liquidation_flag(leverage: float, wick_shock: float, maintenance_margin: float = 0.005) -> bool:
    rough_liq_move = max(0.0, 1.0 / leverage - maintenance_margin)
    return wick_shock >= rough_liq_move


def stress_penalty_rate(config: dict, order_fail: bool = False, maintenance: bool = False) -> float:
    bps = 0.0
    if order_fail:
        bps += config["stress"]["order_fail_penalty_bps"]
    if maintenance:
        bps += config["stress"]["maintenance_penalty_bps"]
    return bps / 10000
