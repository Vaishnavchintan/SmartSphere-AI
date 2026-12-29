# SmartSphere AI — Multi-Agent Code Review & Documentation System

A multi-agent system where four specialized AI agents (Code Quality, Security,
Documentation, Testing) collaborate — via **CrewAI** for orchestration and
**LangChain** for tools/RAG/LLM plumbing — to review Python code the way a
real engineering team would: multiple domain experts, each grounded in
deterministic tooling, synthesizing into one report.

## Why this project

Most "LLM wrapper" projects are a single prompt in a `while True` loop. This
one is designed to show systems-level thinking that's relevant to a
Microsoft SWE internship:

- **Agent orchestration**, not a single mega-prompt (CrewAI `Process.sequential`)
- **Grounded tool use** — agents call real static analysis (pylint, radon,
  regex secret scanning) instead of hallucinating issues
- **RAG over a real codebase** (LangChain + FAISS) so agents have context
  beyond a single file/diff
- **Provider-agnostic LLM layer** — one env var switches OpenAI ⇄ Azure OpenAI
- **A shippable API** (FastAPI), not just a notebook
- **Deterministic unit tests** for the parts of an AI system that actually
  can be tested without mocking an LLM

## Architecture

```mermaid
flowchart LR
    U[User: code / repo] --> API[FastAPI /review]
    API --> CREW[CrewAI Crew - sequential process]

    subgraph Agents
        CA[Code Quality Agent]
        SA[Security Auditor Agent]
        DW[Doc Writer Agent]
        TE[Test Engineer Agent]
    end

    CREW --> CA
    CREW --> SA
    CREW --> DW
    CREW --> TE

    CA --> T1[pylint tool]
    CA --> T2[radon complexity tool]
    SA --> T3[regex secret/SQLi scan tool]
    DW --> RAG[FAISS codebase retriever]
    TE --> RAG

    T1 & T2 & T3 & RAG --> LLM[LangChain LLM layer\nOpenAI / Azure OpenAI]
    LLM --> REPORT[Consolidated Markdown Report]
```

## Project structure

```
ai-code-review-crew/
├── src/
│   ├── llm.py       # provider-agnostic LLM factory (OpenAI / Azure)
│   ├── tools.py      # LangChain tools: pylint, radon, secret scanner
│   ├── rag.py        # FAISS-backed codebase retriever
│   ├── agents.py     # 4 CrewAI agent definitions
│   ├── crew.py        # Task + Crew orchestration
│   ├── main.py         # CLI entry point
│   └── api.py           # FastAPI service
├── tests/
│   └── test_tools.py     # deterministic unit tests (no LLM calls)
├── examples/sample_project/app.py   # intentionally flawed demo file
├── requirements.txt
└── .env.example
```

## Setup

### Option A — VS Code (recommended)
1. Open this folder in VS Code: `code SmartSphere-AI`
2. Install recommended extensions when prompted (Python, Pylance, debugpy)
3. Open the Command Palette → **Tasks: Run Task** → **Setup: Create venv + install deps**
4. Copy `.env.example` → `.env` and add your `OPENAI_API_KEY`
5. Press `F5` and pick a launch config: **Run API Server**, **Run CLI Review**, or **Run Tests**

### Option B — Terminal
```bash
cd SmartSphere-AI
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env   # add your OPENAI_API_KEY (or Azure creds)
```

## Run it

**CLI**, against the intentionally-flawed sample file:
```bash
python -m src.main --file examples/sample_project/app.py \
    --repo examples/sample_project --out report.md
```

**API server:**
```bash
uvicorn src.api:app --reload
# then POST to http://localhost:8000/review with {"code": "..."}
```

**Tests** (no API key required — pure static-analysis logic):
```bash
pytest tests/ -v
```

## What the sample file surfaces

`examples/sample_project/app.py` deliberately contains a hardcoded API key,
a SQL-injection-prone string concatenation, and a deeply nested
`process_orders` function — so a first run gives you a concrete, believable
demo report to screenshot for your resume/portfolio without needing a real
vulnerable codebase.

## Extending this for your application

Ideas if you want to push this further before submitting:
- Swap the FAISS index for Azure AI Search to make the Azure story end-to-end
- Add a GitHub Actions workflow that runs `/review` automatically on PRs
  and posts the report as a PR comment (shows CI/CD + webhook skills)
- Add a `parallel` CrewAI process mode and benchmark latency vs sequential
- Add a simple React/Next.js frontend that hits the FastAPI service

## Resume bullet you can adapt

> Built a multi-agent AI code review system (Python, LangChain, CrewAI, FastAPI)
> orchestrating 4 specialized LLM agents grounded in static analysis (pylint,
> radon) and RAG over the target codebase (FAISS); exposed as a REST API with
> a provider-agnostic LLM layer supporting OpenAI and Azure OpenAI.

<!-- Daily update -->
