"""
crew.py
-------
Wires agents into Tasks and orchestrates them as a sequential Crew.
This is the "controller" layer: given a chunk of code (and optionally a
whole repo for RAG context), it runs all four specialists and merges their
output into one Markdown report.
"""

import os
from crewai import Task, Crew, Process
from src.agents import build_agents

try:
    from src.rag import build_codebase_retriever_tool
except ImportError:
    build_codebase_retriever_tool = None


def run_review(code: str, repo_path: str | None = None) -> str:
    """
    Run the full multi-agent review pipeline on `code`.
    If repo_path is given, builds a RAG index over the repo so agents have
    broader context than just the single snippet/diff being reviewed.
    Returns a consolidated Markdown report (string).
    """
    retriever_tool = None
    if repo_path and os.path.isdir(repo_path):
        retriever_tool = build_codebase_retriever_tool(repo_path)

    agents = build_agents(retriever_tool)

    analyze_task = Task(
        description=(
            f"Review the following code for bugs, style issues, and complexity "
            f"hotspots. Use your tools rather than guessing.\n\nCODE:\n```python\n{code}\n```"
        ),
        expected_output="A bulleted list of issues, each with line number, severity, and a fix suggestion.",
        agent=agents["code_analyzer"],
    )

    security_task = Task(
        description=(
            f"Audit the following code for security vulnerabilities using your scan tool.\n\n"
            f"CODE:\n```python\n{code}\n```"
        ),
        expected_output="A bulleted list of security findings with severity (Low/Medium/High/Critical) and remediation steps.",
        agent=agents["security_auditor"],
    )

    doc_task = Task(
        description=(
            f"Write Google-style docstrings for every function/class in this code, "
            f"plus a 2-3 sentence module summary.\n\nCODE:\n```python\n{code}\n```"
        ),
        expected_output="The code's public functions/classes each with a docstring, plus a short module summary.",
        agent=agents["doc_writer"],
    )

    test_task = Task(
        description=(
            f"Propose pytest test cases (including edge cases) for this code. "
            f"Output actual test function skeletons.\n\nCODE:\n```python\n{code}\n```"
        ),
        expected_output="Runnable pytest test function skeletons covering normal, edge, and failure cases.",
        agent=agents["test_engineer"],
    )

    crew = Crew(
        agents=list(agents.values()),
        tasks=[analyze_task, security_task, doc_task, test_task],
        process=Process.sequential,
        verbose=True,
    )

    result = crew.kickoff()

    report = f"""# AI Code Review Report

## 🔍 Code Quality
{analyze_task.output.raw if analyze_task.output else "N/A"}

## 🔐 Security Audit
{security_task.output.raw if security_task.output else "N/A"}

## 📝 Documentation
{doc_task.output.raw if doc_task.output else "N/A"}

## ✅ Suggested Tests
{test_task.output.raw if test_task.output else "N/A"}
"""
    return report
