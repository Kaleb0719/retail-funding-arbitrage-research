from __future__ import annotations

import math
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path(__file__).resolve().parent / ".mplconfig"))

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from data_fetcher import load_config


NOTIONAL = 1000.0
MAJOR_SYMBOLS = ["BTCUSDT", "ETHUSDT", "SOLUSDT"]
BUCKET_B_SYMBOLS = ["SOLUSDT", "XRPUSDT", "DOGEUSDT", "ADAUSDT", "LINKUSDT", "AVAXUSDT", "LTCUSDT"]


def load_frames(data_dir: Path) -> dict[str, pd.DataFrame]:
    frames = {}
    for path in data_dir.glob("*.csv"):
        frames[path.stem] = pd.read_csv(path)
    return frames


def align_funding(funding: pd.DataFrame, symbols: list[str]) -> pd.DataFrame:
    if funding.empty:
        return pd.DataFrame()
    f = funding[funding["symbol"].isin(symbols)].copy()
    f["funding_time"] = pd.to_datetime(f["funding_time"], utc=True, format="mixed").dt.floor("s")
    wide = (
        f.pivot_table(index=["symbol", "funding_time"], columns="exchange", values="funding_rate", aggfunc="last")
        .reset_index()
        .dropna(subset=["binance", "bybit"])
        .sort_values(["symbol", "funding_time"])
    )
    return wide.reset_index(drop=True)


def precompute_proxies(config: dict, frames: dict[str, pd.DataFrame], symbols: list[str]) -> dict[str, dict[str, float]]:
    orderbooks = frames.get("orderbooks", pd.DataFrame())
    klines = frames.get("klines", pd.DataFrame())
    basis = precompute_basis(klines, symbols)
    proxies = {}
    for symbol in symbols:
        bucket = "A" if symbol in {"BTCUSDT", "ETHUSDT"} else "B"
        proxies[symbol] = {
            "bucket": bucket,
            "basis": basis.get(symbol, 0.0003),
            "spread": spread_proxy(orderbooks, symbol),
            "depth_penalty": depth_penalty(orderbooks, symbol),
            "slippage": config["slippage_bps"][bucket]["base"] / 10000,
        }
    return proxies


def precompute_basis(klines: pd.DataFrame, symbols: list[str]) -> dict[str, float]:
    if klines.empty:
        return {}
    k = klines[klines["symbol"].isin(symbols)].copy()
    if k.empty:
        return {}
    k["time"] = pd.to_datetime(k["time"], utc=True, format="mixed")
    out = {}
    for symbol, g in k.groupby("symbol"):
        closes = g.pivot_table(index="time", columns="exchange", values="close", aggfunc="last").dropna()
        if {"binance", "bybit"}.issubset(closes.columns) and not closes.empty:
            out[symbol] = float((closes["binance"] / closes["bybit"] - 1).abs().median())
    return out


def spread_proxy(orderbooks: pd.DataFrame, symbol: str) -> float:
    if orderbooks.empty or "spread_bps" not in orderbooks:
        return 0.0002
    vals = pd.to_numeric(orderbooks.loc[orderbooks["symbol"] == symbol, "spread_bps"], errors="coerce").dropna()
    return float(vals.mean() / 10000) if not vals.empty else 0.0002


def depth_penalty(orderbooks: pd.DataFrame, symbol: str) -> float:
    if orderbooks.empty or "depth_1pct_usdt" not in orderbooks:
        return 0.0005
    vals = pd.to_numeric(orderbooks.loc[orderbooks["symbol"] == symbol, "depth_1pct_usdt"], errors="coerce")
    vals = vals[vals > 0].dropna()
    if vals.empty:
        return 0.0005
    min_depth = float(vals.min())
    if NOTIONAL <= min_depth * 0.01:
        return 0.0
    if NOTIONAL <= min_depth * 0.05:
        return 0.0005
    return 0.002


def funding_edge(row: pd.Series) -> float:
    return abs(float(row["binance"]) - float(row["bybit"]))


def scenario_rates(config: dict, scenario: str) -> tuple[float, float]:
    fees = config["fees"]
    if scenario == "all_taker":
        return fees["binance"]["taker"] + fees["bybit"]["taker"], fees["binance"]["taker"] + fees["bybit"]["taker"]
    if scenario == "one_maker_one_taker":
        open_rate = fees["binance"]["maker"] + fees["bybit"]["taker"]
        close_rate = fees["binance"]["maker"] + fees["bybit"]["taker"]
        return open_rate, close_rate
    if scenario == "both_maker":
        return fees["binance"]["maker"] + fees["bybit"]["maker"], fees["binance"]["maker"] + fees["bybit"]["maker"]
    raise ValueError(f"unknown scenario {scenario}")


def simulate(
    config: dict,
    events: pd.DataFrame,
    proxies: dict[str, dict[str, float]],
    scenario: str = "all_taker",
    fill_rate: float = 1.0,
    funding_mult: float = 1.0,
    slippage_mult: float = 1.0,
    fee_mult: float = 1.0,
    entry_min: int = 5,
    exit_sec: int = 60,
    label: str = "",
) -> pd.DataFrame:
    rows = []
    open_rate, close_rate = scenario_rates(config, scenario)
    open_rate *= fee_mult
    close_rate *= fee_mult
    failure_penalty_rate = (config["risk_buffers_bps"]["partial_fill"] + config["risk_buffers_bps"]["one_leg"]) / 10000
    timing_mult = math.sqrt((entry_min + exit_sec / 60) / 6)
    for _, event in events.iterrows():
        symbol = event["symbol"]
        p = proxies[symbol]
        gross_rate = funding_edge(event) * funding_mult
        open_fee = open_rate
        close_fee = close_rate
        spread = p["spread"]
        slippage = 2 * p["slippage"] * slippage_mult
        basis = p["basis"] * timing_mult + p["depth_penalty"]
        full_trade_cost = open_fee + close_fee + spread + slippage + basis
        if scenario == "all_taker":
            expected_gross = gross_rate
            expected_cost = full_trade_cost
        else:
            expected_gross = gross_rate * fill_rate
            expected_cost = full_trade_cost * fill_rate + failure_penalty_rate * (1 - fill_rate)
        net_return = expected_gross - expected_cost
        rows.append(
            {
                "label": label,
                "scenario": scenario,
                "fill_rate": fill_rate,
                "funding_mult": funding_mult,
                "slippage_mult": slippage_mult,
                "fee_mult": fee_mult,
                "entry_min": entry_min,
                "exit_sec": exit_sec,
                "symbol": symbol,
                "funding_time": event["funding_time"],
                "gross_funding": gross_rate,
                "total_cost": expected_cost,
                "net_return": net_return,
                "net_pnl": net_return * NOTIONAL,
            }
        )
    return pd.DataFrame(rows)


def summarize(trades: pd.DataFrame, group_cols: list[str]) -> pd.DataFrame:
    rows = []
    for keys, g in trades.groupby(group_cols, dropna=False):
        if not isinstance(keys, tuple):
            keys = (keys,)
        row = dict(zip(group_cols, keys))
        row.update(
            {
                "trade_count": int(len(g)),
                "win_rate": float((g["net_pnl"] > 0).mean()),
                "avg_gross_funding": float(g["gross_funding"].mean()),
                "avg_total_cost": float(g["total_cost"].mean()),
                "avg_net_return": float(g["net_return"].mean()),
                "total_net_pnl": float(g["net_pnl"].sum()),
            }
        )
        rows.append(row)
    return pd.DataFrame(rows)


def line_chart(df: pd.DataFrame, x: str, y: str, title: str, path: Path, hue: str | None = None) -> None:
    fig, ax = plt.subplots(figsize=(8, 4.5))
    if hue:
        for name, g in df.groupby(hue):
            ax.plot(g[x], g[y] * 100, marker="o", label=str(name))
        ax.legend()
    else:
        ax.plot(df[x], df[y] * 100, marker="o")
    ax.axhline(0, color="black", linewidth=1)
    ax.set_title(title)
    ax.set_xlabel(x)
    ax.set_ylabel("avg_net_return (%)")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def nearest_break_even(df: pd.DataFrame, param: str) -> str:
    ok = df[df["avg_net_return"] >= 0]
    if ok.empty:
        return "not reached"
    return str(ok.sort_values(param).iloc[0][param])


def write_report(report_dir: Path, summary: pd.DataFrame, answers: dict[str, str], chart_files: list[Path]) -> Path:
    report_dir.mkdir(parents=True, exist_ok=True)
    report = report_dir / "break_even_report.md"
    lines = [
        "# Break-even / Sensitivity Analysis",
        "",
        "Cached data only. Analyses are run sequentially, not as a nested full-grid stress test.",
        "",
        "## Key Answers",
        "",
    ]
    for k, v in answers.items():
        lines.append(f"- {k}: {v}")
    lines.extend(["", "## Scenario Summary", ""])
    show_cols = ["analysis", "scenario", "fill_rate", "funding_mult", "slippage_mult", "fee_mult", "entry_min", "exit_sec", "trade_count", "win_rate", "avg_gross_funding", "avg_total_cost", "avg_net_return", "total_net_pnl"]
    lines.append(markdown_table(summary[[c for c in show_cols if c in summary.columns]]))
    lines.extend(["", "## Charts", ""])
    for path in chart_files:
        lines.append(f"- {path.name}")
    lines.extend(
        [
            "",
            "## Final Conclusion",
            "",
            answers["final_conclusion"],
        ]
    )
    report.write_text("\n".join(lines), encoding="utf-8")
    return report


def markdown_table(df: pd.DataFrame) -> str:
    if df.empty:
        return "No rows."
    cols = list(df.columns)
    lines = ["| " + " | ".join(cols) + " |", "| " + " | ".join(["---"] * len(cols)) + " |"]
    for _, row in df.iterrows():
        vals = []
        for col in cols:
            val = row[col]
            if isinstance(val, float):
                vals.append(f"{val:.6f}")
            else:
                vals.append("" if pd.isna(val) else str(val))
        lines.append("| " + " | ".join(vals) + " |")
    return "\n".join(lines)


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    config = load_config(root / "config.yaml")
    raw_dir = root / "data" / "raw"
    data_dir = root / "data"
    report_dir = root / "reports"
    chart_dir = root / "charts"
    data_dir.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)
    chart_dir.mkdir(parents=True, exist_ok=True)
    frames = load_frames(raw_dir)

    major_events = align_funding(frames["funding"], MAJOR_SYMBOLS)
    major_proxies = precompute_proxies(config, frames, MAJOR_SYMBOLS)
    bucket_b_events = align_funding(frames["funding"], BUCKET_B_SYMBOLS)
    bucket_b_proxies = precompute_proxies(config, frames, BUCKET_B_SYMBOLS)

    all_summaries = []

    fee_frames = []
    for scenario in ["all_taker", "one_maker_one_taker", "both_maker"]:
        fill_rates = [1.0] if scenario == "all_taker" else [0.3, 0.5, 0.7, 1.0]
        for fill in fill_rates:
            fee_frames.append(simulate(config, major_events, major_proxies, scenario=scenario, fill_rate=fill, label="fee_maker"))
    fee_summary = summarize(pd.concat(fee_frames, ignore_index=True), ["scenario", "fill_rate"])
    fee_summary.insert(0, "analysis", "fee_maker")
    all_summaries.append(fee_summary)

    fee_mult_frames = [
        simulate(config, major_events, major_proxies, scenario="all_taker", fee_mult=m, label="fee_mult")
        for m in [0.0, 0.1, 0.25, 0.5, 0.75, 1.0]
    ]
    fee_mult_summary = summarize(pd.concat(fee_mult_frames, ignore_index=True), ["fee_mult"])
    fee_mult_summary.insert(0, "analysis", "fee_level")
    all_summaries.append(fee_mult_summary)

    funding_frames = [
        simulate(config, major_events, major_proxies, scenario="all_taker", funding_mult=m, label="funding_mult")
        for m in [0.5, 1.0, 1.5, 2.0, 3.0, 5.0]
    ]
    funding_summary = summarize(pd.concat(funding_frames, ignore_index=True), ["funding_mult"])
    funding_summary.insert(0, "analysis", "funding_mult")
    all_summaries.append(funding_summary)

    slippage_frames = [
        simulate(config, major_events, major_proxies, scenario="all_taker", slippage_mult=m, label="slippage_mult")
        for m in [0.5, 1.0, 2.0, 5.0]
    ]
    slippage_summary = summarize(pd.concat(slippage_frames, ignore_index=True), ["slippage_mult"])
    slippage_summary.insert(0, "analysis", "slippage_mult")
    all_summaries.append(slippage_summary)

    timing_frames = []
    for entry in [1, 3, 5, 10]:
        for exit_sec in [10, 30, 60, 180]:
            timing_frames.append(simulate(config, major_events, major_proxies, scenario="all_taker", entry_min=entry, exit_sec=exit_sec, label="timing"))
    timing_summary = summarize(pd.concat(timing_frames, ignore_index=True), ["entry_min", "exit_sec"])
    timing_summary.insert(0, "analysis", "timing")
    all_summaries.append(timing_summary)

    bucket_frames = [
        simulate(config, bucket_b_events, bucket_b_proxies, scenario="all_taker", label="bucket_b"),
        simulate(config, major_events, major_proxies, scenario="all_taker", label="major_reference"),
    ]
    bucket_summary = summarize(pd.concat(bucket_frames, ignore_index=True), ["label"])
    bucket_summary.insert(0, "analysis", "bucket_compare")
    all_summaries.append(bucket_summary)

    summary = pd.concat(all_summaries, ignore_index=True)
    summary.to_csv(data_dir / "break_even_summary.csv", index=False)

    chart_files = [
        chart_dir / "fee_sensitivity.png",
        chart_dir / "maker_fill_sensitivity.png",
        chart_dir / "funding_multiple_sensitivity.png",
        chart_dir / "slippage_sensitivity.png",
        chart_dir / "timing_sensitivity.png",
    ]
    line_chart(fee_mult_summary, "fee_mult", "avg_net_return", "Fee Sensitivity", chart_files[0])
    line_chart(fee_summary[fee_summary["scenario"] != "all_taker"], "fill_rate", "avg_net_return", "Maker Fill Sensitivity", chart_files[1], hue="scenario")
    line_chart(funding_summary, "funding_mult", "avg_net_return", "Funding Multiple Sensitivity", chart_files[2])
    line_chart(slippage_summary, "slippage_mult", "avg_net_return", "Slippage Sensitivity", chart_files[3])
    timing_plot = timing_summary.copy()
    timing_plot["holding_minutes"] = timing_plot["entry_min"] + timing_plot["exit_sec"] / 60
    line_chart(timing_plot.sort_values("holding_minutes"), "holding_minutes", "avg_net_return", "Timing Sensitivity", chart_files[4])

    all_taker_now = fee_summary[fee_summary["scenario"] == "all_taker"].iloc[0]
    zero_fee = fee_mult_summary[fee_mult_summary["fee_mult"] == 0.0].iloc[0]
    both_maker_full = fee_summary[(fee_summary["scenario"] == "both_maker") & (fee_summary["fill_rate"] == 1.0)].iloc[0]
    break_even_fee_mult = nearest_break_even(fee_mult_summary, "fee_mult")
    break_even_fill = nearest_break_even(fee_summary[fee_summary["scenario"] == "both_maker"], "fill_rate")
    break_even_funding = nearest_break_even(funding_summary, "funding_mult")
    analytical_funding_mult_all_taker = all_taker_now["avg_total_cost"] / all_taker_now["avg_gross_funding"]
    analytical_funding_mult_both_maker = both_maker_full["avg_total_cost"] / both_maker_full["avg_gross_funding"]
    negative_fee_needed = zero_fee["avg_net_return"]
    bucket_b_row = bucket_summary[bucket_summary["label"] == "bucket_b"].iloc[0]
    major_row = bucket_summary[bucket_summary["label"] == "major_reference"].iloc[0]
    bucket_b_closer = bucket_b_row["avg_net_return"] > major_row["avg_net_return"]

    answers = {
        "Minimum fee structure required": f"fee multiplier break-even = {break_even_fee_mult}; even zero fees remains avg_net_return={zero_fee['avg_net_return']:.6f}, implying rebates/non-fee improvement of about {abs(negative_fee_needed):.4%} per trade would still be needed.",
        "Minimum maker fill rate required": f"both-maker break-even fill rate = {break_even_fill} in tested grid.",
        "Minimum funding multiple required": f"grid break-even = {break_even_funding}; analytical all-taker multiple is about {analytical_funding_mult_all_taker:.1f}x, both-maker 100% fill is about {analytical_funding_mult_both_maker:.1f}x.",
        "Whether Bucket B is closer to viability": f"{'yes' if bucket_b_closer else 'no'}; Bucket B avg_net_return={bucket_b_row['avg_net_return']:.6f}, major avg_net_return={major_row['avg_net_return']:.6f}.",
        "Dominant problem": f"fees plus insufficient funding. Base avg_gross_funding={all_taker_now['avg_gross_funding']:.6f}, avg_total_cost={all_taker_now['avg_total_cost']:.6f}.",
        "Should retail traders stop here": "yes for funding spread arbitrage under non-VIP realistic execution assumptions.",
        "Timestamp arbitrage next": "yes, but only as research; it tests a different edge source than static spread, and execution risk must be modeled first.",
        "final_conclusion": "Funding spread arbitrage is structurally unsuitable for retail traders under realistic execution assumptions.",
    }
    report = write_report(report_dir, summary, answers, chart_files)
    print(f"summary={data_dir / 'break_even_summary.csv'}")
    print(f"report={report}")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
