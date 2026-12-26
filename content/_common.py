"""Small authoring helpers for PyQuest chapters 2-10.

The generated level shape matches the schema consumed by
tools/build_content.py.  Every level starts with an empty editor.
"""
from __future__ import annotations

from textwrap import dedent


def _clean(text: str) -> str:
    return dedent(text).strip()


def L(
    chapter_id: int,
    order: int,
    title: str,
    summary: str,
    difficulty: int,
    concepts: list[str],
    lesson: str,
    task: str,
    solution: str,
    hints: list[str],
    tests: list[dict],
    needs_input: bool = False,
) -> dict:
    return {
        "id": (chapter_id - 1) * 10 + order,
        "chapterId": chapter_id,
        "orderInChapter": order,
        "title": title,
        "summary": summary,
        "difficulty": difficulty,
        "concepts": list(concepts),
        "lesson": _clean(lesson),
        "task": _clean(task),
        "starterCode": "",
        "solution": _clean(solution),
        "hints": list(hints),
        "needsInput": bool(needs_input),
        "tests": tests,
    }


def t(name: str, expected: str, input: str = "") -> dict:
    """stdout-comparison test case."""
    return {"name": name, "input": input, "expected": _clean(expected)}


def a(name: str, assertion: str, input: str = "") -> dict:
    """assertion test case, used for functions, classes and structured return values."""
    return {"name": name, "input": input, "assertion": _clean(assertion)}
