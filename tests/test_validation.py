import unittest

import pandas as pd

from src.validation import clean_claims, validation_report


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.policies = pd.DataFrame({"policy_id": ["P1", "P2"]})
        self.claims = pd.DataFrame(
            {
                "claim_id": ["C1", "C2", "C3", "C4", "C4"],
                "policy_id": ["P1", "P2", "P1", "P9", "P9"],
                "claim_amount": [100.0, -50.0, 200.0, 75.0, 75.0],
            }
        )

    def test_report_counts_each_issue(self):
        r = validation_report(self.claims, self.policies)
        self.assertEqual(r["negative_or_zero_amount"], 1)
        self.assertEqual(r["orphan_policy_id"], 2)
        self.assertEqual(r["duplicate_claim_id"], 1)

    def test_clean_keeps_only_valid_rows(self):
        out = clean_claims(self.claims, self.policies)
        self.assertEqual(list(out["claim_id"]), ["C1", "C3"])


if __name__ == "__main__":
    unittest.main()
