import json
import unittest
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from src.metrics import calculate_metrics
from src.normalizer import (load_rules, normalize_amount, normalize_records,
                            normalize_status, normalize_timestamp)


ROOT = Path(__file__).parents[1]


class NormalizerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rules = load_rules(ROOT / "rules.json")

    def test_normalizes_all_supported_sources(self):
        with (ROOT / "data" / "transactions_mixed.json").open(encoding="utf-8") as file:
            records = json.load(file)
        valid, invalid = normalize_records(records, self.rules)
        self.assertEqual(len(valid), 3)
        self.assertFalse(invalid)
        self.assertEqual(valid[0].amount, Decimal("100.50"))
        self.assertEqual(valid[1].amount, Decimal("10050"))
        self.assertEqual(valid[2].currency, "EUR")
        self.assertEqual(valid[2].timestamp, "2025-03-10T14:22:00+00:00")

    def test_converts_amount_and_status(self):
        self.assertEqual(normalize_amount("€99,99", self.rules), Decimal("99.99"))
        self.assertEqual(normalize_amount(10050, self.rules), Decimal("10050"))
        self.assertEqual(normalize_status("OK", self.rules), "SUCCESS")

    def test_invalid_records_are_separated(self):
        with (ROOT / "data" / "invalid_transactions.json").open(encoding="utf-8") as file:
            records = json.load(file)
        valid, invalid = normalize_records(records, self.rules)
        self.assertEqual(len(valid), 0)
        self.assertEqual(len(invalid), 6)
        self.assertEqual(invalid[0].position, 1)

    def test_metrics_use_processed_values(self):
        records = [{"id": "1", "amount": "2", "currency": "USD",
                    "timestamp": "2025-03-10", "status": "success"}]
        valid, invalid = normalize_records(records, self.rules)
        metrics = calculate_metrics(2, valid, invalid + [])
        self.assertEqual(metrics["valid"], 1)
        self.assertEqual(metrics["invalid"], 0)
        self.assertEqual(metrics["amount_by_currency"]["USD"], Decimal("2"))
        self.assertEqual(metrics["valid_percentage"], 50.0)

    def test_invalid_date_raises(self):
        with self.assertRaises(ValueError):
            normalize_timestamp("not-a-date", self.rules)


if __name__ == "__main__":
    unittest.main()
