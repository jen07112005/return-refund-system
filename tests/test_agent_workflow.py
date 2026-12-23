import json
import unittest
from pathlib import Path

from src.agent_workflow import process_request

CASES = json.loads(
    (Path(__file__).parent / "sample_requests.json").read_text(encoding="utf-8")
)


class AgentWorkflowTests(unittest.TestCase):
    def test_sample_requests(self):
        for case in CASES:
            with self.subTest(case["name"]):
                result = process_request(case["request"])
                self.assertEqual(
                    result["decision"], case["expected"], result["reason"]
                )

    def test_bad_inputs_go_to_manual_review(self):
        base = {
            "order_id": "ORD-0004",
            "claim_amount": 1000,
            "return_reason": "wrong_size",
        }
        bad = [None, [], "text", {}]
        for amount in (True, 0, -5, "100", [1], float("nan"), float("inf")):
            bad.append({**base, "claim_amount": amount})
        bad.append({**base, "order_id": 123})
        bad.append({**base, "return_reason": "   "})

        for request in bad:
            with self.subTest(request=request):
                self.assertEqual(
                    process_request(request)["decision"], "manual_review"
                )

    def test_retrieval_finds_the_clause_the_rules_applied(self):
        for case in CASES:
            result = process_request(case["request"])
            if result["risk_score"] is not None:
                with self.subTest(case["name"]):
                    self.assertTrue(result["retrieval_matched"])

    def test_history_determines_return_ratio(self):
        result = process_request(CASES[0]["request"])
        history_step = result["trace"][0]
        self.assertIn("return ratio 0.5", history_step["output"])


if __name__ == "__main__":
    unittest.main()
