from __future__ import annotations

import argparse
import os
from pathlib import Path

import pandas as pd

from backtester import run_base_case
from data_fetcher import load_config
from report_generator import write_base_case_report


REQUIRED_RAW_FILES = ["funding.csv", "klines.csv", "orderbooks.csv"]


def load_raw_frames(raw_dir: Path) -> dict[str, pd.DataFrame]:
    missing = [name for name in REQUIRED_RAW_FILES if not (raw_dir / name).exists()]
    if missing:
        missing_text = ", ".join(missing)
        raise FileNotFoundError(
            f"Missing cached raw data files in {raw_dir}: {missing_text}. "
            "Place cached CSV files under data/raw/ or run the original data fetcher with API access."
        )
    frames = {}
    for path in raw_dir.glob("*.csv"):
        frames[path.stem] = pd.read_csv(path)
    return frames


def run_base(project_root: Path) -> None:
    config = load_config(project_root / "config.yaml")
    frames = load_raw_frames(project_root / "data" / "raw")
    trades, summary = run_base_case(config, frames)

    data_dir = project_root / "data"
    report_dir = project_root / "reports"
    data_dir.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)

    trades.to_csv(data_dir / "base_case_trades.csv", index=False)
    summary.to_csv(data_dir / "base_case_summary.csv", index=False)
    write_base_summary_chart(project_root, summary)
    write_base_case_report(report_dir, trades, summary, ["Rebuilt from cached raw CSV data."])
    print(f"Base case rebuilt: {data_dir / 'base_case_summary.csv'}")


def write_base_summary_chart(project_root: Path, summary: pd.DataFrame) -> None:
    if summary.empty:
        return
    os.environ.setdefault("MPLCONFIGDIR", str(project_root / ".mplconfig"))
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    row = summary.iloc[0]
    labels = ["Avg Gross Funding", "Avg Total Cost", "Avg Net Return"]
    values = [
        row["avg_gross_funding"] * 100,
        row["avg_total_cost"] * 100,
        row["avg_net_return"] * 100,
    ]
    colors = ["#4C78A8", "#F58518", "#E45756"]
    chart_dir = project_root / "charts"
    chart_dir.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.bar(labels, values, color=colors)
    ax.axhline(0, color="black", linewidth=1)
    ax.set_ylabel("Return / Cost (%)")
    ax.set_title("Base Case: Gross Funding vs Execution Cost")
    ax.grid(axis="y", alpha=0.25)
    for bar, value in zip(bars, values):
        offset = 0.006 if value >= 0 else -0.006
        vertical_alignment = "bottom" if value >= 0 else "top"
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            value + offset,
            f"{value:.4f}%",
            ha="center",
            va=vertical_alignment,
            fontsize=10,
        )
    fig.tight_layout()
    fig.savefig(chart_dir / "gross_funding_vs_total_cost.png", dpi=150)
    plt.close(fig)


def run_break_even(project_root: Path) -> None:
    import break_even_analysis

    break_even_analysis.main()
    print("Break-even analysis rebuilt from cached raw CSV data.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Rebuild cached research outputs.")
    parser.add_argument(
        "--mode",
        choices=["all", "base", "break-even"],
        default="all",
        help="Which analysis to rebuild from cached data/raw CSV files.",
    )
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parents[1]
    if args.mode in {"all", "base"}:
        run_base(project_root)
    if args.mode in {"all", "break-even"}:
        run_break_even(project_root)


if __name__ == "__main__":
    main()
