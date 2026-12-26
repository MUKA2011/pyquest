#!/usr/bin/env python3
"""Generate docs/levels-overview.md from data/levels.json."""
from __future__ import annotations

import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "levels.json"
OUTPUT = ROOT / "docs" / "levels-overview.md"


def escape_cell(text: str) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ").strip()


def main() -> int:
    data = json.loads(DATA.read_text(encoding="utf-8"))
    chapters = data["chapters"]
    levels = data["levels"]
    lines = [
        "# PyQuest 关卡总览",
        "",
        f"> 由 `tools/build_levels_overview.py` 根据 `data/levels.json` 生成："
        f"{len(chapters)} 章 · {len(levels)} 关 · "
        f"{sum(len(level['tests']) for level in levels)} 条测试。",
        "",
    ]
    for chapter in chapters:
        chapter_levels = [level for level in levels if level["chapterId"] == chapter["id"]]
        first = chapter_levels[0]["id"] if chapter_levels else "—"
        last = chapter_levels[-1]["id"] if chapter_levels else "—"
        lines.extend(
            [
                f"## 第 {chapter['id']} 章 · {chapter['title']}（{chapter['subtitle']}）",
                "",
                f"{chapter['description']}  ",
                f"关卡 ID：{first}–{last}，共 {len(chapter_levels)} 关。",
                "",
                "| 关卡 | 标题 | 难度 | 主要知识 |",
                "| --- | --- | --- | --- |",
            ]
        )
        for level in chapter_levels:
            concepts = "、".join(f"`{escape_cell(concept)}`" for concept in level["concepts"])
            dots = "●" * level["difficulty"] + "○" * (3 - level["difficulty"])
            lines.append(
                f"| {level['id']} | {escape_cell(level['title'])} | {dots} | {concepts} |"
            )
        lines.append("")
    OUTPUT.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"Wrote {OUTPUT.relative_to(ROOT)}: {len(chapters)} chapters, {len(levels)} levels")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
