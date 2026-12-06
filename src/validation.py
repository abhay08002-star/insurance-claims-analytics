"""Data-quality checks and cleaning rules for the claims table."""
import pandas as pd


def find_negative_amounts(claims: pd.DataFrame) -> pd.DataFrame:
    return claims[claims["claim_amount"] <= 0]


def find_orphan_claims(claims: pd.DataFrame, policies: pd.DataFrame) -> pd.DataFrame:
    return claims[~claims["policy_id"].isin(policies["policy_id"])]


def find_duplicate_claims(claims: pd.DataFrame) -> pd.DataFrame:
    return claims[claims.duplicated(subset="claim_id", keep="first")]


def validation_report(claims: pd.DataFrame, policies: pd.DataFrame) -> dict:
    """Count rows failing each check (a row can fail more than one)."""
    return {
        "total_rows": len(claims),
        "negative_or_zero_amount": len(find_negative_amounts(claims)),
        "orphan_policy_id": len(find_orphan_claims(claims, policies)),
        "duplicate_claim_id": len(find_duplicate_claims(claims)),
    }


def clean_claims(claims: pd.DataFrame, policies: pd.DataFrame) -> pd.DataFrame:
    """Drop duplicates, non-positive amounts and claims with no matching policy."""
    out = claims.drop_duplicates(subset="claim_id", keep="first")
    out = out[out["claim_amount"] > 0]
    out = out[out["policy_id"].isin(policies["policy_id"])]
    return out.reset_index(drop=True)
