# Product Spec Review Agent

An AI agent that reviews Product Requirement Documents (PRDs), identifies gaps and risks, and provides actionable product feedback. Built to explore observability and evaluation workflows with Arize AX.

**Stack:** OpenAI GPT-4o-mini · LangGraph · Arize AX

---

## System Overview

```mermaid
flowchart LR
    PRD["PRD text"] --> AGENT

    subgraph AGENT["LangGraph Agent (review_prd)"]
        direction TB
        S1["1 · Extract Structure"] --> S2["2 · Detect Ambiguity"]
        S2 --> S3["3 · Gap Analysis"]
        S3 --> S4["4 · Risk Assessment"]
        S4 --> S5["5 · Generate Report"]
    end

    AGENT -->|"structured review\nscore · verdict · actions"| OUT["StructuredReview"]

    S1 & S2 & S3 & S4 & S5 -.->|"OpenAI\ngpt-4o-mini"| LLM[("OpenAI API")]
    AGENT -.->|"OTLP spans\n(auto-instrumented)"| ARIZE[["Arize AX\nTracing · Datasets · Evals"]]
```

---

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# Fill in OPENAI_API_KEY, ARIZE_API_KEY, ARIZE_SPACE_ID
```

Get your Arize credentials at `app.arize.com` → Settings → API Keys.

---

## How It Works

The agent runs a 5-step LangGraph pipeline. Each step is a traced span in Arize AX:

1. **Extract Structure** — Parse the PRD into goals, requirements, user stories, and success metrics
2. **Detect Ambiguity** — Identify vague terms, undefined concepts, and conflicting statements
3. **Gap Analysis** — Surface missing edge cases, error states, and NFRs
4. **Risk Assessment** — Flag implementation risks with severity and mitigation advice
5. **Generate Report** — Synthesize into a score (0–10), verdict, and prioritized action items

Each step reads the accumulated state and appends its own structured output, so later steps reason over the results of earlier ones:

```mermaid
flowchart TD
    start(["prd_text + variant"]) --> n1["extract_structure"]
    n1 -->|"ExtractedStructure"| n2["detect_ambiguity"]
    n2 -->|"AmbiguityReport"| n3["gap_analysis"]
    n3 -->|"GapAnalysis"| n4["risk_assessment"]
    n4 -->|"RiskAssessment"| n5["generate_report"]
    n5 -->|"StructuredReview"| done(["final_review"])

    subgraph STATE["PRDReviewState (accumulates across steps)"]
        direction LR
        f1["extracted_structure"]
        f2["ambiguity_report"]
        f3["gap_analysis"]
        f4["risk_assessment"]
        f5["final_review"]
    end

    n1 -.-> f1
    n2 -.-> f2
    n3 -.-> f3
    n4 -.-> f4
    n5 -.-> f5
```

The final report distills everything into a score, verdict, critical issues, and prioritized action items:

```mermaid
flowchart LR
    R["StructuredReview"] --> A["overall_score (0–10)"]
    R --> B["verdict: approve / revise / reject"]
    R --> C["critical_issues[]"]
    R --> D["action_items[]\npriority · owner · blocking"]
    R --> E["executive_summary"]
```

Two prompt variants (`terse` / `detailed`) let you compare reviewer depth and eval scores.

### Experiment & Evaluation Flow

`experiments/runner.py` uploads the dataset, runs both prompt variants over every PRD, and scores each run with LLM-as-judge and code evaluators:

```mermaid
flowchart TB
    DS["eval_dataset.py\n5 PRDs (good / mediocre / poor)"] --> UP["upload_dataset → Arize"]
    UP --> EXP{"run experiment\nper variant"}
    EXP --> T1["task: prd_review_terse"]
    EXP --> T2["task: prd_review_detailed"]
    T1 --> EV["Evaluators"]
    T2 --> EV

    subgraph EV["Evaluators"]
        direction TB
        J["LLM-as-judge\ncoherence · relevance · actionability"]
        K["Code checks\nhas_critical_issues · normalized_score"]
    end

    EV --> RES[["Arize AX\ncomparison table + traced runs"]]
```

---

## Usage

**Smoke test (single PRD):**
```bash
python -c "
from dotenv import load_dotenv; load_dotenv()
from arize_setup.tracing import setup_arize_tracing; setup_arize_tracing()
from agent.graph import review_prd
result = review_prd('We need a login page. It should be fast and secure.', variant='terse')
print('Score:', result['final_review']['overall_score'])
print('Verdict:', result['final_review']['verdict'])
"
```

**Run prompt variant experiment (5 PRDs × 2 variants → 10 traced runs):**
```bash
python experiments/runner.py
```

**Interactive demo notebook:**
```bash
jupyter notebook notebooks/demo.ipynb
```

After running, view traces at `app.arize.com` → model `product-spec-review` → Tracing tab.

---

## Project Structure

```
agent/
  graph.py      LangGraph StateGraph (5 nodes, sequential)
  nodes.py      Node functions — one per pipeline step
  schemas.py    Pydantic models for state and step outputs
  prompts.py    System prompts — terse and detailed variants

arize_setup/
  tracing.py    register_otel() + LangChainInstrumentor setup
  evals.py      LLM-as-judge + code evaluators

data/
  sample_prds/  good, mediocre, poor example PRDs
  eval_dataset.py  5-item dataset for experiments

experiments/
  runner.py     Runs both variants, prints comparison table

notebooks/
  demo.ipynb    End-to-end walkthrough
```
