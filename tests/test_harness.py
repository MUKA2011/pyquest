"""Unit tests for js/judge_harness.py.

Run with: python tests/test_harness.py
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
HARNESS_PATH = ROOT / "js" / "judge_harness.py"


def load_harness():
    spec = importlib.util.spec_from_file_location("judge_harness", HARNESS_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class HarnessUnavailable(unittest.TestCase):
    def test_harness_file_exists(self):
        self.assertTrue(HARNESS_PATH.exists(), "js/judge_harness.py must exist")


class RunTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.h = load_harness()

    def test_prints_expression_result(self):
        result = self.h.judge_run("print(1 + 2)", "")
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["stdout"], "3\n")
        self.assertIsNone(result["error"])

    def test_input_supplies_lines_to_input(self):
        result = self.h.judge_run("n = int(input())\nprint(n + 1)", "41\n")
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["stdout"], "42\n")

    def test_input_without_prompt_does_not_invent_output(self):
        result = self.h.judge_run('name = input()\nprint("hi", name)', "Ada\n")
        self.assertEqual(result["stdout"], "hi Ada\n")

    def test_input_prompt_is_written_to_stdout(self):
        result = self.h.judge_run('name = input("name? ")\nprint(name)', "Ada\n")
        self.assertEqual(result["stdout"], "name? Ada\n")

    def test_too_many_inputs_raises_eoferror(self):
        result = self.h.judge_run("a = input()\nb = input()", "only-one\n")
        self.assertEqual(result["status"], "error")
        self.assertIn("EOFError", result["error"])

    def test_syntax_error_reports_line_number(self):
        result = self.h.judge_run("x = 1\nprint(x", "")
        self.assertEqual(result["status"], "error")
        self.assertIn("SyntaxError", result["error"])
        self.assertIn("line 2", result["error"])

    def test_runtime_error_reports_user_line(self):
        result = self.h.judge_run("x = 1\ny = 0\nprint(x / y)", "")
        self.assertEqual(result["status"], "error")
        self.assertIn("ZeroDivisionError", result["error"])
        self.assertIn("line 3", result["error"])
        self.assertNotIn("judge_harness.py", result["error"])

    def test_builtin_input_restored_after_run(self):
        self.h.judge_run("x = input()", "1\n")
        self.assertIsNone(self.h.judge_run("print('ok')", "")["error"])

    def test_duration_is_non_negative_number(self):
        result = self.h.judge_run("print(1)", "")
        self.assertIsInstance(result["durationMs"], (int, float))
        self.assertGreaterEqual(result["durationMs"], 0)

    def test_stdout_keeps_raw_trailing_spaces_during_run(self):
        result = self.h.judge_run('print("a  ")', "")
        self.assertEqual(result["stdout"], "a  \n")


class SubmitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.h = load_harness()

    def test_all_expected_outputs_pass(self):
        code = "a = int(input())\nb = int(input())\nprint(a + b)"
        result = self.h.judge_submit(code, [
            {"name": "2+3", "input": "2\n3\n", "expected": "5"},
            {"name": "10+20", "input": "10\n20\n", "expected": "30"},
        ])
        self.assertEqual(result["status"], "passed")
        self.assertEqual(result["passed"], 2)
        self.assertEqual(result["total"], 2)
        self.assertTrue(all(t["passed"] for t in result["tests"]))

    def test_wrong_answer_reports_expected_and_actual(self):
        result = self.h.judge_submit("print(1)", [
            {"name": "case", "input": "", "expected": "2"},
        ])
        self.assertEqual(result["status"], "failed")
        case = result["tests"][0]
        self.assertFalse(case["passed"])
        self.assertEqual(case["expected"], "2")
        self.assertEqual(case["actual"], "1\n")

    def test_trailing_whitespace_and_newlines_are_normalized(self):
        code = 'print("a   ")\nprint("b")\nprint()'
        result = self.h.judge_submit(code, [
            {"name": "formatting", "expected": "a\nb"},
            {"name": "crlf", "expected": "a\r\nb\r\n"},
        ])
        self.assertEqual(result["status"], "passed")

    def test_indentation_and_internal_blank_lines_are_preserved(self):
        code = 'print("  a")\nprint()\nprint("b")'
        result = self.h.judge_submit(code, [
            {"name": "strict", "expected": "  a\n\nb"},
            {"name": "missing indent", "expected": "a\n\nb"},
        ])
        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["passed"], 1)

    def test_assertion_case_runs_against_user_namespace(self):
        code = "a = 3\nb = 4\nprint(a + b)"
        result = self.h.judge_submit(code, [
            {"name": "variables", "assertion": "assert a == 3 and b == 4"},
        ])
        self.assertEqual(result["status"], "passed")

    def test_assertion_failure_is_reported_without_output_diff(self):
        result = self.h.judge_submit("x = 10", [
            {"name": "must be five", "assertion": "assert x == 5, 'x should be 5'"},
        ])
        self.assertEqual(result["status"], "failed")
        self.assertIn("AssertionError", result["tests"][0]["error"])
        self.assertIn("x should be 5", result["tests"][0]["error"])

    def test_expected_and_assertion_must_both_pass(self):
        code = "x = 5\nprint(x)"
        ok = self.h.judge_submit(code, [
            {"name": "both", "expected": "5", "assertion": "assert x == 5"},
        ])
        self.assertEqual(ok["status"], "passed")
        bad = self.h.judge_submit(code, [
            {"name": "both", "expected": "5", "assertion": "assert x == 6"},
        ])
        self.assertEqual(bad["status"], "failed")

    def test_one_failing_case_does_not_stop_others(self):
        result = self.h.judge_submit("print(1 / 0)", [
            {"name": "runtime error", "expected": "1"},
            {"name": "syntax error", "input": "", "assertion": "assert True"},
        ])
        self.assertEqual(result["total"], 2)
        self.assertTrue(all(not t["passed"] for t in result["tests"]))
        self.assertIn("ZeroDivisionError", result["tests"][0]["error"])

    def test_each_case_uses_a_fresh_namespace(self):
        code = "value = globals().get('value', 0) + 1\nprint(value)"
        result = self.h.judge_submit(code, [
            {"name": "first", "expected": "1"},
            {"name": "second", "expected": "1"},
        ])
        self.assertEqual(result["status"], "passed")

    def test_exit_zero_is_tolerated(self):
        result = self.h.judge_submit("print('bye')\nexit()", [
            {"name": "exit", "expected": "bye"},
        ])
        self.assertEqual(result["status"], "passed")

    def test_missing_input_is_reported_as_error(self):
        result = self.h.judge_submit("print(int(input()))", [
            {"name": "needs input", "input": "", "expected": "1"},
        ])
        self.assertEqual(result["status"], "failed")
        self.assertIn("EOFError", result["tests"][0]["error"])

    def test_empty_tests_is_rejected(self):
        with self.assertRaises(ValueError):
            self.h.judge_submit("print(1)", [])


class RequestProtocolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.h = load_harness()

    def test_run_request_roundtrip(self):
        raw = json.dumps({"type": "run", "code": "print('hey')", "input": ""})
        response = json.loads(self.h.judge_request(raw))
        self.assertTrue(response["ok"])
        self.assertEqual(response["result"]["stdout"], "hey\n")

    def test_submit_request_roundtrip(self):
        raw = json.dumps({
            "type": "submit",
            "code": "print(6 * 7)",
            "tests": [{"name": "answer", "expected": "42"}],
        })
        response = json.loads(self.h.judge_request(raw))
        self.assertTrue(response["ok"])
        self.assertEqual(response["result"]["status"], "passed")

    def test_unknown_request_type_is_reported(self):
        response = json.loads(self.h.judge_request(json.dumps({"type": "nope"})))
        self.assertFalse(response["ok"])
        self.assertIn("type", response["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
