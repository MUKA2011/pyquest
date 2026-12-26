#!/usr/bin/env python3
"""Review chapter knowledge cards for accidental answer leakage.

This is a heuristic review helper, not a hard build gate. It prints levels
where a distinctive line of the reference solution, or the complete expected
output of a test, appears verbatim in the lesson Markdown.

Usage:
    python tools/review_knowledge_cards.py
"""
from __future__ import annotations

import importlib
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from content.chapters import CHAPTERS  # noqa: E402

GENERIC_LINES = {
    "else:",
    "try:",
    "except:",
    "break",
    "continue",
    "pass",
    "return",
    "return None",
    "return True",
    "return False",
    "except ValueError:",
    "except ZeroDivisionError:",
    "raise StopIteration",
}

# Special method signatures and protocol boilerplate are common to both the
# lesson example and the answer by necessity; they do not reveal task logic.
SPECIAL_METHOD_SIGNATURE = re.compile(r"^def __\w+__\(self(?:, \w+)?\):$")


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip())


def main() -> int:
    warnings = 0
    for chapter in CHAPTERS:
        try:
            module = importlib.import_module(f"content.chapter{chapter['id']:02d}")
        except ModuleNotFoundError:
            continue
        for level in getattr(module, "LEVELS", []):
            lesson = normalize(level.get("lesson", ""))
            flags: list[str] = []

            for line in level.get("solution", "").splitlines():
                stripped = line.strip()
                if (
                    len(stripped) < 12
                    or stripped in GENERIC_LINES
                    or SPECIAL_METHOD_SIGNATURE.fullmatch(stripped)
                ):
                    continue
                if stripped in lesson:
                    flags.append(f"solution line appears in lesson: {stripped!r}")

            for test in level.get("tests", []):
                expected = normalize(test.get("expected") or "")
                if len(expected) >= 4 and expected in lesson:
                    flags.append(f"expected output appears in lesson: {expected!r}")

            if flags:
                warnings += len(flags)
                print(f"chapter {chapter['id']} level {level['id']} · {level['title']}")
                for flag in flags:
                    print("  -", flag)

    if warnings:
        print(f"\n{warnings} potential leak(s) to review. Not all are necessarily real leaks.")
    else:
        print("No potential answer leakage detected by the heuristic.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
