"""
main.py
-------
CLI entry point. Example:

    python -m src.main --file examples/sample_project/app.py \
        --repo examples/sample_project --out report.md
"""

import argparse
from src.crew import run_review


def main():
    parser = argparse.ArgumentParser(description="AI Multi-Agent Code Reviewer")
    parser.add_argument("--file", required=True, help="Path to the Python file to review")
    parser.add_argument("--repo", default=None, help="Optional path to full repo for RAG context")
    parser.add_argument("--out", default="report.md", help="Output Markdown report path")
    args = parser.parse_args()

    with open(args.file, "r") as f:
        code = f.read()

    report = run_review(code, repo_path=args.repo)

    with open(args.out, "w") as f:
        f.write(report)

    print(f"\n✅ Report written to {args.out}\n")
    print(report)


if __name__ == "__main__":
    main()
