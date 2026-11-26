import json
import unittest
from pathlib import Path

from src.agents import Agent, load_agent_profiles
from src.normalizer import load_rules, normalize_records
from src.skills import DataQualitySkill, TransactionSearchSkill, build_skill_registry
from src.skills.base import SkillContext


ROOT = Path(__file__).parents[1]


class SkillsAndAgentsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rules = load_rules(ROOT / "rules.json")
        with (ROOT / "data" / "transactions_mixed.json").open(encoding="utf-8") as file:
            records = json.load(file)
        cls.transactions, _ = normalize_records(records, rules)
        with (ROOT / "data" / "invalid_transactions.json").open(encoding="utf-8") as file:
            invalid_records = json.load(file)
        _, cls.invalid = normalize_records(invalid_records, rules)
        cls.context = SkillContext(
            tuple(cls.transactions),
            tuple(cls.invalid),
            len(records) + len(invalid_records),
        )

    def test_search_skill_runs_independently_with_multiple_criteria(self):
        result = TransactionSearchSkill().execute(
            self.context,
            {"status": "success", "currency": "usd"},
        )
        self.assertEqual(result.data["count"], 2)
        self.assertEqual(result.data["transactions"][0]["status"], "SUCCESS")

    def test_quality_skill_reports_errors_and_positions(self):
        result = DataQualitySkill().execute(
            self.context,
            {},
        )
        self.assertEqual(result.data["invalid_records"], len(self.invalid))
        self.assertTrue(result.data["issues"])
        self.assertTrue(result.data["recommendations"])
        self.assertIn("positions", result.data["issues"][0])

    def test_agent_profiles_enforce_distinct_skill_access(self):
        profiles = load_agent_profiles(ROOT / "config" / "agents.json")
        registry = build_skill_registry()
        explorer = Agent(profiles["transaction_explorer"], registry)
        analyst = Agent(profiles["data_quality_analyst"], registry)

        self.assertEqual([skill.name for skill in explorer.available_skills],
                         ["transaction_search"])
        self.assertEqual([skill.name for skill in analyst.available_skills],
                         ["data_quality"])
        with self.assertRaises(PermissionError):
            explorer.run("data_quality", self.context)
        self.assertEqual(
            analyst.run("data_quality", self.context).data["invalid_records"],
            len(self.invalid),
        )

    def test_search_requires_criteria_and_rejects_unknown_arguments(self):
        skill = TransactionSearchSkill()
        with self.assertRaises(ValueError):
            skill.execute(self.context, {})
        with self.assertRaises(ValueError):
            skill.execute(self.context, {"source": "standard"})


if __name__ == "__main__":
    unittest.main()
