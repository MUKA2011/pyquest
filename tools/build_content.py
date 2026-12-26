"""Build data/levels.json from the chapter authoring modules.

Usage: python tools/build_content.py
"""
from __future__ import annotations

import importlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from content.chapters import CHAPTERS  # noqa: E402

OUTPUT = ROOT / "data" / "levels.json"

REQUIRED_LEVEL_FIELDS = {
    "id",
    "chapterId",
    "orderInChapter",
    "title",
    "summary",
    "difficulty",
    "concepts",
    "lesson",
    "task",
    "starterCode",
    "solution",
    "hints",
    "needsInput",
    "tests",
}


class ContentError(Exception):
    pass


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ContentError(message)


def load_levels() -> list[dict]:
    levels: list[dict] = []
    for chapter in CHAPTERS:
        module_name = f"content.chapter{chapter['id']:02d}"
        try:
            module = importlib.import_module(module_name)
        except ModuleNotFoundError:
            continue
        chapter_levels = getattr(module, "LEVELS", [])
        _require(isinstance(chapter_levels, list), f"{module_name}.LEVELS must be a list")
        levels.extend(chapter_levels)
    return levels


def validate(chapters: list[dict], levels: list[dict]) -> None:
    chapter_ids = [chapter["id"] for chapter in chapters]
    _require(len(chapter_ids) == 10, "expected exactly 10 chapters")
    _require(chapter_ids == list(range(1, 11)), "chapter IDs must be 1..10 in order")

    for chapter in chapters:
        for key in ("id", "title", "subtitle", "description", "color", "totalLevels"):
            _require(key in chapter and chapter[key] not in ("", None), f"chapter {chapter.get('id')} missing {key}")
        _require(chapter["totalLevels"] == 10, f"chapter {chapter['id']} totalLevels must be 10")

    ids = [level.get("id") for level in levels]
    _require(len(ids) == len(set(ids)), f"duplicate level ids: {ids}")
    _require(ids == list(range(1, len(levels) + 1)), "level ids must be consecutive starting at 1")

    counts_by_chapter: dict[int, int] = {}
    for level in levels:
        label = f"level {level.get('id')}"
        missing = REQUIRED_LEVEL_FIELDS - set(level)
        _require(not missing, f"{label} missing fields: {sorted(missing)}")
        chapter_id = level["chapterId"]
        _require(chapter_id in chapter_ids, f"{label} references unknown chapter {chapter_id}")
        counts_by_chapter[chapter_id] = counts_by_chapter.get(chapter_id, 0) + 1
        _require(
            level["orderInChapter"] == counts_by_chapter[chapter_id],
            f"{label} orderInChapter should be {counts_by_chapter[chapter_id]}",
        )
        for key in ("title", "summary", "lesson", "task", "solution"):
            _require(isinstance(level[key], str) and level[key].strip(), f"{label} {key} must be non-empty text")
        _require(
            level["starterCode"] == "",
            f"{label} starterCode must be empty (levels are written from a blank editor)",
        )
        _require(
            level["solution"].strip() not in level["lesson"],
            f"{label} knowledge card must not contain the full reference solution",
        )
        _require(isinstance(level["concepts"], list) and level["concepts"], f"{label} concepts must be a non-empty list")
        _require(level["difficulty"] in (1, 2, 3), f"{label} difficulty must be 1, 2, or 3")
        hints = level["hints"]
        _require(isinstance(hints, list) and len(hints) == 3, f"{label} must have exactly 3 hints")
        _require(all(isinstance(hint, str) and hint.strip() for hint in hints), f"{label} hints must be non-empty")
        _require(isinstance(level["needsInput"], bool), f"{label} needsInput must be boolean")

        tests = level["tests"]
        _require(isinstance(tests, list) and tests, f"{label} must have at least one test")
        seen_test_names: set[str] = set()
        for index, test in enumerate(tests, start=1):
            tlabel = f"{label} test {index}"
            _require(isinstance(test, dict), f"{tlabel} must be an object")
            _require(isinstance(test.get("name"), str) and test["name"].strip(), f"{tlabel} needs a name")
            _require(test["name"] not in seen_test_names, f"{label} has duplicate test name {test['name']!r}")
            seen_test_names.add(test["name"])
            _require(test.get("expected") is not None or test.get("assertion"), f"{tlabel} needs expected or assertion")
            if test.get("expected") is not None:
                _require(isinstance(test["expected"], str), f"{tlabel} expected must be a string")
            if test.get("assertion") is not None:
                _require(isinstance(test["assertion"], str) and test["assertion"].strip(), f"{tlabel} assertion must be a string")
            test_input = test.get("input", "")
            _require(isinstance(test_input, str), f"{tlabel} input must be a string")
            if level["needsInput"]:
                _require(test_input != "", f"{tlabel} must provide input because level needsInput is true")
            else:
                _require(test_input == "", f"{tlabel} has input but level needsInput is false")
        _require(
            level["starterCode"] != level["solution"],
            f"{label} starterCode must not already be the solution",
        )

    for chapter in chapters:
        count = counts_by_chapter.get(chapter["id"], 0)
        _require(
            count == chapter["totalLevels"],
            f"chapter {chapter['id']} must contain {chapter['totalLevels']} levels (found {count})",
        )


def main() -> int:
    levels = load_levels()
    try:
        validate(CHAPTERS, levels)
    except ContentError as exc:
        print(f"Content validation failed: {exc}", file=sys.stderr)
        return 1

    available = len(levels)
    chapters = []
    for chapter in CHAPTERS:
        item = dict(chapter)
        item["availableLevels"] = sum(1 for level in levels if level["chapterId"] == chapter["id"])
        chapters.append(item)

    payload = {
        "meta": {
            "version": "1.0.0",
            "phase": "full",
            "title": "PyQuest · Python 百关闯关",
            "chapterCount": len(CHAPTERS),
            "totalLevels": sum(chapter["totalLevels"] for chapter in CHAPTERS),
            "availableLevels": available,
            "stageLabel": "100 关完整版",
        },
        "chapters": chapters,
        "levels": levels,
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"Built {OUTPUT.relative_to(ROOT)}: {available} levels, "
        f"{len(CHAPTERS)} chapters, {sum(len(level['tests']) for level in levels)} tests"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
