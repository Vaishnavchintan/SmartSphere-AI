"""
Unit tests for the deterministic tools layer. These run without any API key
or network access, since they only exercise pylint/radon/regex logic --
important for CI, and important to show in an internship application that
you write tests for the parts of an AI system that CAN be tested
deterministically, rather than trying to unit-test LLM output directly.
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.tools import static_analysis_tool, complexity_tool, security_scan_tool


def test_static_analysis_flags_unused_import():
    code = "import os\n\ndef foo():\n    return 1\n"
    result = static_analysis_tool.func(code)
    assert "os" in result or "unused" in result.lower()


def test_complexity_tool_reports_on_clean_code():
    code = "def add(a, b):\n    return a + b\n"
    result = complexity_tool.func(code)
    assert isinstance(result, str) and len(result) > 0


def test_complexity_tool_flags_nested_branches():
    code = """
def classify(x):
    if x > 0:
        if x > 10:
            if x > 100:
                return "huge"
            return "big"
        return "small"
    else:
        if x < -10:
            return "very negative"
        return "negative"
"""
    result = complexity_tool.func(code)
    assert "classify" in result


def test_security_scan_detects_hardcoded_api_key():
    code = 'API_KEY = "sk-test_1234567890abcdef1234567890"\n'
    result = security_scan_tool.func(code)
    assert "API Key" in result


def test_security_scan_detects_sql_concat():
    code = 'query = "SELECT * FROM users WHERE username = \'" + username + "\'"\n'
    result = security_scan_tool.func(code)
    assert "SQL" in result


def test_security_scan_clean_code_returns_no_findings():
    code = "def add(a, b):\n    return a + b\n"
    result = security_scan_tool.func(code)
    assert "No obvious security smells" in result
