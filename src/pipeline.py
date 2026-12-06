"""End-to-end pipeline: load -> validate -> clean -> SQL analysis -> charts.

Run:  python -m src.generate_data && python -m src.pipeline
"""
import sqlite3
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src.validation import clean_claims, validation_report

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR, SQL_DIR, OUT_DIR = ROOT / "data", ROOT / "sql", ROOT / "outputs"


def load() -> tuple[pd.DataFrame, pd.DataFrame]:
    policies = pd.read_csv(DATA_DIR / "policies.csv", parse_dates=["start_date"])
    claims = pd.read_csv(DATA_DIR / "claims.csv", parse_dates=["claim_date"])
    return policies, claims


def run_sql(conn: sqlite3.Connection) -> dict[str, pd.DataFrame]:
    results = {}
    for path in sorted(SQL_DIR.glob("*.sql")):
        results[path.stem] = pd.read_sql_query(path.read_text(), conn)
    return results


def make_charts(results: dict[str, pd.DataFrame]) -> None:
    lr = results["01_loss_ratio_by_product"]
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(lr["product"], lr["loss_ratio"], color="#1F3A5F")
    ax.set_title("Loss ratio by product (settled claims paid / premium)")
    ax.set_ylabel("Loss ratio")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "loss_ratio_by_product.png", dpi=150)
    plt.close(fig)

    tr = results["02_monthly_trend"]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(tr["month"], tr["claims"], label="Monthly claims", color="#9AA9BC")
    ax.plot(tr["month"], tr["rolling_3m_avg"], label="3-month average", color="#1F3A5F", linewidth=2)
    ax.set_title("Monthly claim volume")
    ax.set_xticks(range(0, len(tr), 3))
    ax.set_xticklabels(tr["month"].iloc[::3], rotation=45, ha="right")
    ax.legend()
    fig.tight_layout()
    fig.savefig(OUT_DIR / "monthly_claims_trend.png", dpi=150)
    plt.close(fig)

    st = results["04_settlement_time"]
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.barh(st["product"], st["avg_days"], color="#1F3A5F")
    ax.set_title("Average days to settle a claim, by product")
    ax.set_xlabel("Days")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "settlement_time_by_product.png", dpi=150)
    plt.close(fig)


def main() -> None:
    OUT_DIR.mkdir(exist_ok=True)
    policies, claims = load()

    report = validation_report(claims, policies)
    print("Validation report:", report)
    clean = clean_claims(claims, policies)
    print(f"Kept {len(clean):,} of {len(claims):,} claim rows after cleaning")
    pd.Series(report).to_csv(OUT_DIR / "validation_report.csv", header=["rows"])

    with sqlite3.connect(":memory:") as conn:
        policies.to_sql("policies", conn, index=False)
        claims.to_sql("claims_raw", conn, index=False)
        clean.to_sql("claims_clean", conn, index=False)
        results = run_sql(conn)

    for name, df in results.items():
        df.to_csv(OUT_DIR / f"{name}.csv", index=False)
        print(f"\n== {name} ==\n{df.head(6).to_string(index=False)}")
    make_charts(results)
    print(f"\nSaved tables and charts to {OUT_DIR}")


if __name__ == "__main__":
    main()
