from pathlib import Path
import unittest

from checker import check, ClaimVerdict


EXAMPLES = Path(__file__).parent / "examples"


class CheckerTests(unittest.TestCase):
    def test_examples(self):
        policy = (EXAMPLES / "policy.txt").read_text(encoding="utf-8")
        cases = {
            "supported": [
                ("Unopened items can be returned within 30 days of delivery.", True),
                ("Refunds go to the original payment method.", True),
            ],
            "unsupported": [
                ("Customers receive a free replacement before shipping back the original item.", False),
            ],
            "mixed": [
                ("Customers pay return shipping unless the item arrived damaged.", True),
                ("Refunds go to the original payment method.", True),
                ("Returns are free for all customers.", False),
            ],
        }
        for name, claims in cases.items():
            with self.subTest(case=name):
                answer = (EXAMPLES / f"{name}.txt").read_text(encoding="utf-8")
                expected = [
                    ClaimVerdict(claim, "supported", claim) if supported
                    else ClaimVerdict(claim, "unsupported", None)
                    for claim, supported in claims
                ]
                self.assertEqual(check(policy, answer), expected)

    def test_policy_qualifiers_and_cosmetic_changes(self):
        policy = "The return fee is 2.50 USD for opened items."
        answer = (
            "1. The RETURN fee is 2.50 USD for opened items\n"
            "2. The return fee is 2.50 USD.\n"
            "3. The return fee is 25.00 USD for opened items."
        )
        results = check(policy, answer)
        self.assertEqual([r.verdict for r in results],
                         ["supported", "unsupported", "unsupported"])
        self.assertEqual(results[0].evidence, policy)
        self.assertEqual(check(policy, "\n"), [])
