#!/usr/bin/env python3
"""Validate and execute the reference solutions of one or more chapter files.

Usage:
    python tools/check_chapter.py 2 3 4

Works without touching data/levels.json, so chapter authors can iterate on
their own files while other chapters are being written.
"""
from __future__ import annotations

import importlib
import importlib.util
import os
import pathlib
import sys
import tempfile
import traceback

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def load_harness():
    spec = importlib.util.spec_from_file_location("judge_harness", ROOT / "js" / "judge_harness.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check_level(level: dict, chapter_id: int, harness) -> list[str]:
    errors: list[str] = []
    label = f"level {level.get('id')}"
    expected_id = (chapter_id - 1) * 10 + level.get("orderInChapter", 0)
    if level.get("id") != expected_id:
        errors.append(f"{label}: id should be {expected_id}, got {level.get('id')}")
    if level.get("chapterId") != chapter_id:
        errors.append(f"{label}: chapterId should be {chapter_id}")
    if level.get("starterCode") != "":
        errors.append(f"{label}: starterCode must be empty")
    if not isinstance(level.get("hints"), list) or len(level.get("hints", [])) != 3:
        errors.append(f"{label}: exactly 3 hints required")
    elif not all(isinstance(hint, str) and hint.strip() for hint in level["hints"]):
        errors.append(f"{label}: hints must be non-empty strings")
    tests = level.get("tests")
    if not isinstance(tests, list) or not tests:
        errors.append(f"{label}: at least one test required")
        return errors
    for test in tests:
        if not test.get("expected") and not test.get("assertion"):
            errors.append(f"{label} test {test.get('name')}: needs expected or assertion")
        test_input = test.get("input", "")
        if level.get("needsInput") and test_input == "":
            errors.append(f"{label} test {test.get('name')}: needsInput level test is missing input")
        if not level.get("needsInput") and test_input != "":
            errors.append(f"{label} test {test.get('name')}: input provided on non-input level")
    if level.get("solution", "").strip() in level.get("lesson", ""):
        errors.append(f"{label}: knowledge card contains the whole reference solution")
    if errors:
        return errors
    try:
        # Keep file-writing exercises out of the project directory.
        previous_cwd = os.getcwd()
        with tempfile.TemporaryDirectory(prefix="pyquest-check-") as temp_dir:
            os.chdir(temp_dir)
            try:
                result = harness.judge_submit(level["solution"], tests)
            finally:
                os.chdir(previous_cwd)
    except Exception as exc:  # noqa: BLE001
        errors.append(f"{label}: judge crashed: {type(exc).__name__}: {exc}")
        return errors
    if result["status"] != "passed":
        for test in result["tests"]:
            if not test["passed"]:
                reason = test["error"] or f"expected {test['expected']!r}, got {test['actual']!r}"
                errors.append(f"{label} test {test['name']!r} failed: {reason}")
    return errors


def main(argv: list[str]) -> int:
    if not argv:
        print("usage: python tools/check_chapter.py CHAPTER_ID [CHAPTER_ID ...]")
        return 2
    harness = load_harness()
    total_errors = 0
    total_levels = 0
    for raw in argv:
        chapter_id = int(raw)
        try:
            module = importlib.import_module(f"content.chapter{chapter_id:02d}")
        except Exception:  # noqa: BLE001
            print(f"chapter {chapter_id}: cannot import module")
            traceback.print_exc()
            total_errors += 1
            continue
        levels = getattr(module, "LEVELS", [])
        if len(levels) != 10:
            print(f"chapter {chapter_id}: expected 10 levels, found {len(levels)}")
            total_errors += 1
        for level in levels:
            total_levels += 1
            errors = check_level(level, chapter_id, harness)
            if errors:
                total_errors += len(errors)
                for error in errors:
                    print("FAIL:", error)
            else:
                print(f"PASS chapter {chapter_id} level {level['id']} · {level['title']}")
    print(f"\n{total_levels} levels checked, {total_errors} error(s)")
    return 1 if total_errors else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
