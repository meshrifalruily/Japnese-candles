from __future__ import annotations

import argparse
import logging
from pathlib import Path

from tabulate import tabulate

from saudi_stock_trader.config import settings
from saudi_stock_trader.services.backtester import Backtester
from saudi_stock_trader.services.scanner import SaudiStockScanner


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="TASI swing-trading analytical scanner")
    parser.add_argument("--limit", type=int, default=None, help="Limit number of TASI symbols to scan")
    parser.add_argument("--include-rejected", action="store_true", help="Include rejected symbols in output")
    parser.add_argument("--backtest", action="store_true", help="Run a simple backtest instead of scanner")
    parser.add_argument("--backtest-limit", type=int, default=40, help="Limit symbols for backtesting")
    return parser.parse_args()


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    args = parse_args()

    if args.backtest:
        summary = Backtester().run(limit=args.backtest_limit)
        print(tabulate([summary.__dict__], headers="keys", tablefmt="github"))
        return

    scanner = SaudiStockScanner()
    results = scanner.scan(limit=args.limit, include_rejected=args.include_rejected)
    output_path = Path(settings.results_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    results.to_csv(output_path, index=False)

    if results.empty:
        print("No analytical opportunities matched the current filters.")
        print(f"CSV saved to: {output_path}")
        return

    columns = [
        "symbol",
        "company",
        "current_price",
        "pattern",
        "rsi",
        "trend",
        "volume_ratio",
        "entry",
        "stop_loss",
        "target",
        "risk_reward",
        "score",
        "rating",
    ]
    print(tabulate(results[columns], headers="keys", tablefmt="github", showindex=False))
    print(f"\nCSV saved to: {output_path}")
    print("Educational analytical output only; not financial advice.")


if __name__ == "__main__":
    main()
