"""
agents.py
---------
Defines the four specialist agents in the crew. Each agent has a narrow,
well-scoped role (mirrors how a real engineering team splits code review
responsibilities) rather than one monolithic "review this code" prompt.
Narrow roles + explicit tools = fewer hallucinations, easier debugging.
"""

from crewai import Agent
from src.llm import get_llm
from src.tools import static_analysis_tool, complexity_tool, security_scan_tool


def build_agents(retriever_tool=None):
    llm = get_llm()
    base_tools = [static_analysis_tool, complexity_tool]
    if retriever_tool:
        base_tools.append(retriever_tool)

    code_analyzer = Agent(
        role="Senior Code Quality Reviewer",
        goal=(
            "Identify correctness issues, style violations, and overly complex "
            "functions in the submitted code, citing specific line numbers."
        ),
        backstory=(
            "A 10-year veteran backend engineer who has reviewed thousands of "
            "pull requests and has zero tolerance for silent bugs or unreadable code."
        ),
        tools=base_tools,
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    security_auditor = Agent(
        role="Application Security Auditor",
        goal=(
            "Find security smells: hardcoded secrets, injection risks, unsafe "
            "deserialization, and missing input validation."
        ),
        backstory=(
            "A former pentester turned AppSec engineer who reviews code the way "
            "an attacker would read it."
        ),
        tools=[security_scan_tool] + ([retriever_tool] if retriever_tool else []),
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    doc_writer = Agent(
        role="Technical Documentation Specialist",
        goal=(
            "Produce clear, accurate docstrings and a short module-level summary "
            "for the code, suitable for onboarding a new engineer."
        ),
        backstory=(
            "A developer-experience engineer obsessed with making codebases "
            "approachable for newcomers."
        ),
        tools=[retriever_tool] if retriever_tool else [],
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    test_engineer = Agent(
        role="Test Coverage Engineer",
        goal=(
            "Propose concrete pytest test cases -- including edge cases and "
            "failure modes -- that would catch regressions in this code."
        ),
        backstory=(
            "A QA-minded SDET who believes untested code is unfinished code."
        ),
        tools=[retriever_tool] if retriever_tool else [],
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    return {
        "code_analyzer": code_analyzer,
        "security_auditor": security_auditor,
        "doc_writer": doc_writer,
        "test_engineer": test_engineer,
    }
