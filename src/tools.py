"""
tools.py
--------
Custom LangChain Tools that give the CrewAI agents real, deterministic
capabilities beyond "just asking an LLM". This is the part hiring managers
actually care about: LLMs hallucinate, so we ground the agents' opinions in
real static-analysis output (pylint, radon, regex secret scanning) and let
the LLM's job be *interpretation and synthesis*, not fact invention.
"""

import re
import subprocess
import tempfile
import os
from langchain.tools import tool


@tool("static_analysis_tool")
def static_analysis_tool(code: str) -> str:
    """
    Run pylint on a Python code snippet and return a condensed report of
    warnings/errors. Input: raw python source code as a string.
    """
    with tempfile.NamedTemporaryFile(suffix=".py", delete=False, mode="w") as f:
        f.write(code)
        path = f.name

    try:
        result = subprocess.run(
            ["pylint", path, "--disable=C0114,C0116", "--score=no"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        output = result.stdout.strip() or "No pylint issues found."
    except Exception as e:
        output = f"Static analysis failed to run: {e}"
    finally:
        os.unlink(path)

    return output


@tool("complexity_tool")
def complexity_tool(code: str) -> str:
    """
    Compute cyclomatic complexity per function using radon.
    Input: raw python source code as a string. Flags functions scoring
    'C' (moderate) or worse as candidates for refactoring.
    """
    with tempfile.NamedTemporaryFile(suffix=".py", delete=False, mode="w") as f:
        f.write(code)
        path = f.name

    try:
        result = subprocess.run(
            ["radon", "cc", path, "-s", "-n", "B"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        output = result.stdout.strip() or "All functions are low complexity (A/B grade)."
    except Exception as e:
        output = f"Complexity analysis failed to run: {e}"
    finally:
        os.unlink(path)

    return output


SECRET_PATTERNS = {
    "AWS Access Key": r"AKIA[0-9A-Z]{16}",
    "Generic API Key": r"(?i)(api|secret)_?key\s*=\s*['\"][A-Za-z0-9_\-]{16,}['\"]",
    "Hardcoded Password": r"(?i)password\s*=\s*['\"].+['\"]",
    "Private Key Block": r"-----BEGIN (RSA|EC|OPENSSH) PRIVATE KEY-----",
    "SQL String Concatenation": r"(SELECT|INSERT|UPDATE|DELETE).+\+\s*\w+",
}


@tool("security_scan_tool")
def security_scan_tool(code: str) -> str:
    """
    Regex-based scan for common security smells: hardcoded secrets,
    credentials, and naive SQL string concatenation (injection risk).
    Input: raw python source code as a string.
    """
    findings = []
    for label, pattern in SECRET_PATTERNS.items():
        for match in re.finditer(pattern, code):
            line_no = code[: match.start()].count("\n") + 1
            findings.append(f"[{label}] line {line_no}: {match.group()[:60]}")

    return "\n".join(findings) if findings else "No obvious security smells detected."
