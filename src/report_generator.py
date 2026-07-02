from __future__ import annotations

from pathlib import Path

import pandas as pd


def pct(x: float | int | None) -> str:
    if x is None or pd.isna(x):
        return "n/a"
    return f"{float(x) * 100:.4f}%"


def money(x: float | int | None) -> str:
    if x is None or pd.isna(x):
        return "n/a"
    return f"{float(x):.4f}"


def write_base_case_report(outdir: str | Path, trades: pd.DataFrame, summary: pd.DataFrame, warnings: list[str]) -> Path:
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    report_path = outdir / "base_case_report.md"

    if summary.empty or summary.iloc[0]["trade_count"] in (None, 0):
        conclusion = "Base case could not produce aligned Binance/Bybit funding events for BTCUSDT, ETHUSDT, SOLUSDT."
    else:
        s = summary.iloc[0]
        conclusion = (
            "Base case result: "
            f"win_rate={pct(s['win_rate'])}, "
            f"avg_gross_funding={pct(s['avg_gross_funding'])}, "
            f"avg_total_cost={pct(s['avg_total_cost'])}, "
            f"avg_net_return={pct(s['avg_net_return'])}, "
            f"total_net_pnl={money(s['total_net_pnl'])} USDT."
        )

    lines = [
        "# Base Case Funding Arbitrage Research",
        "",
        "Scope: Binance vs Bybit, BTCUSDT/ETHUSDT/SOLUSDT only.",
        "",
        "Fixed assumptions:",
        "- capital = 1000 USDT",
        "- leverage = 1x",
        "- execution = all taker",
        "- entry = funding before 5 minutes",
        "- exit = funding after 1 minute",
        "- slippage = base assumption",
        "- funding stress = normal",
        "",
        "## Summary",
        "",
        "| trade_count | win_rate | avg_gross_funding | avg_total_cost | avg_net_return | total_net_pnl | best_symbol | worst_symbol |",
        "|---:|---:|---:|---:|---:|---:|---|---|",
    ]
    if not summary.empty:
        s = summary.iloc[0]
        lines.append(
            f"| {s['trade_count']} | {pct(s['win_rate'])} | {pct(s['avg_gross_funding'])} | "
            f"{pct(s['avg_total_cost'])} | {pct(s['avg_net_return'])} | {money(s['total_net_pnl'])} | "
            f"{s['best_symbol']} | {s['worst_symbol']} |"
        )
    lines.extend(
        [
            "",
            "## Conclusion",
            "",
            conclusion,
            "",
            "## Output Files",
            "",
            "- `data/base_case_trades.csv`",
            "- `data/base_case_summary.csv`",
            f"- `{report_path.name}`",
            "",
            "## Warnings",
        ]
    )
    lines.extend([f"- {w}" for w in warnings] or ["- None"])
    report_path.write_text("\n".join(lines), encoding="utf-8")
    return report_path
