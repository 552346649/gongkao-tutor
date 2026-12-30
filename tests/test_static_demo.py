import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


def read_json(relative: str):
    with (ROOT / relative).open(encoding="utf-8") as handle:
        return json.load(handle)


class StaticDemoTest(unittest.TestCase):
    def test_exam_is_a_class(self):
        exam = read_json("data/exam_specs.json")["specs"][0]
        self.assertEqual(exam["id"], "sydw-2026-national-a")
        self.assertEqual(exam["category"], "A")

    def test_demo_question_counts(self):
        questions = read_json("data/questions.json")["questions"]
        subjective = read_json("data/subjective_examples.json")["examples"]
        self.assertEqual(len(questions), 10)
        self.assertEqual(len(subjective), 1)
        for question in questions:
            self.assertEqual(question["feedback"]["answer"], question["answer"])
            self.assertEqual(question["feedback"]["item_type"], "objective_training")
            for field in ("knowledge_point", "error_reason", "next_practice"):
                self.assertTrue(question["feedback"].get(field))

    def test_plan_and_feedback_have_followups(self):
        plan = read_json("data/demo_tasks.json")["tasks"]
        feedback = read_json("data/subjective_examples.json")["examples"][0]["feedback"]
        self.assertEqual(len(plan), 7)
        self.assertEqual({"day", "title", "items"}, set(plan[0]))
        self.assertGreaterEqual(len(feedback["material_evidence"]), 2)
        self.assertEqual(feedback["item_type"], "subjective_training")
        self.assertEqual([item["kind"] for item in feedback["followups"]], ["同类再练", "隔天复测"])

    def test_sources_have_traceable_fields(self):
        sources = read_json("data/sources.json")["sources"]
        self.assertGreaterEqual(len(sources), 2)
        for source in sources:
            for field in ("id", "title", "url", "publisher"):
                self.assertTrue(source.get(field), f"missing {field}")

    def test_crawler_dry_run_has_no_filesystem_side_effect(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            output = Path(temporary_directory) / "snapshots"
            subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts/crawl_sources.py"),
                    "--sources",
                    str(ROOT / "data/sources.json"),
                    "--output",
                    str(output),
                    "--dry-run",
                    "--limit",
                    "1",
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
