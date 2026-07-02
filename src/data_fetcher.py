from __future__ import annotations

import json
import time
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import pandas as pd


BINANCE = "https://fapi.binance.com"
BYBIT = "https://api.bybit.com"


@dataclass
class FetchResult:
    frames: dict[str, pd.DataFrame]
    warnings: list[str]


def utc_ms(dt: datetime) -> int:
    return int(dt.replace(tzinfo=timezone.utc).timestamp() * 1000)


def http_json(url: str, params: dict[str, Any] | None = None, timeout: int = 15) -> Any:
    if params:
        url = f"{url}?{urlencode(params)}"
    req = Request(url, headers={"User-Agent": "small-retail-funding-arb-research/1.0"})
    with urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def safe_get(url: str, params: dict[str, Any] | None, warnings: list[str], label: str) -> Any | None:
    try:
        time.sleep(0.08)
        return http_json(url, params)
    except Exception as exc:
        warnings.append(f"{label}: {type(exc).__name__}: {exc}")
        return None


def load_config(path: str | Path) -> dict[str, Any]:
    text = Path(path).read_text(encoding="utf-8")
    try:
        import yaml  # type: ignore

        return yaml.safe_load(text)
    except Exception:
        return json.loads(text)


def binance_exchange_info(warnings: list[str]) -> pd.DataFrame:
    data = safe_get(f"{BINANCE}/fapi/v1/exchangeInfo", None, warnings, "binance exchangeInfo")
    rows = []
    for item in (data or {}).get("symbols", []):
        if item.get("contractType") == "PERPETUAL" and item.get("quoteAsset") == "USDT":
            rows.append(
                {
                    "exchange": "binance",
                    "symbol": item["symbol"],
                    "status": item.get("status"),
                    "base_asset": item.get("baseAsset"),
                    "tick_size": _filter_value(item, "PRICE_FILTER", "tickSize"),
                    "step_size": _filter_value(item, "LOT_SIZE", "stepSize"),
                    "min_qty": _filter_value(item, "LOT_SIZE", "minQty"),
                    "min_notional": _filter_value(item, "MIN_NOTIONAL", "notional"),
                }
            )
    return pd.DataFrame(rows)


def _filter_value(item: dict[str, Any], ftype: str, key: str) -> str | None:
    for f in item.get("filters", []):
        if f.get("filterType") == ftype:
            return f.get(key)
    return None


def bybit_instruments(warnings: list[str]) -> pd.DataFrame:
    rows = []
    cursor = None
    while True:
        params = {"category": "linear", "limit": 1000}
        if cursor:
            params["cursor"] = cursor
        data = safe_get(f"{BYBIT}/v5/market/instruments-info", params, warnings, "bybit instruments")
        result = (data or {}).get("result", {})
        for item in result.get("list", []):
            if item.get("quoteCoin") == "USDT" and item.get("contractType") == "LinearPerpetual":
                rows.append(
                    {
                        "exchange": "bybit",
                        "symbol": item["symbol"],
                        "status": item.get("status"),
                        "base_asset": item.get("baseCoin"),
                        "funding_interval_minutes": item.get("fundingInterval"),
                        "tick_size": item.get("priceFilter", {}).get("tickSize"),
                        "qty_step": item.get("lotSizeFilter", {}).get("qtyStep"),
                        "min_order_qty": item.get("lotSizeFilter", {}).get("minOrderQty"),
                        "min_notional": item.get("lotSizeFilter", {}).get("minNotionalValue"),
                    }
                )
        cursor = result.get("nextPageCursor")
        if not cursor:
            break
    return pd.DataFrame(rows)


def current_tickers(symbols: list[str], warnings: list[str]) -> pd.DataFrame:
    rows = []
    bdata = safe_get(f"{BINANCE}/fapi/v1/premiumIndex", None, warnings, "binance premiumIndex")
    for item in bdata or []:
        if item.get("symbol") in symbols:
            rows.append(
                {
                    "exchange": "binance",
                    "symbol": item["symbol"],
                    "mark_price": float(item.get("markPrice") or 0),
                    "index_price": float(item.get("indexPrice") or 0),
                    "last_funding_rate": float(item.get("lastFundingRate") or 0),
                    "next_funding_time": pd.to_datetime(item.get("nextFundingTime"), unit="ms", utc=True),
                    "funding_interval_hours": None,
                }
            )
    ydata = safe_get(f"{BYBIT}/v5/market/tickers", {"category": "linear"}, warnings, "bybit tickers")
    for item in (ydata or {}).get("result", {}).get("list", []):
        if item.get("symbol") in symbols:
            rows.append(
                {
                    "exchange": "bybit",
                    "symbol": item["symbol"],
                    "mark_price": float(item.get("markPrice") or 0),
                    "index_price": float(item.get("indexPrice") or 0),
                    "last_funding_rate": float(item.get("fundingRate") or 0),
                    "next_funding_time": pd.to_datetime(int(item.get("nextFundingTime") or 0), unit="ms", utc=True),
                    "funding_interval_hours": None,
                }
            )
    return pd.DataFrame(rows)


def funding_history(exchange: str, symbol: str, start_ms: int, end_ms: int, warnings: list[str]) -> pd.DataFrame:
    if exchange == "binance":
        data = safe_get(
            f"{BINANCE}/fapi/v1/fundingRate",
            {"symbol": symbol, "startTime": start_ms, "endTime": end_ms, "limit": 1000},
            warnings,
            f"binance funding {symbol}",
        )
        rows = [
            {
                "exchange": "binance",
                "symbol": r["symbol"],
                "funding_time": pd.to_datetime(r["fundingTime"], unit="ms", utc=True),
                "funding_rate": float(r["fundingRate"]),
                "mark_price": float(r.get("markPrice") or 0),
            }
            for r in data or []
        ]
        return pd.DataFrame(rows)
    data = safe_get(
        f"{BYBIT}/v5/market/funding/history",
        {"category": "linear", "symbol": symbol, "startTime": start_ms, "endTime": end_ms, "limit": 200},
        warnings,
        f"bybit funding {symbol}",
    )
    rows = [
        {
            "exchange": "bybit",
            "symbol": r["symbol"],
            "funding_time": pd.to_datetime(int(r["fundingRateTimestamp"]), unit="ms", utc=True),
            "funding_rate": float(r["fundingRate"]),
            "mark_price": None,
        }
        for r in (data or {}).get("result", {}).get("list", [])
    ]
    return pd.DataFrame(rows)


def orderbook_snapshot(exchange: str, symbol: str, warnings: list[str]) -> dict[str, Any]:
    if exchange == "binance":
        data = safe_get(f"{BINANCE}/fapi/v1/depth", {"symbol": symbol, "limit": 20}, warnings, f"binance depth {symbol}")
        bids = data.get("bids", []) if data else []
        asks = data.get("asks", []) if data else []
    else:
        data = safe_get(
            f"{BYBIT}/v5/market/orderbook",
            {"category": "linear", "symbol": symbol, "limit": 25},
            warnings,
            f"bybit depth {symbol}",
        )
        result = (data or {}).get("result", {})
        bids = result.get("b", [])
        asks = result.get("a", [])
    if not bids or not asks:
        return {"exchange": exchange, "symbol": symbol, "bid": None, "ask": None, "spread_bps": None, "depth_1pct_usdt": 0}
    bid = float(bids[0][0])
    ask = float(asks[0][0])
    mid = (bid + ask) / 2
    depth = 0.0
    for price, qty in bids + asks:
        p = float(price)
        if abs(p / mid - 1) <= 0.01:
            depth += p * float(qty)
    return {"exchange": exchange, "symbol": symbol, "bid": bid, "ask": ask, "spread_bps": (ask - bid) / mid * 10000, "depth_1pct_usdt": depth}


def klines_5m(exchange: str, symbol: str, start_ms: int, end_ms: int, warnings: list[str]) -> pd.DataFrame:
    if exchange == "binance":
        data = safe_get(
            f"{BINANCE}/fapi/v1/klines",
            {"symbol": symbol, "interval": "5m", "startTime": start_ms, "endTime": end_ms, "limit": 1000},
            warnings,
            f"binance klines {symbol}",
        )
        rows = data or []
        return pd.DataFrame(
            [{"exchange": exchange, "symbol": symbol, "time": pd.to_datetime(r[0], unit="ms", utc=True), "open": float(r[1]), "high": float(r[2]), "low": float(r[3]), "close": float(r[4]), "volume": float(r[5])} for r in rows]
        )
    data = safe_get(
        f"{BYBIT}/v5/market/kline",
        {"category": "linear", "symbol": symbol, "interval": "5", "start": start_ms, "end": end_ms, "limit": 1000},
        warnings,
        f"bybit klines {symbol}",
    )
    rows = (data or {}).get("result", {}).get("list", [])
    return pd.DataFrame(
        [{"exchange": exchange, "symbol": symbol, "time": pd.to_datetime(int(r[0]), unit="ms", utc=True), "open": float(r[1]), "high": float(r[2]), "low": float(r[3]), "close": float(r[4]), "volume": float(r[5])} for r in rows]
    )


def build_symbol_universe(config: dict[str, Any], warnings: list[str]) -> tuple[dict[str, list[str]], pd.DataFrame, pd.DataFrame]:
    binfo = binance_exchange_info(warnings)
    yinfo = bybit_instruments(warnings)
    common = sorted(set(binfo.symbol).intersection(set(yinfo.symbol))) if not binfo.empty and not yinfo.empty else []
    buckets = config["buckets"]
    universe = {
        "A": [s for s in buckets["A"] if s in common],
        "B": [s for s in buckets["B"] if s in common],
        "C": [s for s in buckets["C_seed"] if s in common],
    }
    if common:
        now = datetime.now(timezone.utc)
        start_ms = utc_ms(now - timedelta(days=config["lookback_days"]))
        end_ms = utc_ms(now)
        scores = []
        for sym in common[:150]:
            fb = funding_history("binance", sym, start_ms, end_ms, warnings)
            fy = funding_history("bybit", sym, start_ms, end_ms, warnings)
            if not fb.empty or not fy.empty:
                allf = pd.concat([fb, fy], ignore_index=True)
                scores.append((sym, allf.funding_rate.abs().mean()))
        ranked = [s for s, _ in sorted(scores, key=lambda x: x[1], reverse=True)[:20]]
        universe["C"] = list(dict.fromkeys(universe["C"] + ranked))[:20]
    return universe, binfo, yinfo


def fetch_all(config: dict[str, Any]) -> FetchResult:
    warnings: list[str] = []
    universe, binfo, yinfo = build_symbol_universe(config, warnings)
    symbols = sorted({s for vals in universe.values() for s in vals})
    now = datetime.now(timezone.utc)
    start_ms = utc_ms(now - timedelta(days=config["lookback_days"]))
    end_ms = utc_ms(now)
    funding = []
    klines = []
    books = []
    for sym in symbols:
        for ex in ["binance", "bybit"]:
            funding.append(funding_history(ex, sym, start_ms, end_ms, warnings))
            klines.append(klines_5m(ex, sym, start_ms, end_ms, warnings))
            books.append(orderbook_snapshot(ex, sym, warnings))
    frames = {
        "binance_instruments": binfo,
        "bybit_instruments": yinfo,
        "tickers": current_tickers(symbols, warnings),
        "funding": pd.concat([f for f in funding if not f.empty], ignore_index=True) if any(not f.empty for f in funding) else pd.DataFrame(),
        "klines": pd.concat([k for k in klines if not k.empty], ignore_index=True) if any(not k.empty for k in klines) else pd.DataFrame(),
        "orderbooks": pd.DataFrame(books),
        "universe": pd.DataFrame([(b, s) for b, vals in universe.items() for s in vals], columns=["bucket", "symbol"]),
    }
    return FetchResult(frames=frames, warnings=warnings)


def save_frames(frames: dict[str, pd.DataFrame], base: str | Path) -> None:
    base = Path(base)
    base.mkdir(parents=True, exist_ok=True)
    for name, df in frames.items():
        df.to_csv(base / f"{name}.csv", index=False)
