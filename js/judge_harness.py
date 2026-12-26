"""Python judge harness shared by the browser Worker and Node verification.

This module must stay compatible with CPython 3.12+ and with Pyodide's
Python 3.13 runtime.  It intentionally has no third-party dependencies.

Public API:
    judge_run(code, stdin_text) -> dict
    judge_submit(code, tests) -> dict
    judge_request(json_payload) -> str
"""
from __future__ import annotations

import builtins
import io
import json
import sys
import time
import traceback
from typing import Any


# ---------------------------------------------------------------------------
# Output normalisation and error formatting
# ---------------------------------------------------------------------------

def _normalize_output(text: str) -> str:
    """Compare outputs without punishing trailing whitespace or final newlines.

    Leading indentation and blank lines inside the output are kept because
    pattern-printing exercises depend on them.
    """
    text = (text or "").replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.rstrip() for line in text.split("\n")]
    while lines and lines[0] == "":
        lines.pop(0)
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines)


def _format_error(exc: BaseException) -> str:
    """Format an exception while hiding the harness' own stack frames."""
    tb = exc.__traceback__
    entries = traceback.extract_tb(tb) if tb is not None else []
    frames = [entry for entry in entries if entry.filename in ("<solution>", "<tests>")]

    parts: list[str] = []
    if frames:
        parts.append("Traceback (most recent call last):\n")
        for frame in frames:
            parts.append(
                f'  File "{frame.filename}", line {frame.lineno}, in {frame.name}\n'
            )
            if frame.line:
                parts.append(f"    {frame.line}\n")
    parts.extend(traceback.format_exception_only(type(exc), exc))
    return "".join(parts).rstrip()


# ---------------------------------------------------------------------------
# Execution
# ---------------------------------------------------------------------------

def _execute(code: str, stdin_text: str, assertion: str | None = None) -> tuple[str, str, str | None]:
    """Execute user code and an optional assertion in a fresh namespace.

    Returns (stdout, stderr, error).  Both stdin and builtins.input are
    replaced so that ``input()`` consumes the supplied test input.
    """
    namespace: dict[str, Any] = {"__name__": "__main__"}
    out = io.StringIO()
    err = io.StringIO()
    old_stdin, old_stdout, old_stderr = sys.stdin, sys.stdout, sys.stderr
    old_input = builtins.input
    error: str | None = None

    try:
        stream = io.StringIO(stdin_text or "")

        def fake_input(prompt: str = "") -> str:
            if prompt:
                out.write(str(prompt))
            line = stream.readline()
            if line == "":
                raise EOFError("输入不足：程序仍在请求输入，但已经没有更多输入了。")
            return line.rstrip("\r\n")

        builtins.input = fake_input
        sys.stdin = stream
        sys.stdout = out
        sys.stderr = err

        exec(compile(code, "<solution>", "exec"), namespace)
        if assertion:
            exec(compile(assertion, "<tests>", "exec"), namespace)
    except SystemExit as exc:
        if exc.code not in (None, 0):
            error = f"程序提前退出：SystemExit({exc.code!r})"
    except BaseException as exc:  # noqa: BLE001 - user code may raise anything
        error = _format_error(exc)
    finally:
        sys.stdin, sys.stdout, sys.stderr = old_stdin, old_stdout, old_stderr
        builtins.input = old_input

    try:
        stdout = out.getvalue()
    except ValueError:
        stdout = ""
        error = error or "输出流被提前关闭了，请检查代码是否关闭了 sys.stdout。"
    try:
        stderr = err.getvalue()
    except ValueError:
        stderr = ""
    return stdout, stderr, error


def _elapsed_ms(started: float) -> float:
    return round((time.perf_counter() - started) * 1000, 2)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def judge_run(code: str, stdin_text: str = "") -> dict:
    """Run code once and return raw output/error (used by the Run button)."""
    started = time.perf_counter()
    stdout, stderr, error = _execute(code or "", stdin_text or "")
    return {
        "status": "error" if error else "ok",
        "stdout": stdout,
        "stderr": stderr,
        "error": error,
        "durationMs": _elapsed_ms(started),
    }


def judge_submit(code: str, tests: list[dict]) -> dict:
    """Run every test case independently and report each result."""
    if not isinstance(tests, list) or not tests:
        raise ValueError("tests must be a non-empty list")

    started = time.perf_counter()
    results: list[dict] = []

    for index, test in enumerate(tests, start=1):
        if not isinstance(test, dict):
            raise ValueError(f"tests[{index - 1}] must be an object")
        name = str(test.get("name") or f"测试 {index}")
        input_text = test.get("input") or ""
        expected = test.get("expected")
        assertion = test.get("assertion")
        has_expected = expected is not None
        expected_text = None if expected is None else str(expected)

        stdout, _stderr, error = _execute(code or "", input_text, assertion)

        passed = error is None
        if passed and has_expected:
            passed = _normalize_output(stdout) == _normalize_output(expected_text or "")

        results.append(
            {
                "name": name,
                "passed": passed,
                "input": input_text,
                "expected": expected_text,
                "actual": stdout,
                "error": error,
            }
        )

    passed_count = sum(1 for item in results if item["passed"])
    return {
        "status": "passed" if passed_count == len(results) else "failed",
        "passed": passed_count,
        "total": len(results),
        "tests": results,
        "durationMs": _elapsed_ms(started),
    }


def judge_request(payload_json: str) -> str:
    """JSON entry point used by the browser Worker and Node scripts."""
    try:
        payload = json.loads(payload_json)
        request_type = payload.get("type")
        if request_type == "run":
            result = judge_run(payload.get("code") or "", payload.get("input") or "")
        elif request_type == "submit":
            result = judge_submit(payload.get("code") or "", payload.get("tests") or [])
        else:
            return json.dumps(
                {"ok": False, "error": "未知的请求 type，应为 run 或 submit。"},
                ensure_ascii=False,
            )
        return json.dumps({"ok": True, "result": result}, ensure_ascii=False)
    except Exception as exc:  # noqa: BLE001 - always answer the Worker
        return json.dumps(
            {"ok": False, "error": f"{type(exc).__name__}: {exc}"},
            ensure_ascii=False,
        )
