#!/usr/bin/env python3
"""Validate the small, dependency-free MVP data package."""
from __future__ import annotations

import json
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def load(name: str) -> dict:
    path = DATA / name
    if not path.exists():
        raise AssertionError(f"missing {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    errors: list[str] = []
    try:
        sources = load("sources.json")
        specs = load("exam_specs.json")
        questions = load("questions.json")
        subjective = load("subjective_examples.json")
        tasks = load("demo_tasks.json")
        state = load("demo_state.json")

        snapshot_index_path = DATA / "snapshots" / "index.json"
        if snapshot_index_path.exists():
            snapshot_index = json.loads(snapshot_index_path.read_text(encoding="utf-8"))
            for snapshot in snapshot_index.get("snapshots", []):
                snapshot_path = ROOT / snapshot["path"]
                if not snapshot_path.exists():
                    errors.append(f"missing snapshot {snapshot['path']}")
                    continue
                digest = hashlib.sha256(snapshot_path.read_bytes()).hexdigest()
                if digest != snapshot.get("sha256"):
                    errors.append(f"snapshot hash mismatch {snapshot['path']}")

        source_rows = sources.get("sources", [])
        source_ids = [row.get("id") for row in source_rows]
        if len(source_ids) != len(set(source_ids)):
            errors.append("duplicate source id")
        if not source_rows:
            errors.append("sources must not be empty")
        for row in source_rows:
            for key in ("id", "title", "publisher", "url", "kind", "crawl_allowed", "license_note"):
                if not row.get(key) and row.get(key) is not False:
                    errors.append(f"source {row.get('id')} missing {key}")

        spec_rows = specs.get("specs", [])
        if len(spec_rows) != 1:
            errors.append("MVP expects exactly one exam spec")
        spec = spec_rows[0] if spec_rows else {}
        if spec.get("id") != "sydw-2026-national-a" or spec.get("category") != "A":
            errors.append("exam spec must be sydw-2026-national-a category A")
        if any(source_id not in source_ids for source_id in spec.get("source_ids", [])):
            errors.append("exam spec references unknown source")

        question_rows = questions.get("questions", [])
        if len(question_rows) != 10:
            errors.append(f"expected 10 demo questions, got {len(question_rows)}")
        question_ids = [row.get("id") for row in question_rows]
        if len(question_ids) != len(set(question_ids)):
            errors.append("duplicate question id")
        for row in question_rows:
            if row.get("spec_id") != "sydw-2026-national-a":
                errors.append(f"question {row.get('id')} has wrong spec_id")
            if row.get("answer") not in {"A", "B", "C", "D"}:
                errors.append(f"question {row.get('id')} has invalid answer")
            if len(row.get("options", [])) != 4:
                errors.append(f"question {row.get('id')} must have 4 options")
            objective_feedback = row.get("feedback", {})
            for key in ("exam_spec_id", "feedback_type", "item_type", "answer", "knowledge_point", "error_reason", "next_practice"):
                if not objective_feedback.get(key):
                    errors.append(f"question {row.get('id')} feedback missing {key}")
            if objective_feedback.get("exam_spec_id") != row.get("spec_id"):
                errors.append(f"question {row.get('id')} feedback has wrong exam_spec_id")
            if objective_feedback.get("item_type") != "objective_training":
                errors.append(f"question {row.get('id')} feedback has wrong item_type")

        examples = subjective.get("examples", [])
        if len(examples) != 1 or examples[0].get("spec_id") != "sydw-2026-national-a":
            errors.append("expected one A-class subjective example")
        else:
            feedback = examples[0].get("feedback", {})
            for key in ("exam_spec_id", "feedback_type", "item_type", "task_requirements", "material_evidence", "coverage_status", "rewrite_prompt", "followups"):
                if not feedback.get(key):
                    errors.append(f"subjective feedback missing {key}")
            if feedback.get("exam_spec_id") != examples[0].get("spec_id"):
                errors.append("subjective feedback has wrong exam_spec_id")
            if feedback.get("item_type") != "subjective_training":
                errors.append("subjective feedback has wrong item_type")

        task_rows = tasks.get("tasks", [])
        if len(task_rows) != 7 or [row.get("day") for row in task_rows] != list(range(1, 8)):
            errors.append("demo task plan must contain days 1..7")
        if tasks.get("spec_id") != "sydw-2026-national-a":
            errors.append("demo task plan has wrong spec_id")
        known_item_ids = set(question_ids) | {row.get("id") for row in examples}
        for task in task_rows:
            for item_id in task.get("items", []):
                if item_id not in known_item_ids:
                    errors.append(f"task {task.get('day')} references unknown item {item_id}")
        if state.get("spec_id") != "sydw-2026-national-a":
            errors.append("demo state has wrong spec_id")

    except (json.JSONDecodeError, AssertionError, OSError) as exc:
        errors.append(str(exc))

    if errors:
        print("DATA INVALID")
        for error in errors:
            print(f"- {error}")
        return 1
    print("DATA OK")
    print("- sources: valid")
    print("- exam_specs: one A-class fixture")
    print("- questions: 10 original demo items")
    print("- subjective_examples: one structured feedback example")
    print("- demo_tasks: 7 days")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
