"""Generate a reproducible, SYNTHETIC insurance dataset (policies and claims).

All data is randomly generated with a fixed seed. It contains no real customer
information. A few deliberately bad rows are injected so that the validation
step in pipeline.py has something realistic to catch.
"""
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
N_POLICIES = 5000
DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def make_policies(rng: np.random.Generator) -> pd.DataFrame:
    products = ["Motor", "Health", "Home", "Travel"]
    regions = ["North", "South", "East", "West", "Central"]
    start = pd.Timestamp("2024-01-01")
    df = pd.DataFrame(
        {
            "policy_id": [f"P{100000 + i}" for i in range(N_POLICIES)],
            "product": rng.choice(products, N_POLICIES, p=[0.4, 0.3, 0.2, 0.1]),
            "region": rng.choice(regions, N_POLICIES),
            "customer_age": rng.integers(18, 80, N_POLICIES),
            "start_date": start + pd.to_timedelta(rng.integers(0, 600, N_POLICIES), unit="D"),
        }
    )
    premium_base = df["product"].map({"Motor": 800, "Health": 1200, "Home": 600, "Travel": 150})
    df["annual_premium"] = (premium_base * rng.uniform(0.7, 1.4, N_POLICIES)).round(2)
    return df


def make_claims(rng: np.random.Generator, policies: pd.DataFrame) -> pd.DataFrame:
    claim_rate = policies["product"].map({"Motor": 0.30, "Health": 0.35, "Home": 0.15, "Travel": 0.10})
    has_claim = rng.random(len(policies)) < claim_rate
    claimed = policies[has_claim].reset_index(drop=True)
    n = len(claimed)

    severity_base = claimed["product"].map({"Motor": 2500, "Health": 3500, "Home": 6000, "Travel": 700})
    claim_amount = (severity_base * rng.lognormal(0, 0.6, n)).round(2)
    claim_date = claimed["start_date"] + pd.to_timedelta(rng.integers(10, 400, n), unit="D")
    days_to_settle = rng.integers(3, 60, n)
    status = rng.choice(["Settled", "Rejected", "Open"], n, p=[0.72, 0.13, 0.15])

    claims = pd.DataFrame(
        {
            "claim_id": [f"C{500000 + i}" for i in range(n)],
            "policy_id": claimed["policy_id"],
            "claim_date": claim_date,
            "claim_amount": claim_amount,
            "status": status,
            "days_to_settle": days_to_settle,
        }
    )
    # Open claims have no settlement time yet.
    claims.loc[claims["status"] == "Open", "days_to_settle"] = np.nan

    # Inject bad rows so the validation step has something to find.
    bad = rng.choice(n, size=max(5, n // 100), replace=False)
    third = len(bad) // 3
    claims.loc[bad[:third], "claim_amount"] = -abs(claims.loc[bad[:third], "claim_amount"])  # negative amounts
    claims.loc[bad[third : 2 * third], "policy_id"] = "P999999"  # orphan claims (no matching policy)
    dupes = claims.loc[bad[2 * third :]]  # duplicate claim rows
    return pd.concat([claims, dupes], ignore_index=True)


def main() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    rng = np.random.default_rng(SEED)
    policies = make_policies(rng)
    claims = make_claims(rng, policies)
    policies.to_csv(DATA_DIR / "policies.csv", index=False)
    claims.to_csv(DATA_DIR / "claims.csv", index=False)
    print(f"Wrote {len(policies):,} policies and {len(claims):,} claims to {DATA_DIR}")


if __name__ == "__main__":
    main()
